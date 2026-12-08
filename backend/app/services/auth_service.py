"""FR1 Accounts: register and log in. Email verification will be added separately."""

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..config import settings
from ..models import Account, Role
from ..security import create_token, hash_password, verify_password


def create_account(db: Session, email: str, password: str, display_name: str,
                   role: Role = Role.STUDENT, verified: bool = True) -> Account:
    email = email.strip().lower()
    if not email.endswith("@" + settings.email_domain):
        raise HTTPException(400, f"Use your @{settings.email_domain} university email")
    if db.scalar(select(Account).where(Account.university_email == email)):
        raise HTTPException(409, "This email is already registered")
    account = Account(university_email=email, password_hash=hash_password(password), display_name=display_name.strip(),
                      role=role, email_verified=verified, verification_token=None)
    db.add(account)
    db.commit()
    return account


def login(db: Session, email: str, password: str) -> tuple[str, Account]:
    account = db.scalar(select(Account).where(Account.university_email == email.strip().lower()))
    if account is None or not verify_password(password, account.password_hash):
        raise HTTPException(401, "Wrong email or password")
    return create_token(account.id), account


def rename(db: Session, account: Account, display_name: str) -> Account:
    account.display_name = display_name.strip()
    db.commit()
    return account
