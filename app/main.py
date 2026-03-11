from fastapi import FastAPI
from app.core.database import Base, engine

app = FastAPI(
    title="Library Management API",
    description="Backend API for managing books, users, and borrow/return workflows.",
    version="1.0.0"
)

Base.metadata.create_all(bind=engine)


@app.get("/")
def root():
    return {"message": "Welcome to Library Management API"}


@app.get("/health")
def health_check():
    return {"status": "ok"}
