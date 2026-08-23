from datetime import datetime, timedelta
from app.extensions import db


class Loan(db.Model):
    __tablename__ = "loans"

    id = db.Column(db.Integer, primary_key=True)
    book_id = db.Column(db.Integer, db.ForeignKey("books.id"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    borrowed_at = db.Column(db.DateTime, default=datetime.utcnow)
    due_date = db.Column(db.DateTime, nullable=False)
    returned_at = db.Column(db.DateTime, nullable=True)

    # lazy="joined" : on affiche quasi systematiquement le livre avec l'emprunt
    book = db.relationship("Book", back_populates="loans", lazy="joined")
    user = db.relationship("User", back_populates="loans", lazy="select")

    @staticmethod
    def default_due_date():
        return datetime.utcnow() + timedelta(days=14)

    @property
    def is_overdue(self):
        if self.returned_at is not None:
            return False
        return datetime.utcnow() > self.due_date
