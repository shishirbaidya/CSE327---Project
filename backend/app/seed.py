"""Demo data from the report: categories, two students and one administrator (only if the database is empty)."""
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import Account, Category, ItemCondition, Role
from .services import auth_service, trade_service


def seed_if_empty(db: Session) -> None:
    if db.scalar(select(Account).limit(1)):
        return
    cats = [Category(name=n) for n in ("Books", "Electronics", "Calculators", "Academic Supplies")]
    db.add_all(cats)
    db.commit()
    auth_service.create_account(db, "admin@northsouth.edu", "admin123", "Admin", Role.ADMIN, verified=True)
    alice = auth_service.create_account(db, "alice@northsouth.edu", "alice123", "Alice", verified=True)
    auth_service.create_account(db, "bob@northsouth.edu", "bob123", "Bob", verified=True)
    trade_service.publish_listing(db, alice, "Casio fx-991EX Scientific Calculator",
                                  "Light wear on the cover; keypad and display work perfectly.",
                                  Decimal("1800"), cats[2].id, ItemCondition.USED, [])
    trade_service.publish_listing(db, alice, "Software Engineering, 10th Edition (Sommerville)",
                                  "Some highlighting in chapters 1-8. No torn pages.",
                                  Decimal("900"), cats[0].id, ItemCondition.LIKE_NEW, [])
