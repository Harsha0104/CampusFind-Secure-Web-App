"""Create local demo users and sample listings. Passwords are not stored in source."""

from __future__ import annotations

import argparse
import secrets
import string

from campusfind import create_app
from campusfind.extensions import db
from campusfind.models import Item, User


def _generate_password(length: int = 14) -> str:
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*"
    return "".join(secrets.choice(alphabet) for _ in range(length))


def _upsert_user(username: str, email: str, role: str, password: str) -> User:
    user = User.query.filter_by(username=username).first()
    if user is None:
        user = User(username=username, email=email, role=role)
        user.set_password(password)
        db.session.add(user)
        print(f"Created {role} user: {username}")
    else:
        user.email = email
        user.role = role
        user.set_password(password)
        print(f"Updated {role} user: {username}")
    return user


def main() -> None:
    parser = argparse.ArgumentParser(description="Seed CampusFind demo data")
    parser.add_argument("--admin-password", default=None, help="Admin password (generated if omitted)")
    parser.add_argument("--student-password", default=None, help="Student password (generated if omitted)")
    parser.add_argument("--with-samples", action="store_true", help="Add sample lost/found listings")
    args = parser.parse_args()

    admin_password = args.admin_password or _generate_password()
    student_password = args.student_password or _generate_password()

    app = create_app()
    with app.app_context():
        admin = _upsert_user(
            username="admin",
            email="admin@campusfind.local",
            role="admin",
            password=admin_password,
        )
        student = _upsert_user(
            username="student",
            email="student@campusfind.local",
            role="student",
            password=student_password,
        )
        db.session.commit()

        if args.with_samples and Item.query.count() == 0:
            samples = [
                Item(
                    title="Navy backpack with laptop sleeve",
                    description="Left near the library printers. Contains notebooks only.",
                    category="lost",
                    location="Central Library · Level 1",
                    status="open",
                    owner_id=student.id,
                ),
                Item(
                    title="Silver water bottle",
                    description="Found on a bench outside Building C after lunch.",
                    category="found",
                    location="Building C courtyard",
                    status="open",
                    owner_id=admin.id,
                ),
                Item(
                    title="Campus ID card (initials SR)",
                    description="Picked up near the student commons entrance.",
                    category="found",
                    location="Student Commons",
                    status="claimed",
                    owner_id=admin.id,
                ),
            ]
            db.session.add_all(samples)
            db.session.commit()
            print(f"Added {len(samples)} sample listings.")

        print("\nDemo credentials (store these safely; they are not saved in the repo):")
        print(f"  admin    / {admin_password}")
        print(f"  student  / {student_password}")


if __name__ == "__main__":
    main()
