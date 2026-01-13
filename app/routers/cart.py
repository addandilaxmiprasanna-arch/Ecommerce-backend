from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app import crud, schemas, database, models
from app.dependencies import get_current_user

router = APIRouter(
    prefix="/cart",
    tags=["cart"]
)

get_db = database.get_db


# ➕ Add to cart
@router.post("/", response_model=schemas.CartItemRead)
def add_item(
    item: schemas.CartItemCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    product = crud.get_product(db, item.product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    cart_item = crud.add_to_cart(
        db, current_user.id, item.product_id, item.quantity
    )

    return {
        "id": cart_item.id,
        "product_id": product.id,
        "quantity": cart_item.quantity,
        "product_name": product.name,
        "product_price": product.price
    }


# 👀 View cart
@router.get("/", response_model=list[schemas.CartItemRead])
def view_cart(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    items = crud.get_cart_items(db, current_user.id)
    result = []

    for item in items:
        result.append({
            "id": item.id,
            "product_id": item.product.id,
            "quantity": item.quantity,
            "product_name": item.product.name,
            "product_price": item.product.price
        })

    return result


# ✏ Update quantity
@router.put("/{item_id}")
def update_item(
    item_id: int,
    data: schemas.CartItemUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    cart_item = db.query(models.CartItem).filter_by(id=item_id).first()

    if not cart_item or cart_item.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Cart item not found")

    return crud.update_cart_item(db, cart_item, data.quantity)


# ❌ Remove from cart
@router.delete("/{item_id}")
def remove_item(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    cart_item = db.query(models.CartItem).filter_by(id=item_id).first()

    if not cart_item or cart_item.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Cart item not found")

    crud.delete_cart_item(db, cart_item)
    return {"detail": "Item removed from cart"}
