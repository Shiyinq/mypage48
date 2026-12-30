from typing import List, Optional

from pydantic import BaseModel, Field

from src.llm.constants import MAX_TICKETS_PER_SCAN


class AnalyzeImageRequest(BaseModel):
    image: str = Field(description="Base64 encoded image string")


class AnalysisResult(BaseModel):
    title: str = ""
    date: str = Field(default="", description="YYYY-MM-DD")
    time: str = ""
    gate_open: Optional[str] = None
    day: str = ""
    section: str = ""
    number: str = ""
    price: float = 0
    ticket_id: str = ""
    box_2d: Optional[List[int]] = Field(
        default=None,
        description="Normalized bounding box [ymin, xmin, ymax, xmax] in 0-1000 scale",
    )


class AnalyzeTicketsResponse(BaseModel):
    tickets: List[AnalysisResult]
    total_detected: int
    truncated: bool = False
    max_tickets: int = MAX_TICKETS_PER_SCAN
