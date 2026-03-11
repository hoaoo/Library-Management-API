from pydantic import BaseModel, field_validator
from datetime import datetime
from typing import Optional


class BorrowCreate(BaseModel):
    # Dữ liệu gửi lên khi mượn sách
    book_id: int
    due_date: datetime

    @field_validator("book_id")
    @classmethod
    def validate_book_id(cls, value: int):
        """
        book_id phải lớn hơn 0.
        """
        if value <= 0:
            raise ValueError("book_id must be greater than 0")
        return value

    @field_validator("due_date")
    @classmethod
    def validate_due_date(cls, value: datetime):
        """
        Hạn trả phải lớn hơn thời điểm hiện tại.
        """
        if value <= datetime.now(value.tzinfo):
            raise ValueError("due_date must be in the future")
        return value


class BorrowResponse(BaseModel):
    id: int
    user_id: int
    user_name: str
    user_email: str
    book_id: int
    book_title: str
    book_author: str
    borrow_date: datetime
    due_date: datetime
    return_date: Optional[datetime] = None
    status: str