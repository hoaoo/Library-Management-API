from fastapi import FastAPI
from app.core.database import Base, engine

# Import model để SQLAlchemy nhận biết và tạo bảng
from app.models.user import User
from app.models.book import Book
from app.models.borrow import BorrowRecord

# Import router books
from app.routers.books import router as books_router

app = FastAPI(
    title="Library Management API",
    description="Backend API for managing books, users, and borrow/return workflows.",
    version="1.0.0"
)

# Tạo tất cả bảng trong database
Base.metadata.create_all(bind=engine)

# Gắn router books vào app
app.include_router(books_router)


@app.get("/")
def root():
    """
    API gốc để kiểm tra server hoạt động.
    """
    return {"message": "Welcome to Library Management API"}


@app.get("/health")
def health_check():
    """
    API health check để kiểm tra trạng thái hệ thống.
    """
    return {"status": "ok"}