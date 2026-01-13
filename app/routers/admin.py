from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app import models
from app.dependencies import get_current_admin

router = APIRouter(
    prefix="/admin",
    tags=["admin"]
)

@router.get("/users")
def get_all_users(
    db: Session = Depends(get_db),
    admin = Depends(get_current_admin)
):
    return db.query(models.User).all()
