"""Initial marketplace categories and local demo accounts; never adds sample listings."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import Account, Category, Role
from .services import auth_service


def seed_if_empty(db: Session) -> None:
    if not db.scalar(select(Category).limit(1)):
        db.add_all(Category(name=n) for n in ("Books", "Electronics", "Calculators", "Academic Supplies"))
        db.commit()

    if not db.scalar(select(Account).limit(1)):
        auth_service.create_account(db, "admin@northsouth.edu", "admin123", "Admin", Role.ADMIN, verified=True)
        auth_service.create_account(db, "alice@northsouth.edu", "alice123", "Alice", verified=True)
        auth_service.create_account(db, "bob@northsouth.edu", "bob123", "Bob", verified=True)
