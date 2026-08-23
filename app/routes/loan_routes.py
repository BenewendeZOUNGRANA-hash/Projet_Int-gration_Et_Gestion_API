from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from app.schemas import LoanSchema, LoanCreateSchema
from app.services import loan_service
from app.models import User
from app.utils.decorators import role_required
from app.utils.pagination import paginated_response, get_pagination_args

loan_bp = Blueprint("loans", __name__, url_prefix="/api/v1/loans")

loan_schema = LoanSchema()
loan_create_schema = LoanCreateSchema()


@loan_bp.route("", methods=["POST"])
@jwt_required()
def borrow():
    """Emprunte un livre.
    ---
    tags: [Loans]
    responses:
      201:
        description: Emprunt cree
      409:
        description: Livre indisponible ou quota d'emprunts atteint
    """
    data = loan_create_schema.load(request.get_json(force=True) or {})
    user_id = int(get_jwt_identity())
    loan = loan_service.borrow_book(user_id, data["book_id"])
    return jsonify(loan_schema.dump(loan)), 201


@loan_bp.route("/<int:loan_id>/return", methods=["PATCH"])
@jwt_required()
def return_loan(loan_id):
    """Retourne un livre emprunte.
    ---
    tags: [Loans]
    responses:
      200:
        description: Emprunt cloture
      403:
        description: Acces refuse
    """
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    loan = loan_service.return_book(loan_id, user)
    return jsonify(loan_schema.dump(loan)), 200


@loan_bp.route("/me", methods=["GET"])
@jwt_required()
def my_loans():
    """Liste mes emprunts.
    ---
    tags: [Loans]
    responses:
      200:
        description: Mes emprunts, pagines
    """
    user_id = int(get_jwt_identity())
    page, per_page = get_pagination_args(request)
    pagination = loan_service.list_loans_for_user(user_id, page, per_page)
    return jsonify(paginated_response(pagination, loan_schema)), 200


@loan_bp.route("", methods=["GET"])
@role_required("staff")
def all_loans():
    """Liste tous les emprunts (reserve au staff).
    ---
    tags: [Loans]
    responses:
      200:
        description: Tous les emprunts, pagines
    """
    page, per_page = get_pagination_args(request)
    pagination = loan_service.list_all_loans(page, per_page)
    return jsonify(paginated_response(pagination, loan_schema)), 200
