"""Database tables (the ERD in the report). Business state rules live here as methods, like the class diagram."""
import enum
from datetime import datetime, timezone
from decimal import Decimal
from typing import Optional

from sqlalchemy import Enum, ForeignKey, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base
from .errors import DomainError


def now() -> datetime:
    return datetime.now(timezone.utc)


class Role(str, enum.Enum):
    STUDENT = "STUDENT"
    ADMIN = "ADMIN"


class SaleStatus(str, enum.Enum):
    AVAILABLE = "AVAILABLE"
    RESERVED = "RESERVED"
    SOLD = "SOLD"
    WITHDRAWN = "WITHDRAWN"


class ItemCondition(str, enum.Enum):
    NEW = "NEW"
    LIKE_NEW = "LIKE_NEW"
    USED = "USED"
    WORN = "WORN"


class RequestStatus(str, enum.Enum):
    PENDING = "PENDING"
    ACCEPTED = "ACCEPTED"
    DECLINED = "DECLINED"
    CLOSED = "CLOSED"        # another request for the same item was accepted
    COMPLETED = "COMPLETED"


class Resolution(str, enum.Enum):
    OPEN = "OPEN"
    DISMISSED = "DISMISSED"
    HIDDEN = "HIDDEN"


class NotificationType(str, enum.Enum):
    PURCHASE_REQUEST = "PURCHASE_REQUEST"
    REQUEST_ACCEPTED = "REQUEST_ACCEPTED"
    REQUEST_DECLINED = "REQUEST_DECLINED"
    REQUEST_CLOSED = "REQUEST_CLOSED"
    SALE_COMPLETED = "SALE_COMPLETED"
    MESSAGE_RECEIVED = "MESSAGE_RECEIVED"
    REPORT_RECEIVED = "REPORT_RECEIVED"
    REPORT_REVIEWED = "REPORT_REVIEWED"


def enum_col(e):
    return Enum(e, native_enum=False, length=20)   # stored as readable text in PostgreSQL


class Account(Base):
    __tablename__ = "account"
    id: Mapped[int] = mapped_column("account_id", primary_key=True)
    university_email: Mapped[str] = mapped_column(String(255), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    display_name: Mapped[str] = mapped_column(String(100))
    email_verified: Mapped[bool] = mapped_column(default=False)
    role: Mapped[Role] = mapped_column(enum_col(Role), default=Role.STUDENT)
    verification_token: Mapped[Optional[str]] = mapped_column(String(64))

    @property
    def can_trade(self) -> bool:      # class diagram: Account.canTrade()
        return self.email_verified


class Category(Base):
    __tablename__ = "category"
    id: Mapped[int] = mapped_column("category_id", primary_key=True)
    name: Mapped[str] = mapped_column(String(80), unique=True)


class Listing(Base):
    """AVAILABLE -> RESERVED -> SOLD, or AVAILABLE -> WITHDRAWN. Illegal moves raise DomainError (HTTP 409)."""
    __tablename__ = "listing"
    id: Mapped[int] = mapped_column("listing_id", primary_key=True)
    seller_id: Mapped[int] = mapped_column(ForeignKey("account.account_id"))
    category_id: Mapped[int] = mapped_column(ForeignKey("category.category_id"))
    title: Mapped[str] = mapped_column(String(200))
    description: Mapped[Optional[str]] = mapped_column(Text)
    asking_price: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    item_condition: Mapped[ItemCondition] = mapped_column(enum_col(ItemCondition))
    sale_status: Mapped[SaleStatus] = mapped_column(enum_col(SaleStatus), default=SaleStatus.AVAILABLE)
    hidden: Mapped[bool] = mapped_column("is_hidden", default=False)   # set by an admin via Report.resolve()
    posted_at: Mapped[datetime] = mapped_column(default=now)

    seller: Mapped[Account] = relationship()
    category: Mapped[Category] = relationship()
    photos: Mapped[list["ListingPhoto"]] = relationship(
        back_populates="listing", cascade="all, delete-orphan", order_by="ListingPhoto.id")

    def add_photo(self, image_url: str) -> None:
        self.photos.append(ListingPhoto(image_url=image_url))

    def edit_details(self, title, description, price, condition, category) -> None:
        self._require(SaleStatus.AVAILABLE, "Only available listings can be edited")
        self.title, self.description, self.asking_price = title, description, price
        self.item_condition, self.category = condition, category

    def withdraw(self) -> None:
        self._require(SaleStatus.AVAILABLE, "Only available listings can be withdrawn")
        self.sale_status = SaleStatus.WITHDRAWN

    def reserve(self) -> None:
        self._require(SaleStatus.AVAILABLE, "Item unavailable")
        self.sale_status = SaleStatus.RESERVED

    def mark_sold(self) -> None:
        self._require(SaleStatus.RESERVED, "Only a reserved listing can be marked as sold")
        self.sale_status = SaleStatus.SOLD

    def _require(self, expected: SaleStatus, message: str) -> None:
        if self.sale_status != expected:
            raise DomainError(message)


class ListingPhoto(Base):
    """Only the path of the uploaded image file is stored in PostgreSQL; the file itself is in the uploads/ folder."""
    __tablename__ = "listing_photo"
    id: Mapped[int] = mapped_column("photo_id", primary_key=True)
    listing_id: Mapped[int] = mapped_column(ForeignKey("listing.listing_id"))
    image_url: Mapped[str] = mapped_column(String(300))
    listing: Mapped[Listing] = relationship(back_populates="photos")


class PurchaseRequest(Base):
    __tablename__ = "purchase_request"
    id: Mapped[int] = mapped_column("request_id", primary_key=True)
    listing_id: Mapped[int] = mapped_column(ForeignKey("listing.listing_id"))
    buyer_id: Mapped[int] = mapped_column(ForeignKey("account.account_id"))
    status: Mapped[RequestStatus] = mapped_column("request_status", enum_col(RequestStatus), default=RequestStatus.PENDING)
    requested_at: Mapped[datetime] = mapped_column(default=now)

    listing: Mapped[Listing] = relationship()
    buyer: Mapped[Account] = relationship()

    def accept(self) -> None:
        self._require(RequestStatus.PENDING, "Only pending requests can be accepted")
        self.status = RequestStatus.ACCEPTED

    def decline(self) -> None:
        self._require(RequestStatus.PENDING, "Only pending requests can be declined")
        self.status = RequestStatus.DECLINED

    def complete(self) -> None:
        self._require(RequestStatus.ACCEPTED, "Only an accepted request can be completed")
        self.status = RequestStatus.COMPLETED

    def close(self) -> None:
        if self.status == RequestStatus.PENDING:
            self.status = RequestStatus.CLOSED

    def _require(self, expected: RequestStatus, message: str) -> None:
        if self.status != expected:
            raise DomainError(message)


class Message(Base):
    __tablename__ = "message"
    id: Mapped[int] = mapped_column("message_id", primary_key=True)
    listing_id: Mapped[int] = mapped_column(ForeignKey("listing.listing_id"))
    sender_id: Mapped[int] = mapped_column(ForeignKey("account.account_id"))
    recipient_id: Mapped[int] = mapped_column(ForeignKey("account.account_id"))
    body: Mapped[str] = mapped_column(Text)
    sent_at: Mapped[datetime] = mapped_column(default=now)

    listing: Mapped[Listing] = relationship()
    sender: Mapped[Account] = relationship(foreign_keys=[sender_id])
    recipient: Mapped[Account] = relationship(foreign_keys=[recipient_id])


class Report(Base):
    __tablename__ = "report"
    id: Mapped[int] = mapped_column("report_id", primary_key=True)
    listing_id: Mapped[int] = mapped_column(ForeignKey("listing.listing_id"))
    reporter_id: Mapped[int] = mapped_column(ForeignKey("account.account_id"))
    reviewer_id: Mapped[Optional[int]] = mapped_column(ForeignKey("account.account_id"))   # empty until an admin reviews
    reason: Mapped[str] = mapped_column(Text)
    resolution: Mapped[Resolution] = mapped_column(enum_col(Resolution), default=Resolution.OPEN)

    listing: Mapped[Listing] = relationship()
    reporter: Mapped[Account] = relationship(foreign_keys=[reporter_id])
    reviewer: Mapped[Optional[Account]] = relationship(foreign_keys=[reviewer_id])

    def resolve(self, admin: Account, decision: Resolution) -> None:   # class diagram: Report.resolve(admin, decision)
        if self.resolution != Resolution.OPEN:
            raise DomainError("Report already resolved")
        if decision == Resolution.OPEN:
            raise DomainError("Choose DISMISSED or HIDDEN")
        self.reviewer, self.resolution = admin, decision
        if decision == Resolution.HIDDEN:
            self.listing.hidden = True


class Notification(Base):
    """A persisted in-app notification created by an Observer of marketplace events."""
    __tablename__ = "notification"
    id: Mapped[int] = mapped_column("notification_id", primary_key=True)
    account_id: Mapped[int] = mapped_column(ForeignKey("account.account_id"), index=True)
    event_type: Mapped[NotificationType] = mapped_column(enum_col(NotificationType))
    message: Mapped[str] = mapped_column(String(300))
    link: Mapped[str] = mapped_column(String(300))
    is_read: Mapped[bool] = mapped_column(default=False)
    created_at: Mapped[datetime] = mapped_column(default=now)

    account: Mapped[Account] = relationship()
