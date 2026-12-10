import asyncio
import base64
import json
import time
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from urllib.parse import quote_plus, urljoin, urlparse

import httpx
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

from src.admin.schemas import IDNLivePlusConfig
from src.admin.service import AdminService
from src.auth.schemas import UserCurrent
from src.config import Settings
from src.live.constants import IDN_HEADERS
from src.live.exceptions import (
    CommentsFetchError,
    FetchIdnError,
    FetchShowroomError,
    GiftsFetchError,
    ProxyError,
    StreamingUrlNotFoundError,
)
from src.live.idn_auth import cognito_refresh_tokens, extract_session_id
from src.live.schemas import (
    LiveMember,
    LiveResponse,
    LiveStatus,
    LiveStreamInfo,
    LiveStreamingURL,
)
from src.logging_config import create_logger
from src.members.repository import MemberRepository

logger = create_logger("live_service", __name__)


class LiveService:
    _cache = {}
    _cache_ttl = 10  # seconds cache
    _idn_config_cache = None
    _idn_config_updated_at = 0
    _token_expires_at = 0.0

    def __init__(
        self,
        member_repository: MemberRepository,
        admin_service: AdminService,
        config: Settings,
    ):
        self.member_repository = member_repository
        self.admin_service = admin_service
        self.config = config
        self.showroom_headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
            "Accept": "application/json, text/plain, */*",
            "Referer": "https://www.showroom-live.com/",
        }

    async def get_live_status(self) -> LiveResponse:
        """Get unified live status from Showroom and IDN"""
        now = datetime.now(timezone.utc)
        if "data" in LiveService._cache:
            updated_at = LiveService._cache.get("updated_at")
            if (
                updated_at
                and (now - updated_at).total_seconds() < LiveService._cache_ttl
            ):
                return LiveService._cache["data"]

        showroom_lives, idn_lives = await asyncio.gather(
            self.fetch_showroom_lives(), self.fetch_idn_lives(), return_exceptions=True
        )

        if isinstance(showroom_lives, Exception):
            logger.error(f"Error fetching Showroom lives: {showroom_lives!r}")
            showroom_lives = LiveService._cache.get("showroom_lives", [])
        else:
            LiveService._cache["showroom_lives"] = showroom_lives

        if isinstance(idn_lives, Exception):
            logger.error(f"Error fetching IDN lives: {idn_lives!r}")
            idn_lives = LiveService._cache.get("idn_lives", [])
        else:
            LiveService._cache["idn_lives"] = idn_lives

        all_lives = showroom_lives + idn_lives
        response = LiveResponse(data=all_lives, total=len(all_lives), updated_at=now)

        LiveService._cache["data"] = response
        LiveService._cache["updated_at"] = now
        return response

    async def fetch_showroom_lives(self) -> List[LiveStatus]:
        """Fetch active JKT48 rooms from official Showroom API"""
        url = "https://www.showroom-live.com/api/live/onlives"
        try:
            async with httpx.AsyncClient(headers=self.showroom_headers) as client:
                res = await client.get(url, timeout=10.0)
                res.raise_for_status()
                data = res.json()

                all_rooms_map = {}
                for genre in data.get("onlives", []):
                    for room in genre.get("lives", []):
                        rid = room.get("room_id")
                        if rid:
                            all_rooms_map[rid] = room

                all_rooms = list(all_rooms_map.values())

                if not all_rooms:
                    return []

                # Fetch all members to match (including trainees)
                active_members = await self.member_repository.find_all(limit=500)
                member_map = {}
                for m in active_members:
                    showroom_url = m.get("socials", {}).get("showroom", "")
                    if showroom_url:
                        # Extract room_url_key from URL (last part)
                        key = showroom_url.split("/")[-1].strip()
                        if key:
                            member_map[key] = m

                results = []
                for room in all_rooms:
                    key = room.get("room_url_key")
                    if key in member_map or key == "officialJKT48":
                        if key in member_map:
                            member_data = member_map[key]
                            member = LiveMember(
                                id=member_data["id"],
                                name=member_data["name"],
                                nickname=member_data.get("nickname"),
                                img=member_data.get("img"),
                            )
                        else:
                            # Fallback for official account
                            member = LiveMember(
                                id=f"temp_sr_{key}",
                                name=room.get("main_name", "JKT48 Official"),
                                nickname="officialJKT48",
                                img=room.get("image")
                                or "/media/news/migrated/jkt48logo.jpg",
                            )

                        results.append(
                            LiveStatus(
                                platform="showroom",
                                room_id=str(room.get("room_id")),
                                room_url_key=key,
                                live_id=f"{room.get('room_id')}-{room.get('started_at')}"
                                if room.get("started_at")
                                else None,
                                title=room.get("main_name"),
                                view_num=room.get("view_num", 0),
                                image=room.get("image"),
                                start_at=datetime.fromtimestamp(
                                    room.get("started_at"), tz=timezone.utc
                                )
                                if room.get("started_at")
                                else None,
                                member=member,
                            )
                        )

                # DEBUG MOCK: If no JKT48 members are live, take up to 8 Showroom lives for testing multi-view
                if self.config.is_env_dev and not results and all_rooms:
                    for room in all_rooms[:1]:
                        results.append(
                            LiveStatus(
                                platform="showroom",
                                room_id=str(room.get("room_id")),
                                room_url_key=room.get("room_url_key"),
                                live_id=f"{room.get('room_id')}-{room.get('started_at')}"
                                if room.get("started_at")
                                else None,
                                title=f"[DEBUG] {room.get('main_name')}",
                                view_num=room.get("view_num", 0),
                                image=room.get("image"),
                                start_at=datetime.fromtimestamp(
                                    room.get("started_at"), tz=timezone.utc
                                )
                                if room.get("started_at")
                                else datetime.now(timezone.utc),
                                member=LiveMember(
                                    id=f"debug_{room.get('room_id')}",
                                    name=room.get("main_name"),
                                    nickname=room.get("nickname")
                                    or room.get("main_name"),
                                    img="",
                                ),
                            )
                        )

                return results
        except Exception as e:
            logger.exception(f"Exception in fetch_showroom_lives: {str(e)}")
            raise FetchShowroomError()

    async def _refresh_idn_tokens(self, refresh_token: str, client_id: str) -> bool:
        result = await cognito_refresh_tokens(refresh_token, client_id)
        if not result:
            return False
        try:
            id_token = result["id_token"]
            access_token = result["access_token"]
            expires_in = result.get("expires_in", 86400)
            session_id = extract_session_id(id_token) or (
                LiveService._idn_config_cache.get("session_id")
                if LiveService._idn_config_cache
                else None
            )
            update_data = IDNLivePlusConfig(
                auth_token=id_token,
                access_token=access_token,
                session_id=session_id,
                refresh_token=refresh_token,
                cognito_client_id=client_id,
            )
            await self.admin_service.update_idn_live_plus_config(update_data)
            LiveService._token_expires_at = time.time() + expires_in
            LiveService._idn_config_cache = None
            logger.info(
                "IDN tokens refreshed via Cognito (fallback). "
                f"Expires in {expires_in}s"
            )
            return True
        except Exception as e:
            logger.exception(f"Failed to save refreshed IDN tokens: {e!r}")
            return False

    async def _get_idn_config(self) -> dict:
        """Fetch IDN config from cache or DB, fallback to .env."""
        now = time.time()
        is_token_expired = (
            LiveService._token_expires_at > 0
            and now >= LiveService._token_expires_at - 1800
        )

        if (
            LiveService._idn_config_cache
            and (now - LiveService._idn_config_updated_at) < 60
            and not is_token_expired
        ):
            self._log_token_expiry(now, prefix="[CACHED] ")
            logger.info("Using cached IDN config")
            return LiveService._idn_config_cache
        try:
            db_config = await self.admin_service.get_idn_live_plus_config()
        except Exception as e:
            logger.warning(f"Failed to fetch IDN config from DB: {e!r}")
            db_config = None

        merged_config = {
            "api_key": self.config.idn_live_plus_api_key,
            "auth_token": self.config.idn_auth_token,
            "access_token": self.config.idn_access_token,
            "session_id": self.config.idn_session_id,
            "aes_key": self.config.IDN_AES_KEY,
            "refresh_token": self.config.idn_refresh_token,
            "cognito_client_id": self.config.cognito_client_id,
            "enabled": True,
        }

        enabled = True

        if db_config:
            config_data = db_config.data
            enabled = config_data.enabled
            merged_config["enabled"] = enabled if enabled is not None else True
            if config_data.api_key:
                merged_config["api_key"] = config_data.api_key
            if config_data.auth_token:
                merged_config["auth_token"] = config_data.auth_token
            if config_data.access_token:
                merged_config["access_token"] = config_data.access_token
            if config_data.session_id:
                merged_config["session_id"] = config_data.session_id
            if config_data.aes_key:
                merged_config["aes_key"] = config_data.aes_key
            if config_data.refresh_token:
                merged_config["refresh_token"] = config_data.refresh_token
            if config_data.cognito_client_id:
                merged_config["cognito_client_id"] = config_data.cognito_client_id

        # Override _token_expires_at from actual JWT expiry (accurate after restart)
        for token_key in ("auth_token", "access_token"):
            token = merged_config.get(token_key)
            if token:
                try:
                    _, payload_b64, _ = token.split(".")
                    padding = 4 - len(payload_b64) % 4
                    if padding != 4:
                        payload_b64 += "=" * padding
                    payload = json.loads(base64.urlsafe_b64decode(payload_b64))
                    exp = int(payload.get("exp", 0))
                    if exp and (
                        not LiveService._token_expires_at
                        or exp < LiveService._token_expires_at
                    ):
                        LiveService._token_expires_at = exp
                except Exception as e:
                    logger.exception(f"Failed to check intial token expiry: {e!r}")
        # Re-evaluate token expiry after fetching from DB/JWT
        is_token_expired = (
            LiveService._token_expires_at > 0
            and now >= LiveService._token_expires_at - 1800
        )

        refresh_token = merged_config.get("refresh_token")
        client_id = merged_config.get("cognito_client_id")
        if refresh_token and client_id and enabled:
            if not LiveService._token_expires_at:
                LiveService._token_expires_at = now
            if is_token_expired or not merged_config.get("auth_token"):
                logger.info("IDN tokens expired or missing, attempting Cognito refresh")
                await self._refresh_idn_tokens(refresh_token, client_id)
                merged_config = await self._get_idn_config()
                return merged_config

        LiveService._idn_config_cache = merged_config
        LiveService._idn_config_updated_at = now

        self._log_token_expiry(now, prefix="[FETCHED] ")
        return merged_config

    def _log_token_expiry(self, now: float, prefix: str = ""):
        if LiveService._token_expires_at > 0:
            from datetime import timedelta

            exp_dt = datetime.fromtimestamp(
                LiveService._token_expires_at, tz=timezone(timedelta(hours=7))
            )
            exp_str = exp_dt.strftime("%d %b %Y, %H:%M WIB")
            diff_sec = int(LiveService._token_expires_at - now)

            if diff_sec > 0:
                h, r = divmod(diff_sec, 3600)
                m, s = divmod(r, 60)
                expires_in = f"{h}h {m}m" if h > 0 else f"{m}m {s}s"
            else:
                expires_in = "already expired"

            logger.info(
                f"{prefix}IDN Token Status | Expires at: {exp_str} · Expires in {expires_in}"
            )
        else:
            logger.info(f"{prefix}IDN Token Status | No token expiry set in database")

    async def _fetch_premium_idn_raw_streams(
        self, status_filter: Optional[List[str]] = None
    ) -> List[dict]:
        """Fetch premium streams (IDN Live+) using the IDN API Key"""
        idn_config = await self._get_idn_config()
        api_key = idn_config.get("api_key")
        if not api_key:
            return []

        url = "https://api.idn.app/api/v4/livestreams?category=idnliveplus&n=1"
        try:
            async with httpx.AsyncClient() as client:
                res = await client.get(
                    url, headers={"x-api-key": api_key, **IDN_HEADERS}, timeout=30.0
                )
                res.raise_for_status()
                res_data = res.json()
                items = res_data.get("data") or []

                normalized = []
                for item in items:
                    # Only include streams created by JKT48
                    creator_name = item.get("creator", {}).get("name", "")
                    if creator_name.strip().upper() != "JKT48":
                        continue

                    status = str(item.get("status", "")).upper()
                    if status_filter is not None and status not in status_filter:
                        continue

                    # Normalize live_at integer to ISO format string so the existing parser doesn't break
                    live_at_int = item.get("live_at")
                    live_at_str = None
                    if live_at_int:
                        try:
                            # Convert to ISO string with Z
                            dt = datetime.fromtimestamp(live_at_int, tz=timezone.utc)
                            live_at_str = dt.isoformat().replace("+00:00", "Z")
                        except Exception:
                            pass

                    item["live_at"] = live_at_str
                    item["live_type"] = "idnliveplus"
                    item["streamer_uuid"] = item.get("creator", {}).get("uuid")
                    item["record"] = idn_config.get("enabled", True)
                    normalized.append(item)
                return normalized
        except Exception as e:
            logger.warning(f"Failed to fetch IDN premium streams: {e!r}")

        return []

    async def fetch_idn_lives(self) -> List[LiveStatus]:
        """Fetch active JKT48 streams from official IDN GraphQL"""
        url = "https://api.idn.app/graphql"
        query = """
        query GetLivestream($page: Int) {
            getLivestreams(page: $page) {
            slug
            title
            image_url
            view_count
            playback_url
            room_identifier
            status
            live_at
            creator {
              name
              username
            }
          }
        }
        """
        try:
            async with httpx.AsyncClient() as client:
                # Fetch first 4 pages concurrently to ensure we capture all active streams
                tasks = []
                for page in range(1, 5):
                    tasks.append(
                        client.post(
                            url,
                            json={"query": query, "variables": {"page": page}},
                            headers=IDN_HEADERS,
                            timeout=30.0,
                        )
                    )

                responses = await asyncio.gather(*tasks, return_exceptions=True)

                raw_streams = []
                for res in responses:
                    if isinstance(res, Exception):
                        logger.warning(f"Failed to fetch IDN page: {res!r}")
                        continue
                    try:
                        res.raise_for_status()
                        res_data = res.json()
                        page_streams = res_data.get("data", {}).get(
                            "getLivestreams", []
                        )
                        if page_streams:
                            raw_streams.extend(page_streams)
                    except Exception as parse_err:
                        logger.warning(
                            f"Error parsing IDN response page: {parse_err!r}"
                        )

                premium_streams = await self._fetch_premium_idn_raw_streams(
                    status_filter=["LIVE", "ON_LIVE"]
                )
                raw_streams = premium_streams + raw_streams

                if not raw_streams:
                    return []

                # Deduplicate streams by slug
                seen_slugs = set()
                streams = []
                for s in raw_streams:
                    slug = s.get("slug")
                    if slug and slug not in seen_slugs:
                        seen_slugs.add(slug)
                        streams.append(s)

                # Fetch all members to match
                active_members = await self.member_repository.find_all(limit=500)
                member_map = {}
                for m in active_members:
                    idn_url = m.get("socials", {}).get("idn_app", "")
                    if idn_url:
                        # Normalize username: remove trailing slash, take last part, remove @
                        username = (
                            idn_url.rstrip("/")
                            .split("/")[-1]
                            .replace("@", "")
                            .strip()
                            .lower()
                        )
                        if username:
                            member_map[username] = m

                results = []
                for stream in streams:
                    # IDN status can be "live" (lowercase) or "ON_LIVE"
                    status = str(stream.get("status", "")).upper()
                    if status not in ["LIVE", "ON_LIVE"]:
                        continue

                    username = (
                        str(stream.get("creator", {}).get("username") or "")
                        .replace("@", "")
                        .strip()
                        .lower()
                    )
                    if username in member_map:
                        member = member_map[username]
                        playback_url = stream.get("playback_url")
                        streaming_urls = []
                        if playback_url:
                            streaming_urls.append(
                                LiveStreamingURL(
                                    url=playback_url, label="HLS", quality=0
                                )
                            )

                        results.append(
                            LiveStatus(
                                platform="idn",
                                live_id=stream.get("slug"),
                                title=stream.get("title"),
                                image=stream.get("image_url"),
                                view_num=stream.get("view_count") or 0,
                                start_at=datetime.fromisoformat(
                                    stream.get("live_at").replace("Z", "+00:00")
                                ).astimezone(timezone.utc)
                                if stream.get("live_at")
                                else None,
                                streaming_url=streaming_urls,
                                room_identifier=stream.get("chat_room_id")
                                if stream.get("live_type") == "idnliveplus"
                                and stream.get("chat_room_id")
                                else stream.get("room_identifier"),
                                room_url_key=stream.get("creator", {}).get("username"),
                                member=LiveMember(
                                    id=member["id"],
                                    name=member["name"],
                                    nickname=member.get("nickname"),
                                    img=member.get("img"),
                                ),
                                live_type=stream.get("live_type", "public"),
                                streamer_uuid=stream.get("streamer_uuid"),
                                record=stream.get("record", True),
                            )
                        )
                    else:
                        # Fallback for IDN JKT48 members not in DB
                        creator_name = str(stream.get("creator", {}).get("name") or "")
                        if (
                            "JKT48" in creator_name.upper()
                            or "JKT48" in str(stream.get("title") or "").upper()
                        ):
                            playback_url = stream.get("playback_url")
                            streaming_urls = []
                            if playback_url:
                                streaming_urls.append(
                                    LiveStreamingURL(
                                        url=playback_url, label="HLS", quality=0
                                    )
                                )

                            results.append(
                                LiveStatus(
                                    platform="idn",
                                    live_id=stream.get("slug"),
                                    title=stream.get("title"),
                                    image=stream.get("image_url"),
                                    view_num=stream.get("view_count") or 0,
                                    start_at=datetime.fromisoformat(
                                        stream.get("live_at").replace("Z", "+00:00")
                                    ).astimezone(timezone.utc)
                                    if stream.get("live_at")
                                    else None,
                                    streaming_url=streaming_urls,
                                    room_identifier=stream.get("chat_room_id")
                                    if stream.get("live_type") == "idnliveplus"
                                    and stream.get("chat_room_id")
                                    else stream.get("room_identifier"),
                                    room_url_key=stream.get("creator", {}).get(
                                        "username"
                                    ),
                                    member=LiveMember(
                                        id=username,
                                        name=creator_name,
                                        nickname=creator_name.split(" ")[0],
                                        img=stream.get("creator", {}).get("avatar")
                                        or "/media/news/migrated/jkt48logo.jpg",
                                    ),
                                    live_type=stream.get("live_type", "public"),
                                    streamer_uuid=stream.get("streamer_uuid"),
                                    record=stream.get("record", True),
                                )
                            )

                # DEBUG MOCK: If no JKT48 members are live, take the first available IDN live for testing
                if self.config.is_env_dev and not results and streams:
                    stream = streams[0]
                    room_id = (
                        stream.get("chat_room_id")
                        if stream.get("live_type") == "idnliveplus"
                        and stream.get("chat_room_id")
                        else stream.get("room_identifier")
                    )
                    results.append(
                        LiveStatus(
                            platform="idn",
                            live_id=stream.get("slug"),
                            title=f"[DEBUG] {stream.get('title')}",
                            image=stream.get("image_url"),
                            view_num=stream.get("view_count") or 0,
                            start_at=datetime.fromisoformat(
                                stream.get("live_at").replace("Z", "+00:00")
                            ).astimezone(timezone.utc)
                            if stream.get("live_at")
                            else datetime.now(timezone.utc),
                            streaming_url=[
                                LiveStreamingURL(
                                    url=stream.get("playback_url"),
                                    label="HLS",
                                    quality=0,
                                )
                            ]
                            if stream.get("playback_url")
                            else [],
                            room_identifier=room_id,
                            room_url_key=stream.get("creator", {}).get("username"),
                            member=LiveMember(
                                id=f"debug_{stream.get('slug')}",
                                name=stream.get("creator", {}).get("name")
                                or "DEBUG TEST STREAM",
                                nickname=stream.get("creator", {}).get("username")
                                or "Debug",
                                img="",
                            ),
                        )
                    )

                return results
        except Exception as e:
            logger.exception(f"Exception in fetch_idn_lives: {str(e)}")
            raise FetchIdnError()

    @staticmethod
    def _decrypt_idn_value(encrypted: Any, aes_key: str) -> Optional[str]:
        """Decrypt an IDN AES-256-CBC payload (``arishem`` or ``galaktus``)."""
        if isinstance(encrypted, str):
            value = encrypted.strip()
            if value.startswith(("http://", "https://")):
                return value

        if not encrypted or not aes_key:
            return None

        try:
            if isinstance(encrypted, str):
                try:
                    decoded_str = base64.b64decode(encrypted).decode("utf-8")
                    payload = json.loads(decoded_str)
                except Exception:
                    if not encrypted.startswith("{"):
                        raise ValueError("Invalid IDN encrypted payload format")
                    payload = json.loads(encrypted)
            else:
                payload = encrypted

            iv = base64.b64decode(payload["iv"])
            ciphertext = base64.b64decode(payload["value"])
            cipher = Cipher(
                algorithms.AES(aes_key.encode("utf-8")),
                modes.CBC(iv),
                backend=default_backend(),
            )
            decryptor = cipher.decryptor()
            decrypted_padded = decryptor.update(ciphertext) + decryptor.finalize()

            # Remove PKCS7 padding
            padding_len = decrypted_padded[-1]
            if padding_len < 1 or padding_len > 16:
                raise ValueError("Invalid PKCS7 padding")
            return decrypted_padded[:-padding_len].decode("utf-8")
        except Exception as e:
            logger.error(f"Failed to decrypt IDN payload: {e!r}")
            return None

    @staticmethod
    def _extract_playback_url(value: Optional[str]) -> Optional[str]:
        """Return an HTTP(S) playback URL from a decrypted IDN value."""
        if not value:
            return None

        value = value.strip()
        if value.startswith(("http://", "https://")):
            return value

        if value.startswith("{"):
            try:
                data = json.loads(value)
            except Exception:
                return None
            for key in ("playback_url", "url", "src"):
                candidate = data.get(key)
                if isinstance(candidate, str) and candidate.startswith(
                    ("http://", "https://")
                ):
                    return candidate

        return None

    async def get_idn_playback_url(
        self,
        streamer_uuid: str,
        slug: str,
        fallback_url: Optional[str] = None,
    ) -> Optional[str]:
        """Fetch the current IDN Live+ playback URL.

        IDN's web player prefers the plain ``playback_url`` from the ``apt``
        response, otherwise it decrypts ``galaktus`` and loads the result
        directly. The older ``arishem`` value is only an AWS IVS token, so it
        must be appended to the base playback URL as a fallback.
        """
        idn_config = await self._get_idn_config()
        auth_token = idn_config.get("auth_token")
        if not auth_token:
            logger.warning("IDN_AUTH_TOKEN is missing. Cannot fetch playback URL.")
            return None

        if not idn_config.get("enabled", True):
            logger.info("Playback URL skipped (IDN Live+ disabled)")
            return None

        url = f"https://api.idn.app/api/v1/apt?streamer_uuid={streamer_uuid}&slug={slug}&n=1"
        try:
            # Note: auth_token is expected to include "Bearer ", but let's handle if it doesn't
            bearer = (
                auth_token
                if auth_token.startswith("Bearer ")
                else f"Bearer {auth_token}"
            )

            headers = {"Authorization": bearer, **IDN_HEADERS}
            if idn_config.get("api_key"):
                headers["X-Api-Key"] = idn_config["api_key"]
            if idn_config.get("access_token"):
                headers["Access-Token"] = idn_config["access_token"]
            if idn_config.get("session_id"):
                headers["Session-Id"] = idn_config["session_id"]

            async with httpx.AsyncClient() as client:
                res = await client.post(url, headers=headers, timeout=10.0)
                res.raise_for_status()
                body = res.json()

            if not isinstance(body, dict):
                return None

            # IDN has returned both a flat body and a ``data`` wrapper.
            payload = body.get("data")
            if not isinstance(payload, dict):
                payload = body

            aes_key = idn_config.get("aes_key") or ""

            # Current IDN player: decrypt ``galaktus`` and load it as the source.
            encrypted_galaktus = payload.get("galaktus") or body.get("galaktus")
            decrypted_galaktus = self._decrypt_idn_value(encrypted_galaktus, aes_key)
            if decrypted_galaktus:
                playback_url = self._extract_playback_url(decrypted_galaktus)
                if playback_url:
                    logger.info(
                        "IDN Live+ playback URL resolved from galaktus "
                        f"(host={urlparse(playback_url).hostname}) for {slug}"
                    )
                    return playback_url
                logger.warning(f"Decrypted galaktus is not an HTTP URL for {slug}")

            # Some player versions load the plain playback URL from the response.
            for source in (payload, body):
                candidate = source.get("playback_url")
                if isinstance(candidate, str) and candidate.startswith(
                    ("http://", "https://")
                ):
                    logger.info(
                        "IDN Live+ playback URL resolved from apt playback_url "
                        f"(host={urlparse(candidate).hostname}) for {slug}"
                    )
                    return candidate

            # Legacy ``arishem``: append the IVS token to the base URL.
            encrypted_arishem = payload.get("arishem") or body.get("arishem")
            decrypted_arishem = self._decrypt_idn_value(encrypted_arishem, aes_key)
            if decrypted_arishem and fallback_url:
                separator = "&" if "?" in fallback_url else "?"
                result = (
                    f"{fallback_url}{separator}"
                    f"token={quote_plus(decrypted_arishem)}"
                )
                logger.info(
                    "IDN Live+ playback URL resolved from legacy arishem token "
                    f"(host={urlparse(fallback_url).hostname}) for {slug}"
                )
                return result

            logger.warning(
                f"No usable IDN Live+ playback URL in apt response for {slug}"
            )
            return None
        except Exception as e:
            logger.exception(f"Failed to fetch IDN playback URL for {slug}: {e!r}")
            return None

    async def get_streaming_url(
        self, platform: str, id: str, current_user: Optional[UserCurrent] = None
    ) -> LiveStreamInfo:
        """Get streaming URL and room info for a specific platform and ID"""
        if platform == "showroom":
            actual_room_id = id.split("-")[0] if "-" in id else id
            urls = await self.fetch_showroom_streaming_url(actual_room_id)
            profile = await self.fetch_showroom_profile(actual_room_id)
            if not urls:
                raise StreamingUrlNotFoundError()
            # Get view_num and start_at from unified list
            view_num = 0
            start_at = None
            image = None
            lives = await self.fetch_showroom_lives()
            for live in lives:
                if live.room_id == actual_room_id:
                    view_num = live.view_num
                    start_at = live.start_at
                    image = live.image
                    break

            return LiveStreamInfo(
                streaming_urls=urls,
                view_num=view_num,
                start_at=start_at,
                image=image,
                member=profile,
                live_type="public",  # Showroom is always public
                live_id=None,
                room_url_key=None,
            )
        elif platform == "idn":
            lives = await self.fetch_idn_lives()
            for live in lives:
                if live.live_id == id:
                    room_id = live.room_identifier

                    # For IDN Live+, we use the detail API to get the AWS IVS Chat Room ARN
                    if live.live_type == "idnliveplus":
                        if not current_user or not current_user.isAdmin:
                            raise StreamingUrlNotFoundError()

                        if not room_id or not str(room_id).startswith("arn:"):
                            pass
                            # NOTE: The detail endpoint /api/v4/livestream/{id} currently returns a 404.
                            # This is likely because IDN has removed it or because the stream has ended.
                            # The code below is temporarily commented out until replaced with playback_url parsing logic.
                            """
                            try:
                                detail_url = (
                                    f"https://api.idn.app/api/v4/livestream/{id}?n=1"
                                )
                                async with httpx.AsyncClient(timeout=10.0) as client:
                                    headers = {**IDN_HEADERS}
                                    idn_config = await self._get_idn_config()
                                    if idn_config.get("api_key"):
                                        headers["x-api-key"] = idn_config.get("api_key")
                                    res = await client.get(detail_url, headers=headers)
                                    if res.status_code == 200:
                                        data = res.json().get("data", {})
                                        api_chat_room_id = data.get("chat_room_id")
                                        if api_chat_room_id:
                                            room_id = api_chat_room_id
                                    else:
                                        logger.warning(
                                            f"Failed to fetch IDN chat room ID. Status: {res.status_code}, Body: {res.text}"
                                        )
                            except Exception as api_err:
                                logger.exception(
                                    f"Failed to fetch IDN chat room ID from detail API for {id}: {api_err!r}"
                                )
                            """

                            # NEW METHOD: Scrape the chat_room_id from the web HTML's __NEXT_DATA__
                            # We can share this logic for both premium and regular streams!

                    # Fallback to scraping HTML for both IDN Live+ (if missing ARN) and regular IDN Live
                    if (
                        live.live_type == "idnliveplus"
                        and (not room_id or not str(room_id).startswith("arn:"))
                    ) or (live.live_type != "idnliveplus" and not room_id):
                        if live.room_url_key:
                            try:
                                username = live.room_url_key
                                slug = id
                                scrape_url = (
                                    f"https://www.idn.app/{username}/live/{slug}"
                                )

                                async with httpx.AsyncClient(
                                    follow_redirects=True, timeout=30.0
                                ) as client:
                                    res = await client.get(scrape_url)

                                    import re

                                    match = re.search(
                                        r'<script id="__NEXT_DATA__" type="application/json">(.*?)</script>',
                                        res.text,
                                    )
                                    if match:
                                        data = json.loads(match.group(1))
                                        livestream = (
                                            data.get("props", {})
                                            .get("pageProps", {})
                                            .get("livestream", {})
                                        )
                                        scraped_chat_room_id = livestream.get(
                                            "chat_room_id"
                                        )

                                        if live.live_type == "idnliveplus":
                                            if scraped_chat_room_id and str(
                                                scraped_chat_room_id
                                            ).startswith("arn:"):
                                                room_id = scraped_chat_room_id
                                            else:
                                                logger.warning(
                                                    f"chat_room_id (ARN) not found in __NEXT_DATA__ for premium {id}"
                                                )
                                        else:
                                            room_id = (
                                                scraped_chat_room_id
                                                or livestream.get("room_identifier")
                                            )
                                    else:
                                        logger.warning(
                                            f"__NEXT_DATA__ script tag not found for {id}"
                                        )
                            except Exception as scrape_err:
                                logger.exception(
                                    f"Failed to scrape IDN chat room ID for {id}: {scrape_err!r}"
                                )

                    # For premium streams, resolve the current Live+ playback URL.
                    # Regular IDN lives keep using `live.streaming_url` untouched.
                    streaming_urls = live.streaming_url
                    if live.live_type == "idnliveplus" and live.streamer_uuid:
                        base_url = streaming_urls[0].url if streaming_urls else None
                        playback_url = await self.get_idn_playback_url(
                            live.streamer_uuid, id, fallback_url=base_url
                        )
                        if playback_url:
                            if streaming_urls:
                                streaming_urls[0].url = playback_url
                            else:
                                streaming_urls = [
                                    LiveStreamingURL(
                                        url=playback_url, label="HLS", quality=0
                                    )
                                ]

                    return LiveStreamInfo(
                        streaming_urls=streaming_urls,
                        room_identifier=room_id,
                        view_num=live.view_num,
                        start_at=live.start_at,
                        image=live.image,
                        member=live.member,
                        live_type=live.live_type,
                        live_id=live.live_id,
                        room_url_key=live.room_url_key,
                    )
        raise StreamingUrlNotFoundError()

    async def fetch_showroom_profile(self, room_id: str) -> Optional[LiveMember]:
        """Fetch Showroom room profile to get member name and image"""
        url = f"https://www.showroom-live.com/api/room/profile?room_id={room_id}"
        try:
            async with httpx.AsyncClient(headers=self.showroom_headers) as client:
                res = await client.get(url, timeout=10.0)
                if res.status_code == 200:
                    data = res.json()
                    return LiveMember(
                        id=str(data.get("room_id")),
                        name=data.get("main_name", "Unknown Member"),
                        nickname=data.get("nickname"),
                        img=data.get("image"),
                    )
        except Exception as e:
            logger.exception(f"Failed to fetch showroom profile for {room_id}: {e!r}")
            return None

    async def fetch_showroom_streaming_url(
        self, room_id: str
    ) -> List[LiveStreamingURL]:
        """Fetch streaming URL from official Showroom API"""
        url = f"https://www.showroom-live.com/api/live/streaming_url?room_id={room_id}"
        try:
            async with httpx.AsyncClient(headers=self.showroom_headers) as client:
                res = await client.get(url, timeout=10.0)
                res.raise_for_status()
                data = res.json()

                streaming_urls = []
                for stream in data.get("streaming_url_list", []):
                    stream_url = stream.get("url")
                    if not stream_url or not stream_url.startswith(
                        ("http://", "https://")
                    ):
                        continue

                    streaming_urls.append(
                        LiveStreamingURL(
                            url=stream_url,
                            label=stream.get("label"),
                            quality=stream.get("quality", 0),
                        )
                    )
                return streaming_urls
        except Exception as e:
            logger.exception(
                f"Error fetching Showroom streaming URL for {room_id}: {e!r}"
            )
            return []

    async def get_showroom_comments(self, room_id: str) -> Dict[Any, Any]:
        """Fetch Showroom comment log via proxy to bypass CORS"""
        url = f"https://www.showroom-live.com/api/live/comment_log?room_id={room_id}"
        try:
            async with httpx.AsyncClient(
                headers=self.showroom_headers, timeout=10.0
            ) as client:
                res = await client.get(url)
                return res.json()
        except Exception as e:
            logger.exception(f"Error fetching showroom comments for {room_id}: {e!r}")
            raise CommentsFetchError()

    async def get_showroom_gifts(self, room_id: str) -> Dict[Any, Any]:
        """Fetch Showroom gift log via proxy to bypass CORS"""
        url = f"https://www.showroom-live.com/api/live/gift_log?room_id={room_id}"
        try:
            async with httpx.AsyncClient(
                headers=self.showroom_headers, timeout=10.0
            ) as client:
                res = await client.get(url)
                return res.json()
        except Exception as e:
            logger.exception(f"Error fetching showroom gifts for {room_id}: {e!r}")
            raise GiftsFetchError()

    async def get_showroom_gift_list(self, room_id: str) -> Dict[Any, Any]:
        """Fetch Showroom gift list via proxy to bypass CORS"""
        url = f"https://www.showroom-live.com/api/live/gift_list?room_id={room_id}"
        try:
            async with httpx.AsyncClient(
                headers=self.showroom_headers, timeout=10.0
            ) as client:
                res = await client.get(url)
                return res.json()
        except Exception as e:
            logger.exception(f"Error fetching showroom gift list for {room_id}: {e!r}")
            raise GiftsFetchError()

    async def proxy_hls_request(self, url: str) -> Dict[str, Any]:
        """Proxy HLS playlist and segments to bypass CORS"""
        try:
            if "showroom-live.com" in url:
                headers = self.showroom_headers
            elif "live-video.net" in url or "idn.app" in url:
                headers = {"Origin": "https://www.idn.app"}
            else:
                headers = {}
            async with httpx.AsyncClient(
                headers=headers, follow_redirects=True, timeout=30.0
            ) as client:
                resp = await client.get(url)

            if resp.status_code != 200:
                return {
                    "content": resp.content,
                    "media_type": None,
                    "status_code": resp.status_code,
                }

            content_type = resp.headers.get("content-type", "")

            # If it's an m3u8 playlist, rewrite internal URLs
            if url.endswith(".m3u8") or "mpegurl" in content_type.lower():
                content = resp.text
                lines = content.splitlines()
                rewritten_lines = []

                for line in lines:
                    line = line.strip()
                    if not line:
                        continue

                    if line.startswith("#"):
                        # Handle tags that might contain URIs (e.g., #EXT-X-KEY, #EXT-X-MAP, #EXT-X-MEDIA)
                        if "URI=" in line:
                            # Simple replacement for URI="url"
                            import re

                            def replace_uri(match):
                                original_uri = match.group(1).strip("\"'")
                                absolute_uri = urljoin(url, original_uri)
                                prefix = "/api" if self.config.is_env_dev else ""
                                proxied_uri = f"{prefix}/jkt48/live/proxy?url={quote_plus(absolute_uri)}"
                                return f'URI="{proxied_uri}"'

                            line = re.sub(
                                r'URI=(["\']?)([^"\',]+)\1', replace_uri, line
                            )

                        rewritten_lines.append(line)
                    else:
                        # This is a URL (variant playlist or segment)
                        absolute_url = urljoin(url, line)
                        prefix = "/api" if self.config.is_env_dev else ""
                        proxied_url = (
                            f"{prefix}/jkt48/live/proxy?url={quote_plus(absolute_url)}"
                        )
                        rewritten_lines.append(proxied_url)

                return {
                    "content": "\n".join(rewritten_lines),
                    "media_type": "application/vnd.apple.mpegurl",
                    "headers": {
                        "Access-Control-Allow-Origin": "*",
                        "Cache-Control": "no-cache",
                    },
                }

            # For segments (.ts), just return the content
            return {
                "content": resp.content,
                "media_type": content_type,
                "headers": {
                    "Access-Control-Allow-Origin": "*",
                    "Cache-Control": "public, max-age=3600",
                },
            }

        except Exception as e:
            logger.exception(f"Error proxying HLS request for {url}: {e!r}")
            raise ProxyError()

    async def get_scheduled_premium_lives(self) -> LiveResponse:
        """Fetch scheduled IDN Live+ streams"""
        streams = await self._fetch_premium_idn_raw_streams(status_filter=["SCHEDULED"])

        results = []
        for stream in streams:
            scheduled_at_ts = stream.get("scheduled_at")
            scheduled_at = (
                datetime.fromtimestamp(scheduled_at_ts, tz=timezone.utc)
                if scheduled_at_ts
                else None
            )

            results.append(
                LiveStatus(
                    platform="idn",
                    live_id=stream.get("slug"),
                    title=stream.get("title"),
                    image=stream.get("image_url"),
                    view_num=stream.get("view_count") or 0,
                    start_at=scheduled_at,
                    scheduled_at=scheduled_at,
                    streaming_url=[],
                    room_identifier=stream.get("room_identifier"),
                    room_url_key=stream.get("creator", {}).get("username"),
                    member=LiveMember(
                        id=stream.get("creator", {}).get("username") or "",
                        name=stream.get("creator", {}).get("name") or "",
                        nickname=str(
                            stream.get("creator", {}).get("username") or ""
                        ).split(" ")[0],
                        img=stream.get("creator", {}).get("image_url")
                        or stream.get("creator", {}).get("avatar")
                        or "/media/news/migrated/jkt48logo.jpg",
                    ),
                    live_type="idnliveplus",
                    streamer_uuid=stream.get("streamer_uuid"),
                )
            )

        return LiveResponse(
            data=results,
            total=len(results),
            updated_at=datetime.now(timezone.utc),
        )
