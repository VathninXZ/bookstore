from sqlalchemy.orm import Session
from sqlalchemy import desc, func
from . import models, schemas
from .auth import get_password_hash, verify_password
from datetime import datetime
import random
import string

# --- Book CRUD ---

def get_books(db: Session, skip: int = 0, limit: int = 100):
    """Get all books with pagination"""
    return db.query(models.Book).offset(skip).limit(limit).all()

def get_book(db: Session, book_id: int):
    """Get a single book by ID"""
    return db.query(models.Book).filter(models.Book.id == book_id).first()

def create_book(db: Session, book: schemas.BookCreate):
    """Create a new book"""
    db_book = models.Book(**book.model_dump())
    db.add(db_book)
    db.commit()
    db.refresh(db_book)
    return db_book

def update_book(db: Session, book_id: int, book_update: schemas.BookUpdate):
    """Update a book"""
    db_book = get_book(db, book_id)
    if db_book:
        update_data = book_update.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_book, key, value)
        db_book.updated_at = datetime.now()
        db.commit()
        db.refresh(db_book)
    return db_book

def delete_book(db: Session, book_id: int):
    """Delete a book"""
    db_book = get_book(db, book_id)
    if db_book:
        db.delete(db_book)
        db.commit()
        return True
    return False

def update_book_stock(db: Session, book_id: int, quantity: int):
    """Update book stock after order"""
    db_book = get_book(db, book_id)
    if db_book and db_book.stock >= quantity:
        db_book.stock -= quantity
        db.commit()
        db.refresh(db_book)
        return db_book
    return None

# --- Order CRUD ---

def generate_order_number():
    """Generate unique order number"""
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    random_suffix = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
    return f"ORD-{timestamp}-{random_suffix}"

def create_order(db: Session, order: schemas.OrderCreate):
    """Create a new order with items"""
    # Generate unique order number
    order_number = generate_order_number()
    
    # Create order
    db_order = models.Order(
        order_number=order_number,
        customer_name=order.customer_name,
        customer_email=order.customer_email,
        customer_address=order.customer_address,
        customer_city=order.customer_city,
        customer_zip=order.customer_zip,
        payment_method=order.payment_method,
        total_amount=order.total_amount,
        status="pending"
    )
    db.add(db_order)
    db.commit()
    db.refresh(db_order)
    
    # Create order items and update stock
    for item in order.items:
        db_item = models.OrderItem(
            order_id=db_order.id,
            book_id=item.book_id,
            quantity=item.quantity,
            price_at_time=item.price_at_time
        )
        db.add(db_item)
        
        # Update stock
        update_book_stock(db, item.book_id, item.quantity)
    
    db.commit()
    db.refresh(db_order)
    
    return db_order

def get_orders(db: Session, skip: int = 0, limit: int = 100):
    """Get all orders"""
    return db.query(models.Order).order_by(desc(models.Order.created_at)).offset(skip).limit(limit).all()

def get_order(db: Session, order_id: int):
    """Get a single order by ID"""
    return db.query(models.Order).filter(models.Order.id == order_id).first()

def get_order_by_number(db: Session, order_number: str):
    """Get an order by order number"""
    return db.query(models.Order).filter(models.Order.order_number == order_number).first()

def update_order_status(db: Session, order_id: int, status: str):
    """Update order status"""
    db_order = get_order(db, order_id)
    if db_order:
        db_order.status = status
        db.commit()
        db.refresh(db_order)
    return db_order

# --- User CRUD ---

def get_user_by_id(db: Session, user_id: int):
    """Get a user by ID"""
    return db.query(models.User).filter(models.User.id == user_id).first()

def get_user_by_username(db: Session, username: str):
    """Get a user by username"""
    return db.query(models.User).filter(models.User.username == username).first()

def get_user_by_email(db: Session, email: str):
    """Get a user by email"""
    return db.query(models.User).filter(models.User.email == email).first()

def get_users(db: Session, skip: int = 0, limit: int = 100):
    """Get all users"""
    return db.query(models.User).offset(skip).limit(limit).all()

def create_user(db: Session, user: schemas.UserCreate):
    """Create a new user"""
    # Check if username exists
    if get_user_by_username(db, user.username):
        return None
    
    # Check if email exists
    if get_user_by_email(db, user.email):
        return None
    
    db_user = models.User(
        username=user.username,
        email=user.email,
        password_hash=get_password_hash(user.password),
        full_name=user.full_name,
        is_active=True,
        is_admin=False
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def authenticate_user(db: Session, username: str, password: str):
    """Authenticate a user"""
    user = get_user_by_username(db, username)
    if not user:
        return None
    if not verify_password(password, user.password_hash):
        return None
    if not user.is_active:
        return None
    return user

def update_user(db: Session, user_id: int, user_update: schemas.UserUpdate):
    """Update a user"""
    db_user = get_user_by_id(db, user_id)
    if not db_user:
        return None
    
    update_data = user_update.model_dump(exclude_unset=True)
    
    # Check if username is being changed and is unique
    if 'username' in update_data:
        existing = get_user_by_username(db, update_data['username'])
        if existing and existing.id != user_id:
            return None
    
    # Check if email is being changed and is unique
    if 'email' in update_data:
        existing = get_user_by_email(db, update_data['email'])
        if existing and existing.id != user_id:
            return None
    
    # Hash password if provided
    if 'password' in update_data and update_data['password']:
        update_data['password_hash'] = get_password_hash(update_data.pop('password'))
    
    for key, value in update_data.items():
        setattr(db_user, key, value)
    
    db_user.updated_at = func.now()
    db.commit()
    db.refresh(db_user)
    return db_user

def delete_user(db: Session, user_id: int):
    """Delete a user (soft delete - deactivate)"""
    db_user = get_user_by_id(db, user_id)
    if db_user:
        db_user.is_active = False
        db_user.updated_at = func.now()
        db.commit()
        db.refresh(db_user)
        return db_user
    return None

def get_user_orders(db: Session, user_id: int):
    """Get all orders for a user"""
    return db.query(models.Order).filter(models.Order.user_id == user_id).all()

# --- Seed Data ---

def seed_books(db: Session):
    """Seed initial books if database is empty"""
    if db.query(models.Book).count() > 0:
        return
    
    sample_books = [
        {
            "title": "The Great Gatsby",
            "author": "F. Scott Fitzgerald",
            "price": 12.99,
            "currency": "USD",
            "image": "https://via.placeholder.com/128x192/3498db/ffffff?text=Gatsby",
            "description": "A classic novel about the American dream.",
            "category": "Fiction",
            "stock": 15
        },
        {
            "title": "To Kill a Mockingbird",
            "author": "Harper Lee",
            "price": 14.99,
            "currency": "USD",
            "image": "https://via.placeholder.com/128x192/e74c3c/ffffff?text=Mockingbird",
            "description": "A powerful story about racial injustice.",
            "category": "Fiction",
            "stock": 12
        },
        {
            "title": "1984",
            "author": "George Orwell",
            "price": 11.99,
            "currency": "USD",
            "image": "https://via.placeholder.com/128x192/2ecc71/ffffff?text=1984",
            "description": "A dystopian novel about totalitarianism.",
            "category": "Science Fiction",
            "stock": 20
        },
        {
            "title": "Pride and Prejudice",
            "author": "Jane Austen",
            "price": 13.99,
            "currency": "USD",
            "image": "https://via.placeholder.com/128x192/f1c40f/000000?text=Pride",
            "description": "A romantic novel of manners.",
            "category": "Romance",
            "stock": 10
        },
        {
            "title": "The Hobbit",
            "author": "J.R.R. Tolkien",
            "price": 15.99,
            "currency": "USD",
            "image": "https://via.placeholder.com/128x192/9b59b6/ffffff?text=Hobbit",
            "description": "A fantasy adventure in Middle-earth.",
            "category": "Fantasy",
            "stock": 8
        }
    ]
    
    for book_data in sample_books:
        book = models.Book(**book_data)
        db.add(book)
    
    db.commit()