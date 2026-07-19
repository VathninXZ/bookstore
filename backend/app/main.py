from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer
from .database import engine, Base
from .routes import books_router, orders_router, auth_router, admin_router
from . import crud
from .database import SessionLocal

# Create database tables
Base.metadata.create_all(bind=engine)

def seed_database():
    db = SessionLocal()
    try:
        # Seed books
        crud.seed_books(db)
        
        # Create admin user if it doesn't exist
        admin = crud.get_user_by_username(db, "admin")
        if not admin:
            from .schemas import UserCreate
            admin_user = UserCreate(
                username="admin",
                email="admin@bookstore.com",
                password="admin123",
                full_name="Administrator"
            )
            created_admin = crud.create_user(db, admin_user)
            if created_admin:
                created_admin.is_admin = True
                db.commit()
                db.refresh(created_admin)
                print("✅ Admin user created successfully!")
        else:
            if not admin.is_admin:
                admin.is_admin = True
                db.commit()
                db.refresh(admin)
                print("✅ Admin status updated!")
    except Exception as e:
        print(f"❌ Error seeding database: {e}")
    finally:
        db.close()

# Create FastAPI app
app = FastAPI(
    title="Bookstore API",
    description="A simple bookstore e-commerce API with authentication",
    version="2.0.0",
    # ✅ Add security scheme for Swagger UI
    swagger_ui_parameters={
        "persistAuthorization": True,  # Keep token after page refresh
    }
)

# ✅ Add OAuth2 scheme for Swagger UI
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3000",
        "http://localhost:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)

# Include routers
app.include_router(auth_router)
app.include_router(books_router)
app.include_router(orders_router)
app.include_router(admin_router)

@app.get("/")
def root():
    return {
        "message": "Welcome to the Bookstore API",
        "docs": "/docs",
        "redoc": "/redoc"
    }

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.on_event("startup")
def startup_event():
    seed_database()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)