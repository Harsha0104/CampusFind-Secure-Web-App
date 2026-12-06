from pathlib import Path

from flask import Flask

from campusfind.extensions import csrf, db, login_manager
from campusfind.security import set_security_headers


def create_app(config_object="config.Config"):
    app = Flask(
        __name__,
        instance_relative_config=True,
        template_folder="templates",
        static_folder="static",
    )
    app.config.from_object(config_object)

    Path(app.instance_path).mkdir(parents=True, exist_ok=True)

    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    from campusfind.admin_routes import admin_bp
    from campusfind.auth import auth_bp
    from campusfind.items import items_bp
    from campusfind.main import main_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(items_bp)
    app.register_blueprint(admin_bp)

    @app.after_request
    def apply_security_headers(response):
        return set_security_headers(response)

    with app.app_context():
        from campusfind import models  # noqa: F401

        db.create_all()

    return app
