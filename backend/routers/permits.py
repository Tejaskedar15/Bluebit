"""Business permit application and status API."""
from fastapi import APIRouter, HTTPException

from permit_service import create_application, get_application_by_id
from schemas import BusinessPermitCreate, BusinessPermitResponse, ApplicationStatusResponse

router = APIRouter()


@router.post("/permits", response_model=BusinessPermitResponse)
async def apply_permit(data: BusinessPermitCreate):
    app = await create_application(
        business_name=data.business_name,
        owner_name=data.owner_name,
        business_type=data.business_type,
        address=data.address,
        required_documents=data.required_documents,
    )
    return BusinessPermitResponse(
        application_id=app["application_id"],
        business_name=app["business_name"],
        owner_name=app["owner_name"],
        business_type=app["business_type"],
        address=app["address"],
        status=app["status"],
        created_at=app["created_at"],
    )


@router.get("/permits/{application_id}", response_model=ApplicationStatusResponse)
async def get_status(application_id: str):
    app = await get_application_by_id(application_id)
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")
    return ApplicationStatusResponse(
        application_id=app["application_id"],
        status=app["status"],
        business_name=app["business_name"],
        created_at=app["created_at"],
    )
