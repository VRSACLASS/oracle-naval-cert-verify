import os
from flask import Flask


def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("SESSION_SECRET", "dev-secret-key")
    app.config["DATABASE"] = os.path.join(app.instance_path, "certificates.db")
    app.config["BASE_URL"] = "https://cert-verify-system-oracle-naval-class.replit.app"

    os.makedirs(app.instance_path, exist_ok=True)
    os.makedirs(os.path.join(app.static_folder, "qrcodes"), exist_ok=True)

    from app.database import init_db

    init_db(app)

    from app.routes import main_bp

    app.register_blueprint(main_bp)

    return app
