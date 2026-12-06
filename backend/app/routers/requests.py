from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Account
from ..schemas import RequestOut
from ..security import current_user, trader
from ..services import trade_service

router = APIRouter(prefix="/api", tags=["Requests and completion (FR5, FR6)"])


@router.post("/listings/{listing_id}/requests", response_model=RequestOut, status_code=201)
def submit(listing_id: int, user: Account = Depends(trader), db: Session = Depends(get_db)):
    return trade_service.submit_request(db, user, listing_id)


@router.get("/listings/{listing_id}/requests", response_model=list[RequestOut])
def for_listing(listing_id: int, user: Account = Depends(current_user), db: Session = Depends(get_db)):
    return trade_service.incoming_requests(db, user, listing_id)


@router.get("/requests/mine", response_model=list[RequestOut])
def mine(user: Account = Depends(current_user), db: Session = Depends(get_db)):
    return trade_service.my_requests(db, user)


@router.post("/requests/{request_id}/accept", response_model=RequestOut)
def accept(request_id: int, user: Account = Depends(trader), db: Session = Depends(get_db)):
    return trade_service.accept_request(db, user, request_id)


@router.post("/requests/{request_id}/decline", response_model=RequestOut)
def decline(request_id: int, user: Account = Depends(trader), db: Session = Depends(get_db)):
    return trade_service.decline_request(db, user, request_id)


@router.post("/requests/{request_id}/complete", response_model=RequestOut)
def complete(request_id: int, user: Account = Depends(trader), db: Session = Depends(get_db)):
    return trade_service.complete_sale(db, user, request_id)
