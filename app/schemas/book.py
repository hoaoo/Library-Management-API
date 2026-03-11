from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class BookBase(BaseModel):
    # Thông tin chung của sách
    title: str
    author: str
    category: Optional[str] = None
    published_year: Optional[int] = None
    quantity: int


class BookCreate(BookBase):
    # Schema dùng khi tạo sách mới
    pass


class BookUpdate(BaseModel):
    # Schema dùng khi cập nhật sách
    # Tất cả field đều optional để có thể update từng phần
    title: Optional[str] = None
    author: Optional[str] = None
    category: Optional[str] = None
    published_year: Optional[int] = None
    quantity: Optional[int] = None
    available_quantity: Optional[int] = None


class BookResponse(BookBase):
    # Schema trả dữ liệu về cho client
    id: int
    available_quantity: int
    created_at: datetime

    class Config:
        from_attributes = True