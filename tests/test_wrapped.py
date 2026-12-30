from datetime import datetime

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_public_profile_includes_wrapped_stats(
    client: AsyncClient, db, create_user, create_ticket
):
    """Test GET /api/u/{username} returns both existing stats and rich wrapped stats."""
    _, user_id, _ = await create_user("wrappeduser", full_name="Wrapped Fan")

    # Seed members
    await db["members"].insert_many(
        [
            {
                "id": "m1",
                "name": "Oline Manuel",
                "nickname": "Oline",
                "generation": "12",
                "member_type": "JKT48",
                "active": True,
                "img": "https://example.com/oline.jpg",
            },
            {
                "id": "m2",
                "name": "Fiony Alveria",
                "nickname": "Fiony",
                "generation": "8",
                "member_type": "JKT48",
                "active": True,
                "img": "https://example.com/fiony.jpg",
            },
            {
                "id": "m3",
                "name": "Freya Jayawardana",
                "nickname": "Freya",
                "generation": "7",
                "member_type": "JKT48",
                "active": True,
                "img": "https://example.com/freya.jpg",
            },
        ]
    )

    # Make user public (All Time) with m1 as Oshi
    await db["users"].update_one(
        {"userId": user_id},
        {"$set": {"isPublic": True, "publicYear": None, "oshiIds": ["m1"]}},
    )

    # Seed events with member lineups + seitansai + graduation
    await db["events"].insert_many(
        [
            {
                "id": "e1",
                "title": "Cara Meminum Ramune",
                "date": datetime(2026, 3, 14, 14, 0),
                "memberIds": ["m1", "m2"],
                "seitansaiIds": ["m1"],
                "graduationIds": [],
            },
            {
                "id": "e2",
                "title": "Cara Meminum Ramune",
                "date": datetime(2026, 3, 14, 19, 0),
                "memberIds": ["m1", "m2", "m3"],
                "seitansaiIds": [],
                "graduationIds": [],
            },
            {
                "id": "e3",
                "title": "Aturan Anti Cinta",
                "date": datetime(2026, 5, 10, 16, 0),
                "memberIds": ["m1"],
                "seitansaiIds": [],
                "graduationIds": ["m3"],
            },
        ]
    )

    # Create tickets (double-show on 2026-03-14 + single show on 2026-05-10)
    await create_ticket(
        user_id,
        {
            "title": "Cara Meminum Ramune",
            "date": "2026-03-14",
            "time": "14:00",
            "day": "Saturday",
            "section": "A",
            "number": "5",
            "price": 200000,
            "two_shot": {
                "member_name": "Oline Manuel",
                "type": "Roulette",
                "price": 100000,
            },
        },
    )
    await create_ticket(
        user_id,
        {
            "title": "Cara Meminum Ramune",
            "date": "2026-03-14",
            "time": "19:00",
            "day": "Saturday",
            "section": "A",
            "number": "5",
            "price": 200000,
            "two_shot": {
                "member_name": "Oline Manuel",
                "type": "Birthday",
                "price": 100000,
            },
        },
    )
    await create_ticket(
        user_id,
        {
            "title": "Aturan Anti Cinta",
            "date": "2026-05-10",
            "time": "16:00",
            "day": "Sunday",
            "section": "C",
            "number": "12",
            "price": 200000,
        },
    )

    res = await client.get("/api/u/wrappeduser")
    assert res.status_code == 200
    data = res.json()

    assert data["username"] == "wrappeduser"
    assert data["isPublic"] is True
    assert data["isOwner"] is False
    assert "stats" not in data

    wrapped = data["wrapped"]
    assert wrapped is not None
    assert "totalSpent" not in wrapped

    assert wrapped["totalShows"] == 3
    assert wrapped["estimatedHours"] == 6
    assert wrapped["matchedShowsCount"] == 3
    assert wrapped["uniqueMembersMet"] == 3
    assert wrapped["totalActiveMembers"] == 3
    assert "seitansaiCount" not in wrapped
    assert "graduationCount" not in wrapped
    assert "doubleShowDays" not in wrapped
    assert "liveWatch" not in wrapped
    assert "persona" not in wrapped
    assert "rank" not in wrapped

    # Top members met in theater
    assert len(wrapped["topMembersMet"]) == 3
    assert wrapped["topMembersMet"][0]["id"] == "m1"
    assert wrapped["topMembersMet"][0]["count"] == 3
    assert wrapped["topMembersMet"][0]["percentageOfShows"] == 100.0
    assert wrapped["topMembersMet"][0]["isOshi"] is True
    assert wrapped["topMembersMet"][1]["id"] == "m2"
    assert wrapped["topMembersMet"][1]["count"] == 2
    assert wrapped["topMembersMet"][2]["id"] == "m3"
    assert wrapped["topMembersMet"][2]["count"] == 1

    # Oshi spotlight
    assert len(wrapped["oshiSpotlight"]) == 1
    assert wrapped["oshiSpotlight"][0]["id"] == "m1"
    assert wrapped["oshiSpotlight"][0]["theaterMeetings"] == 3
    assert wrapped["oshiSpotlight"][0]["twoShotCount"] == 2

    # Consolidated shows, heatmap & 2-shots
    assert wrapped["topShow"] == "Cara Meminum Ramune"
    assert wrapped["topShowCount"] == 2
    assert wrapped["showCounts"] == {
        "Cara Meminum Ramune": 2,
        "Aturan Anti Cinta": 1,
    }
    assert wrapped["heatmapData"] == {"2026-03-14": 2, "2026-05-10": 1}
    assert wrapped["totalTwoShots"] == 2
    assert wrapped["twoShotBreakdown"]["roulette"] == 1
    assert wrapped["twoShotBreakdown"]["birthday"] == 1
    assert wrapped["topTwoShots"][0]["name"] == "Oline Manuel"
    assert wrapped["topTwoShots"][0]["count"] == 2

    # Rhythm & seats
    assert wrapped["peakMonth"] == {"monthIndex": 3, "count": 2}
    assert wrapped["favoriteDay"] == {"day": "Saturday", "count": 2}
    assert wrapped["topRow"] == "A"
    assert wrapped["topRowCount"] == 2
    assert wrapped["topSeat"] == "A-5"
    assert wrapped["topSeatCount"] == 2
    assert wrapped["rowCounts"] == {"A": 2, "C": 1}
    assert wrapped["seatCounts"] == {"A-5": 2, "C-12": 1}
    assert wrapped["firstShow"]["date"] == "2026-03-14"
    assert wrapped["lastShow"]["date"] == "2026-05-10"


@pytest.mark.asyncio
async def test_public_profile_private_owner_preview(
    client: AsyncClient, db, create_user, create_ticket
):
    """Private profiles return 404 to others, 200 to owner scoped to current year."""
    _, owner_id, owner_headers = await create_user("privateowner")
    _, _, other_headers = await create_user("othervisitor")

    current_year = datetime.now().year
    await create_ticket(
        owner_id, {"title": "Past Show", "date": f"{current_year - 1}-02-01"}
    )
    await create_ticket(
        owner_id, {"title": "Pajama Drive", "date": f"{current_year}-02-01"}
    )

    res_anon = await client.get("/api/u/privateowner")
    assert res_anon.status_code == 404

    res_other = await client.get("/api/u/privateowner", headers=other_headers)
    assert res_other.status_code == 404

    res_owner = await client.get("/api/u/privateowner", headers=owner_headers)
    assert res_owner.status_code == 200
    data = res_owner.json()
    assert data["isPublic"] is False
    assert data["isOwner"] is True
    assert data["publicYear"] == current_year
    assert data["wrapped"]["totalShows"] == 1
    assert data["wrapped"]["topShow"] == "Pajama Drive"

    # Even legacy private accounts with publicYear=None default to current year
    await db["users"].update_one({"userId": owner_id}, {"$set": {"publicYear": None}})
    res_legacy = await client.get("/api/u/privateowner", headers=owner_headers)
    assert res_legacy.status_code == 200
    legacy_data = res_legacy.json()
    assert legacy_data["publicYear"] == current_year
    assert legacy_data["wrapped"]["totalShows"] == 1


@pytest.mark.asyncio
async def test_public_profile_wrapped_respects_public_year(
    client: AsyncClient, db, create_user, create_ticket
):
    """Wrapped stats on /api/u/{username} respect the user's configured publicYear."""
    _, user_id, _ = await create_user("yearscoped")

    await db["users"].update_one(
        {"userId": user_id},
        {"$set": {"isPublic": True, "publicYear": 2025}},
    )

    await create_ticket(user_id, {"title": "Show 2025", "date": "2025-07-01"})
    await create_ticket(user_id, {"title": "Show 2026", "date": "2026-07-01"})

    res = await client.get("/api/u/yearscoped")
    assert res.status_code == 200
    data = res.json()
    assert data["publicYear"] == 2025
    assert "stats" not in data
    assert data["wrapped"]["totalShows"] == 1
    assert data["wrapped"]["topShow"] == "Show 2025"
    assert data["wrapped"]["showCounts"] == {"Show 2025": 1}


@pytest.mark.asyncio
async def test_public_profile_single_pass_no_duplicate_queries(
    client: AsyncClient, db, create_user, create_ticket, monkeypatch
):
    """Ensure GET /api/u/{username} queries each collection at most once."""
    from src.events.repository import EventsRepository
    from src.members.repository import MemberRepository
    from src.tickets.service import TicketsService
    from src.users.repository import UserRepository

    _, user_id, _ = await create_user("singlepassuser")
    await db["members"].insert_many(
        [
            {
                "id": "m10",
                "name": "Oline Manuel",
                "nickname": "Oline",
                "active": True,
                "img": "https://example.com/oline.jpg",
            },
            {
                "id": "m11",
                "name": "Gita Sekar",
                "nickname": "Gita",
                "active": True,
                "img": "https://example.com/gita.jpg",
            },
        ]
    )
    await db["users"].update_one(
        {"userId": user_id},
        {"$set": {"isPublic": True, "publicYear": 2026, "oshiIds": ["m10"]}},
    )
    await db["events"].insert_one(
        {
            "id": "ev1",
            "title": "Pajama Drive",
            "date": datetime(2026, 4, 5, 19, 0),
            "memberIds": ["m10"],
        }
    )
    await create_ticket(
        user_id,
        {
            "title": "Pajama Drive",
            "date": "2026-04-05",
            "two_shot": {
                "member_name": "Gita Sekar",
                "type": "Roulette",
                "price": 100000,
            },
        },
    )

    counts = {
        "users_find_one": 0,
        "tickets_get_my_tickets": 0,
        "events_find_wrapped": 0,
        "members_count": 0,
        "members_find_by_ids": 0,
        "members_find_by_names": 0,
        "members_find_by_id": 0,
        "members_find_by_name": 0,
    }

    def track(cls, attr, key):
        orig = getattr(cls, attr)

        async def wrapper(*args, **kwargs):
            counts[key] += 1
            return await orig(*args, **kwargs)

        monkeypatch.setattr(cls, attr, wrapper)

    track(UserRepository, "find_one", "users_find_one")
    track(TicketsService, "get_my_tickets", "tickets_get_my_tickets")
    track(EventsRepository, "find_events_for_wrapped", "events_find_wrapped")
    track(MemberRepository, "count", "members_count")
    track(MemberRepository, "find_by_ids", "members_find_by_ids")
    track(MemberRepository, "find_by_names", "members_find_by_names")
    track(MemberRepository, "find_by_id", "members_find_by_id")
    track(MemberRepository, "find_by_name", "members_find_by_name")

    res = await client.get("/api/u/singlepassuser")
    assert res.status_code == 200
    data = res.json()
    assert data["wrapped"]["totalShows"] == 1
    assert (
        data["wrapped"]["topTwoShots"][0]["imageUrl"] == "https://example.com/gita.jpg"
    )

    assert counts["users_find_one"] == 1
    assert counts["tickets_get_my_tickets"] == 1
    assert counts["events_find_wrapped"] == 1
    assert counts["members_count"] == 1
    assert counts["members_find_by_ids"] == 1
    assert counts["members_find_by_names"] == 1
    assert counts["members_find_by_id"] == 0
    assert counts["members_find_by_name"] == 0


@pytest.mark.asyncio
async def test_public_profile_top_two_shots_sorted_by_count_then_latest_date(
    client: AsyncClient, db, create_user, create_ticket
):
    """Top 2-shots sort by highest count, then most recent 2-shot date (not spend)."""
    _, user_id, _ = await create_user("twoshotorderuser")
    await db["users"].update_one(
        {"userId": user_id},
        {"$set": {"isPublic": True, "publicYear": 2026}},
    )

    # Abigail: 1x on 2026-02-01 (higher price, older)
    await create_ticket(
        user_id,
        {
            "title": "Show 1",
            "date": "2026-02-01",
            "time": "19:00",
            "two_shot": {
                "member_name": "Abigail Rachel",
                "type": "Birthday",
                "price": 500000,
            },
        },
    )
    # Zelda: 1x on 2026-11-20 (lower price, newer -> must beat Abigail)
    await create_ticket(
        user_id,
        {
            "title": "Show 2",
            "date": "2026-11-20",
            "time": "19:00",
            "two_shot": {
                "member_name": "Zelda Member",
                "type": "Roulette",
                "price": 100000,
            },
        },
    )
    # Gita: 2x (oldest overall, but highest count -> must be #1)
    await create_ticket(
        user_id,
        {
            "title": "Show 3",
            "date": "2026-01-10",
            "time": "14:00",
            "two_shot": {
                "member_name": "Gita Sekar",
                "type": "Roulette",
                "price": 100000,
            },
        },
    )
    await create_ticket(
        user_id,
        {
            "title": "Show 4",
            "date": "2026-01-11",
            "time": "19:00",
            "two_shot": {
                "member_name": "Gita Sekar",
                "type": "Roulette",
                "price": 100000,
            },
        },
    )

    res = await client.get("/api/u/twoshotorderuser")
    assert res.status_code == 200
    top_two_shots = res.json()["wrapped"]["topTwoShots"]
    assert [item["name"] for item in top_two_shots] == [
        "Gita Sekar",
        "Zelda Member",
        "Abigail Rachel",
    ]
    assert [item["count"] for item in top_two_shots] == [2, 1, 1]


@pytest.mark.asyncio
async def test_public_profile_style_default_and_update(
    client: AsyncClient, db, create_user
):
    """Test publicStyle defaults to 'default', updates to 'diary', and validates."""
    token, user_id, _ = await create_user("diaryuser", full_name="Diary Fan")
    headers = {"Authorization": f"Bearer {token}"}
    await db["users"].update_one(
        {"userId": user_id},
        {"$set": {"isPublic": True, "publicYear": 2026}},
    )

    # Defaults to "default"
    res = await client.get("/api/u/diaryuser")
    assert res.status_code == 200
    assert res.json()["publicStyle"] == "default"

    # Owner updates style to "diary"
    patch_res = await client.patch(
        "/api/users/profile",
        json={"publicStyle": "diary"},
        headers=headers,
    )
    assert patch_res.status_code == 200

    # Public profile and owner profile both reflect "diary"
    res_after = await client.get("/api/u/diaryuser")
    assert res_after.status_code == 200
    assert res_after.json()["publicStyle"] == "diary"

    me_res = await client.get("/api/users/profile", headers=headers)
    assert me_res.status_code == 200
    assert me_res.json()["profile"]["publicStyle"] == "diary"

    # Supports "magazine", "receipt", and "idol" themes as well
    for style in ("magazine", "receipt", "idol"):
        style_patch = await client.patch(
            "/api/users/profile",
            json={"publicStyle": style},
            headers=headers,
        )
        assert style_patch.status_code == 200
        style_res = await client.get("/api/u/diaryuser")
        assert style_res.status_code == 200
        assert style_res.json()["publicStyle"] == style

    # Invalid style is rejected with 422
    bad_res = await client.patch(
        "/api/users/profile",
        json={"publicStyle": "neon-9000"},
        headers=headers,
    )
    assert bad_res.status_code == 422


@pytest.mark.asyncio
async def test_public_profile_top_teams_from_event_detail(
    client: AsyncClient, db, create_user, create_ticket
):
    """Aggregate wrapped.topTeams from events.raw_data.detail.jkt48_member_type."""
    _, user_id, _ = await create_user("teamwrappeduser", full_name="Team Fan")
    await db["users"].update_one(
        {"userId": user_id},
        {"$set": {"isPublic": True, "publicYear": 2026}},
    )

    await db["events"].insert_many(
        [
            {
                "id": "te1",
                "title": "Cara Meminum Ramune",
                "date": datetime(2026, 2, 1, 14, 0),
                "memberIds": [],
                "raw_data": {"detail": {"jkt48_member_type": "PASSION"}},
            },
            {
                "id": "te2",
                "title": "Cara Meminum Ramune",
                "date": datetime(2026, 2, 8, 19, 0),
                "memberIds": [],
                "raw_data": {"detail": {"jkt48_member_type": "passion"}},
            },
            {
                "id": "te3",
                "title": "Aturan Anti Cinta",
                "date": datetime(2026, 3, 2, 19, 0),
                "memberIds": [],
                "raw_data": {"detail": {"jkt48_member_type": "LOVE"}},
            },
            {
                "id": "te4",
                "title": "Pajama Drive",
                "date": datetime(2026, 4, 3, 19, 0),
                "memberIds": [],
                "raw_data": {"detail": {"jkt48_member_type": "TRAINEE"}},
            },
            {
                "id": "te5",
                "title": "Sambil Menggandeng Erat Tanganku",
                "date": datetime(2026, 5, 4, 19, 0),
                "memberIds": [],
                "raw_data": {"detail": {"jkt48_member_type": "DREAM"}},
            },
            {
                "id": "te6",
                "title": "Pertaruhan Cinta",
                "date": datetime(2026, 6, 5, 19, 0),
                "memberIds": [],
                "raw_data": {"detail": {"jkt48_member_type": "JKT48"}},
            },
            {
                "id": "te7",
                "title": "JKT48 SCHOOL",
                "date": datetime(2026, 7, 6, 19, 0),
                "memberIds": [],
                "raw_data": {"detail": {"jkt48_member_type": "ALL"}},
            },
        ]
    )

    for title, date_str in [
        ("Cara Meminum Ramune", "2026-02-01"),
        ("Cara Meminum Ramune", "2026-02-08"),
        ("Aturan Anti Cinta", "2026-03-02"),
        ("Pajama Drive", "2026-04-03"),
        ("Sambil Menggandeng Erat Tanganku", "2026-05-04"),
        ("Pertaruhan Cinta", "2026-06-05"),
        ("JKT48 SCHOOL", "2026-07-06"),
    ]:
        await create_ticket(user_id, {"title": title, "date": date_str})

    res = await client.get("/api/u/teamwrappeduser")
    assert res.status_code == 200
    wrapped = res.json()["wrapped"]

    # "ALL" is ignored; 6 of 7 shows have valid team types
    assert wrapped["totalShows"] == 7
    assert wrapped["matchedTeamShowsCount"] == 6
    assert [t["team"] for t in wrapped["topTeams"]] == [
        "PASSION",
        "LOVE",
        "DREAM",
        "TRAINEE",
        "JKT48",
    ]
    assert wrapped["topTeams"][0] == {
        "team": "PASSION",
        "count": 2,
        "percentageOfShows": 33.3,
    }
    assert wrapped["topTeams"][1] == {
        "team": "LOVE",
        "count": 1,
        "percentageOfShows": 16.7,
    }
