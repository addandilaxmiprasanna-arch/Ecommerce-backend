from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime

# -------------------------
# PRODUCT SCHEMAS
# -------------------------
class ProductCreate(BaseModel):
    name: str
    description: Optional[str] = None
    price: float
    stock: Optional[int] = 0
    category_id: int


class ProductUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    stock: Optional[int] = None  


class ProductRead(BaseModel):
    id: int
    name: str
    description: Optional[str]
    price: float
    stock: int
    category_id: Optional[int]

    model_config = {
        "from_attributes": True
    }


# -------------------------
# USER SCHEMAS
# -------------------------
class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str


class UserRead(BaseModel):
    id: int
    username: str
    email: EmailStr
    is_active: bool

    model_config = {
        "from_attributes": True
    }


class UserLogin(BaseModel):
    username: str
    password: str


# -------------------------
# CATEGORY SCHEMAS
# -------------------------
class CategoryCreate(BaseModel):
    name: str


class CategoryRead(BaseModel):
    id: int
    name: str

    model_config = {
        "from_attributes": True
    }


# -------------------------
# CART SCHEMAS
# -------------------------
class CartItemCreate(BaseModel):
    product_id: int
    quantity: int = 1


class CartItemUpdate(BaseModel):
    quantity: int


class CartItemRead(BaseModel):
    id: int
    product_id: int
    quantity: int
    product_name: str
    product_price: float

    model_config = {
        "from_attributes": True
    }


# -------------------------
# ORDER SCHEMAS
# -------------------------
class OrderItemRead(BaseModel):
    product_id: int
    quantity: int
    price: float

    model_config = {
        "from_attributes": True
    }


class OrderRead(BaseModel):
    id: int
    total_amount: float
    status: str
    created_at: datetime
    items: List[OrderItemRead]

    model_config = {
        "from_attributes": True
    }


# ✅ VERY IMPORTANT FOR PYDANTIC v2
OrderItemRead.model_rebuild()
OrderRead.model_rebuild()
# ---------- PAYMENT ----------
class PaymentRead(BaseModel):
    id: int
    amount: float
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}

