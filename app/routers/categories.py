from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app import schemas, crud, database
from app.dependencies import get_current_user

router = APIRouter(
    prefix="/categories",
    tags=["categories"]
)

get_db = database.get_db

@router.post("/", response_model=schemas.CategoryRead)
def create_category(
    category: schemas.CategoryCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    return crud.create_category(db, category)

@router.get("/", response_model=List[schemas.CategoryRead])
def list_categories(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    return crud.get_categories(db)
