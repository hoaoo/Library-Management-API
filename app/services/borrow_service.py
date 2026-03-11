from datetime import datetime, timezone
from sqlalchemy.orm import Session, joinedload

from app.models.book import Book
from app.models.borrow import BorrowRecord
from app.models.user import User
from app.schemas.borrow import BorrowCreate


def serialize_borrow_record(record: BorrowRecord) -> dict:
    """
    Chuyển BorrowRecord thành dict response đẹp hơn,
    có thêm thông tin user và book.
    """
    return {
        "id": record.id,
        "user_id": record.user_id,
        "user_name": record.user.full_name if record.user else "",
        "user_email": record.user.email if record.user else "",
        "book_id": record.book_id,
        "book_title": record.book.title if record.book else "",
        "book_author": record.book.author if record.book else "",
        "borrow_date": record.borrow_date,
        "due_date": record.due_date,
        "return_date": record.return_date,
        "status": record.status
    }


def borrow_book(db: Session, current_user: User, borrow_data: BorrowCreate):
    """
    Xử lý nghiệp vụ mượn sách:
    - kiểm tra sách có tồn tại không
    - kiểm tra còn số lượng để mượn không
    - tạo borrow record
    - giảm available_quantity
    """
    book = db.query(Book).filter(Book.id == borrow_data.book_id).first()

    if not book:
        return None, "Book not found"

    if book.available_quantity <= 0:
        return None, "Book is out of stock"

    new_borrow = BorrowRecord(
        user_id=current_user.id,
        book_id=book.id,
        due_date=borrow_data.due_date,
        status="borrowed"
    )

    book.available_quantity -= 1

    db.add(new_borrow)
    db.commit()
    db.refresh(new_borrow)

    # Query lại record cùng quan hệ để response ổn định hơn
    borrow_record = (
        db.query(BorrowRecord)
        .options(
            joinedload(BorrowRecord.user),
            joinedload(BorrowRecord.book)
        )
        .filter(BorrowRecord.id == new_borrow.id)
        .first()
    )

    if not borrow_record:
        return None, "Borrow record not found after creation"

    return serialize_borrow_record(borrow_record), None


def return_book(db: Session, current_user: User, book_id: int):
    """
    Xử lý nghiệp vụ trả sách:
    - tìm record đang mượn của user cho book đó
    - cập nhật trạng thái trả
    - tăng available_quantity
    """
    borrow_record = (
        db.query(BorrowRecord)
        .options(
            joinedload(BorrowRecord.user),
            joinedload(BorrowRecord.book)
        )
        .filter(
            BorrowRecord.user_id == current_user.id,
            BorrowRecord.book_id == book_id,
            BorrowRecord.status == "borrowed"
        )
        .first()
    )

    if not borrow_record:
        return None, "No active borrow record found"

    book = db.query(Book).filter(Book.id == book_id).first()

    if not book:
        return None, "Book not found"

    borrow_record.status = "returned"
    borrow_record.return_date = datetime.now(timezone.utc)
    book.available_quantity += 1

    db.commit()
    db.refresh(borrow_record)

    borrow_record = (
        db.query(BorrowRecord)
        .options(
            joinedload(BorrowRecord.user),
            joinedload(BorrowRecord.book)
        )
        .filter(BorrowRecord.id == borrow_record.id)
        .first()
    )

    return serialize_borrow_record(borrow_record), None


def get_my_borrowed_books(db: Session, current_user: User):
    """
    Lấy danh sách sách user hiện tại đang mượn.
    """
    records = (
        db.query(BorrowRecord)
        .options(
            joinedload(BorrowRecord.user),
            joinedload(BorrowRecord.book)
        )
        .filter(
            BorrowRecord.user_id == current_user.id,
            BorrowRecord.status == "borrowed"
        )
        .all()
    )

    return [serialize_borrow_record(record) for record in records]


def get_overdue_books(db: Session):
    """
    Lấy danh sách các bản ghi mượn đã quá hạn nhưng chưa trả.
    """
    now = datetime.now(timezone.utc)

    records = (
        db.query(BorrowRecord)
        .options(
            joinedload(BorrowRecord.user),
            joinedload(BorrowRecord.book)
        )
        .filter(
            BorrowRecord.status == "borrowed",
            BorrowRecord.due_date < now
        )
        .all()
    )

    return [serialize_borrow_record(record) for record in records]