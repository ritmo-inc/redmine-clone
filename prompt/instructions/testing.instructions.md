---
applyTo: "tests/**/*.py"
---

# TDD & Testing Rules

## Mandatory Requirements

### 1. TDD-Centric Workflow

**All implementations must proceed with TDD (Test-Driven Development).**

#### RED → GREEN → REFACTOR Cycle

1. **RED Phase**: Clarify requirements → Design test cases (Normal, Edge, Error) → Write failing test → Confirm RED
2. **GREEN Phase**: Minimal implementation to pass test → Confirm GREEN → Confirm all tests pass
3. **REFACTOR Phase**: Improve code quality (DRY, naming, complexity) → Rerun tests → Confirm coverage ≥ 80%

### 2. Test Coverage Requirements

**Minimum 80% test coverage is mandatory.**

```bash
poetry run pytest --cov=app --cov-report=term-missing
# Requirements: Statements ≥ 80%, Branches ≥ 80%, Functions ≥ 80%, Lines ≥ 80%
```

**Critical parts (authentication, payment, personal information handling, etc.) require 100% coverage.**

### 3. Test-First Principle

```
❌ Prohibited: Write implementation → Add tests later
✅ Correct: Write test (confirm fail) → Write implementation (confirm pass) → Refactor (confirm pass)
```

## Test Quality Standards

### 1. AAA Pattern Mandatory

```python
def test_register_creates_user(client, db_session):
    # Arrange
    form = {"username": "alice", "email": "alice@example.com", "password": "pw12345678"}

    # Act
    response = client.post("/register", data=form, follow_redirects=True)

    # Assert
    assert response.status_code == 200
    assert db_session.query(User).filter_by(username="alice").one()
```

### 2. Test Naming Convention

```python
# ✅ Good: test_<対象>_<条件>_<期待する振る舞い>
def test_get_user_with_valid_id_returns_user(): ...
def test_get_user_with_unknown_id_returns_404(): ...

# ❌ Bad: Ambiguous
def test_user(): ...
```

### 3. Edge Case Coverage

**Test edge cases for all functions**: Normal cases, boundary values, error cases.

### 4. Appropriate Mocking

**External dependencies should be properly mocked.** No actual DB access in unit tests.

### 5. Test Independence

**Tests should be order-independent and executable independently.**

## Best Practices

- **Small Steps**: One test focuses on one concern
- **Readability**: Test code has same quality as production code
- **Speed**: All tests run in seconds
- **Reliability**: Eliminate non-deterministic tests
- **Maintainability**: If test breaks, suspect implementation problem
