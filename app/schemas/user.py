from pydantic import BaseModel, EmailStr, Field, field_validator
from datetime import datetime


class UserBase(BaseModel):
    # Thông tin cơ bản của user
    full_name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr

    @field_validator("full_name")
    @classmethod
    def validate_full_name(cls, value: str):
        """
        Không cho phép tên chỉ toàn khoảng trắng.
        """
        if not value.strip():
            raise ValueError("Full name cannot be blank")
        return value


class UserCreate(UserBase):
    # Schema dùng khi đăng ký tài khoản
    password: str = Field(..., min_length=6, max_length=100)


class UserResponse(UserBase):
    # Schema trả dữ liệu user về cho client
    id: int
    role: str
    created_at: datetime

    class Config:
        from_attributes = True