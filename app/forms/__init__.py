"""Forms package initialization."""

from app.forms.project import ProjectForm
from app.forms.task import TaskForm
from app.forms.user import LoginForm, RegistrationForm

__all__ = ["LoginForm", "RegistrationForm", "ProjectForm", "TaskForm"]
