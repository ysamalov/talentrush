#!/usr/bin/env python3
"""
Seed script — creates demo company, users, vacancies, and candidates.
Run: python scripts/seed.py
"""
import asyncio
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from backend.app.db.session import AsyncSessionLocal, init_db
from backend.app.models.models import Company, User, Vacancy, Candidate, CandidateVacancy
from backend.app.core.security import get_password_hash


DEMO_VACANCIES = [
    dict(title="Senior Software Engineer", department="Engineering", location="Remote",
         seniority_level="senior", salary_min=140000, salary_max=180000,
         required_skills=["React", "Node.js", "PostgreSQL", "TypeScript", "AWS"],
         nice_to_have_skills=["Kubernetes", "GraphQL"], status="open"),
    dict(title="Product Manager", department="Product", location="San Francisco",
         seniority_level="mid", salary_min=120000, salary_max=150000,
         required_skills=["Product Strategy", "Analytics", "Agile", "SQL"],
         nice_to_have_skills=["Figma", "A/B Testing"], status="open"),
    dict(title="Data Scientist", department="Analytics", location="New York",
         seniority_level="senior", salary_min=130000, salary_max=160000,
         required_skills=["Python", "Machine Learning", "SQL", "Statistics"],
         nice_to_have_skills=["MLflow", "Spark"], status="open"),
]

DEMO_CANDIDATES = [
    dict(full_name="Alex Chen", email="alex.chen@example.com", phone="+1-415-555-0101",
         linkedin_url="https://linkedin.com/in/alexchen", source="linkedin"),
    dict(full_name="Maria Santos", email="m.santos@example.com", phone="+1-212-555-0102",
         source="referral"),
    dict(full_name="James Park", email="jpark@example.com", source="direct"),
    dict(full_name="Priya Nair", email="priya.n@example.com", source="linkedin"),
]


async def seed():
    print("Initializing database...")
    await init_db()

    async with AsyncSessionLocal() as db:
        # Company
        company = Company(name="Acme Corp", domain="acme.com", industry="Technology", size="200-500")
        db.add(company)
        await db.flush()

        # Admin user
        admin = User(
            company_id=company.id,
            email="demo@talentos.ai",
            hashed_password=get_password_hash("demo1234"),
            full_name="Sarah Mitchell",
            role="admin",
            is_verified=True,
        )
        db.add(admin)

        # Recruiter user
        recruiter = User(
            company_id=company.id,
            email="recruiter@talentos.ai",
            hashed_password=get_password_hash("demo1234"),
            full_name="Tom Bradley",
            role="recruiter",
            is_verified=True,
        )
        db.add(recruiter)
        await db.flush()

        # Vacancies
        vacancy_ids = []
        for v_data in DEMO_VACANCIES:
            v = Vacancy(company_id=company.id, created_by_id=admin.id, **v_data)
            db.add(v)
            await db.flush()
            vacancy_ids.append(v.id)

        # Candidates
        stages = ["applied", "ai_screening", "hr_review", "interview"]
        for i, c_data in enumerate(DEMO_CANDIDATES):
            c = Candidate(company_id=company.id, **c_data)
            db.add(c)
            await db.flush()

            cv = CandidateVacancy(
                candidate_id=c.id,
                vacancy_id=vacancy_ids[0],
                stage=stages[i % len(stages)],
                ai_score=70 + (i * 7),
            )
            db.add(cv)

        await db.commit()
        print(f"✓ Seeded company: {company.name}")
        print(f"✓ Users: demo@talentos.ai / demo1234")
        print(f"✓ {len(DEMO_VACANCIES)} vacancies created")
        print(f"✓ {len(DEMO_CANDIDATES)} candidates created")
        print("\nDone! 🚀")


if __name__ == "__main__":
    asyncio.run(seed())
