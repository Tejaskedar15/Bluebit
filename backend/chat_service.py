"""Chat orchestration: intent, context, and service calls."""
import json
from typing import Any, Dict, List, Optional

from database import db
from models import create_chat_session_doc
from intent import (
    Intent,
    detect_intent_rules,
    BUSINESS_PERMIT_SLOTS,
    SLOT_LABELS,
    get_next_slot,
    normalize_slot_value,
)
from permit_service import create_application, get_application_by_id
from eligibility import check_eligibility


async def get_session_context(session_id: str) -> Dict[str, Any]:
    row = await db.chat_sessions.find_one({"session_id": session_id})
    if not row or not row.get("context"):
        return {}
    return json.loads(row["context"])


async def set_session_context(session_id: str, context: Dict[str, Any]) -> None:
    context_str = json.dumps(context)
    row = await db.chat_sessions.find_one({"session_id": session_id})
    if not row:
        doc = create_chat_session_doc(session_id=session_id, context=context_str)
        await db.chat_sessions.insert_one(doc)
    else:
        await db.chat_sessions.update_one(
            {"session_id": session_id},
            {"$set": {"context": context_str}}
        )


async def list_schemes(category: Optional[str] = None) -> List[Dict[str, Any]]:
    query = {}
    if category:
        query["category"] = category
    
    cursor = db.government_schemes.find(query)
    schemes = await cursor.to_list(length=100)
    
    return [
        {
            # Return stringified _id or id depending on schema
            "id": str(s["_id"]),
            "name": s["name"],
            "slug": s["slug"],
            "description": s["description"],
            "eligibility_criteria": s["eligibility_criteria"],
            "benefits": s["benefits"],
            "category": s["category"],
        }
        for s in schemes
    ]


async def search_schemes(query: str) -> List[Dict[str, Any]]:
    """Match schemes by name, category, or description."""
    all_schemes = await list_schemes()
    q = query.lower()
    out = []
    for s in all_schemes:
        if (
            q in s["name"].lower()
            or q in s["category"].lower()
            or q in s["description"].lower()
        ):
            out.append(s)
    if not out:
        return all_schemes  # fallback: show all
    return out


def quick_replies_main() -> List[Dict[str, str]]:
    return [
        {"label": "Apply for business permit", "payload": "I want to apply for a business permit."},
        {"label": "Check application status", "payload": "Check my application status."},
        {"label": "View government schemes", "payload": "What schemes are available for small businesses?"},
        {"label": "Check eligibility", "payload": "Am I eligible for the Startup Support Scheme?"},
    ]


async def process_chat(session_id: str, user_message: str, file_ids: Optional[List[str]] = None) -> Dict[str, Any]:
    """
    Process one user turn and return bot response with optional quick_replies and form_slots.
    """
    context = await get_session_context(session_id)
    intent = context.get("intent")
    slots = context.get("slots", {})
    # If we're in a flow, treat message as slot value unless it looks like a new intent
    in_flow = intent in (
        Intent.BUSINESS_PERMIT_APPLY,
        Intent.CHECK_STATUS,
        Intent.ELIGIBILITY_CHECK,
    )

    if not in_flow or not context.get("awaiting_slot"):
        detected = detect_intent_rules(user_message)
        if detected != Intent.UNKNOWN:
            intent = detected
            slots = {}
            context["intent"] = intent
            context["slots"] = slots
            context["awaiting_slot"] = None

    # Greeting
    if intent == Intent.GREETING or (not intent and detect_intent_rules(user_message) == Intent.GREETING):
        await set_session_context(session_id, {})
        return {
            "message": "Hello! I'm the Senate Bot Administrator. I can help you with:\n\n• Applying for business permits\n• Checking your application status\n• Information on government schemes\n• Checking eligibility for benefits\n\nWhat would you like to do?",
            "quick_replies": quick_replies_main(),
        }

    # ----- Business Permit Application -----
    if intent == Intent.BUSINESS_PERMIT_APPLY:
        slot_order = BUSINESS_PERMIT_SLOTS
        if context.get("awaiting_slot"):
            next_slot = context["awaiting_slot"]
            if next_slot == "required_documents" and file_ids:
                slots[next_slot] = file_ids
            else:
                slots[next_slot] = normalize_slot_value(next_slot, user_message.strip())
            context["slots"] = slots
        next_s = get_next_slot(slots, slot_order)
        if next_s:
            context["awaiting_slot"] = next_s
            await set_session_context(session_id, context)
            if next_s == "required_documents":
                return {
                    "message": f"Please provide: **{SLOT_LABELS[next_s]}** (You can use the attachment button)",
                    "form_slots": {"next_slot": next_s, "label": SLOT_LABELS[next_s], "collected": slots},
                }
            return {
                "message": f"Please provide: **{SLOT_LABELS[next_s]}**",
                "form_slots": {"next_slot": next_s, "label": SLOT_LABELS[next_s], "collected": slots},
            }
        # All slots collected — submit
        try:
            app = await create_application(
                business_name=slots["business_name"],
                owner_name=slots["owner_name"],
                business_type=slots["business_type"],
                address=slots["address"],
                document_file_ids=slots.get("required_documents") if isinstance(slots.get("required_documents"), list) else None,
            )
            await set_session_context(session_id, {})
            return {
                "message": f"Your business permit application has been successfully submitted.\n\n**Application ID: {app['application_id']}**\n\nYou can check status anytime by saying \"Check my application status\" and entering this ID.",
                "application_id": app['application_id'],
                "quick_replies": quick_replies_main(),
            }
        except Exception as e:
            return {"message": f"Sorry, we couldn't submit your application. Please try again. ({e})", "quick_replies": quick_replies_main()}

    # ----- Check Status -----
    if intent == Intent.CHECK_STATUS:
        if context.get("awaiting_slot") == "application_id":
            app_id = user_message.strip().upper()
            app = await get_application_by_id(app_id)
            await set_session_context(session_id, {})
            if app:
                return {
                    "message": f"**Application ID:** {app['application_id']}\n**Status:** {app['status']}\n**Business:** {app['business_name']}",
                    "status": app['status'],
                    "application_id": app['application_id'],
                    "quick_replies": quick_replies_main(),
                }
            return {
                "message": "No application found with that ID. Please check and try again.",
                "quick_replies": quick_replies_main(),
            }
        context["intent"] = Intent.CHECK_STATUS
        context["awaiting_slot"] = "application_id"
        await set_session_context(session_id, context)
        return {
            "message": "Please enter your **Application ID** (e.g. BP10234).",
            "form_slots": {"next_slot": "application_id", "label": "Application ID", "collected": {}},
        }

    # ----- Scheme Info -----
    if intent == Intent.SCHEME_INFO:
        schemes = await search_schemes(user_message)
        if not schemes:
            await set_session_context(session_id, {})
            return {"message": "No schemes found. Try \"What schemes are available?\"", "quick_replies": quick_replies_main()}
        lines = ["Here are the available government schemes:\n"]
        for s in schemes:
            lines.append(f"**{s['name']}**\n{s['description']}\nEligibility: {s['eligibility_criteria']}\nBenefits: {s['benefits']}\n")
        await set_session_context(session_id, {})
        return {
            "message": "\n".join(lines),
            "quick_replies": [
                {"label": "Check eligibility (Startup)", "payload": "Am I eligible for the Startup Support Scheme?"},
                {"label": "Check eligibility (Small business)", "payload": "Am I eligible for the Small Business Loan Scheme?"},
                {"label": "Back to menu", "payload": "Hello"},
            ],
        }

    # ----- Eligibility Check -----
    if intent == Intent.ELIGIBILITY_CHECK:
        slot_order = ["scheme_slug", "age", "business_type", "income_level", "location"]
        if context.get("awaiting_slot"):
            next_slot = context["awaiting_slot"]
            slots[next_slot] = normalize_slot_value(next_slot, user_message.strip())
            context["slots"] = slots
        next_s = get_next_slot(slots, slot_order)
        if next_s == "scheme_slug" and not slots.get("scheme_slug"):
            for scheme in await list_schemes():
                if scheme["slug"] in user_message.lower().replace(" ", "-") or scheme["name"].lower() in user_message.lower():
                    slots["scheme_slug"] = scheme["slug"]
                    next_s = get_next_slot(slots, slot_order)
                    break
            if not slots.get("scheme_slug"):
                schemes = await list_schemes()
                names = ", ".join(s["name"] for s in schemes)
                context["awaiting_slot"] = "scheme_slug"
                await set_session_context(session_id, context)
                return {
                    "message": f"Which scheme do you want to check? Options: {names}",
                    "form_slots": {"next_slot": "scheme_slug", "label": "Scheme name", "collected": slots},
                }
        if next_s:
            context["awaiting_slot"] = next_s
            context["slots"] = slots
            await set_session_context(session_id, context)
            return {
                "message": f"Please provide: **{SLOT_LABELS[next_s]}**",
                "form_slots": {"next_slot": next_s, "label": SLOT_LABELS[next_s], "collected": slots},
            }
        eligible, reason = check_eligibility(
            scheme_slug=slots.get("scheme_slug", ""),
            age=int(slots["age"]) if slots.get("age") else None,
            business_type=slots.get("business_type"),
            income_level=slots.get("income_level"),
            location=slots.get("location"),
        )
        await set_session_context(session_id, {})
        scheme_name = slots.get("scheme_slug", "").replace("-", " ").title()
        if eligible:
            msg = f"You are **eligible** for {scheme_name}.\n\n{reason}"
        else:
            msg = f"You are **not eligible** for {scheme_name}.\n\n{reason}"
        return {"message": msg, "quick_replies": quick_replies_main()}

    # Default / unknown
    await set_session_context(session_id, {})
    return {
        "message": "I can help you with business permits, application status, government schemes, and eligibility checks. What would you like to do?",
        "quick_replies": quick_replies_main(),
    }
