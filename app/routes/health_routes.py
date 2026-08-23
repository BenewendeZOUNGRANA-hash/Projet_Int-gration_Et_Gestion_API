from flask import Blueprint, jsonify
from sqlalchemy import text
from app.extensions import db

health_bp = Blueprint("health", __name__, url_prefix="")


@health_bp.route("/health", methods=["GET"])
def health():
    """Verifie l'etat de l'API et de la base de donnees.
    ---
    tags: [Health]
    responses:
      200:
        description: Service en bonne sante
      500:
        description: Base de donnees inaccessible
    """
    try:
        db.session.execute(text("SELECT 1"))
        db_status = "ok"
    except Exception:
        db_status = "error"
    status_code = 200 if db_status == "ok" else 500
    return jsonify(status="ok" if db_status == "ok" else "degraded", database=db_status), status_code
