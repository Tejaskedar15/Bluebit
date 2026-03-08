"""Pydantic schemas for API request/response."""
from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional, List


# ----- Business Permit -----
class BusinessPermitCreate(BaseModel):
    business_name: str
    owner_name: str
    business_type: str
    address: str
    required_documents: Optional[str] = None


class BusinessPermitResponse(BaseModel):
    application_id: str
    business_name: str
    owner_name: str
    business_type: str
    address: str
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


# ----- Application Status -----
class ApplicationStatusResponse(BaseModel):
    application_id: str
    status: str
    business_name: str
    created_at: datetime

    class Config:
        from_attributes = True


# ----- Government Scheme -----
class SchemeResponse(BaseModel):
    id: str = Field(alias="_id")
    name: str
    slug: str
    description: str
    eligibility_criteria: str
    benefits: str
    category: str

    class Config:
        populate_by_name = True


# ----- Eligibility (in-memory rules, can be DB later) -----
class EligibilityCheckRequest(BaseModel):
    scheme_slug: str
    age: Optional[int] = None
    business_type: Optional[str] = None
    income_level: Optional[str] = None  # low, medium, high
    location: Optional[str] = None


class EligibilityCheckResponse(BaseModel):
    eligible: bool
    scheme_name: str
    message: str
    reason: Optional[str] = None


# ----- Chat -----
class ChatMessage(BaseModel):
    role: str  # user | assistant
    content: str


class ChatRequest(BaseModel):
    session_id: str
    message: str
    file_ids: Optional[List[str]] = None
    history: Optional[List[ChatMessage]] = None


class QuickReply(BaseModel):
    label: str
    payload: str


class ChatResponse(BaseModel):
    message: str
    quick_replies: Optional[List[QuickReply]] = None
    form_slots: Optional[dict] = None  # e.g. {"business_name": {"label": "...", "type": "text"}}
    application_id: Optional[str] = None
    status: Optional[str] = None
