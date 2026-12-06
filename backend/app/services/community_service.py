"""FR4 Messaging and FR7 Moderation."""
from fastapi import HTTPException
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from ..models import Account, Listing, Message, Report, Resolution


def send_message(db: Session, sender: Account, listing_id: int, recipient_id: int, body: str) -> Message:
    """A message is always between the listing's seller and exactly one other student."""
    listing, recipient = db.get(Listing, listing_id), db.get(Account, recipient_id)
    if listing is None or recipient is None:
        raise HTTPException(404, "Not found")
    if (listing.seller_id == sender.id) == (listing.seller_id == recipient.id):
        raise HTTPException(400, "Messages are between the seller and one buyer")
    message = Message(listing=listing, sender=sender, recipient=recipient, body=body.strip())
    db.add(message)
    db.commit()
    return message


def inbox(db: Session, user: Account) -> list[Message]:
    """Privacy rule: only messages where the user is sender or recipient are ever returned."""
    return list(db.scalars(select(Message).where(or_(Message.sender_id == user.id, Message.recipient_id == user.id))
                           .order_by(Message.sent_at)))


def report_listing(db: Session, reporter: Account, listing_id: int, reason: str) -> Report:
    listing = db.get(Listing, listing_id)
    if listing is None:
        raise HTTPException(404, "Not found")
    report = Report(listing=listing, reporter=reporter, reason=reason.strip(), resolution=Resolution.OPEN)
    db.add(report)
    db.commit()
    return report


def open_reports(db: Session) -> list[Report]:
    return list(db.scalars(select(Report).where(Report.resolution == Resolution.OPEN).order_by(Report.id)))


def resolve_report(db: Session, admin: Account, report_id: int, decision: Resolution) -> Report:
    report = db.get(Report, report_id)
    if report is None:
        raise HTTPException(404, "Not found")
    report.resolve(admin, decision)
    db.commit()
    return report
