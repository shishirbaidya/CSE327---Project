"""Pydantic models = the JSON the React app sends and receives. Python snake_case <-> JSON camelCase."""
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel

from .models import ItemCondition, NotificationType, RequestStatus, Resolution, Role, SaleStatus


class Camel(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True, from_attributes=True)


# ---- requests ----
class RegisterIn(Camel):
    email: str
    password: str = Field(min_length=6, max_length=72)
    display_name: str = Field(min_length=1, max_length=100)

class LoginIn(Camel):
    email: str
    password: str

class VerifyIn(Camel):
    token: str

class NameIn(Camel):
    display_name: str = Field(min_length=1, max_length=100)

class MessageIn(Camel):
    recipient_id: int
    body: str = Field(min_length=1, max_length=2000)

class ReportIn(Camel):
    reason: str = Field(min_length=1, max_length=1000)

class DecisionIn(Camel):
    decision: Resolution


# ---- responses ----
class AccountOut(Camel):
    id: int
    display_name: str

class CategoryOut(Camel):
    id: int
    name: str

class PhotoOut(Camel):
    id: int
    image_url: str          # e.g. "/uploads/3f9c...jpg"

class ListingOut(Camel):
    id: int
    seller: AccountOut
    category: CategoryOut
    title: str
    description: str | None
    asking_price: float
    item_condition: ItemCondition
    sale_status: SaleStatus
    hidden: bool
    posted_at: datetime
    photos: list[PhotoOut]

class RequestOut(Camel):
    id: int
    listing: ListingOut
    buyer: AccountOut
    status: RequestStatus
    requested_at: datetime

class MessageOut(Camel):
    id: int
    listing: ListingOut
    sender: AccountOut
    recipient: AccountOut
    body: str
    sent_at: datetime

class ReportOut(Camel):
    id: int
    listing: ListingOut
    reporter: AccountOut
    reason: str
    resolution: Resolution

class NotificationOut(Camel):
    id: int
    event_type: NotificationType
    message: str
    link: str
    is_read: bool
    created_at: datetime
