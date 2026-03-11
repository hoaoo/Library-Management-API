from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.user import UserCreate
from app.core.security import hash_password, verify_password


def get_user_by_email(db: Session, email: str):
    """
    Tìm user theo email.
    """
    return db.query(User).filter(User.email == email).first()


def register_user(db: Session, user_data: UserCreate):
    """
    Đăng ký tài khoản mới.
    - Kiểm tra email đã tồn tại chưa
    - Hash mật khẩu
    - Lưu user vào database
    """
    existing_user = get_user_by_email(db, user_data.email)

    if existing_user:
        return None

    new_user = User(
        full_name=user_data.full_name,
        email=user_data.email,
        password_hash=hash_password(user_data.password),
        role="user"
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


def authenticate_user(db: Session, email: str, password: str):
    """
    Xác thực user khi đăng nhập.
    - Tìm user theo email
    - So sánh password nhập vào với password_hash trong DB
    """
    user = get_user_by_email(db, email)

    if not user:
        return None

    if not verify_password(password, user.password_hash):
        return None

    return user