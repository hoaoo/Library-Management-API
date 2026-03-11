from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_active_user, require_admin
from app.models.user import User
from app.schemas.borrow import BorrowCreate, BorrowResponse
from app.services.borrow_service import (
    borrow_book,
    return_book,
    get_my_borrowed_books,
    get_overdue_books,
)

router = APIRouter(prefix="/borrows", tags=["Borrows"])


@router.post("/", response_model=BorrowResponse, status_code=status.HTTP_201_CREATED)
def create_borrow_record(
    borrow_data: BorrowCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """
    API mượn sách.
    Chỉ user đã đăng nhập mới mượn được.
    """
    borrow_record, error = borrow_book(db, current_user, borrow_data)

    if error == "Book not found":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=error,
        )

    if error == "Book is out of stock":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error,
        )

    if error == "Borrow record not found after creation":
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error,
        )

    return borrow_record


@router.post("/return/{book_id}", response_model=BorrowResponse)
def return_borrowed_book(
    book_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """
    API trả sách theo book_id.
    """
    borrow_record, error = return_book(db, current_user, book_id)

    if error == "No active borrow record found":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=error,
        )

    if error == "Book not found":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=error,
        )

    if error == "Borrow record not found after return":
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error,
        )

    return borrow_record


@router.get("/my-books", response_model=list[BorrowResponse])
def read_my_borrowed_books(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """
    API xem danh sách sách user hiện tại đang mượn.
    """
    return get_my_borrowed_books(db, current_user)


@router.get("/overdue", response_model=list[BorrowResponse])
def read_overdue_books(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    """
    API xem danh sách sách quá hạn.
    Chỉ admin mới được xem.
    """
    return get_overdue_books(db)