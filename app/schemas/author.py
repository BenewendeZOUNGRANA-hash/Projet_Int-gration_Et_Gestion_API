from marshmallow import Schema, fields, validate


class AuthorSchema(Schema):
    id = fields.Int(dump_only=True)
    name = fields.Str(required=True, validate=validate.Length(min=1, max=150))
    nationality = fields.Str(allow_none=True)
    bio = fields.Str(allow_none=True)
