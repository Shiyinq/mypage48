import base64
import json
import re
from typing import Any, List, Optional

import httpx
from google import genai
from google.genai import types

from src.config import Settings
from src.image_validation import ImageTooLargeError as ImageTooLargeValidationError
from src.image_validation import (
    ImageValidationError,
    sanitize_image_bytes,
    validate_base64_image_with_mime,
)
from src.image_validation import (
    InvalidImageTypeError as InvalidImageTypeValidationError,
)
from src.llm.constants import MAX_SCAN_IMAGE_SIZE_BYTES, MAX_TICKETS_PER_SCAN
from src.llm.exceptions import (
    ImageAnalysisError,
    ImageTooLargeError,
    InvalidImageError,
    InvalidImageTypeError,
)
from src.llm.repository import LLMRepository
from src.llm.schemas import (
    AnalysisResult,
    AnalyzeImageRequest,
    AnalyzeTicketsResponse,
)
from src.logging_config import create_logger

logger = create_logger("llm_service", __name__)


def _clean_text(value: Any) -> str:
    if value is None:
        return ""
    return " ".join(str(value).split()).strip()


def _clean_seat_number(value: Any) -> str:
    text = _clean_text(value)
    if not text:
        return ""
    # Extract trailing/standalone numeric seat value (e.g. "G-3" -> "3", "03" -> "3")
    match = re.search(r"(\d+)", text)
    if match:
        return str(int(match.group(1)))
    return text


def _clean_price(value: Any) -> float:
    if value is None or value == "":
        return 0.0
    try:
        parsed = float(value)
        return parsed if parsed >= 0 else 0.0
    except (TypeError, ValueError):
        digits = re.sub(r"[^\d.]", "", str(value))
        try:
            parsed = float(digits) if digits else 0.0
            return parsed if parsed >= 0 else 0.0
        except ValueError:
            return 0.0


def _sanitize_box_2d(value: Any) -> Optional[List[int]]:
    if not isinstance(value, list) or len(value) != 4:
        return None
    try:
        coords = [int(round(float(v))) for v in value]
    except (TypeError, ValueError):
        return None

    ymin, xmin, ymax, xmax = [max(0, min(1000, c)) for c in coords]
    # Reject inverted or degenerate tiny boxes
    if ymax <= ymin or xmax <= xmin:
        return None
    if (ymax - ymin) < 15 or (xmax - xmin) < 15:
        return None

    return [ymin, xmin, ymax, xmax]


def _strip_markdown_fences(text: str) -> str:
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```[a-zA-Z]*\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)
    return cleaned.strip()


def _sanitize_ticket(raw: Any) -> Optional[AnalysisResult]:
    if not isinstance(raw, dict):
        return None

    title = _clean_text(raw.get("title"))
    date = _clean_text(raw.get("date"))
    time_val = _clean_text(raw.get("time"))
    gate_open_clean = _clean_text(raw.get("gate_open"))
    gate_open = gate_open_clean or None
    day = _clean_text(raw.get("day"))
    section = _clean_text(raw.get("section")).upper()
    number = _clean_seat_number(raw.get("number"))
    price = _clean_price(raw.get("price"))
    ticket_id = _clean_text(raw.get("ticket_id"))
    box_2d = _sanitize_box_2d(raw.get("box_2d"))

    # Ignore completely empty placeholder items
    if not any([title, date, time_val, section, number, ticket_id]) and price == 0.0:
        return None

    return AnalysisResult(
        title=title,
        date=date,
        time=time_val,
        gate_open=gate_open,
        day=day,
        section=section,
        number=number,
        price=price,
        ticket_id=ticket_id,
        box_2d=box_2d,
    )


class LLMService:
    def __init__(
        self,
        repository: LLMRepository,
        config: Settings,
    ):
        self.repository = repository
        self.config = config
        self.client: Optional[genai.Client] = None

        if self.config.gemini_api_key:
            self.provider: Optional[str] = "gemini"
            self.client = genai.Client(api_key=self.config.gemini_api_key)
        elif self.config.openai_api_key:
            self.provider = "openai"
        else:
            self.provider = None

    def _build_prompt(self, show_titles_list: str) -> str:
        return f"""
        Analyze this image which may contain ONE or MULTIPLE JKT48 theater tickets
        (for example: 1, 6, 30, or up to {MAX_TICKETS_PER_SCAN} tickets arranged
        in a grid, table, fan, or screenshot).

        Scan systematically from top-to-bottom and left-to-right.
        Detect EVERY distinct visible JKT48 theater ticket up to
        {MAX_TICKETS_PER_SCAN} tickets maximum.
        Do NOT duplicate the same ticket. If no JKT48 theater ticket is visible
        in the image, return an empty "tickets" array.

        For EACH detected ticket, extract:
        1. title: Title of the show.
        2. date: Date converted to YYYY-MM-DD format.
        3. time: Time of the show in 24-hour HH:MM format (e.g., 14:00 or 19:00).
        4. gate_open: Gate Open Time (usually labeled 'OPEN GATE', e.g., 18:30).
        5. day: Day of the week.
        6. section: Seat Section/Row (The single letter part, e.g., "G").
        7. number: Seat Number (The numeric part only, e.g., "3" from "G-3").
        8. price: Price (Numeric only, e.g., 200000).
        9. ticket_id: Ticket Number (The large ID number).
        10. box_2d: Bounding box [ymin, xmin, ymax, xmax] as 4 integers in
            0-1000 normalized coordinates tightly framing this specific ticket.

        Return ONLY valid JSON with this exact structure:
        {{
          "tickets": [
            {{
              "title": "Pajama Drive",
              "date": "2025-06-28",
              "time": "19:00",
              "gate_open": "18:30",
              "day": "Saturday",
              "section": "F",
              "number": "2",
              "price": 200000,
              "ticket_id": "330227",
              "box_2d": [100, 120, 480, 450]
            }}
          ]
        }}

        IMPORTANT RULES:
        - NEVER include newlines or extra whitespace in any extracted field.
        - NEVER skip a visible ticket if some fields are occluded or blurry:
          include it with "" for unreadable text or 0 for unreadable price.
        - For the title, match one of these known show titles when recognizable:
        {show_titles_list}

        Ticket text may span multiple lines or contain apostrophes/special chars.
        Always use the EXACT title from the list above when matched.
        """

    async def _analyze_with_gemini(
        self, clean_bytes: bytes, clean_mime: str, prompt: str
    ) -> str:
        if not self.client:
            raise ImageAnalysisError()

        image_part = types.Part.from_bytes(data=clean_bytes, mime_type=clean_mime)

        response = await self.client.aio.models.generate_content(
            model=self.config.gemini_model,
            contents=[image_part, prompt],
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                max_output_tokens=65536,
                response_schema={
                    "type": "OBJECT",
                    "properties": {
                        "tickets": {
                            "type": "ARRAY",
                            "items": {
                                "type": "OBJECT",
                                "properties": {
                                    "title": {"type": "STRING"},
                                    "date": {
                                        "type": "STRING",
                                        "description": "YYYY-MM-DD",
                                    },
                                    "time": {"type": "STRING"},
                                    "gate_open": {"type": "STRING"},
                                    "day": {"type": "STRING"},
                                    "section": {
                                        "type": "STRING",
                                        "description": "Row letter",
                                    },
                                    "number": {
                                        "type": "STRING",
                                        "description": "Seat number only",
                                    },
                                    "price": {"type": "NUMBER"},
                                    "ticket_id": {"type": "STRING"},
                                    "box_2d": {
                                        "type": "ARRAY",
                                        "items": {"type": "INTEGER"},
                                        "description": (
                                            "[ymin, xmin, ymax, xmax] "
                                            "normalized 0-1000"
                                        ),
                                    },
                                },
                                "required": [
                                    "title",
                                    "date",
                                    "section",
                                    "number",
                                    "price",
                                ],
                            },
                        }
                    },
                    "required": ["tickets"],
                },
            ),
        )

        json_text = response.text
        if not json_text:
            raise ImageAnalysisError()
        return json_text

    async def _analyze_with_openai(
        self, clean_bytes: bytes, clean_mime: str, prompt: str
    ) -> str:
        api_key = self.config.openai_api_key
        if not api_key:
            raise ImageAnalysisError()

        b64_image = base64.b64encode(clean_bytes).decode("ascii")
        endpoint = f"{self.config.openai_base_url}/chat/completions"

        payload = {
            "model": self.config.openai_model,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:{clean_mime};base64,{b64_image}"
                            },
                        },
                    ],
                }
            ],
            "response_format": {"type": "json_object"},
            "temperature": 0.1,
        }

        async with httpx.AsyncClient(timeout=180.0) as http_client:
            resp = await http_client.post(
                endpoint,
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json",
                },
                json=payload,
            )

        if resp.status_code >= 400:
            logger.error(
                f"OpenAI-compatible API returned status {resp.status_code}: "
                f"{resp.text[:300]}"
            )
            raise ImageAnalysisError()

        body = resp.json()
        choices = body.get("choices") or []
        if not choices:
            raise ImageAnalysisError()

        content = choices[0].get("message", {}).get("content")
        if not content or not isinstance(content, str):
            raise ImageAnalysisError()
        return content

    async def analyze_ticket_image(
        self, request: AnalyzeImageRequest
    ) -> AnalyzeTicketsResponse:
        # Strictly validate real image (magic bytes, MIME, Pillow decode, max 20MB)
        try:
            image_bytes, mime_type = validate_base64_image_with_mime(
                request.image, max_size_bytes=MAX_SCAN_IMAGE_SIZE_BYTES
            )
            # Re-encode through Pillow to strip EXIF/metadata and trailing payloads
            clean_bytes, clean_mime = sanitize_image_bytes(
                image_bytes, mime_type, max_dimension=4096, jpeg_quality=92
            )
        except ImageTooLargeValidationError:
            raise ImageTooLargeError()
        except InvalidImageTypeValidationError:
            raise InvalidImageTypeError()
        except ImageValidationError:
            raise InvalidImageError()

        if not self.provider:
            logger.error(
                "No LLM API key configured (set GEMINI_API_KEY or OPENAI_API_KEY)"
            )
            raise ImageAnalysisError()

        try:
            show_titles = await self.repository.get_show_titles()
            show_titles_list = "\n".join(f"- {title}" for title in show_titles)
            prompt = self._build_prompt(show_titles_list)

            if self.provider == "gemini":
                logger.info(
                    f"Analyzing ticket image with provider=gemini "
                    f"model={self.config.gemini_model}"
                )
                raw_text = await self._analyze_with_gemini(
                    clean_bytes, clean_mime, prompt
                )
            else:
                logger.info(
                    f"Analyzing ticket image with provider=openai "
                    f"model={self.config.openai_model} "
                    f"base_url={self.config.openai_base_url}"
                )
                raw_text = await self._analyze_with_openai(
                    clean_bytes, clean_mime, prompt
                )

            json_text = _strip_markdown_fences(raw_text)
            if not json_text:
                raise ImageAnalysisError()

            data = json.loads(json_text)

            if isinstance(data, dict) and isinstance(data.get("tickets"), list):
                raw_items = data["tickets"]
            elif isinstance(data, list):
                raw_items = data
            elif isinstance(data, dict):
                # Graceful fallback if model ever returns a single flat ticket object
                raw_items = [data]
            else:
                raise ImageAnalysisError()

            sanitized: List[AnalysisResult] = []
            for item in raw_items:
                ticket = _sanitize_ticket(item)
                if ticket is not None:
                    sanitized.append(ticket)

            total_detected = len(sanitized)
            truncated = total_detected > MAX_TICKETS_PER_SCAN
            capped_tickets = sanitized[:MAX_TICKETS_PER_SCAN]

            logger.info(
                f"Ticket image analysis completed via provider={self.provider}: "
                f"detected={total_detected}, returned={len(capped_tickets)}, "
                f"truncated={truncated}"
            )

            return AnalyzeTicketsResponse(
                tickets=capped_tickets,
                total_detected=total_detected,
                truncated=truncated,
                max_tickets=MAX_TICKETS_PER_SCAN,
            )

        except (ImageTooLargeError, InvalidImageTypeError, InvalidImageError):
            raise
        except ImageAnalysisError:
            raise
        except Exception as e:
            logger.exception(f"Error analyzing image: {str(e)}")
            raise ImageAnalysisError()
