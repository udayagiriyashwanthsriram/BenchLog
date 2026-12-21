
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import Asset
from backend.schemas import AssetCreate, AssetRead


router = APIRouter(
    prefix="/assets",
    tags=["Assets"]
)


# Register a new asset
@router.post(
    "/",
    response_model=AssetRead,
    status_code=status.HTTP_201_CREATED
)
def create_asset(
    asset_data: AssetCreate,
    db: Session = Depends(get_db)
):
    asset = Asset(**asset_data.model_dump())

    db.add(asset)

    try:
        db.commit()
        db.refresh(asset)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An asset with this asset code already exists."
        )

    return asset


# Retrieve all registered assets
@router.get("/", response_model=list[AssetRead])
def get_assets(db: Session = Depends(get_db)):
    statement = select(Asset).order_by(Asset.id)

    return db.scalars(statement).all()


# Retrieve one asset using its ID
@router.get("/{asset_id}", response_model=AssetRead)
def get_asset(
    asset_id: int,
    db: Session = Depends(get_db)
):
    asset = db.get(Asset, asset_id)

    if asset is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Asset not found."
        )

    return asset
