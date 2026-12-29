import asyncio
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple

from src.achievements.service import AchievementsService
from src.auth.schemas import OshiResponse
from src.dashboard.constants import DashboardConstants
from src.events.repository import EventsRepository
from src.logging_config import create_logger
from src.members.service import MemberService
from src.storage.service import StorageService
from src.tickets.service import TicketsService
from src.users.exceptions import PublicUserNotFoundError
from src.users.repository import UserRepository
from src.users.schemas import (
    PublicUserResponse,
    UserInDB,
    WrappedFavoriteDay,
    WrappedMemberStat,
    WrappedOshiStat,
    WrappedPeakMonth,
    WrappedShowHighlight,
    WrappedStats,
    WrappedTeamStat,
    WrappedTwoShotBreakdown,
    WrappedTwoShotStat,
)

logger = create_logger("wrapped_service", __name__)

DAYS_ORDER = list(DashboardConstants.DAYS)
THEATER_ROWS = set(DashboardConstants.THEATER_ROWS)
TEAM_TYPES_ORDER = ("LOVE", "DREAM", "PASSION", "TRAINEE", "JKT48")
TEAM_TYPES_RANK = {team: idx for idx, team in enumerate(TEAM_TYPES_ORDER)}


class WrappedService:
    """Single-pass service for building a user's public profile & Wrapped stats."""

    def __init__(
        self,
        user_repository: UserRepository,
        tickets_service: TicketsService,
        events_repository: EventsRepository,
        member_service: MemberService,
        achievements_service: AchievementsService,
        storage_service: StorageService,
    ):
        self.user_repository = user_repository
        self.tickets_service = tickets_service
        self.events_repository = events_repository
        self.member_service = member_service
        self.achievements_service = achievements_service
        self.storage_service = storage_service

    @staticmethod
    def _normalize_title(title: Optional[str]) -> str:
        return " ".join((title or "").strip().lower().split())

    @staticmethod
    def _extract_date_str(value: Any) -> Optional[str]:
        if isinstance(value, datetime):
            return value.strftime("%Y-%m-%d")
        if isinstance(value, str) and len(value) >= 10:
            return value[:10]
        return None

    @staticmethod
    def _extract_hour(value: Any) -> Optional[int]:
        if isinstance(value, datetime):
            return value.hour
        if isinstance(value, str):
            parts = value.strip().split(":")
            if parts and parts[0].isdigit():
                return int(parts[0])
        return None

    def _match_ticket_to_event(
        self,
        ticket,
        events_by_key: Dict[Tuple[str, str], List[dict]],
        events_by_date: Dict[str, List[dict]],
    ) -> Optional[dict]:
        date_str = self._extract_date_str(ticket.event.date if ticket.event else None)
        title_norm = self._normalize_title(ticket.event.title if ticket.event else None)
        if not date_str or not title_norm:
            return None

        candidates = events_by_key.get((title_norm, date_str))
        if not candidates:
            day_events = events_by_date.get(date_str, [])
            candidates = [
                e
                for e in day_events
                if (
                    title_norm in self._normalize_title(e.get("title"))
                    or self._normalize_title(e.get("title")) in title_norm
                )
                and self._normalize_title(e.get("title"))
            ]

        if not candidates:
            return None

        if len(candidates) == 1:
            return candidates[0]

        # Multiple shows on the same day with the same title -> pick closest hour
        ticket_hour = self._extract_hour(ticket.event.time if ticket.event else None)
        if ticket_hour is not None:
            best_event = None
            best_diff = 999
            for evt in candidates:
                evt_hour = self._extract_hour(evt.get("date"))
                if evt_hour is not None:
                    diff = abs(evt_hour - ticket_hour)
                    if diff < best_diff:
                        best_diff = diff
                        best_event = evt
            if best_event is not None:
                return best_event

        return candidates[0]

    async def get_public_profile(
        self,
        username: str,
        viewer_user_id: Optional[str] = None,
    ) -> PublicUserResponse:
        """Build full public profile with consolidated Wrapped stats in one pass.

        Queries each collection at most once:
        - users: 1 lookup
        - tickets: 1 fetch (filtered in-memory; all_tickets reused for achievements)
        - members: 1 active count + 1 find_by_ids + at most 1 find_by_names
        - events: 1 date-range fetch (only when tickets exist)
        """
        user_data = await self.user_repository.find_one({"username": username.lower()})
        if not user_data:
            raise PublicUserNotFoundError()

        user = UserInDB(**user_data)
        is_owner = bool(viewer_user_id and viewer_user_id == user.userId)
        if not user.isPublic and not is_owner:
            raise PublicUserNotFoundError()

        # Handle "This Year" (-1) and private previews with legacy unset publicYear
        # by defaulting to the current year
        if user.publicYear == -1 or (not user.isPublic and user.publicYear is None):
            query_year: Optional[int] = datetime.now().year
        else:
            query_year = user.publicYear
        display_year = query_year

        # Single fetch: tickets, active member count & avatar in parallel
        async def resolve_avatar():
            if not user.profilePicture:
                return None, None, None, user.blurHash
            try:
                variants = await self.storage_service.resolve_image_variants(
                    user.profilePicture, default_blur_hash=user.blurHash
                )
                return (
                    variants.get("url"),
                    variants.get("url_medium"),
                    variants.get("url_small"),
                    variants.get("blurHash") or user.blurHash,
                )
            except Exception:
                return user.profilePicture, None, None, user.blurHash

        all_tickets, total_active_members, avatar_tuple = await asyncio.gather(
            self.tickets_service.get_my_tickets(
                user.userId, None, resolve_images=False
            ),
            self.member_service.repository.count(include_inactive=False),
            resolve_avatar(),
        )
        (
            profile_picture,
            profile_picture_medium,
            profile_picture_small,
            blur_hash,
        ) = avatar_tuple

        # Filter tickets in-memory for query_year (zero duplicate DB query!)
        if query_year is not None:
            year_prefix = f"{query_year}-"
            tickets = [
                t
                for t in all_tickets
                if (
                    self._extract_date_str(t.event.date if t.event else None) or ""
                ).startswith(year_prefix)
            ]
        else:
            tickets = all_tickets

        # Lifetime achievements (computed from already-fetched all_tickets)
        achievements_full = self.achievements_service.calculate_achievements_full(
            all_tickets
        )
        unlocked_achievements = sum(1 for a in achievements_full if a.get("isUnlocked"))
        total_achievements = len(achievements_full)

        # Single-pass aggregation over period tickets
        total_shows = len(tickets)
        estimated_hours = total_shows * 2
        row_counts: Dict[str, int] = {}
        seat_counts: Dict[str, int] = {}
        show_counts: Dict[str, int] = {}
        heatmap_data: Dict[str, int] = {}
        monthly_counts = [0] * 12
        day_counts: Dict[str, int] = {d: 0 for d in DAYS_ORDER}

        two_shot_breakdown = WrappedTwoShotBreakdown()
        two_shot_member_counts: Dict[str, int] = {}
        two_shot_member_last_date: Dict[str, Tuple[str, str]] = {}
        total_two_shots = 0
        ticket_dates: List[datetime] = []

        for t in tickets:
            date_str = self._extract_date_str(t.event.date if t.event else None)
            if date_str:
                heatmap_data[date_str] = heatmap_data.get(date_str, 0) + 1
                try:
                    dt = datetime.strptime(date_str, "%Y-%m-%d")
                    ticket_dates.append(dt)
                    monthly_counts[dt.month - 1] += 1
                    day_name = (
                        t.event.day.strip().capitalize()
                        if t.event and t.event.day
                        else dt.strftime("%A")
                    )
                    if day_name in day_counts:
                        day_counts[day_name] += 1
                    else:
                        fallback_day = dt.strftime("%A")
                        if fallback_day in day_counts:
                            day_counts[fallback_day] += 1
                except ValueError:
                    pass

            if t.event and t.event.title:
                title_clean = t.event.title.strip()
                if title_clean:
                    show_counts[title_clean] = show_counts.get(title_clean, 0) + 1

            if t.seat and t.seat.section:
                section_clean = t.seat.section.strip().upper()
                if section_clean:
                    row = section_clean[0]
                    if row in THEATER_ROWS:
                        row_counts[row] = row_counts.get(row, 0) + 1
                    if t.seat.number is not None and str(t.seat.number).strip():
                        seat_key = f"{row}-{t.seat.number}"
                        seat_counts[seat_key] = seat_counts.get(seat_key, 0) + 1

            if t.two_shot and t.two_shot.member_name:
                total_two_shots += 1
                m_name = t.two_shot.member_name.strip()
                two_shot_member_counts[m_name] = (
                    two_shot_member_counts.get(m_name, 0) + 1
                )
                ts_sort_key = (
                    date_str or "",
                    (t.event.time or "").strip() if t.event else "",
                )
                prev_key = two_shot_member_last_date.get(m_name)
                if prev_key is None or ts_sort_key > prev_key:
                    two_shot_member_last_date[m_name] = ts_sort_key
                ts_type = (t.two_shot.type or "").strip().lower()
                if ts_type == "roulette":
                    two_shot_breakdown.roulette += 1
                elif ts_type == "birthday":
                    two_shot_breakdown.birthday += 1
                elif ts_type == "graduate":
                    two_shot_breakdown.graduate += 1
                elif ts_type == "chekicha":
                    two_shot_breakdown.chekicha += 1

        # Top row, top exact seat, top show
        top_row = None
        top_row_count = 0
        if row_counts:
            top_row = max(row_counts, key=lambda r: (row_counts[r], r))
            top_row_count = row_counts[top_row]

        top_seat = None
        top_seat_count = 0
        if seat_counts:
            top_seat = max(seat_counts, key=lambda s: (seat_counts[s], s))
            top_seat_count = seat_counts[top_seat]

        top_show = None
        top_show_count = 0
        if show_counts:
            top_show = max(show_counts, key=lambda s: (show_counts[s], s))
            top_show_count = show_counts[top_show]

        # Peak month & favorite day
        peak_month = None
        max_month_count = max(monthly_counts) if monthly_counts else 0
        if max_month_count > 0:
            peak_month = WrappedPeakMonth(
                monthIndex=monthly_counts.index(max_month_count) + 1,
                count=max_month_count,
            )

        favorite_day = None
        if any(day_counts.values()):
            best_day = max(DAYS_ORDER, key=lambda d: day_counts.get(d, 0))
            if day_counts[best_day] > 0:
                favorite_day = WrappedFavoriteDay(
                    day=best_day, count=day_counts[best_day]
                )

        # Single batch events query for Theater Member Meetings & Team Breakdown
        member_meeting_counts: Dict[str, int] = {}
        matched_shows_count = 0
        team_counts: Dict[str, int] = {}
        matched_team_shows_count = 0

        if ticket_dates:
            min_dt = min(ticket_dates) - timedelta(days=1)
            max_dt = max(ticket_dates) + timedelta(days=2)
            raw_events = await self.events_repository.find_events_for_wrapped(
                min_dt, max_dt
            )

            events_by_key: Dict[Tuple[str, str], List[dict]] = {}
            events_by_date: Dict[str, List[dict]] = {}
            for evt in raw_events:
                evt_date_str = self._extract_date_str(evt.get("date"))
                evt_title_norm = self._normalize_title(evt.get("title"))
                if not evt_date_str or not evt_title_norm:
                    continue
                events_by_key.setdefault((evt_title_norm, evt_date_str), []).append(evt)
                events_by_date.setdefault(evt_date_str, []).append(evt)

            for t in tickets:
                matched_evt = self._match_ticket_to_event(
                    t, events_by_key, events_by_date
                )
                if not matched_evt:
                    continue
                member_ids = matched_evt.get("memberIds") or []
                if member_ids:
                    matched_shows_count += 1
                    for m_id in set(str(mid) for mid in member_ids if mid):
                        member_meeting_counts[m_id] = (
                            member_meeting_counts.get(m_id, 0) + 1
                        )

                raw_data = matched_evt.get("raw_data")
                detail = raw_data.get("detail") if isinstance(raw_data, dict) else None
                raw_team = (
                    detail.get("jkt48_member_type")
                    if isinstance(detail, dict)
                    else None
                )
                team_type = (
                    raw_team.strip().upper() if isinstance(raw_team, str) else ""
                )
                if team_type in TEAM_TYPES_RANK:
                    matched_team_shows_count += 1
                    team_counts[team_type] = team_counts.get(team_type, 0) + 1

        sorted_teams = sorted(
            team_counts.items(),
            key=lambda kv: (-kv[1], TEAM_TYPES_RANK[kv[0]]),
        )
        top_teams: List[WrappedTeamStat] = []
        for team_name, count in sorted_teams:
            pct = (
                round((count / matched_team_shows_count) * 100, 1)
                if matched_team_shows_count > 0
                else 0.0
            )
            top_teams.append(
                WrappedTeamStat(
                    team=team_name,
                    count=count,
                    percentageOfShows=pct,
                )
            )

        unique_members_met = len(member_meeting_counts)
        oshi_id_list = [str(oid) for oid in (user.oshiIds or [])]
        oshi_id_set = set(oshi_id_list)

        sorted_members_met = sorted(
            member_meeting_counts.items(),
            key=lambda kv: (-kv[1], 0 if kv[0] in oshi_id_set else 1, kv[0]),
        )
        top_member_ids = [mid for mid, _ in sorted_members_met[:5]]

        sorted_two_shots = sorted(
            two_shot_member_counts.items(),
            key=lambda kv: kv[0].lower(),
        )
        sorted_two_shots.sort(
            key=lambda kv: (
                kv[1],
                two_shot_member_last_date.get(kv[0], ("", "")),
            ),
            reverse=True,
        )
        sorted_two_shots = sorted_two_shots[:5]

        # Batch-fetch ALL needed members by ID once (oshis + topMembersMet)
        needed_member_ids = list(dict.fromkeys(top_member_ids + oshi_id_list))
        member_docs = await self.member_service.repository.find_by_ids(
            needed_member_ids
        )

        # Index fetched docs by id, lowercase name, and lowercase nickname
        member_by_id: Dict[str, dict] = {}
        member_by_name: Dict[str, dict] = {}

        def _index_member(doc: dict):
            mid = str(doc.get("id") or "")
            if mid:
                member_by_id[mid] = doc
            name_val = (doc.get("name") or "").strip().lower()
            if name_val:
                member_by_name[name_val] = doc
            nick_val = (doc.get("nickname") or "").strip().lower()
            if nick_val and nick_val not in member_by_name:
                member_by_name[nick_val] = doc

        for doc in member_docs:
            _index_member(doc)

        # Fetch only missing top 2-shot members in a single batch query
        missing_ts_names = [
            name
            for name, _ in sorted_two_shots
            if name.strip().lower() not in member_by_name
        ]
        if missing_ts_names:
            extra_docs = await self.member_service.repository.find_by_names(
                missing_ts_names
            )
            for doc in extra_docs:
                mid = str(doc.get("id") or "")
                if mid and mid not in member_by_id:
                    member_docs.append(doc)
                _index_member(doc)

        # Resolve images ONCE per unique member document in parallel
        if member_docs:
            await asyncio.gather(
                *(self.member_service._resolve_member(doc) for doc in member_docs)
            )

        # Build profile.oshis + wrapped.oshiSpotlight from already-resolved member docs
        oshis: List[OshiResponse] = []
        oshi_spotlight: List[WrappedOshiStat] = []
        for oid_str in oshi_id_list:
            doc = member_by_id.get(oid_str)
            if not doc:
                continue
            m_name = doc.get("name", "Unknown")
            m_nick = doc.get("nickname") or "-"
            socials_raw = doc.get("socials")
            socials = socials_raw if isinstance(socials_raw, dict) else None

            oshis.append(
                OshiResponse(
                    id=oid_str,
                    name=m_name,
                    nickname=m_nick,
                    generation=doc.get("generation") or "-",
                    memberType=doc.get("member_type"),
                    profilePicture=doc.get("img")
                    or "https://upload.wikimedia.org/wikipedia/commons/8/82/JKT48.svg",
                    profilePicture_medium=doc.get("img_medium"),
                    profilePicture_small=doc.get("img_small"),
                    blurHash=doc.get("blurHash"),
                    catchphrase=doc.get("jiko") or "-",
                    socials=socials,
                )
            )

            ts_count = 0
            for ts_name, cnt in two_shot_member_counts.items():
                if ts_name.lower() == m_name.lower() or (
                    m_nick != "-" and ts_name.lower() == m_nick.lower()
                ):
                    ts_count += cnt

            oshi_spotlight.append(
                WrappedOshiStat(
                    id=oid_str,
                    name=m_name,
                    nickname=doc.get("nickname"),
                    generation=doc.get("generation"),
                    memberType=doc.get("member_type"),
                    profilePicture=doc.get("img"),
                    profilePicture_medium=doc.get("img_medium"),
                    profilePicture_small=doc.get("img_small"),
                    blurHash=doc.get("blurHash"),
                    theaterMeetings=member_meeting_counts.get(oid_str, 0),
                    twoShotCount=ts_count,
                )
            )

        # Build top 5 members met in theater
        top_members_met: List[WrappedMemberStat] = []
        for mid, count in sorted_members_met[:5]:
            doc = member_by_id.get(mid)
            if not doc:
                continue
            pct = (
                round((count / matched_shows_count) * 100, 1)
                if matched_shows_count > 0
                else 0.0
            )
            top_members_met.append(
                WrappedMemberStat(
                    id=mid,
                    name=doc.get("name", "Unknown"),
                    nickname=doc.get("nickname"),
                    generation=doc.get("generation"),
                    memberType=doc.get("member_type"),
                    count=count,
                    percentageOfShows=pct,
                    isOshi=mid in oshi_id_set,
                    imageUrl=doc.get("img"),
                    imageUrl_medium=doc.get("img_medium"),
                    imageUrl_small=doc.get("img_small"),
                    blurHash=doc.get("blurHash"),
                )
            )

        # Build top 5 2-shot members from already-resolved docs
        top_two_shots: List[WrappedTwoShotStat] = []
        for name, count in sorted_two_shots:
            doc = member_by_name.get(name.strip().lower())
            top_two_shots.append(
                WrappedTwoShotStat(
                    name=name,
                    count=count,
                    imageUrl=doc.get("img") if doc else None,
                    imageUrl_medium=doc.get("img_medium") if doc else None,
                    imageUrl_small=doc.get("img_small") if doc else None,
                    blurHash=doc.get("blurHash") if doc else None,
                )
            )

        # First & last show (pure in-memory, zero DB queries)
        first_show = None
        last_show = None
        if tickets:
            chronological = sorted(
                tickets,
                key=lambda x: (
                    self._extract_date_str(x.event.date if x.event else None) or "",
                    x.event.time if x.event and x.event.time else "",
                ),
            )

            def build_show_highlight(t) -> WrappedShowHighlight:
                title = t.event.title.strip() if t.event and t.event.title else "-"
                seat_label = None
                if t.seat and t.seat.section:
                    row = t.seat.section.strip().upper()[0]
                    seat_label = (
                        f"{row}-{t.seat.number}" if t.seat.number is not None else row
                    )
                return WrappedShowHighlight(
                    title=title,
                    date=self._extract_date_str(t.event.date if t.event else None)
                    or "",
                    time=t.event.time if t.event else None,
                    seat=seat_label,
                )

            first_show = build_show_highlight(chronological[0])
            last_show = (
                first_show
                if len(chronological) == 1
                else build_show_highlight(chronological[-1])
            )

        wrapped = WrappedStats(
            totalShows=total_shows,
            estimatedHours=estimated_hours,
            totalTwoShots=total_two_shots,
            topRow=top_row,
            topRowCount=top_row_count,
            topSeat=top_seat,
            topSeatCount=top_seat_count,
            topShow=top_show,
            topShowCount=top_show_count,
            rowCounts=row_counts,
            seatCounts=seat_counts,
            showCounts=show_counts,
            heatmapData=heatmap_data,
            matchedShowsCount=matched_shows_count,
            matchedTeamShowsCount=matched_team_shows_count,
            uniqueMembersMet=unique_members_met,
            totalActiveMembers=total_active_members,
            twoShotBreakdown=two_shot_breakdown,
            topMembersMet=top_members_met,
            topTeams=top_teams,
            oshiSpotlight=oshi_spotlight,
            topTwoShots=top_two_shots,
            monthlyCounts=monthly_counts,
            peakMonth=peak_month,
            favoriteDay=favorite_day,
            firstShow=first_show,
            lastShow=last_show,
            unlockedAchievements=unlocked_achievements,
            totalAchievements=total_achievements,
        )

        return PublicUserResponse(
            name=user.name,
            username=user.username,
            bio=user.bio,
            profilePicture=profile_picture,
            profilePicture_medium=profile_picture_medium,
            profilePicture_small=profile_picture_small,
            blurHash=blur_hash,
            oshis=oshis,
            createdAt=user.createdAt,
            publicYear=display_year,
            publicStyle=user.publicStyle,
            isPublic=user.isPublic,
            isOwner=is_owner,
            wrapped=wrapped,
        )
