from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Account
from ..schemas import LoginIn, NameIn, RegisterIn
from ..security import current_user
from ..services import auth_service

router = APIRouter(prefix="/api/auth", tags=["Accounts (FR1)"])


def profile(a: Account) -> dict:
    return {"id": a.id, "displayName": a.display_name, "email": a.university_email, "role": a.role.value, "canTrade": a.can_trade}


@router.post("/register", status_code=201)
def register(body: RegisterIn, db: Session = Depends(get_db)):
    auth_service.create_account(db, body.email, body.password, body.display_name, verified=True)
    return {"message": "Account created. You can now sign in."}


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
