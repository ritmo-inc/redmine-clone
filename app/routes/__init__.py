"""Routes package initialization."""

# Routes are registered in app/__init__.py

# Import all Blueprint objects for easy access
from .main import main_bp as main
from .project import project_bp
from .report import report_bp
from .task import task_bp
from .timelog import timelog_bp
from .user import user_bp

__all__ = ["main", "project_bp", "report_bp", "task_bp", "timelog_bp", "user_bp"]
