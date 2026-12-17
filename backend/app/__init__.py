"""Gatherly Flask application factory."""
import os
from datetime import timedelta

from dotenv import load_dotenv
from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.engine import URL

db = SQLAlchemy()
jwt = JWTManager()


def create_app(config=None):
    load_dotenv()
    app = Flask(__name__)
    database_url = os.getenv("DATABASE_URL")
    # Docker Compose provides credentials separately so passwords containing
    # URL-reserved characters are escaped correctly by SQLAlchemy.
    db_user = os.getenv("DB_USER")
    db_password = os.getenv("DB_PASSWORD")
    db_name = os.getenv("DB_NAME")
    db_host = os.getenv("DB_HOST")
    db_port = os.getenv("DB_PORT")
    if all((db_user, db_password, db_name, db_host, db_port)):
        database_url = URL.create(
            "mysql+pymysql",
            username=db_user,
            password=db_password,
            host=db_host,
            port=int(db_port),
            database=db_name,
            query={"charset": "utf8mb4"},
        )
    app.config.update(
        SECRET_KEY=os.getenv("SECRET_KEY"),
        JWT_SECRET_KEY=os.getenv("JWT_SECRET_KEY"),
        SQLALCHEMY_DATABASE_URI=database_url,
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        JWT_ACCESS_TOKEN_EXPIRES=timedelta(hours=1),
    )
    if config:
        app.config.update(config)
    if not app.config.get("TESTING") and (not app.config.get("SECRET_KEY") or not app.config.get("JWT_SECRET_KEY") or not app.config.get("SQLALCHEMY_DATABASE_URI")):
        raise RuntimeError("Set SECRET_KEY, JWT_SECRET_KEY, and either DATABASE_URL or all DB_USER, DB_PASSWORD, DB_NAME, DB_HOST, and DB_PORT variables")
    db.init_app(app)
    jwt.init_app(app)
    CORS(app)

    from app.api.auth import auth_bp
    from app.api.events import events_bp
    from app.api.registrations import registrations_bp
    # Import every model before create_all so its table is present in db.metadata.
    # Models import `db` from this module, keeping all tables on this same instance.
    from app.models import Event, Registration, User  # noqa: F401
    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(events_bp, url_prefix="/api/events")
    app.register_blueprint(registrations_bp, url_prefix="/api/registrations")

    # Local development convenience. create_all is additive: it creates missing
    # tables and leaves existing tables/data intact. Never run this for tests.
    auto_create_tables = app.config.get(
        "GATHERLY_AUTO_CREATE_TABLES",
        os.getenv("GATHERLY_AUTO_CREATE_TABLES", "true").strip().lower() in {"1", "true", "yes", "on"},
    )
    if auto_create_tables and not app.config.get("TESTING"):
        try:
            with app.app_context():
                db.create_all()
            app.logger.info(
                "Gatherly database initialization complete (configured database; models: users, events, registrations)."
            )
            print("Gatherly database initialization complete: users, events, registrations are available.")
        except Exception as exc:
            app.logger.exception("Gatherly database initialization failed.")
            raise RuntimeError(
                "Gatherly could not initialize its database tables. Verify DATABASE_URL, "
                "that the MySQL server is running, and that the configured user can access database 'gatherly'."
            ) from exc

    @app.get("/api/health")
    def health():
        return {"status": "ok", "application": "Gatherly"}, 200

    @app.errorhandler(404)
    def not_found(_error):
        return {"error": "Resource not found"}, 404

    @app.errorhandler(500)
    def internal_error(_error):
        db.session.rollback()
        return {"error": "Internal server error"}, 500

    return app
