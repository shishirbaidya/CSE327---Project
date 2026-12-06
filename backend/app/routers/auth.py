from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Account
from ..schemas import LoginIn, NameIn, RegisterIn, VerifyIn
from ..security import current_user
from ..services import auth_service

router = APIRouter(prefix="/api/auth", tags=["Accounts (FR1)"])


def profile(a: Account) -> dict:
    return {"id": a.id, "displayName": a.display_name, "email": a.university_email, "role": a.role.value, "canTrade": a.can_trade}


@router.post("/register", status_code=201)
def register(body: RegisterIn, db: Session = Depends(get_db)):
    account = auth_service.create_account(db, body.email, body.password, body.display_name)
    # DEMO MODE: a real system would email this code. We return it so the UI can simulate the email.
    print(f"Verification code for {body.email}: {account.verification_token}")
    return {"message": "Account created. Verify your email to start trading.", "verificationToken": account.verification_token}


@router.post("/verify")
def verify(body: VerifyIn, db: Session = Depends(get_db)):
    auth_service.verify_email(db, body.token)
    return {"message": "Email verified. You can now buy and sell."}


@router.post("/login")
def login(body: LoginIn, db: Session = Depends(get_db)):
    token, account = auth_service.login(db, body.email, body.password)
    return {"token": token, "user": profile(account)}


@router.get("/me")
def me(user: Account = Depends(current_user)):
    return profile(user)


@router.put("/me")
def rename(body: NameIn, user: Account = Depends(current_user), db: Session = Depends(get_db)):
    return profile(auth_service.rename(db, user, body.display_name))
