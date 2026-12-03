
from getpass import getpass

from sqlalchemy import select

import app.models

from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models.user import User
from app.models.enums import UserRole


def seed_users():

    accounts = [
        {
            "email": "admin@smartclinic.com",
            "role": UserRole.ADMIN,
        },
        {
            "email": "doctor@smartclinic.com",
            "role": UserRole.DOCTOR,
        },
    ]

    with SessionLocal() as db:

        try:
            for account in accounts:

                existing_user = db.scalar(
                    select(User).where(
                        User.email == account["email"]
                    )
                )

                if existing_user:
                    print(
                        f"User already exists: {account['email']}"
                    )
                    continue

                password = getpass(
                    f"Password for {account['email']}: "
                )

                user = User(
                    email=account["email"],
                    hashed_password=hash_password(password),
                    role=account["role"],
                    is_active=True,
                )

                db.add(user)

                print(f"Prepared user: {account['email']}")

            db.commit()
            print("Seed completed successfully")

        except Exception:
            db.rollback()
            raise


if __name__ == "__main__":
    seed_users()
