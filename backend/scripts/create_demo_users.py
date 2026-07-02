"""
Create local demo users for development.

Run from the backend directory:
    python scripts/create_demo_users.py

This script is idempotent: it only creates users that do not already exist.
Passwords are stored using the same hash helper used by the application.
"""

from __future__ import annotations

import sys
from pathlib import Path

from sqlalchemy.exc import OperationalError
from sqlalchemy import select

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.core.security import hash_password  # noqa: E402
from app.db.database import SessionLocal  # noqa: E402
from app.models import User  # noqa: E402
from app.models.enums import UserRole  # noqa: E402


DEMO_PASSWORD = "Demo123456"

DEMO_USERS = [
    {
        "name": "Demo Quality",
        "email": "quality@demo.com",
        "password": DEMO_PASSWORD,
        "role": UserRole.QUALITY,
    },
    {
        "name": "Demo Leader",
        "email": "leader@demo.com",
        "password": DEMO_PASSWORD,
        "role": UserRole.LEADER,
    },
    {
        "name": "Demo Management",
        "email": "management@demo.com",
        "password": DEMO_PASSWORD,
        "role": UserRole.MANAGEMENT,
    },
]


def create_demo_users() -> None:
    created_emails: list[str] = []
    existing_emails: list[str] = []

    with SessionLocal() as db:
        for demo_user in DEMO_USERS:
            email = demo_user["email"]
            existing_user = db.scalar(select(User).where(User.email == email))
            if existing_user:
                existing_emails.append(email)
                continue

            db.add(
                User(
                    area_id=None,
                    name=demo_user["name"],
                    email=email,
                    password=hash_password(demo_user["password"]),
                    role=demo_user["role"],
                    is_active=True,
                )
            )
            created_emails.append(email)

        db.commit()

    print("Demo users seed completed.")
    if created_emails:
        print("Created users:")
        for email in created_emails:
            print(f"  - {email}")

    if existing_emails:
        print("Already existed:")
        for email in existing_emails:
            print(f"  - {email}")

    print("Development password for all demo users: Demo123456")


if __name__ == "__main__":
    try:
        create_demo_users()
    except OperationalError as exc:
        raise SystemExit(
            "Could not connect to the configured PostgreSQL database. "
            "Review backend/.env DATABASE_URL or the local PostgreSQL credentials before running this seed."
        ) from exc
