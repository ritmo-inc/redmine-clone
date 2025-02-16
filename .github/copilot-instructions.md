このリポジトリを新規に Flask で構築してください。UI は変更せず、Flask と Bootstrap を使用して同じ仕様を実現してください。以下の条件に従ってください。

条件
Flask での実装は最適な設計とコーディングを心がけてください。
app ディレクトリを作成し、models.py、forms.py、routes.py、main.py、init.py、seed.py に相当するファイルは各ドメインごとにフォルダ分けして格納してください。
templates ディレクトリは app ディレクトリ配下に配置し、HTML ファイルはドメインごとにフォルダ分けして整理してください。
Render というサービスにデプロイするための設定を行い、必要であれば.env.example に設定を書いてください。
環境構築方法を明確に記述した README を作成してください。
Flask での実装における一般的な.gitignore 設定を含め、以下の設定を追加してください。
.env

instance/
migrations/

.mypy_cache/

**/**pycache**/**
使用する Python のバージョンは 3.12.8、Poetry は 2.0.1 とし、asdf で設定してください。
seed.py で環境構築時にコマンドを実行すればテストに使えるシードデータがすべて入るようにしてください。
poetry.toml には以下の設定を必須としてください。
[virtualenvs]
in-project = true
VSCode の extensions.json、settings.json、launch.json を作成し、settings.json には Black や Mypy、Isort、Flake8 等での保存時のフォーマット設定を必須としてください。
GitHub Actions の ci.yml を作成してください。
エラーやバグがないようにし、3 人以上のレビュワーやテスターが確認するつもりで広い視野で確認してください。
プロの Flask や Python に精通しているエンジニアから見ても適切なコーディングを心がけてください。
リプレイス後の最適な copilot-instructions.md を.github ディレクトリ配下に作成してください。
以下に記載のあるライブラリは必ず Poetry でインストールしてください。
[project]
name = "redmine-clone"
version = "0.1.0"
description = ""
authors = [
{name = "KosukeIsogai", email = "kouiso@ritmo.co.jp"}
]
license = {text = "UNLICENSED"}
readme = "README.md"
requires-python = "3.12.8"
dependencies = [
"flask (>=3.1.0,<4.0.0)",
"flask-sqlalchemy (>=3.1.1,<4.0.0)",
"flask-login (>=0.6.3,<0.7.0)",
"python-dotenv (>=1.0.1,<2.0.0)",
"flask-wtf (>=1.2.2,<2.0.0)",
"flask-migrate (>=4.1.0,<5.0.0)",
"email-validator (>=2.2.0,<3.0.0)"
]

[build-system]
requires = ["poetry-core>=2.0.0,<3.0.0"]
build-backend = "poetry.core.masonry.api"

[tool.poetry]
package-mode = false
[tool.poetry.group.dev.dependencies]
flake8 = "^7.1.1"
isort = "^6.0.0"
mypy = "^1.15.0"

css は必要最低限にしていただき、bootstrap の記法でスタイルを実装するようにしてください。
できる限り vanila の javascript は使わず、bootstrap か flask の記法で対応してください。操作、の部分の編集や削除の見た目はアイコンを使っておしゃれに簡素に表示してください。 タスク一覧はカードビューは消して、リストビューだけにしてください。
チェックボックスがすべて押されたとき、全体のチェックボックスも自動で ON になるべきです。
ステータスのところや状態のところはバッジのような表示の仕方にしてください。

また、プロジェクトは該当のプロジェクトに遷移できるようにリンクを付けてください。

また、各行にチェックボックをつけて一括削除に対応してください。

Yagniの法則に従ってください。

# Redmine Clone Project Development Guidelines

## Project Overview

This is a Flask-based task management system inspired by Redmine. The project follows modern Python development practices and Flask application architecture patterns.

## Code Style & Standards

### Python

- Python version: 3.12.8
- Follow PEP 8 guidelines
- Use type hints for all function parameters and return values
- Keep functions focused and single-purpose
- Maximum line length: 88 characters (Black formatter default)

### Flask Specific

- Use Blueprint pattern for route organization
- Follow RESTful API design principles
- Implement proper error handling using Flask error handlers
- Use Flask-SQLAlchemy for database operations
- Implement proper form validation using WTForms

### Database

- Use migrations for all database changes
- Write meaningful migration messages
- Test migrations both up and down
- Keep models in domain-specific folders

### Templates

- Use template inheritance from base.html
- Implement proper CSRF protection
- Use Bootstrap 5 for styling
- Minimize custom CSS, prefer Bootstrap classes
- Keep JavaScript minimal, prefer Bootstrap's built-in functionality

### Testing

- Write tests for all new features
- Maintain test coverage above 80%
- Use pytest for testing
- Include both unit and integration tests

## Security Guidelines

- Always validate form input
- Use CSRF protection for all forms
- Implement proper user authentication
- Use secure password hashing
- Follow OWASP security guidelines
- Keep dependencies updated

## Git Workflow

- Use feature branches for new development
- Write meaningful commit messages
- Reference issue numbers in commits where applicable
- Keep commits focused and atomic
- Pull requests must pass all CI checks

## Project Structure

```
app/
├── __init__.py          # Application factory
├── config.py           # Configuration settings
├── models/            # Domain models
├── forms/             # WTForms classes
├── routes/            # Blueprint routes
├── templates/         # Jinja2 templates
└── static/            # Static files
```

## Development Setup

1. Use asdf for Python version management
2. Use Poetry for dependency management
3. Activate pre-commit hooks
4. Set up local environment variables

## Code Review Guidelines

- Check for type hints
- Verify error handling
- Ensure proper testing
- Review security implications
- Check for documentation
- Verify UI/UX consistency

## Performance Considerations

- Use database indexes appropriately
- Implement caching where beneficial
- Optimize database queries
- Monitor template rendering performance

## Documentation Requirements

- Update README.md for significant changes
- Document new API endpoints
- Include docstrings for all functions
- Keep requirements updated
- Document configuration changes
