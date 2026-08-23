from marshmallow import Schema, fields, validate
from app.schemas.author import AuthorSchema


class BookSchema(Schema):
    id = fields.Int(dump_only=True)
    title = fields.Str(required=True, validate=validate.Length(min=1, max=200))
    isbn = fields.Str(required=True, validate=validate.Length(min=10, max=20))
    year = fields.Int(allow_none=True)
    genre = fields.Str(allow_none=True)
    available = fields.Bool(dump_only=True)
    author_id = fields.Int(required=True, load_only=True)
    author = fields.Nested(AuthorSchema, dump_only=True)


class BookCreateSchema(Schema):
    title = fields.Str(required=True, validate=validate.Length(min=1, max=200))
    isbn = fields.Str(required=True, validate=validate.Length(min=10, max=20))
    year = fields.Int(allow_none=True)
    genre = fields.Str(allow_none=True)
    author_id = fields.Int(required=True)
