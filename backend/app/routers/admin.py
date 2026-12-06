from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Account
from ..schemas import DecisionIn, ReportOut
from ..security import admin
from ..services import community_service

router = APIRouter(prefix="/api/admin", tags=["Administrator (FR7)"])


@router.get("/reports", response_model=list[ReportOut])
def open_reports(_: Account = Depends(admin), db: Session = Depends(get_db)):
    return community_service.open_reports(db)


@router.post("/reports/{report_id}/resolve", response_model=ReportOut)
def resolve(report_id: int, body: DecisionIn, user: Account = Depends(admin), db: Session = Depends(get_db)):
    return community_service.resolve_report(db, user, report_id, body.decision)
