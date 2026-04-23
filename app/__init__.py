from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_migrate import Migrate
from flask_swagger_ui import get_swaggerui_blueprint

db = SQLAlchemy()
jwt = JWTManager()
migrate = Migrate()


def create_app(config_name="default"):
    app = Flask(__name__)

    from app.config import config
    app.config.from_object(config[config_name])

    db.init_app(app)
    jwt.init_app(app)
    migrate.init_app(app, db)

    # Swagger UI at /docs
    swaggerui_blueprint = get_swaggerui_blueprint(
        "/docs",
        "/static/swagger.json",
        config={"app_name": "Task Manager API"},
    )
    app.register_blueprint(swaggerui_blueprint, url_prefix="/docs")

    from .routes.auth import auth_bp
    from .routes.tasks import tasks_bp
    from .routes.users import users_bp

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(tasks_bp, url_prefix="/api/tasks")
    app.register_blueprint(users_bp, url_prefix="/api/users")

    @app.route("/health")
    def health():
        return {"status": "ok", "message": "Task Manager API is running"}, 200

    return app
