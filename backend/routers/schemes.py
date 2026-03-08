"""Government schemes and eligibility API."""
from fastapi import APIRouter
from typing import Optional

from chat_service import list_schemes, search_schemes
from eligibility import check_eligibility
from schemas import SchemeResponse, EligibilityCheckRequest, EligibilityCheckResponse

router = APIRouter()


@router.get("/schemes", response_model=list[SchemeResponse])
async def get_schemes(category: Optional[str] = None):
    schemes = await list_schemes(category=category)
    return [SchemeResponse(**s) for s in schemes]


@router.post("/eligibility", response_model=EligibilityCheckResponse)
def post_eligibility(req: EligibilityCheckRequest):
    eligible, reason = check_eligibility(
        scheme_slug=req.scheme_slug,
        age=req.age,
        business_type=req.business_type,
        income_level=req.income_level,
        location=req.location,
    )
    scheme_name = req.scheme_slug.replace("-", " ").title()
    return EligibilityCheckResponse(
        eligible=eligible,
        scheme_name=scheme_name,
        message=reason,
        reason=None if eligible else reason,
    )
