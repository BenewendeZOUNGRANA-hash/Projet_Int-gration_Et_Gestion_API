from flask import Blueprint, request, jsonify
from app.schemas import BookSchema, BookCreateSchema
from app.services import book_service
from app.utils.decorators import role_required
from app.utils.pagination import paginated_response, get_pagination_args

book_bp = Blueprint("books", __name__, url_prefix="/api/v1/books")

book_schema = BookSchema()
book_create_schema = BookCreateSchema()


@book_bp.route("", methods=["GET"])
def list_books():
    """Liste les livres avec recherche, filtre et pagination.
    ---
    tags: [Books]
    parameters:
      - in: query
        name: search
        type: string
      - in: query
        name: genre
        type: string
      - in: query
        name: available
        type: boolean
      - in: query
        name: sort
        type: string
      - in: query
        name: page
        type: integer
      - in: query
        name: per_page
        type: integer
    responses:
      200:
        description: Collection paginee de livres
    """
    search = request.args.get("search")
    genre = request.args.get("genre")
    available_raw = request.args.get("available")
    available = None
    if available_raw is not None:
        available = available_raw.lower() in ("1", "true", "yes")
    sort = request.args.get("sort", "title")
    page, per_page = get_pagination_args(request)

    pagination = book_service.query_books(
        search=search, genre=genre, available=available, sort=sort, page=page, per_page=per_page
    )
    return jsonify(paginated_response(pagination, book_schema)), 200


@book_bp.route("/<int:book_id>", methods=["GET"])
def get_book(book_id):
    """Recupere un livre par son identifiant.
    ---
    tags: [Books]
    responses:
      200:
        description: Le livre
      404:
        description: Livre introuvable
    """
    book = book_service.get_book_or_404(book_id)
    return jsonify(book_schema.dump(book)), 200


@book_bp.route("", methods=["POST"])
@role_required("staff")
def create_book():
    """Cree un livre (reserve au staff).
    ---
    tags: [Books]
    responses:
      201:
        description: Livre cree
      403:
        description: Acces refuse
      409:
        description: ISBN deja existant
    """
    data = book_create_schema.load(request.get_json(force=True) or {})
    book = book_service.create_book(data)
    return jsonify(book_schema.dump(book)), 201


@book_bp.route("/<int:book_id>", methods=["PUT"])
@role_required("staff")
def update_book(book_id):
    """Met a jour un livre (reserve au staff).
    ---
    tags: [Books]
    responses:
      200:
        description: Livre mis a jour
    """
    data = book_create_schema.load(request.get_json(force=True) or {}, partial=True)
    book = book_service.update_book(book_id, data)
    return jsonify(book_schema.dump(book)), 200


@book_bp.route("/<int:book_id>", methods=["DELETE"])
@role_required("staff")
def delete_book(book_id):
    """Supprime un livre (reserve au staff).
    ---
    tags: [Books]
    responses:
      204:
        description: Livre supprime
    """
    book_service.delete_book(book_id)
    return "", 204
