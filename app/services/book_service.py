from app.extensions import db
from app.models import Book
from app.errors import ApiError


def query_books(search=None, genre=None, available=None, sort="title", page=1, per_page=10):
    query = Book.query

    if search:
        like = f"%{search}%"
        query = query.filter(Book.title.ilike(like))
    if genre:
        query = query.filter(Book.genre == genre)
    if available is not None:
        query = query.filter(Book.available == available)

    sort_map = {
        "title": Book.title.asc(),
        "-title": Book.title.desc(),
        "year": Book.year.asc(),
        "-year": Book.year.desc(),
    }
    query = query.order_by(sort_map.get(sort, Book.title.asc()))

    return query.paginate(page=page, per_page=per_page, error_out=False)


def get_book_or_404(book_id):
    book = Book.query.get(book_id)
    if book is None:
        raise ApiError("Livre introuvable", 404)
    return book


def create_book(data):
    if Book.query.filter_by(isbn=data["isbn"]).first():
        raise ApiError("Un livre avec cet ISBN existe deja", 409)
    book = Book(**data)
    db.session.add(book)
    db.session.commit()
    return book


def update_book(book_id, data):
    book = get_book_or_404(book_id)
    for key, value in data.items():
        setattr(book, key, value)
    db.session.commit()
    return book


def delete_book(book_id):
    book = get_book_or_404(book_id)
    db.session.delete(book)
    db.session.commit()
