"""Class diagram: TradeService. Listings (FR2), discovery (FR3), requests (FR5) and completion (FR6).
Each function is ONE database transaction: db.commit() saves listing and request changes together."""
from decimal import Decimal
from typing import Optional

from fastapi import HTTPException
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from ..models import (Account, Category, ItemCondition, Listing, NotificationType, PurchaseRequest,
                      RequestStatus, Role, SaleStatus)
from ..observers import NotificationEvent, marketplace_events


def _not_found() -> HTTPException:
    return HTTPException(404, "Not found")


def _lock_listing(db: Session, listing_id: int) -> Listing:
    """SELECT ... FOR UPDATE: PostgreSQL makes other transactions wait on this row until we commit."""
    listing = db.scalar(select(Listing).where(Listing.id == listing_id).with_for_update())
    if listing is None:
        raise _not_found()
    return listing


def _owned_listing(db: Session, user: Account, listing_id: int) -> Listing:
    listing = _lock_listing(db, listing_id)
    if listing.seller_id != user.id:
        raise HTTPException(403, "Only the owner can change this listing")
    return listing


def _close_pending(db: Session, listing: Listing) -> None:
    for r in db.scalars(select(PurchaseRequest).where(
            PurchaseRequest.listing_id == listing.id, PurchaseRequest.status == RequestStatus.PENDING)):
        r.close()
        marketplace_events.notify(db, NotificationEvent(
            account_id=r.buyer_id,
            event_type=NotificationType.REQUEST_CLOSED,
            message=f'Your request for "{listing.title}" was closed because the item is no longer available.',
            link=f"/listing/{listing.id}",
        ))


# ---------------- FR2 Listings ----------------
def publish_listing(db: Session, seller: Account, title: str, description: str, price: Decimal,
                    category_id: int, condition: ItemCondition, image_urls: list[str]) -> Listing:
    listing = Listing(seller=seller, sale_status=SaleStatus.AVAILABLE, hidden=False)
    _apply(db, listing, title, description, price, category_id, condition, image_urls)
    db.add(listing)
    db.commit()
    return listing


def edit_listing(db: Session, user: Account, listing_id: int, title: str, description: str, price: Decimal,
                 category_id: int, condition: ItemCondition, new_image_urls: list[str]) -> Listing:
    listing = _owned_listing(db, user, listing_id)
    _apply(db, listing, title, description, price, category_id, condition, new_image_urls)
    db.commit()
    return listing


def withdraw_listing(db: Session, user: Account, listing_id: int) -> None:
    listing = _owned_listing(db, user, listing_id)
    listing.withdraw()
    _close_pending(db, listing)
    db.commit()


def my_listings(db: Session, user: Account) -> list[Listing]:
    return list(db.scalars(select(Listing).where(Listing.seller_id == user.id).order_by(Listing.posted_at.desc())))


def _apply(db, listing, title, description, price, category_id, condition, image_urls) -> None:
    category = db.get(Category, category_id)
    if category is None:
        raise HTTPException(400, "Unknown category")
    listing.edit_details(title.strip(), description.strip(), price, condition, category)
    for url in image_urls:
        listing.add_photo(url)


# ---------------- FR3 Discovery ----------------
def search(db: Session, q: Optional[str], category_id: Optional[int], min_price: Optional[Decimal],
           max_price: Optional[Decimal], condition: Optional[ItemCondition]) -> list[Listing]:
    stmt = select(Listing).where(Listing.sale_status == SaleStatus.AVAILABLE, Listing.hidden.is_(False))
    if q:
        stmt = stmt.where(or_(Listing.title.ilike(f"%{q.strip()}%"), Listing.description.ilike(f"%{q.strip()}%")))
    if category_id:
        stmt = stmt.where(Listing.category_id == category_id)
    if min_price is not None:
        stmt = stmt.where(Listing.asking_price >= min_price)
    if max_price is not None:
        stmt = stmt.where(Listing.asking_price <= max_price)
    if condition:
        stmt = stmt.where(Listing.item_condition == condition)
    return list(db.scalars(stmt.order_by(Listing.posted_at.desc())))


def get_listing(db: Session, listing_id: int, viewer: Optional[Account]) -> Listing:
    """Hidden listings are only visible to their owner and to administrators."""
    listing = db.get(Listing, listing_id)
    if listing is None:
        raise _not_found()
    privileged = viewer is not None and (viewer.role == Role.ADMIN or viewer.id == listing.seller_id)
    if listing.hidden and not privileged:
        raise _not_found()
    return listing


# ---------------- FR5 Requests ----------------
def submit_request(db: Session, buyer: Account, listing_id: int) -> PurchaseRequest:
    """Sequence diagram 'Request an item': lock listing, check available, save PENDING request, commit."""
    listing = _lock_listing(db, listing_id)
    if listing.hidden or listing.sale_status != SaleStatus.AVAILABLE:
        raise HTTPException(409, "Item unavailable")
    if listing.seller_id == buyer.id:
        raise HTTPException(400, "You cannot request your own item")
    if db.scalar(select(PurchaseRequest).where(PurchaseRequest.listing_id == listing_id,
                                               PurchaseRequest.buyer_id == buyer.id,
                                               PurchaseRequest.status == RequestStatus.PENDING)):
        raise HTTPException(409, "You already have a pending request for this item")
    request = PurchaseRequest(listing=listing, buyer=buyer, status=RequestStatus.PENDING)
    db.add(request)
    marketplace_events.notify(db, NotificationEvent(
        account_id=listing.seller_id,
        event_type=NotificationType.PURCHASE_REQUEST,
        message=f'New purchase request for "{listing.title}".',
        link=f"/listing/{listing.id}",
    ))
    db.commit()
    return request


def my_requests(db: Session, buyer: Account) -> list[PurchaseRequest]:
    return list(db.scalars(select(PurchaseRequest).where(PurchaseRequest.buyer_id == buyer.id)
                           .order_by(PurchaseRequest.requested_at.desc())))


def incoming_requests(db: Session, owner: Account, listing_id: int) -> list[PurchaseRequest]:
    listing = db.get(Listing, listing_id)
    if listing is None:
        raise _not_found()
    if listing.seller_id != owner.id:
        raise HTTPException(403, "Only the seller can see requests")
    return list(db.scalars(select(PurchaseRequest).where(PurchaseRequest.listing_id == listing_id)
                           .order_by(PurchaseRequest.requested_at.desc())))


def _request_for_seller(db: Session, seller: Account, request_id: int) -> PurchaseRequest:
    """Lock the listing FIRST, then read the request, so we never act on a stale status."""
    listing_id = db.scalar(select(PurchaseRequest.listing_id).where(PurchaseRequest.id == request_id))
    if listing_id is None:
        raise _not_found()
    listing = _lock_listing(db, listing_id)
    if listing.seller_id != seller.id:
        raise HTTPException(403, "Only the seller can decide on requests")
    return db.get(PurchaseRequest, request_id)


def decline_request(db: Session, seller: Account, request_id: int) -> PurchaseRequest:
    request = _request_for_seller(db, seller, request_id)
    request.decline()
    marketplace_events.notify(db, NotificationEvent(
        account_id=request.buyer_id,
        event_type=NotificationType.REQUEST_DECLINED,
        message=f'Your request for "{request.listing.title}" was declined.',
        link=f"/listing/{request.listing_id}",
    ))
    db.commit()
    return request


def accept_request(db: Session, seller: Account, request_id: int) -> PurchaseRequest:
    """Reserves the item and closes competing requests. The row lock makes two simultaneous approvals run one
    after the other; the second sees RESERVED and fails (HTTP 409): at most one accepted request per item."""
    request = _request_for_seller(db, seller, request_id)
    request.listing.reserve()
    request.accept()
    db.flush()
    _close_pending(db, request.listing)
    marketplace_events.notify(db, NotificationEvent(
        account_id=request.buyer_id,
        event_type=NotificationType.REQUEST_ACCEPTED,
        message=f'Your request for "{request.listing.title}" was accepted.',
        link=f"/listing/{request.listing_id}",
    ))
    db.commit()
    return request


# ---------------- FR6 Completion ----------------
def complete_sale(db: Session, seller: Account, request_id: int) -> PurchaseRequest:
    request = _request_for_seller(db, seller, request_id)
    request.complete()
    request.listing.mark_sold()
    marketplace_events.notify(db, NotificationEvent(
        account_id=request.buyer_id,
        event_type=NotificationType.SALE_COMPLETED,
        message=f'The sale of "{request.listing.title}" was marked complete.',
        link=f"/listing/{request.listing_id}",
    ))
    db.commit()
    return request
