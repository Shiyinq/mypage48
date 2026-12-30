import base64
import json
from io import BytesIO

import pytest
from httpx import AsyncClient
from PIL import Image
from pydantic import SecretStr

from src.config import config
from src.llm.constants import MAX_TICKETS_PER_SCAN


@pytest.fixture(autouse=True)
def isolate_llm_config(monkeypatch):
    """Ensure LLM unit tests never depend on local .env keys or make real API calls."""
    monkeypatch.setattr(config, "GEMINI_API_KEY", SecretStr("test-gemini-key"))
    monkeypatch.setattr(config, "GEMINI_MODEL", "gemini-2.5-flash")
    monkeypatch.setattr(config, "OPENAI_API_KEY", None)

VALID_1X1_PNG = (
    "data:image/png;base64,"
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
)


def _make_mock_client(response_text: str):
    class MockGenResponse:
        text = response_text

    class MockModels:
        async def generate_content(self, model, contents, config):
            return MockGenResponse()

    class MockAio:
        def __init__(self):
            self.models = MockModels()

    class MockClient:
        def __init__(self, api_key):
            self.aio = MockAio()

    return MockClient


def _make_jpeg_data_url(width: int = 16, height: int = 16) -> str:
    img = Image.new("RGB", (width, height), color=(220, 40, 40))
    buf = BytesIO()
    img.save(buf, format="JPEG", quality=90)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/jpeg;base64,{b64}"


@pytest.mark.asyncio
async def test_analyze_ticket_single_success(
    client: AsyncClient, db, create_user, monkeypatch
):
    payload_json = json.dumps(
        {
            "tickets": [
                {
                    "title": "Mock Show",
                    "date": "2024-01-01",
                    "time": "19:00",
                    "gate_open": "18:00",
                    "day": "Monday",
                    "section": "A",
                    "number": "10",
                    "price": 150000,
                    "ticket_id": "MOCK-123",
                    "box_2d": [100, 120, 900, 880],
                }
            ]
        }
    )
    monkeypatch.setattr("src.llm.service.genai.Client", _make_mock_client(payload_json))
    _, _, headers = await create_user("llm_single")

    response = await client.post(
        "/api/llm/analyze-ticket", json={"image": VALID_1X1_PNG}, headers=headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["total_detected"] == 1
    assert data["truncated"] is False
    assert data["max_tickets"] == MAX_TICKETS_PER_SCAN
    assert len(data["tickets"]) == 1
    assert data["tickets"][0]["title"] == "Mock Show"
    assert data["tickets"][0]["ticket_id"] == "MOCK-123"
    assert data["tickets"][0]["box_2d"] == [100, 120, 900, 880]


@pytest.mark.asyncio
async def test_analyze_ticket_multiple_success(
    client: AsyncClient, db, create_user, monkeypatch
):
    tickets = [
        {
            "title": "Renai Kinshi Jourei",
            "date": f"2025-01-{i + 1:02d}",
            "time": "19:00",
            "gate_open": "18:30",
            "day": "Saturday",
            "section": "G",
            "number": str(i + 1),
            "price": 200000,
            "ticket_id": f"MULTI-{i + 1:03d}",
            "box_2d": [10 + i * 20, 10, 80 + i * 20, 300],
        }
        for i in range(30)
    ]
    monkeypatch.setattr(
        "src.llm.service.genai.Client",
        _make_mock_client(json.dumps({"tickets": tickets})),
    )
    _, _, headers = await create_user("llm_multi")

    response = await client.post(
        "/api/llm/analyze-ticket",
        json={"image": _make_jpeg_data_url()},
        headers=headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["total_detected"] == 30
    assert data["truncated"] is False
    assert len(data["tickets"]) == 30
    assert data["tickets"][0]["ticket_id"] == "MULTI-001"
    assert data["tickets"][29]["ticket_id"] == "MULTI-030"


@pytest.mark.asyncio
async def test_analyze_ticket_caps_at_100(
    client: AsyncClient, db, create_user, monkeypatch
):
    tickets = [
        {
            "title": "Ramune no Nomikata",
            "date": "2025-02-01",
            "time": "14:00",
            "day": "Saturday",
            "section": "B",
            "number": str((i % 20) + 1),
            "price": 200000,
            "ticket_id": f"CAP-{i + 1:03d}",
        }
        for i in range(105)
    ]
    monkeypatch.setattr(
        "src.llm.service.genai.Client",
        _make_mock_client(json.dumps({"tickets": tickets})),
    )
    _, _, headers = await create_user("llm_cap")

    response = await client.post(
        "/api/llm/analyze-ticket", json={"image": VALID_1X1_PNG}, headers=headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["total_detected"] == 105
    assert data["truncated"] is True
    assert data["max_tickets"] == 100
    assert len(data["tickets"]) == 100
    assert data["tickets"][99]["ticket_id"] == "CAP-100"


@pytest.mark.asyncio
async def test_analyze_ticket_zero_detected(
    client: AsyncClient, db, create_user, monkeypatch
):
    monkeypatch.setattr(
        "src.llm.service.genai.Client", _make_mock_client(json.dumps({"tickets": []}))
    )
    _, _, headers = await create_user("llm_zero")

    response = await client.post(
        "/api/llm/analyze-ticket", json={"image": VALID_1X1_PNG}, headers=headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["tickets"] == []
    assert data["total_detected"] == 0
    assert data["truncated"] is False


@pytest.mark.asyncio
async def test_analyze_ticket_invalid_box_preserves_ticket_data(
    client: AsyncClient, db, create_user, monkeypatch
):
    payload_json = json.dumps(
        {
            "tickets": [
                {
                    "title": "Pajama Drive",
                    "date": "2025-03-10",
                    "time": "19:00",
                    "day": "Monday",
                    "section": "C",
                    "number": "C-7",
                    "price": 200000,
                    "ticket_id": "SAFE-001",
                    # Inverted / invalid bounding box should become None without losing ticket data
                    "box_2d": [900, 800, 100, 200],
                },
                {
                    "title": "Pajama Drive",
                    "date": "2025-03-10",
                    "time": "19:00",
                    "day": "Monday",
                    "section": "C",
                    "number": "8",
                    "price": 200000,
                    "ticket_id": "SAFE-002",
                    # Too tiny bounding box
                    "box_2d": [10, 10, 15, 15],
                },
            ]
        }
    )
    monkeypatch.setattr("src.llm.service.genai.Client", _make_mock_client(payload_json))
    _, _, headers = await create_user("llm_badbox")

    response = await client.post(
        "/api/llm/analyze-ticket", json={"image": VALID_1X1_PNG}, headers=headers
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data["tickets"]) == 2
    assert data["tickets"][0]["ticket_id"] == "SAFE-001"
    assert data["tickets"][0]["number"] == "7"
    assert data["tickets"][0]["box_2d"] is None
    assert data["tickets"][1]["ticket_id"] == "SAFE-002"
    assert data["tickets"][1]["box_2d"] is None


@pytest.mark.asyncio
async def test_analyze_ticket_rejects_manipulated_images(
    client: AsyncClient, db, create_user, monkeypatch
):
    monkeypatch.setattr(
        "src.llm.service.genai.Client", _make_mock_client(json.dumps({"tickets": []}))
    )
    _, _, headers = await create_user("llm_sec")

    # 1. Plain script disguised as JPEG
    fake_script = base64.b64encode(b"<script>alert(1)</script>").decode("ascii")
    res = await client.post(
        "/api/llm/analyze-ticket",
        json={"image": f"data:image/jpeg;base64,{fake_script}"},
        headers=headers,
    )
    assert res.status_code == 400

    # 2. Corrupted/spoofed PNG header followed by garbage bytes
    corrupt_png = base64.b64encode(b"\x89PNG\r\n\x1a\nNOT_A_REAL_PNG_BODY").decode(
        "ascii"
    )
    res = await client.post(
        "/api/llm/analyze-ticket",
        json={"image": f"data:image/png;base64,{corrupt_png}"},
        headers=headers,
    )
    assert res.status_code == 400

    # 3. MIME mismatch: real JPEG bytes declared as image/png
    jpeg_b64 = _make_jpeg_data_url().split(",", 1)[1]
    res = await client.post(
        "/api/llm/analyze-ticket",
        json={"image": f"data:image/png;base64,{jpeg_b64}"},
        headers=headers,
    )
    assert res.status_code == 400


@pytest.mark.asyncio
async def test_analyze_ticket_accepts_image_over_3mb_up_to_20mb(
    client: AsyncClient, db, create_user, monkeypatch
):
    payload_json = json.dumps(
        {
            "tickets": [
                {
                    "title": "Aturan Anti Cinta",
                    "date": "2025-05-01",
                    "time": "19:00",
                    "day": "Thursday",
                    "section": "D",
                    "number": "5",
                    "price": 200000,
                    "ticket_id": "BIG-001",
                }
            ]
        }
    )
    monkeypatch.setattr("src.llm.service.genai.Client", _make_mock_client(payload_json))
    _, _, headers = await create_user("llm_large")

    # Build a valid uncompressed PNG > 3.5 MB (passes 20 MB scan limit, would have failed old 3 MB limit)
    import os

    img = Image.frombytes("RGB", (1150, 1150), os.urandom(1150 * 1150 * 3))
    buf = BytesIO()
    img.save(buf, format="PNG", compress_level=0)
    raw_bytes = buf.getvalue()
    assert len(raw_bytes) > 3 * 1024 * 1024

    b64 = base64.b64encode(raw_bytes).decode("ascii")
    response = await client.post(
        "/api/llm/analyze-ticket",
        json={"image": f"data:image/png;base64,{b64}"},
        headers=headers,
    )
    assert response.status_code == 200
    assert response.json()["tickets"][0]["ticket_id"] == "BIG-001"


@pytest.mark.asyncio
async def test_analyze_ticket_uses_openai_compatible_when_gemini_unset(
    client: AsyncClient, db, create_user, monkeypatch
):
    from pydantic import SecretStr

    from src.config import config

    monkeypatch.setattr(config, "GEMINI_API_KEY", None)
    monkeypatch.setattr(config, "OPENAI_API_KEY", SecretStr("openai-test-key"))
    monkeypatch.setattr(config, "OPENAI_MODEL", "")
    monkeypatch.setattr(config, "OPENAI_BASE_URL", "")

    captured = {}

    class MockHTTPResponse:
        status_code = 200
        text = ""

        def json(self):
            return {
                "choices": [
                    {
                        "message": {
                            "content": (
                                "```json\n"
                                + json.dumps(
                                    {
                                        "tickets": [
                                            {
                                                "title": "Pajama Drive",
                                                "date": "2025-06-28",
                                                "time": "19:00",
                                                "day": "Saturday",
                                                "section": "A",
                                                "number": "1",
                                                "price": 200000,
                                                "ticket_id": "OAI-001",
                                                "box_2d": [50, 50, 900, 900],
                                            }
                                        ]
                                    }
                                )
                                + "\n```"
                            )
                        }
                    }
                ]
            }

    class MockAsyncClient:
        def __init__(self, timeout=None):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc, tb):
            return False

        async def post(self, url, headers=None, json=None):
            captured["url"] = url
            captured["headers"] = headers
            captured["json"] = json
            return MockHTTPResponse()

    monkeypatch.setattr("src.llm.service.httpx.AsyncClient", MockAsyncClient)
    _, _, headers = await create_user("llm_openai")

    response = await client.post(
        "/api/llm/analyze-ticket", json={"image": VALID_1X1_PNG}, headers=headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["total_detected"] == 1
    assert data["tickets"][0]["ticket_id"] == "OAI-001"
    # Verify default base URL and default model fallback work even when empty
    assert captured["url"] == "https://api.deepseek.com/chat/completions"
    assert captured["headers"]["Authorization"] == "Bearer openai-test-key"
    assert captured["json"]["model"] == "deepseek-flash"


@pytest.mark.asyncio
async def test_analyze_ticket_fails_cleanly_when_no_llm_key(
    client: AsyncClient, db, create_user, monkeypatch
):
    from src.config import config

    monkeypatch.setattr(config, "GEMINI_API_KEY", None)
    monkeypatch.setattr(config, "OPENAI_API_KEY", None)
    _, _, headers = await create_user("llm_nokey")

    response = await client.post(
        "/api/llm/analyze-ticket", json={"image": VALID_1X1_PNG}, headers=headers
    )
    assert response.status_code == 500
