"""Seed government schemes into the database."""
import asyncio
from database import db

SCHEMES = [
    {
        "name": "Startup Support Scheme",
        "slug": "startup-support-scheme",
        "description": "Financial and mentoring support for early-stage startups and new entrepreneurs.",
        "eligibility_criteria": "Age 18-45, registered business less than 3 years old, annual income under 5 lakh.",
        "benefits": "Seed grant up to 2 lakh, tax exemption for 3 years, mentorship program access.",
        "category": "startup",
    },
    {
        "name": "Small Business Loan Scheme",
        "slug": "small-business-loan-scheme",
        "description": "Subsidized loans for small and micro businesses to expand operations.",
        "eligibility_criteria": "Registered MSME, turnover under 50 lakh, business operational for 1+ year.",
        "benefits": "Loans up to 10 lakh at 6% interest, 2-year moratorium on principal.",
        "category": "small_business",
    },
    {
        "name": "Agriculture Subsidy Scheme",
        "slug": "agriculture-subsidy-scheme",
        "description": "Subsidies for seeds, equipment, and irrigation for farmers.",
        "eligibility_criteria": "Landholding certificate, farmer ID, primary occupation agriculture.",
        "benefits": "50% subsidy on seeds and equipment, interest-free crop loans up to 1 lakh.",
        "category": "agriculture",
    },
    {
        "name": "Women Entrepreneur Scheme",
        "slug": "women-entrepreneur-scheme",
        "description": "Dedicated support for women-owned businesses.",
        "eligibility_criteria": "Business owned and operated by women (51%+ stake), turnover under 25 lakh.",
        "benefits": "Grant up to 1 lakh, waived registration fees, priority processing.",
        "category": "women_entrepreneur",
    },
]


async def seed_schemes():
    for s in SCHEMES:
        existing = await db.government_schemes.find_one({"slug": s["slug"]})
        if not existing:
            await db.government_schemes.insert_one(s)
            print(f"Inserted scheme: {s['name']}")


if __name__ == "__main__":
    asyncio.run(seed_schemes())
    print("Schemes seeded.")

