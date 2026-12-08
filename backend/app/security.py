"""Password hashing, login tokens (JWT) and the permission checks used by every protected endpoint."""
from datetime import datetime, timedelta, timezone
from typing import Optional

import bcrypt
import jwt
from fastapi import Depends, Header, HTTPException
from sqlalchemy.orm import Session

from .config import settings
from .database import get_db
from .models import Account, Role


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, password_hash: str) -> bool:
    return bcrypt.checkpw(password.encode(), password_hash.encode())


def create_token(account_id: int) -> str:
    payload = {"sub": str(account_id), "exp": datetime.now(timezone.utc) + timedelta(hours=12)}
    return jwt.encode(payload, settings.secret_key, algorithm="HS256")


# ---- FastAPI dependencies: each endpoint states the permission it needs in its signature ----
def optional_user(authorization: Optional[str] = Header(default=None), db: Session = Depends(get_db)) -> Optional[Account]:
    """Visitor -> None. Signed-in student -> Account. The browser sends 'Authorization: Bearer <token>'."""
    if not authorization or not authorization.startswith("Bearer "):
        return None
    try:
        data = jwt.decode(authorization[7:], settings.secret_key, algorithms=["HS256"])
    except jwt.PyJWTError:
        return None
    return db.get(Account, int(data["sub"]))


def current_user(user: Optional[Account] = Depends(optional_user)) -> Account:
    if user is None:
        raise HTTPException(401, "Please sign in")
    return user


def trader(user: Account = Depends(current_user)) -> Account:
    if not user.can_trade:
        raise HTTPException(403, "Verify your university email before trading")
    return user


def admin(user: Account = Depends(current_user)) -> Account:
    if user.role != Role.ADMIN:
        raise HTTPException(403, "Administrators only")
    return user
