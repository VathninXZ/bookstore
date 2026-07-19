from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.encoders import jsonable_encoder
from sqlalchemy.orm import Session
from typing import List
import json
from .. import crud, schemas, database
from ..dependencies import get_current_admin_user

router = APIRouter(prefix="/api/admin", tags=["admin"])

# --- Admin Book Management ---

@router.post("/books", response_model=schemas.Book, status_code=status.HTTP_201_CREATED)
def admin_create_book(
    book: schemas.BookCreate,
    db: Session = Depends(database.get_db),
    current_user: schemas.User = Depends(get_current_admin_user)
):
    """Create a new book (Admin only)"""
    try:
        # Log the received data for debugging
        print(f"📚 Received book data type: {type(book)}")
        print(f"📚 Received book data: {book}")
        print(f"📚 Book dict: {book.model_dump()}")
        
        # Validate required fields
        if not book.title or not book.author:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Title and author are required"
            )
        
        if book.price <= 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Price must be greater than 0"
            )
        
        if book.stock < 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Stock cannot be negative"
            )
        
        return crud.create_book(db, book)
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Error creating book: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.put("/books/{book_id}", response_model=schemas.Book)
def admin_update_book(
    book_id: int,
    book_update: schemas.BookUpdate,
    db: Session = Depends(database.get_db),
    current_user: schemas.User = Depends(get_current_admin_user)
):
    """Update a book (Admin only)"""
    try:
        print(f"📚 Updating book {book_id} with data: {book_update}")
        book = crud.update_book(db, book_id, book_update)
        if not book:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Book with ID {book_id} not found"
            )
        return book
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Error updating book: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.delete("/books/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
def admin_delete_book(
    book_id: int,
    db: Session = Depends(database.get_db),
    current_user: schemas.User = Depends(get_current_admin_user)
):
    """Delete a book (Admin only)"""
    try:
        deleted = crud.delete_book(db, book_id)
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Book with ID {book_id} not found"
            )
        return None
    except Exception as e:
        print(f"❌ Error deleting book: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

# --- Admin Order Management ---

@router.get("/orders", response_model=List[schemas.Order])
def admin_get_orders(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(database.get_db),
    current_user: schemas.User = Depends(get_current_admin_user)
):
    """Get all orders (Admin only)"""
    try:
        return crud.get_orders(db, skip=skip, limit=limit)
    except Exception as e:
        print(f"❌ Error fetching orders: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.patch("/orders/{order_id}/status", response_model=schemas.Order)
def admin_update_order_status(
    order_id: int,
    status_data: dict,
    db: Session = Depends(database.get_db),
    current_user: schemas.User = Depends(get_current_admin_user)
):
    """Update order status (Admin only)"""
    try:
        valid_statuses = ["pending", "paid", "shipped", "delivered", "cancelled"]
        new_status = status_data.get("status")
        
        if new_status not in valid_statuses:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid status. Must be one of: {', '.join(valid_statuses)}"
            )
        
        order = crud.update_order_status(db, order_id, new_status)
        if not order:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Order with ID {order_id} not found"
            )
        return order
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Error updating order status: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

# --- Admin User Management ---

@router.get("/users", response_model=List[schemas.User])
def admin_get_users(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(database.get_db),
    current_user: schemas.User = Depends(get_current_admin_user)
):
    """Get all users (Admin only)"""
    try:
        return crud.get_users(db, skip=skip, limit=limit)
    except Exception as e:
        print(f"❌ Error fetching users: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.patch("/users/{user_id}/status", response_model=schemas.User)
def admin_toggle_user_status(
    user_id: int,
    status_data: dict,
    db: Session = Depends(database.get_db),
    current_user: schemas.User = Depends(get_current_admin_user)
):
    """Toggle user active status (Admin only)"""
    try:
        user = crud.get_user_by_id(db, user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User with ID {user_id} not found"
            )
        
        # Prevent admin from deactivating themselves
        if user_id == current_user.id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot deactivate your own account"
            )
        
        user.is_active = status_data.get("is_active", user.is_active)
        db.commit()
        db.refresh(user)
        return user
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Error toggling user status: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.patch("/users/{user_id}/admin", response_model=schemas.User)
def admin_toggle_admin_status(
    user_id: int,
    admin_data: dict,
    db: Session = Depends(database.get_db),
    current_user: schemas.User = Depends(get_current_admin_user)
):
    """Toggle user admin status (Admin only)"""
    try:
        user = crud.get_user_by_id(db, user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User with ID {user_id} not found"
            )
        
        # Prevent admin from changing their own admin status
        if user_id == current_user.id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot change your own admin status"
            )
        
        user.is_admin = admin_data.get("is_admin", user.is_admin)
        db.commit()
        db.refresh(user)
        return user
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Error toggling admin status: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )