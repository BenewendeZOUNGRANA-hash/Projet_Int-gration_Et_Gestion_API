from app.extensions import db
from app.models import Loan, Book
from app.errors import ApiError

MAX_ACTIVE_LOANS = 3


def _active_loans_count(user_id):
    return Loan.query.filter_by(user_id=user_id, returned_at=None).count()


def borrow_book(user_id, book_id):
    book = Book.query.get(book_id)
    if book is None:
        raise ApiError("Livre introuvable", 404)

    if not book.available:
        raise ApiError("Ce livre n'est pas disponible", 409)

    if _active_loans_count(user_id) >= MAX_ACTIVE_LOANS:
        raise ApiError(
            f"Nombre maximum d'emprunts actifs atteint ({MAX_ACTIVE_LOANS})", 409
        )

    loan = Loan(book_id=book_id, user_id=user_id, due_date=Loan.default_due_date())
    book.available = False
    db.session.add(loan)
    db.session.commit()
    return loan


def return_book(loan_id, user):
    loan = Loan.query.get(loan_id)
    if loan is None:
        raise ApiError("Emprunt introuvable", 404)

    if not user.is_staff() and loan.user_id != user.id:
        raise ApiError("Acces refuse a cet emprunt", 403)

    if loan.returned_at is not None:
        raise ApiError("Ce livre a deja ete retourne", 409)

    from datetime import datetime

    loan.returned_at = datetime.utcnow()
    loan.book.available = True
    db.session.commit()
    return loan


def list_loans_for_user(user_id, page=1, per_page=10):
    query = Loan.query.filter_by(user_id=user_id).order_by(Loan.borrowed_at.desc())
    return query.paginate(page=page, per_page=per_page, error_out=False)


def list_all_loans(page=1, per_page=10):
    query = Loan.query.order_by(Loan.borrowed_at.desc())
    return query.paginate(page=page, per_page=per_page, error_out=False)
