from sqlalchemy.orm import Session
from sqlalchemy import asc, desc

from app.models.book import Book
from app.schemas.book import BookCreate, BookUpdate


def apply_sort(query, sort_by: str = "id", order: str = "asc"):
    """
    Áp dụng sắp xếp cho query.
    - sort_by: tên cột muốn sắp xếp
    - order: asc hoặc desc
    """
    # Danh sách cột được phép sort
    sortable_fields = {
        "id": Book.id,
        "title": Book.title,
        "author": Book.author,
        "category": Book.category,
        "published_year": Book.published_year,
        "quantity": Book.quantity,
        "available_quantity": Book.available_quantity,
        "created_at": Book.created_at,
    }

    # Nếu sort_by không hợp lệ thì mặc định dùng id
    sort_column = sortable_fields.get(sort_by, Book.id)

    # Chọn tăng dần hoặc giảm dần
    if order.lower() == "desc":
        return query.order_by(desc(sort_column))

    return query.order_by(asc(sort_column))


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

    db.add(new_book)
    db.commit()
    db.refresh(new_book)

    return new_book


def get_all_books(
    db: Session,
    skip: int = 0,
    limit: int = 10,
    sort_by: str = "id",
    order: str = "asc"
):
    """
    Lấy danh sách sách có phân trang và sắp xếp.
    """
    query = db.query(Book)
    query = apply_sort(query, sort_by=sort_by, order=order)
    return query.offset(skip).limit(limit).all()


def get_book_by_id(db: Session, book_id: int):
    """
    Lấy thông tin 1 cuốn sách theo id.
    """
    return db.query(Book).filter(Book.id == book_id).first()


def search_books(
    db: Session,
    title: str | None = None,
    author: str | None = None,
    category: str | None = None,
    skip: int = 0,
    limit: int = 10,
    sort_by: str = "id",
    order: str = "asc"
):
    """
    Tìm kiếm sách theo title, author, category.
    Có hỗ trợ phân trang và sắp xếp.
    """
    query = db.query(Book)

    if title:
        query = query.filter(Book.title.ilike(f"%{title}%"))

    if author:
        query = query.filter(Book.author.ilike(f"%{author}%"))

    if category:
        query = query.filter(Book.category.ilike(f"%{category}%"))

    query = apply_sort(query, sort_by=sort_by, order=order)

    return query.offset(skip).limit(limit).all()


def update_book(db: Session, book_id: int, book_data: BookUpdate):
    """
    Cập nhật thông tin sách theo id.
    Chỉ update các field được gửi lên.
    """
    book = db.query(Book).filter(Book.id == book_id).first()

    if not book:
        return None

    update_data = book_data.model_dump(exclude_unset=True)

    old_quantity = book.quantity
    old_available_quantity = book.available_quantity

    for field, value in update_data.items():
        setattr(book, field, value)

    if "quantity" in update_data and "available_quantity" not in update_data:
        borrowed_count = old_quantity - old_available_quantity
        book.available_quantity = max(book.quantity - borrowed_count, 0)

    db.commit()
    db.refresh(book)

    return book


def delete_book(db: Session, book_id: int):
    """
    Xóa sách theo id.
    """
    book = db.query(Book).filter(Book.id == book_id).first()

    if not book:
        return None

    db.delete(book)
    db.commit()

    return book