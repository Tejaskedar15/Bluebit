"""Application ID generation and business permit service."""
import random
import string
from database import db
from models import create_business_permit_doc


def generate_application_id() -> str:
    prefix = "BP"
    num = "".join(random.choices(string.digits, k=5))
    return f"{prefix}{num}"


async def create_application(
    business_name: str,
    owner_name: str,
    business_type: str,
    address: str,
    document_file_ids: list = None,
) -> dict:
    app_id = generate_application_id()
    while await db.business_permit_applications.find_one({"application_id": app_id}):
        app_id = generate_application_id()
        
    doc = create_business_permit_doc(
        application_id=app_id,
        business_name=business_name,
        owner_name=owner_name,
        business_type=business_type,
        address=address,
        document_file_ids=document_file_ids,
    )
    await db.business_permit_applications.insert_one(doc)
    return doc


async def get_application_by_id(application_id: str) -> dict | None:
    app_id = application_id.strip().upper()
    return await db.business_permit_applications.find_one({"application_id": app_id})

