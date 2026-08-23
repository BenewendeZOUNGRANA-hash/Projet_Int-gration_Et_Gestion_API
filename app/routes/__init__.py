from app.routes.auth_routes import auth_bp
from app.routes.book_routes import book_bp
from app.routes.author_routes import author_bp
from app.routes.loan_routes import loan_bp
from app.routes.health_routes import health_bp


def register_blueprints(app):
    app.register_blueprint(auth_bp)
    app.register_blueprint(book_bp)
    app.register_blueprint(author_bp)
    app.register_blueprint(loan_bp)
    app.register_blueprint(health_bp)
