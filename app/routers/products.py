# app/routers/products.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app import crud, schemas, database,models
from app.dependencies import get_current_user

router = APIRouter(
    prefix="/products",
    tags=["products"]
)

get_db = database.get_db

@router.get("/search", response_model=List[schemas.ProductRead])
def search_products(
    query: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    in_stock: bool | None = False,
    sort_by: str = "id",      # id | price | name | stock
    order: str = "asc",       # asc | desc
    skip: int = 0,
    limit: int = 10,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    return crud.search_products(
        db=db,
        query=query,
        min_price=min_price,
        max_price=max_price,
        in_stock=in_stock,
        sort_by=sort_by,
        order=order,
        skip=skip,
        limit=limit
    )

# Create product
@router.post("/", response_model=schemas.ProductRead)
def create_product(
    product: schemas.ProductCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    return crud.create_product(db, product,current_user.id)

# Get all products
@router.get("/", response_model=List[schemas.ProductRead])
def read_products(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    return crud.get_products(db, skip=skip, limit=limit)

# Get product by ID
@router.get("/{product_id}", response_model=schemas.ProductRead)
def read_product(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    db_product = crud.get_product(db, product_id)
    if db_product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return db_product

# Delete product
@router.delete("/{product_id}")
def delete_product(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    db_product = crud.get_product(db, product_id)
    if db_product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    if db_product.owner_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="Not allowed to delete this product"
        )
    db.delete(db_product)
    db.commit()
    return {"detail": "Product deleted successfully"}



@router.put("/{product_id}", response_model=schemas.ProductRead)
def update_product(
    product_id: int,
    product: schemas.ProductUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    db_product = crud.get_product(db, product_id)

    if not db_product:
        raise HTTPException(status_code=404, detail="Product not found")

    # 🔐 OWNER CHECK (THIS IS CORRECT NOW)
    if db_product.owner_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="Not authorized to update this product"
        )

    return crud.update_product(db, db_product, product)

