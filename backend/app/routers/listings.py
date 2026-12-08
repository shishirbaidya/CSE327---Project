from decimal import Decimal
from typing import Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, Response, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Account, Category, ItemCondition
from ..schemas import CategoryOut, ListingOut
from ..security import optional_user, trader, current_user
from ..services import trade_service
from ..storage import save_photos

router = APIRouter(prefix="/api", tags=["Listings (FR2, FR3)"])


@router.get("/categories", response_model=list[CategoryOut])
def categories(db: Session = Depends(get_db)):
    return db.scalars(select(Category).order_by(Category.id)).all()


@router.get("/listings", response_model=list[ListingOut])
def search(q: Optional[str] = None, categoryId: Optional[int] = None, min: Optional[Decimal] = None,
           max: Optional[Decimal] = None, condition: Optional[ItemCondition] = None, db: Session = Depends(get_db)):
    """Public: visitors can browse (FR3)."""
    return trade_service.search(db, q, categoryId, min, max, condition)


@router.get("/listings/mine", response_model=list[ListingOut])
def mine(user: Account = Depends(current_user), db: Session = Depends(get_db)):
    return trade_service.my_listings(db, user)


@router.get("/listings/{listing_id}", response_model=ListingOut)
def get_one(listing_id: int, viewer: Optional[Account] = Depends(optional_user), db: Session = Depends(get_db)):
    return trade_service.get_listing(db, listing_id, viewer)


# Creating a listing is a multipart/form-data request: normal text fields + the photo files.
@router.post("/listings", response_model=ListingOut, status_code=201)
def publish(title: str = Form(..., max_length=200), description: str = Form(""),
            asking_price: Decimal = Form(..., alias="askingPrice", ge=0, le=99999999),
            category_id: int = Form(..., alias="categoryId"),
            item_condition: ItemCondition = Form(..., alias="itemCondition"),
            photos: list[UploadFile] = File(default=[]),
            user: Account = Depends(trader), db: Session = Depends(get_db)):
    urls = save_photos(photos)                      # 1) validate and store the image files in uploads/
    if not urls:
        raise HTTPException(400, "Upload at least one photo of the item")
    return trade_service.publish_listing(db, user, title, description, asking_price, category_id, item_condition, urls)  # 2) save row + photo paths


@router.put("/listings/{listing_id}", response_model=ListingOut)
def edit(listing_id: int, title: str = Form(..., max_length=200), description: str = Form(""),
         asking_price: Decimal = Form(..., alias="askingPrice", ge=0, le=99999999),
         category_id: int = Form(..., alias="categoryId"),
         item_condition: ItemCondition = Form(..., alias="itemCondition"),
         photos: list[UploadFile] = File(default=[]),
         user: Account = Depends(trader), db: Session = Depends(get_db)):
    return trade_service.edit_listing(db, user, listing_id, title, description, asking_price, category_id,
                                      item_condition, save_photos(photos))


@router.delete("/listings/{listing_id}", status_code=204)
def withdraw(listing_id: int, user: Account = Depends(trader), db: Session = Depends(get_db)):
    trade_service.withdraw_listing(db, user, listing_id)
    return Response(status_code=204)
