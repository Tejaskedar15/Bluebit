"""Chat API router."""
from fastapi import APIRouter
from schemas import ChatRequest, ChatResponse, QuickReply

from chat_service import process_chat

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    result = await process_chat(req.session_id, req.message, getattr(req, "file_ids", None))
    return ChatResponse(
        message=result["message"],
        quick_replies=[QuickReply(label=q["label"], payload=q["payload"]) for q in result.get("quick_replies", [])],
        form_slots=result.get("form_slots"),
        application_id=result.get("application_id"),
        status=result.get("status"),
    )
