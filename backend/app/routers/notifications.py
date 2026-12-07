from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Account, Notification
from ..schemas import NotificationOut
from ..security import current_user

router = APIRouter(prefix="/api/notifications", tags=["Notifications"])


@router.get("", response_model=list[NotificationOut])
def mine(user: Account = Depends(current_user), db: Session = Depends(get_db)):
    return list(db.scalars(
        select(Notification)
        .where(Notification.account_id == user.id)
        .order_by(Notification.created_at.desc(), Notification.id.desc())
    ))


@router.post("/{notification_id}/read", response_model=NotificationOut)
def mark_read(notification_id: int, user: Account = Depends(current_user), db: Session = Depends(get_db)):
    notification = db.scalar(select(Notification).where(
        Notification.id == notification_id,
        Notification.account_id == user.id,
    ))
    if notification is None:
        raise HTTPException(404, "Not found")
    notification.is_read = True
    db.commit()
    return notification
