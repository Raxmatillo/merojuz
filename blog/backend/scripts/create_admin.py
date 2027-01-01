"""Create the first Blog administrator interactively.

Run from blog/backend after setting DATABASE_URL:
    python -m scripts.create_admin
"""
import getpass

from sqlalchemy import select

from app.db import get_engine
from app.models import AdminUser
from app.security import hash_password
from sqlalchemy.orm import Session


def main() -> None:
    email = input("Admin email: ").strip().lower()
    display_name = input("Display name: ").strip()
    password = getpass.getpass("Password (min. 12 characters): ")
    confirmation = getpass.getpass("Confirm password: ")
    if len(password) < 12 or password != confirmation:
        raise SystemExit("Password must be at least 12 characters and both entries must match.")
    if not email or not display_name:
        raise SystemExit("Email and display name are required.")

    with Session(get_engine()) as db:
        if db.scalar(select(AdminUser.id).where(AdminUser.email == email)):
            raise SystemExit("An admin with this email already exists.")
        db.add(AdminUser(email=email, display_name=display_name, password_hash=hash_password(password)))
        db.commit()
    print("Blog admin created.")


if __name__ == "__main__":
    main()
