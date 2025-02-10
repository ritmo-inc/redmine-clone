import os

from dotenv import load_dotenv
from flask import Flask
from flask_login import LoginManager
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy

load_dotenv()

db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = "user.login"
migrate = Migrate()


def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")
    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("SQLALCHEMY_DATABASE_URI")

    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)

    from app.main.route import main
    from app.project.route import project_bp
    from app.task.route import task_bp
    from app.user.route import user

    app.register_blueprint(user)
    app.register_blueprint(main)
    app.register_blueprint(task_bp)
    app.register_blueprint(project_bp, url_prefix="/projects")

    return app


from app.user.model import User


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))
