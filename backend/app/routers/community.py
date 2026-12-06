from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Account
from ..schemas import MessageIn, MessageOut, ReportIn, ReportOut
from ..security import current_user, trader
from ..services import community_service

router = APIRouter(prefix="/api", tags=["Messaging and reporting (FR4, FR7)"])


@router.get("/messages", response_model=list[MessageOut])
def inbox(user: Account = Depends(current_user), db: Session = Depends(get_db)):
    return community_service.inbox(db, user)


@router.post("/listings/{listing_id}/messages", response_model=MessageOut, status_code=201)
def send(listing_id: int, body: MessageIn, user: Account = Depends(trader), db: Session = Depends(get_db)):
    return community_service.send_message(db, user, listing_id, body.recipient_id, body.body)


@router.post("/listings/{listing_id}/report", response_model=ReportOut, status_code=201)
def report(listing_id: int, body: ReportIn, user: Account = Depends(trader), db: Session = Depends(get_db)):
    return community_service.report_listing(db, user, listing_id, body.reason)
