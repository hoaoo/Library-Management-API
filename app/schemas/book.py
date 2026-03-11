from pydantic import BaseModel, Field, field_validator
from datetime import datetime
from typing import Optional


class BookCreate(BaseModel):
    """
    Schema dùng khi tạo sách mới.
    Validate chặt dữ liệu đầu vào.
    """
    title: str = Field(..., min_length=1, max_length=200)
    author: str = Field(..., min_length=1, max_length=100)
    category: Optional[str] = Field(None, max_length=100)
    published_year: Optional[int] = None
    quantity: int = Field(..., gt=0)

    @field_validator("title", "author")
    @classmethod
    def validate_not_blank(cls, value: str):
        # Không cho phép chuỗi rỗng hoặc chỉ chứa khoảng trắng
        if not value.strip():
            raise ValueError("Field cannot be blank")
        return value

    @field_validator("published_year")
    @classmethod
    def validate_published_year(cls, value):
        # Kiểm tra năm xuất bản hợp lý
        if value is not None and (value < 1000 or value > 2100):
            raise ValueError("Published year must be between 1000 and 2100")
        return value


class BookUpdate(BaseModel):
    """
    Schema dùng khi cập nhật sách.
    Tất cả field đều optional.
    """
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    author: Optional[str] = Field(None, min_length=1, max_length=100)
    category: Optional[str] = Field(None, max_length=100)
    published_year: Optional[int] = None
    quantity: Optional[int] = Field(None, gt=0)
    available_quantity: Optional[int] = Field(None, ge=0)

    @field_validator("title", "author")
    @classmethod
    def validate_not_blank(cls, value):
        if value is not None and not value.strip():
            raise ValueError("Field cannot be blank")
        return value

    @field_validator("published_year")
    @classmethod
    def validate_published_year(cls, value):
        if value is not None and (value < 1000 or value > 2100):
            raise ValueError("Published year must be between 1000 and 2100")
        return value


class BookResponse(BaseModel):
    """
    Schema dùng để trả dữ liệu về client.
    Không validate quá chặt để tránh crash khi DB có dữ liệu cũ.
    """
    id: int
    title: str
    author: str
    category: Optional[str] = None
    published_year: Optional[int] = None
    quantity: int
    available_quantity: int
    created_at: datetime

    class Config:
        from_attributes = True