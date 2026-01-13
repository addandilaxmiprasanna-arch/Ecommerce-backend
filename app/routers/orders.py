from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app import crud, database, models, schemas
from app.dependencies import get_current_user

router = APIRouter(
    prefix="/orders",
    tags=["orders"]
)

get_db = database.get_db


# 🧾 Checkout
@router.post("/checkout", response_model=schemas.OrderRead)
def checkout(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    try:
        order = crud.create_order(db, current_user.id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    if not order:
        raise HTTPException(status_code=400, detail="Cart is empty")

    return order



# 📜 My orders
@router.get("/", response_model=list[schemas.OrderRead])
def my_orders(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    return crud.get_user_orders(db, current_user.id)
