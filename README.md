# Redmine Clone

A Flask-based task management system inspired by Redmine, built with modern Python practices and Bootstrap 5.

## Features

- User Authentication and Authorization
- Project Management
- Task Tracking
- Time Logging
- Report Generation
- RESTful API Design
- Bootstrap 5 UI

## Requirements

- Python 3.12.8
- Poetry 2.0.1
- SQLite3

## Quick Start

### Using asdf

```bash
# Install asdf if you haven't already
git clone https://github.com/asdf-vm/asdf.git ~/.asdf --branch v0.13.1

# Add to your shell (for bash)
echo '. "$HOME/.asdf/asdf.sh"' >> ~/.bashrc
echo '. "$HOME/.asdf/completions/asdf.bash"' >> ~/.bashrc

# Add Python plugin
asdf plugin add python

# Install Python 3.12.8
asdf install python 3.12.8
asdf global python 3.12.8

# Install Poetry
curl -sSL https://install.python-poetry.org | python3 -
```

### Project Setup

1. Clone the repository:

   ```bash
   git clone https://github.com/yourusername/redmine-clone.git
   cd redmine-clone
   ```

2. Install dependencies:

   ```bash
   poetry install
   ```

3. Create environment file:

   ```bash
   cp .env.example .env
   ```

4. Initialize the database:

   ```bash
   poetry run flask db upgrade
   ```

5. Load sample data (optional):

   ```bash
   poetry run python -m app.seed
   ```

6. Run the development server:
   ```bash
   poetry run flask run
   ```

The application will be available at http://localhost:5000

## Development

### VSCode Setup

1. Install recommended extensions:

   - Open VSCode
   - Press Ctrl/Cmd + Shift + P
   - Type "Show Recommended Extensions"
   - Install all recommended extensions

2. Configure Python interpreter:
   - Press Ctrl/Cmd + Shift + P
   - Type "Python: Select Interpreter"
   - Choose the interpreter from .venv folder

### Running Tests

```bash
poetry run pytest
```

With coverage:

```bash
poetry run pytest --cov=app --cov-report=term-missing
```

### Code Quality

Format code:

```bash
poetry run black .
poetry run isort .
```

Run linters:

```bash
poetry run flake8 .
poetry run mypy .
```

### Pre-commit Hooks

Install pre-commit hooks:

```bash
poetry run pre-commit install
```

## Database Migrations

Create a migration:

This project is unlicensed - see the [LICENSE](LICENSE) file for details.## License5. Create a Pull Request4. Push to the branch3. Commit your changes2. Create your feature branch1. Fork the repository## Contributing- Password: password- Email: admin@example.comAfter running seed script:## Default Login - `DATABASE_URL`: your-database-url - `SECRET_KEY`: your-secret-key - `PYTHON_VERSION`: 3.12.84. Add environment variables:3. Connect your forked repository2. Create a new Web Service on Render1. Fork this repository### Render## Deployment`└── static/            # Static assets├── templates/         # Jinja2 templates├── timelog/           # Time tracking├── task/              # Task management├── project/            # Project management├── user/               # User management├── core/               # Core functionality├── __init__.py          # Application factoryapp/`## Project Structure`poetry run flask db downgrade`bashRevert migrations:`poetry run flask db upgrade`bashApply migrations:`poetry run flask db migrate -m "migration description"`bash
