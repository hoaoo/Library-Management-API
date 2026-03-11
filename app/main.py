from fastapi import FastAPI
from app.core.database import Base, engine

from app.models.user import User
from app.models.book import Book
from app.models.borrow import BorrowRecord

from app.routers.books import router as books_router
from app.routers.auth import router as auth_router
from app.routers.users import router as users_router
from app.routers.borrows import router as borrows_router

app = FastAPI(
    title="Library Management API",
    description="Backend API for managing books, users, and borrow/return workflows.",
    version="1.0.0"
)

Base.metadata.create_all(bind=engine)

app.include_router(books_router)
app.include_router(auth_router)
app.include_router(users_router)
app.include_router(borrows_router)


@app.get("/")
def root():
    return {"message": "Welcome to Library Management API"}


@app.get("/health")
def health_check():
    return {"status": "ok"}