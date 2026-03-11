from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.book import BookCreate, BookUpdate, BookResponse
from app.services.book_service import (
    create_book,
    get_all_books,
    get_book_by_id,
    search_books,
    update_book,
    delete_book
)

router = APIRouter(prefix="/books", tags=["Books"])


@router.post("/", response_model=BookResponse, status_code=status.HTTP_201_CREATED)
def create_new_book(book: BookCreate, db: Session = Depends(get_db)):
    """
    API tạo sách mới.
    """
    return create_book(db, book)


@router.get("/", response_model=list[BookResponse])
def read_books(
    skip: int = Query(0, ge=0, description="Bỏ qua bao nhiêu bản ghi đầu"),
    limit: int = Query(10, ge=1, le=100, description="Số lượng bản ghi tối đa cần lấy"),
    sort_by: str = Query("id", description="Sắp xếp theo cột"),
    order: str = Query("asc", pattern="^(asc|desc)$", description="Thứ tự sắp xếp: asc hoặc desc"),
    db: Session = Depends(get_db)
):
    """
    API lấy danh sách tất cả sách có phân trang và sắp xếp.
    Ví dụ:
    - /books/?skip=0&limit=10
    - /books/?sort_by=title&order=asc
    - /books/?sort_by=created_at&order=desc
    """
    return get_all_books(
        db,
        skip=skip,
        limit=limit,
        sort_by=sort_by,
        order=order
    )


@router.get("/search", response_model=list[BookResponse])
def search_books_api(
    title: str | None = Query(None, description="Tìm theo tên sách"),
    author: str | None = Query(None, description="Tìm theo tác giả"),
    category: str | None = Query(None, description="Tìm theo thể loại"),
    skip: int = Query(0, ge=0, description="Bỏ qua bao nhiêu bản ghi đầu"),
    limit: int = Query(10, ge=1, le=100, description="Số lượng bản ghi tối đa cần lấy"),
    sort_by: str = Query("id", description="Sắp xếp theo cột"),
    order: str = Query("asc", pattern="^(asc|desc)$", description="Thứ tự sắp xếp: asc hoặc desc"),
    db: Session = Depends(get_db)
):
    """
    API tìm kiếm sách theo title, author, category.
    Có hỗ trợ phân trang và sắp xếp.
    Ví dụ:
    - /books/search?title=clean
    - /books/search?author=martin
    - /books/search?category=programming
    - /books/search?title=python&skip=0&limit=5
    - /books/search?title=python&sort_by=published_year&order=desc
    """
    return search_books(
        db,
        title=title,
        author=author,
        category=category,
        skip=skip,
        limit=limit,
        sort_by=sort_by,
        order=order
    )


@router.get("/{book_id}", response_model=BookResponse)
def read_book(book_id: int, db: Session = Depends(get_db)):
    """
    API lấy chi tiết 1 cuốn sách theo id.
    """
    book = get_book_by_id(db, book_id)

    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Book not found"
        )

    return book


@router.put("/{book_id}", response_model=BookResponse)
def update_existing_book(
    book_id: int,
    book_data: BookUpdate,
    db: Session = Depends(get_db)
):
    """
    API cập nhật thông tin sách theo id.
    """
    updated_book = update_book(db, book_id, book_data)

    if not updated_book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Book not found"
        )

    return updated_book


@router.delete("/{book_id}")
def delete_existing_book(book_id: int, db: Session = Depends(get_db)):
    """
    API xóa sách theo id.
    """
    deleted_book = delete_book(db, book_id)

    if not deleted_book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Book not found"
        )

    return {"message": "Book deleted successfully"}