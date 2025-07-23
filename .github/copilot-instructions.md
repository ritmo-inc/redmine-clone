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
使用する Python のバージョンは 3.11.11、Poetry は 2.0.1 とし、asdf で設定してください。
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
requires-python = "3.11.11"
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

Yagni の法則に従ってください。

# Redmine Clone Project Development Guidelines

## Project Overview

This is a Flask-based task management system inspired by Redmine. The project aims to provide a simple but effective task management solution following modern Python development practices.

## Code Architecture

### Directory Structure

```
app/
├── __init__.py          # Application factory and configuration
├── core/               # Core functionality and utilities
├── user/               # User management module
├── project/            # Project management module
├── task/              # Task management module
├── timelog/           # Time tracking module
├── templates/         # Jinja2 templates
└── static/            # Static assets
```

### Design Patterns

- Use Flask Blueprints for modular code organization
- Follow Repository pattern for database operations
- Implement Service Layer pattern for business logic
- Use Flask-SQLAlchemy for ORM
- Implement proper form validation using WTForms

### Database Design

- Use meaningful table names and relationships
- Implement proper foreign key constraints
- Use appropriate indexes for performance
- Follow SQLAlchemy best practices
- Use migrations for schema changes

## Coding Standards

### Python Style

- Follow PEP 8 guidelines
- Use type hints consistently
- Maximum line length: 88 characters (Black default)
- Use docstrings for all public functions/classes
- Keep functions focused and single-purpose

### Flask Guidelines

- Use application factory pattern
- Organize routes using Blueprints
- Implement proper error handling
- Use Flask-Login for authentication
- Follow RESTful principles where applicable

### Template Guidelines

- Use template inheritance
- Keep logic out of templates
- Use Bootstrap classes consistently
- Minimize custom CSS
- Follow ARIA accessibility guidelines

## Security Best Practices

- Always validate user input
- Use CSRF protection
- Implement proper authentication
- Follow secure password practices
- Sanitize user-generated content
- Use secure session configuration

## Testing Strategy

### Unit Tests

- Test all models and forms
- Mock external dependencies
- Use pytest fixtures effectively
- Test edge cases
- Maintain high coverage

### Integration Tests

- Test API endpoints
- Verify database operations
- Check authentication flows
- Test form submissions
- Validate error handling

## Performance Considerations

- Use database indexes appropriately
- Implement proper query optimization
- Follow SQLAlchemy performance best practices
- Monitor template rendering performance
- Use efficient database relationships

## Documentation Requirements

- Keep README.md updated
- Document API endpoints
- Include docstrings
- Document configuration options
- Maintain change log

## Development Workflow

1. Create feature branch
2. Write tests first (TDD)
3. Implement feature
4. Run linters and formatters
5. Submit pull request
6. Get code review
7. Address feedback
8. Merge to main

## Tools and Commands

### Development Setup

```bash
poetry install
poetry run flask db upgrade
poetry run python -m app.seed
```

### Running Tests

```bash
poetry run pytest
```

### Code Formatting

```bash
poetry run black .
poetry run isort .
```

### Type Checking

```bash
poetry run mypy .
```

## Deployment Guidelines

- Use environment variables for configuration
- Follow 12-factor app principles
- Document deployment steps
- Use proper logging configuration
- Implement health checks
- Monitor application metrics

## Error Handling

- Use appropriate HTTP status codes
- Implement proper exception handling
- Log errors appropriately
- Provide user-friendly error messages
- Handle edge cases gracefully

Remember:

- Keep it simple (KISS principle)
- Don't repeat yourself (DRY principle)
- You aren't gonna need it (YAGNI principle)
- Write code for maintainability
- Think about security first

---

## ショートカットエイリアス

以下のエイリアスコマンドを使用して、開発効率を向上させることができます：

- `/update-rules`: **これまでの会話内容を分析し、出てきた新しいルールや改善点を整理してまとめ、追加内容を提示して承認を得てからcopilot-instructions.mdに追加する**
- `/renew`: **copilot-instructions.mdの内容を一切変更せず、AIが理解しやすい文章構造に整理・最適化する（指示の追加・削除・意味変更は絶対禁止）**
