"""Eligibility rules for government schemes (e.g. startup support)."""
from typing import Optional, Tuple


def check_startup_support_scheme(
    age: Optional[int] = None,
    business_type: Optional[str] = None,
    income_level: Optional[str] = None,
    location: Optional[str] = None,
) -> Tuple[bool, str]:
    """Returns (eligible, reason)."""
    if age is not None and (age < 18 or age > 45):
        return False, "Age must be between 18 and 45 for this scheme."
    if income_level and income_level.lower() in ("high", "medium"):
        return False, "Your income exceeds the scheme criteria (annual income must be under 5 lakh)."
    if age is not None and income_level and business_type:
        return True, "You meet the basic eligibility for the Startup Support Scheme."
    return True, "Based on the information provided, you appear eligible. Submit full details for final verification."


def check_small_business_loan(
    business_type: Optional[str] = None,
    income_level: Optional[str] = None,
) -> Tuple[bool, str]:
    if income_level and income_level.lower() == "high":
        return False, "Scheme targets businesses with turnover under 50 lakh."
    return True, "You may be eligible. Ensure your business is registered as MSME and operational for 1+ year."


def check_agriculture_subsidy(
    business_type: Optional[str] = None,
    location: Optional[str] = None,
) -> Tuple[bool, str]:
    if business_type and "agriculture" not in (business_type or "").lower() and "farmer" not in (business_type or "").lower():
        return False, "This scheme is for farmers and agriculture-based applicants."
    return True, "Eligibility depends on landholding and farmer ID. Submit documents for verification."


def check_women_entrepreneur(
    business_type: Optional[str] = None,
    income_level: Optional[str] = None,
) -> Tuple[bool, str]:
    if income_level and income_level.lower() == "high":
        return False, "Scheme is for businesses with turnover under 25 lakh."
    return True, "Business must be 51%+ women-owned. Submit ownership proof for verification."


SCHEME_ELIGIBILITY = {
    "startup-support-scheme": check_startup_support_scheme,
    "small-business-loan-scheme": check_small_business_loan,
    "agriculture-subsidy-scheme": check_agriculture_subsidy,
    "women-entrepreneur-scheme": check_women_entrepreneur,
}


def check_eligibility(
    scheme_slug: str,
    age: Optional[int] = None,
    business_type: Optional[str] = None,
    income_level: Optional[str] = None,
    location: Optional[str] = None,
) -> Tuple[bool, str]:
    fn = SCHEME_ELIGIBILITY.get(scheme_slug)
    if not fn:
        return False, f"Unknown scheme: {scheme_slug}"
    return fn(
        age=age,
        business_type=business_type,
        income_level=income_level,
        location=location,
    )
