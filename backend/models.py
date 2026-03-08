"""Document templates for MongoDB."""
from datetime import datetime
import enum
from typing import Optional, Any


class ApplicationStatus(str, enum.Enum):
    SUBMITTED = "Submitted"
    UNDER_REVIEW = "Under Review"
    APPROVED = "Approved"
    REJECTED = "Rejected"

# MongoDB documents are dictionaries.
# We don't strictly need declarative models for PyMongo,
# but we define these basic factory functions/types for clarity.

def create_business_permit_doc(
    application_id: str,
    business_name: str,
    owner_name: str,
    business_type: str,
    address: str,
    document_file_ids: list = None,
    status: str = "Pending"
) -> dict:
    return {
        "application_id": application_id,
        "business_name": business_name,
        "owner_name": owner_name,
        "business_type": business_type,
        "address": address,
        "document_file_ids": document_file_ids or [],
        "status": status,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }

def create_chat_session_doc(session_id: str, context: str) -> dict:
    return {
        "session_id": session_id,
        "context": context,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }

