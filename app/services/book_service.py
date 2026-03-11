from sqlalchemy.orm import Session
from app.models.book import Book
from app.schemas.book import BookCreate, BookUpdate


def create_book(db: Session, book_data: BookCreate) -> Book:
    """
    Tạo sách mới trong database.
    Khi tạo mới, available_quantity sẽ bằng quantity ban đầu.
    """
    new_book = Book(
        title=book_data.title,
        author=book_data.author,
        category=book_data.category,
        published_year=book_data.published_year,
        quantity=book_data.quantity,
        available_quantity=book_data.quantity
    )

    db.add(new_book)       # thêm object vào session
    db.commit()            # lưu xuống database
    db.refresh(new_book)   # reload lại dữ liệu mới nhất từ DB

    return new_book


def get_all_books(db: Session):
    """
    Lấy toàn bộ danh sách sách.
    """
    return db.query(Book).all()


def get_book_by_id(db: Session, book_id: int):
    """
    Lấy thông tin 1 cuốn sách theo id.
    Nếu không tìm thấy sẽ trả về None.
    """
    return db.query(Book).filter(Book.id == book_id).first()


def update_book(db: Session, book_id: int, book_data: BookUpdate):
    """
    Cập nhật thông tin sách theo id.
    Chỉ update các field được gửi lên.
    """
    book = db.query(Book).filter(Book.id == book_id).first()

    # Nếu không tìm thấy sách
    if not book:
        return None

    # Lấy dữ liệu được gửi lên, chỉ lấy field nào user thực sự truyền vào
    update_data = book_data.model_dump(exclude_unset=True)

    # Lưu quantity và available_quantity cũ
    # để xử lý hợp lý khi quantity thay đổi
    old_quantity = book.quantity
    old_available_quantity = book.available_quantity

    # Gán giá trị mới cho từng field
    for field, value in update_data.items():
        setattr(book, field, value)

    # Nếu user chỉ sửa quantity mà không sửa available_quantity
    # thì ta tự tính lại available_quantity
    if "quantity" in update_data and "available_quantity" not in update_data:
        # số lượng sách đang được mượn
        borrowed_count = old_quantity - old_available_quantity

        # số lượng còn lại mới = tổng mới - số đang mượn
        # dùng max(..., 0) để tránh số âm
        book.available_quantity = max(book.quantity - borrowed_count, 0)

    db.commit()
    db.refresh(book)

    return book


def delete_book(db: Session, book_id: int):
    """
    Xóa sách theo id.
    """
    book = db.query(Book).filter(Book.id == book_id).first()

    # Nếu không tìm thấy sách
    if not book:
        return None

    db.delete(book)
    db.commit()

    return book