from fastapi import APIRouter, Depends, Request

from src.config import config
from src.dependencies import get_current_user, get_llm_service, require_csrf_protection
from src.limiter import limiter
from src.llm.schemas import AnalyzeImageRequest, AnalyzeTicketsResponse
from src.llm.service import LLMService

router = APIRouter()


@router.post("/analyze-ticket", response_model=AnalyzeTicketsResponse)
@limiter.limit(
    f"{config.llm_analyze_requests_per_minute}/minute", override_defaults=True
)
async def analyze_ticket(
    request: Request,
    body: AnalyzeImageRequest,
    current_user=Depends(get_current_user),
    service: LLMService = Depends(get_llm_service),
    _=Depends(require_csrf_protection),
):
    """
    Analyze a ticket image and extract details for one or multiple tickets
    (up to 100) using Gemini. Requires authentication.
    """
    return await service.analyze_ticket_image(body)
