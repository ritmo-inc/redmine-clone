from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_migrate import Migrate  # 追加
from dotenv import load_dotenv
import os

load_dotenv()

db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = "users.login"
migrate = Migrate()  # 追加


def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")
    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("SQLALCHEMY_DATABASE_URI")

    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)  # 追加

    from app.users.route import users
    from app.main.routes import main
    from app.tasks.route import tasks

    app.register_blueprint(users)
    app.register_blueprint(main)
    app.register_blueprint(tasks)

    return app
