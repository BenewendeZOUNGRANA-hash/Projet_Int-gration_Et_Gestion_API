from flask import Blueprint, request, jsonify
from flask_jwt_extended import (
    create_access_token,
    create_refresh_token,
    jwt_required,
    get_jwt_identity,
    get_jwt,
)
from app.extensions import limiter
from app.schemas import RegisterSchema, LoginSchema, UserSchema
from app.services import auth_service
from app.models import User

auth_bp = Blueprint("auth", __name__, url_prefix="/api/v1/auth")

register_schema = RegisterSchema()
login_schema = LoginSchema()
user_schema = UserSchema()


@auth_bp.route("/register", methods=["POST"])
def register():
    """Inscription d'un nouvel utilisateur.
    ---
    tags: [Auth]
    parameters:
      - in: body
        name: body
        schema:
          type: object
          properties:
            email: {type: string}
            username: {type: string}
            password: {type: string}
            role: {type: string, enum: [member, staff]}
    responses:
      201:
        description: Utilisateur cree
    """
    data = register_schema.load(request.get_json(force=True) or {})
    user = auth_service.register_user(data)
    return jsonify(user_schema.dump(user)), 201


@auth_bp.route("/login", methods=["POST"])
@limiter.limit("5 per minute")
def login():
    """Connexion et emission des jetons JWT.
    ---
    tags: [Auth]
    responses:
      200:
        description: Jetons d'acces et de rafraichissement
    """
    data = login_schema.load(request.get_json(force=True) or {})
    user = auth_service.authenticate(data["email"], data["password"])
    extra_claims = {"role": user.role}
    access_token = create_access_token(identity=str(user.id), additional_claims=extra_claims)
    refresh_token = create_refresh_token(identity=str(user.id), additional_claims=extra_claims)
    return jsonify(access_token=access_token, refresh_token=refresh_token), 200


@auth_bp.route("/refresh", methods=["POST"])
@jwt_required(refresh=True)
def refresh():
    """Renouvelle le jeton d'acces a partir du jeton de rafraichissement.
    ---
    tags: [Auth]
    responses:
      200:
        description: Nouveau jeton d'acces
    """
    identity = get_jwt_identity()
    claims = get_jwt()
    access_token = create_access_token(
        identity=identity, additional_claims={"role": claims.get("role")}
    )
    return jsonify(access_token=access_token), 200


@auth_bp.route("/me", methods=["GET"])
@jwt_required()
def me():
    """Retourne le profil de l'utilisateur connecte.
    ---
    tags: [Auth]
    responses:
      200:
        description: Profil utilisateur
    """
    user_id = get_jwt_identity()
    user = User.query.get(int(user_id))
    return jsonify(user_schema.dump(user)), 200
