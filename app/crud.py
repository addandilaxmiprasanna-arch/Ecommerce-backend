from sqlalchemy.orm import Session
from . import models, schemas
from sqlalchemy import or_
from app.utils import hash_password

# PRODUCT CRUD
def create_product(db: Session, product: schemas.ProductCreate,user_id: int):
    db_product = models.Product(
        name=product.name,
        description=product.description,
        price=product.price,
        stock=product.stock,
        owner_id=user_id,
        category_id= product.category_id
        )
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product


def get_products(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Product).offset(skip).limit(limit).all()


def get_product(db: Session, product_id: int):
    return db.query(models.Product).filter(models.Product.id == product_id).first()


# USER CRUD
def create_user(db: Session, user: schemas.UserCreate):
    hashed_pw = hash_password(user.password)
    db_user = models.User(
        username=user.username,
        email=user.email,
        hashed_password=hashed_pw
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def get_user_by_username(db: Session, username: str):
    return db.query(models.User).filter(models.User.username == username).first()


def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()

def update_product(
    db: Session,
    db_product: models.Product,
    product: schemas.ProductUpdate
):
    if product.name is not None:
        db_product.name = product.name
    if product.description is not None:
        db_product.description = product.description
    if product.price is not None:
        db_product.price = product.price
    if product.stock is not None:
        db_product.stock = product.stock

    db.commit()
    db.refresh(db_product)
    return db_product

# PRODUCT SEARCH
def search_products(
    db: Session,
    query: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    in_stock: bool | None = None,
    sort_by: str = "id",
    order: str = "asc",
    skip: int = 0,
    limit: int = 10
):
    q = db.query(models.Product)

    # 🔍 Search by name
    if query:
        q = q.filter(
            or_(
                models.Product.name.ilike(f"%{query}%"),
                models.Product.description.ilike(f"%{query}%")
            )
        )


    # 💰 Price filters
    if min_price is not None:
        q = q.filter(models.Product.price >= min_price)

    if max_price is not None:
        q = q.filter(models.Product.price <= max_price)

    # 📦 Stock filter
    if in_stock:
        q = q.filter(models.Product.stock > 0)

    # ↕ Sorting
    sort_column = getattr(models.Product, sort_by, models.Product.id)
    if order == "desc":
        sort_column = sort_column.desc()
    else:
        sort_column = sort_column.asc()

    q = q.order_by(sort_column)

    # 📄 Pagination
    return q.offset(skip).limit(limit).all()

# CATEGORY CRUD
def create_category(db: Session, category: schemas.CategoryCreate):
    db_category = models.Category(name=category.name)
    db.add(db_category)
    db.commit()
    db.refresh(db_category)
    return db_category

def get_categories(db: Session):
    return db.query(models.Category).all()

# CART CRUD
def add_to_cart(db: Session, user_id: int, product_id: int, quantity: int):
    # Check if product already in cart
    cart_item = (
        db.query(models.CartItem)
        .filter(
            models.CartItem.user_id == user_id,
            models.CartItem.product_id == product_id
        )
        .first()
    )

    if cart_item:
        cart_item.quantity += quantity
    else:
        cart_item = models.CartItem(
            user_id=user_id,
            product_id=product_id,
            quantity=quantity
        )
        db.add(cart_item)

    db.commit()
    db.refresh(cart_item)
    return cart_item


def get_cart_items(db: Session, user_id: int):
    return (
        db.query(models.CartItem)
        .filter(models.CartItem.user_id == user_id)
        .all()
    )


def update_cart_item(db: Session, cart_item: models.CartItem, quantity: int):
    cart_item.quantity = quantity
    db.commit()
    db.refresh(cart_item)
    return cart_item


def delete_cart_item(db: Session, cart_item: models.CartItem):
    db.delete(cart_item)
    db.commit()

# ORDER CRUD
def create_order(db: Session, user_id: int):
    cart_items = (
        db.query(models.CartItem)
        .filter(models.CartItem.user_id == user_id)
        .all()
    )

    if not cart_items:
        return None

    # 🔐 STOCK CHECK
    for item in cart_items:
        if item.product.stock < item.quantity:
            raise ValueError(
                f"Not enough stock for product '{item.product.name}'"
            )

    total = sum(item.quantity * item.product.price for item in cart_items)

    order = models.Order(
        user_id=user_id,
        total_amount=total,
        status="PLACED"
    )
    db.add(order)
    db.commit()
    db.refresh(order)

    for item in cart_items:
        order_item = models.OrderItem(
            order_id=order.id,
            product_id=item.product_id,
            quantity=item.quantity,
            price=item.product.price
        )
        db.add(order_item)

    # Clear cart
    for item in cart_items:
        db.delete(item)

    db.commit()
    return order


def get_user_orders(db: Session, user_id: int):
    return db.query(models.Order).filter(models.Order.user_id == user_id).all()

# PAYMENT / CHECKOUT (D STEP)

def confirm_payment(
    db: Session,
    order: models.Order,
    success: bool
):
    """
    Handles payment result:
    - If success → mark order PAID + reduce stock
    - If failed → mark order FAILED
    """

    if success:
        order.status = "PAID"

        # 🔻 Reduce stock
        for item in order.items:
            product = (
                db.query(models.Product)
                .filter(models.Product.id == item.product_id)
                .first()
            )
            if product:
                product.stock -= item.quantity

    else:
        order.status = "FAILED"

    db.commit()
    db.refresh(order)
    return order




