import os

from dotenv import load_dotenv
from flask import Flask
from flask_login import LoginManager
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy

load_dotenv()

db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = "users.login"
migrate = Migrate()


def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")
    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("SQLALCHEMY_DATABASE_URI")

    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)

    from app.main.routes import main
    from app.project.route import projects  # 追加
    from app.tasks.route import tasks
    from app.users.route import users

    app.register_blueprint(users)
    app.register_blueprint(main)
    app.register_blueprint(tasks)
    app.register_blueprint(projects)  # 追加

    return app
