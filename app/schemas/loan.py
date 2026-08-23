from marshmallow import Schema, fields
from app.schemas.book import BookSchema


class LoanSchema(Schema):
    id = fields.Int(dump_only=True)
    book_id = fields.Int(load_only=True)
    user_id = fields.Int(dump_only=True)
    book = fields.Nested(BookSchema, dump_only=True)
    borrowed_at = fields.DateTime(dump_only=True)
    due_date = fields.DateTime(dump_only=True)
    returned_at = fields.DateTime(dump_only=True, allow_none=True)
    overdue = fields.Method("get_overdue", dump_only=True)

    def get_overdue(self, obj):
        return obj.is_overdue


class LoanCreateSchema(Schema):
    book_id = fields.Int(required=True)
