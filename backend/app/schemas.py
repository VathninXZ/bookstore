from pydantic import BaseModel, Field, ConfigDict, EmailStr
from typing import Optional, List
from datetime import datetime

# ==================== Book Schemas ====================

class BookBase(BaseModel):
    title: str = Field(..., min_length=1, description="Book title")
    author: str = Field(..., min_length=1, description="Book author")
    price: float = Field(..., gt=0, description="Book price")
    currency: str = Field(default="USD", description="Currency code")
    image: str = Field(default="", description="Image URL")
    description: str = Field(default="", description="Book description")
    category: str = Field(default="", description="Book category")
    stock: int = Field(default=10, ge=0, description="Stock quantity")

    model_config = ConfigDict(from_attributes=True)

class BookCreate(BookBase):
    pass

class BookUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1)
    author: Optional[str] = Field(None, min_length=1)
    price: Optional[float] = Field(None, gt=0)
    currency: Optional[str] = None
    image: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    stock: Optional[int] = Field(None, ge=0)

    model_config = ConfigDict(from_attributes=True)

class Book(BookBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)

# ==================== User Schemas ====================

class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    full_name: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)

class UserCreate(UserBase):
    password: str = Field(..., min_length=6)

class UserLogin(BaseModel):
    username: str
    password: str

class UserUpdate(BaseModel):
    username: Optional[str] = Field(None, min_length=3, max_length=50)
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    password: Optional[str] = Field(None, min_length=6)

    model_config = ConfigDict(from_attributes=True)

class User(UserBase):
    id: int
    is_active: bool
    is_admin: bool
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)

# ==================== Auth Schemas ====================

class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: User

class TokenRefresh(BaseModel):
    refresh_token: str

class TokenData(BaseModel):
    user_id: Optional[int] = None
    username: Optional[str] = None

# ==================== Order Schemas ====================

class OrderItemBase(BaseModel):
    book_id: int
    quantity: int = Field(..., gt=0)
    price_at_time: float = Field(..., gt=0)

    model_config = ConfigDict(from_attributes=True)

class OrderItemCreate(OrderItemBase):
    pass

class OrderItem(OrderItemBase):
    id: int
    order_id: int
    book: Optional[Book] = None

    model_config = ConfigDict(from_attributes=True)

class OrderBase(BaseModel):
    customer_name: str
    customer_email: EmailStr
    customer_address: str
    customer_city: str
    customer_zip: str
    payment_method: str
    total_amount: float = Field(..., gt=0)

    model_config = ConfigDict(from_attributes=True)

class OrderCreate(OrderBase):
    items: List[OrderItemCreate]

class Order(OrderBase):
    id: int
    order_number: str
    status: str
    created_at: datetime
    items: List[OrderItem] = []

    model_config = ConfigDict(from_attributes=True)

# ==================== Cart Schemas ====================

class CartItem(BaseModel):
    id: int
    title: str
    price: float
    quantity: int
    image: Optional[str] = None

class CartCheckout(BaseModel):
    items: List[CartItem]
    customer_name: str
    customer_email: EmailStr
    customer_address: str
    customer_city: str
    customer_zip: str
    payment_method: str