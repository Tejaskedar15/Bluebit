"""Intent detection and conversation state for the chatbot."""
import re
import json
import uuid
from typing import Optional, Dict, Any, List, Tuple
from enum import Enum


class Intent(str, Enum):
    GREETING = "greeting"
    BUSINESS_PERMIT_APPLY = "business_permit_apply"
    CHECK_STATUS = "check_status"
    SCHEME_INFO = "scheme_info"
    ELIGIBILITY_CHECK = "eligibility_check"
    UNKNOWN = "unknown"


# Keywords for rule-based intent (fallback when no LLM)
INTENT_KEYWORDS = {
    Intent.GREETING: ["hi", "hello", "hey", "good morning", "good afternoon", "start"],
    Intent.BUSINESS_PERMIT_APPLY: [
        "apply", "business permit", "permit", "license", "shop license", "business license",
        "register my business", "get a permit"
    ],
    Intent.CHECK_STATUS: [
        "status", "check", "track", "application", "my application", "permit status"
    ],
    Intent.SCHEME_INFO: [
        "scheme", "schemes", "government scheme", "subsidy", "startup", "small business",
        "agriculture", "benefits", "what schemes", "available schemes"
    ],
    Intent.ELIGIBILITY_CHECK: [
        "eligible", "eligibility", "qualify", "do i qualify", "am i eligible"
    ],
}


def detect_intent_rules(message: str) -> Intent:
    """Rule-based intent detection from user message."""
    lower = message.strip().lower()
    for intent, keywords in INTENT_KEYWORDS.items():
        if any(kw in lower for kw in keywords):
            return intent
    if not lower or lower in ("ok", "yes", "no", "cancel"):
        return Intent.UNKNOWN
    return Intent.UNKNOWN


def normalize_slot_value(key: str, value: Any) -> Any:
    if key == "age" and value is not None:
        try:
            return int(value)
        except (ValueError, TypeError):
            return None
    return value


# Slots required for each flow
BUSINESS_PERMIT_SLOTS = [
    "business_name", "owner_name", "business_type", "address", "required_documents"
]
STATUS_SLOTS = ["application_id"]
ELIGIBILITY_SLOTS = ["scheme_slug", "age", "business_type", "income_level", "location"]

# Slot labels for UI
SLOT_LABELS = {
    "business_name": "Business name",
    "owner_name": "Owner name",
    "business_type": "Business type (e.g. Retail, Restaurant, Services)",
    "address": "Business address",
    "required_documents": "PAN card, Aadhaar card, proof of address, and passport-sized photographs (Please provide the information or attach the documents)",
    "application_id": "Application ID",
    "scheme_slug": "Scheme name",
    "age": "Your age",
    "income_level": "Income level (low / medium / high)",
    "location": "Location / state",
}


def get_next_slot(slots: Dict[str, Any], slot_order: List[str]) -> Optional[str]:
    for s in slot_order:
        if slots.get(s) in (None, ""):
            return s
    return None


def build_form_slots(slot_order: List[str], collected: Dict[str, Any]) -> Optional[dict]:
    next_s = get_next_slot(collected, slot_order)
    if not next_s:
        return None
    return {
        "next_slot": next_s,
        "label": SLOT_LABELS.get(next_s, next_s),
        "collected": collected,
    }
