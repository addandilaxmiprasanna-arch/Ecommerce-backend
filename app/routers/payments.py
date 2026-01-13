from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app import crud, database, models, schemas
from app.dependencies import get_current_user

router = APIRouter(
    prefix="/payments",
    tags=["payments"]
)

get_db = database.get_db


@router.post("/{order_id}", response_model=schemas.PaymentRead)
def make_payment(
    order_id: int,
    success: bool = True,   # simulate payment gateway
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    order = db.query(models.Order).filter_by(id=order_id).first()

    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    if order.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not your order")

    if order.status != "placed":
        raise HTTPException(
            status_code=400,
            detail=f"Order already {order.status}"
        )

    # 🔁 update order + stock
    crud.confirm_payment(db, order, success)

    payment = models.Payment(
        order_id=order.id,
        amount=order.total_amount,
        status="SUCCESS" if success else "FAILED"
    )
    db.add(payment)
    db.commit()
    db.refresh(payment)

    return payment
