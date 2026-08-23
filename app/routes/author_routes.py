from flask import Blueprint, request, jsonify
from app.schemas import AuthorSchema, BookSchema
from app.services import author_service
from app.utils.decorators import role_required

author_bp = Blueprint("authors", __name__, url_prefix="/api/v1/authors")

author_schema = AuthorSchema()
book_schema = BookSchema()


@author_bp.route("", methods=["GET"])
def list_authors():
    """Liste tous les auteurs.
    ---
    tags: [Authors]
    responses:
      200:
        description: Liste des auteurs
    """
    authors = author_service.list_authors()
    return jsonify(author_schema.dump(authors, many=True)), 200


@author_bp.route("/<int:author_id>", methods=["GET"])
def get_author(author_id):
    """Recupere un auteur par son identifiant.
    ---
    tags: [Authors]
    """
    author = author_service.get_author_or_404(author_id)
    return jsonify(author_schema.dump(author)), 200


@author_bp.route("/<int:author_id>/books", methods=["GET"])
def get_author_books(author_id):
    """Liste les livres d'un auteur.
    ---
    tags: [Authors]
    """
    author = author_service.get_author_or_404(author_id)
    return jsonify(book_schema.dump(author.books, many=True)), 200


@author_bp.route("", methods=["POST"])
@role_required("staff")
def create_author():
    """Cree un auteur (reserve au staff).
    ---
    tags: [Authors]
    """
    data = author_schema.load(request.get_json(force=True) or {})
    author = author_service.create_author(data)
    return jsonify(author_schema.dump(author)), 201


@author_bp.route("/<int:author_id>", methods=["PUT"])
@role_required("staff")
def update_author(author_id):
    """Met a jour un auteur (reserve au staff).
    ---
    tags: [Authors]
    """
    data = author_schema.load(request.get_json(force=True) or {}, partial=True)
    author = author_service.update_author(author_id, data)
    return jsonify(author_schema.dump(author)), 200


@author_bp.route("/<int:author_id>", methods=["DELETE"])
@role_required("staff")
def delete_author(author_id):
    """Supprime un auteur (reserve au staff).
    ---
    tags: [Authors]
    """
    author_service.delete_author(author_id)
    return "", 204
