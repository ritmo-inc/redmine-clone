# Day 25: 🔧 「安全第一！」エラーハンドリング

---

## 今日のゴール

エラーページと基本的なエラー処理・バリデーションを実装し、「プロのアプリみたいに安定動作」するシステムを完成させる

---

## なぜこれを学ぶのか？

どんなアプリケーションでも予期しないエラーは発生します。エラーが起きたときに「画面が真っ白になる」のではなく、「何が起きたのか」「次に何をすればいいのか」をユーザーに分かりやすく伝えることが重要です。

**例え話**: 電車の運行中止時に「申し訳ございません。只今システムエラーが発生しております。代替交通手段をご案内いたします」と案内されるように、エラー時も適切な案内が必要です。

---

## 実装内容

### 1. カスタムエラーページの作成

```html
<!-- app/templates/errors/400.html -->
{% extends "base.html" %} {% block title %}400 - 不正なリクエスト{% endblock %}
{% block content %}
<div class="container py-5">
  <div class="row justify-content-center">
    <div class="col-md-6 text-center">
      <div class="mb-4">
        <div class="display-1 text-warning">⚠️</div>
        <h1 class="h2 text-muted">400 - 不正なリクエスト</h1>
      </div>

      <div class="card">
        <div class="card-body">
          <h5 class="card-title">申し訳ございません</h5>
          <p class="card-text">
            送信されたリクエストに問題があります。<br />
            入力内容を確認して、もう一度お試しください。
          </p>

          <div class="mt-4">
            <a
              href="javascript:history.back()"
              class="btn btn-outline-primary me-2"
            >
              ← 前のページに戻る
            </a>
            <a href="{{ url_for('main.home') }}" class="btn btn-primary">
              🏠 ホームに戻る
            </a>
          </div>
        </div>
      </div>

      <div class="mt-4">
        <small class="text-muted">
          問題が続く場合は、管理者にお問い合わせください。
        </small>
      </div>
    </div>
  </div>
</div>
{% endblock %}
```

```html
<!-- app/templates/errors/403.html -->
{% extends "base.html" %} {% block title %}403 - アクセス拒否{% endblock %} {%
block content %}
<div class="container py-5">
  <div class="row justify-content-center">
    <div class="col-md-6 text-center">
      <div class="mb-4">
        <div class="display-1 text-danger">🚫</div>
        <h1 class="h2 text-muted">403 - アクセス拒否</h1>
      </div>

      <div class="card">
        <div class="card-body">
          <h5 class="card-title">アクセス権限がありません</h5>
          <p class="card-text">
            このページまたは機能にアクセスする権限がありません。<br />
            適切な権限を持つアカウントでログインしてください。
          </p>

          <div class="mt-4">
            {% if current_user.is_authenticated %}
            <a href="{{ url_for('main.home') }}" class="btn btn-primary">
              🏠 ホームに戻る
            </a>
            {% else %}
            <a href="{{ url_for('auth.login') }}" class="btn btn-primary me-2">
              🔑 ログイン
            </a>
            <a
              href="{{ url_for('main.home') }}"
              class="btn btn-outline-primary"
            >
              🏠 ホームに戻る
            </a>
            {% endif %}
          </div>
        </div>
      </div>
    </div>
  </div>
</div>
{% endblock %}
```

```html
<!-- app/templates/errors/404.html -->
{% extends "base.html" %} {% block title %}404 - ページが見つかりません{%
endblock %} {% block content %}
<div class="container py-5">
  <div class="row justify-content-center">
    <div class="col-md-6 text-center">
      <div class="mb-4">
        <div class="display-1">🔍</div>
        <h1 class="h2 text-muted">404 - ページが見つかりません</h1>
      </div>

      <div class="card">
        <div class="card-body">
          <h5 class="card-title">お探しのページは見つかりませんでした</h5>
          <p class="card-text">
            URLが間違っているか、ページが移動または削除された可能性があります。
          </p>

          <div class="mt-4">
            <a
              href="javascript:history.back()"
              class="btn btn-outline-primary me-2"
            >
              ← 前のページに戻る
            </a>
            <a href="{{ url_for('main.home') }}" class="btn btn-primary">
              🏠 ホームに戻る
            </a>
          </div>

          <!-- 検索機能がある場合 -->
          {% if url_for('search.index') %}
          <div class="mt-3">
            <p class="text-muted">または、検索してみてください：</p>
            <form
              method="GET"
              action="{{ url_for('search.index') }}"
              class="d-flex"
            >
              <input
                type="text"
                class="form-control me-2"
                name="q"
                placeholder="検索キーワード"
              />
              <button type="submit" class="btn btn-outline-secondary">
                🔍
              </button>
            </form>
          </div>
          {% endif %}
        </div>
      </div>
    </div>
  </div>
</div>
{% endblock %}
```

```html
<!-- app/templates/errors/500.html -->
{% extends "base.html" %} {% block title %}500 - サーバーエラー{% endblock %} {%
block content %}
<div class="container py-5">
  <div class="row justify-content-center">
    <div class="col-md-6 text-center">
      <div class="mb-4">
        <div class="display-1 text-danger">💥</div>
        <h1 class="h2 text-muted">500 - サーバーエラー</h1>
      </div>

      <div class="card">
        <div class="card-body">
          <h5 class="card-title">申し訳ございません</h5>
          <p class="card-text">
            サーバーで予期しないエラーが発生しました。<br />
            しばらく待ってから再度お試しください。
          </p>

          <div class="mt-4">
            <button
              onclick="location.reload()"
              class="btn btn-outline-primary me-2"
            >
              🔄 ページを再読み込み
            </button>
            <a href="{{ url_for('main.home') }}" class="btn btn-primary">
              🏠 ホームに戻る
            </a>
          </div>
        </div>
      </div>

      <div class="mt-4">
        <small class="text-muted">
          エラーコード: 500<br />
          時刻: {{ moment().format('YYYY-MM-DD HH:mm:ss') }}<br />
          問題が続く場合は、管理者にお問い合わせください。
        </small>
      </div>
    </div>
  </div>
</div>
{% endblock %}
```

### 2. エラーハンドラーの実装

```python
# app/core/error_handler.py
"""
Day 25: エラーハンドリングシステム

【初心者向け解説】
アプリケーションで発生するエラーを適切に処理し、
ユーザーにわかりやすいエラーページを表示します。
"""

from flask import render_template, request, current_app
from werkzeug.exceptions import HTTPException
import logging

class ErrorHandler:
    """エラーハンドリングクラス"""

    @staticmethod
    def register_error_handlers(app):
        """エラーハンドラーを登録"""

        @app.errorhandler(400)
        def bad_request(error):
            """400 - 不正なリクエスト"""
            current_app.logger.warning(f"400 Error: {request.url} - {error}")
            return render_template('errors/400.html'), 400

        @app.errorhandler(403)
        def forbidden(error):
            """403 - アクセス拒否"""
            current_app.logger.warning(f"403 Error: {request.url} - User: {getattr(request, 'user', 'Anonymous')}")
            return render_template('errors/403.html'), 403

        @app.errorhandler(404)
        def not_found(error):
            """404 - ページが見つからない"""
            current_app.logger.info(f"404 Error: {request.url}")
            return render_template('errors/404.html'), 404

        @app.errorhandler(500)
        def internal_error(error):
            """500 - サーバーエラー"""
            current_app.logger.error(f"500 Error: {request.url} - {error}")
            # データベースのロールバック
            from app import db
            db.session.rollback()
            return render_template('errors/500.html'), 500

        @app.errorhandler(Exception)
        def handle_exception(error):
            """未処理の例外をキャッチ"""
            # HTTPエラーの場合はそのまま処理
            if isinstance(error, HTTPException):
                return error

            # その他の例外は500エラーとして処理
            current_app.logger.error(f"Unhandled Exception: {request.url} - {error}", exc_info=True)
            from app import db
            db.session.rollback()
            return render_template('errors/500.html'), 500


def log_error(error_type, message, extra_info=None):
    """エラーログを記録"""
    log_message = f"[{error_type}] {message}"
    if extra_info:
        log_message += f" - Extra: {extra_info}"

    current_app.logger.error(log_message)
```

### 3. フォームバリデーション強化

```python
# app/core/validators.py
"""
Day 25: カスタムバリデーター

【初心者向け解説】
フォーム入力の検証ルールを定義し、
不正なデータの入力を防ぎます。
"""

from wtforms.validators import ValidationError
from wtforms import StringField, TextAreaField
import re

class CustomValidators:
    """カスタムバリデーター集"""

    @staticmethod
    def safe_string(form, field):
        """安全な文字列かチェック（XSS対策）"""
        dangerous_chars = ['<script', '</script', 'javascript:', 'onclick=', 'onerror=']
        value = field.data.lower() if field.data else ''

        for dangerous in dangerous_chars:
            if dangerous in value:
                raise ValidationError('入力に使用できない文字が含まれています')

    @staticmethod
    def project_name_validator(form, field):
        """プロジェクト名のバリデーション"""
        if not field.data:
            return

        # 文字数チェック
        if len(field.data) < 2:
            raise ValidationError('プロジェクト名は2文字以上で入力してください')

        if len(field.data) > 100:
            raise ValidationError('プロジェクト名は100文字以内で入力してください')

        # 不正文字チェック
        if not re.match(r'^[a-zA-Z0-9ぁ-んァ-ヶー一-龯\s\-_\.]+$', field.data):
            raise ValidationError('プロジェクト名に使用できない文字が含まれています')

    @staticmethod
    def task_title_validator(form, field):
        """タスクタイトルのバリデーション"""
        if not field.data:
            return

        # 文字数チェック
        if len(field.data.strip()) < 1:
            raise ValidationError('タスクタイトルを入力してください')

        if len(field.data) > 200:
            raise ValidationError('タスクタイトルは200文字以内で入力してください')

        # 空白のみのチェック
        if not field.data.strip():
            raise ValidationError('タスクタイトルが空白のみです')


def validate_and_clean_input(data, field_type='text'):
    """入力データの検証とクリーニング"""
    if not data:
        return data

    # 基本的なクリーニング
    cleaned = data.strip()

    # フィールドタイプ別の処理
    if field_type == 'email':
        cleaned = cleaned.lower()
    elif field_type == 'name':
        # 名前の場合は最初の文字を大文字に
        cleaned = cleaned.title()

    return cleaned
```

### 4. 安全なデータベース操作

```python
# app/core/database_helper.py
"""
Day 25: 安全なデータベース操作

【初心者向け解説】
データベース操作時のエラーハンドリングと
安全な操作を提供します。
"""

from app import db
from flask import current_app, flash
from sqlalchemy.exc import SQLAlchemyError
from contextlib import contextmanager

@contextmanager
def safe_db_operation():
    """安全なデータベース操作のコンテキストマネージャー"""
    try:
        yield
        db.session.commit()
    except SQLAlchemyError as e:
        db.session.rollback()
        current_app.logger.error(f"Database error: {e}")
        flash('データベースエラーが発生しました。もう一度お試しください。', 'danger')
        raise
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Unexpected error: {e}")
        flash('予期しないエラーが発生しました。', 'danger')
        raise


def safe_create(model_instance):
    """安全なレコード作成"""
    try:
        with safe_db_operation():
            db.session.add(model_instance)
        return True, None
    except Exception as e:
        return False, str(e)


def safe_update(model_instance, **kwargs):
    """安全なレコード更新"""
    try:
        with safe_db_operation():
            for key, value in kwargs.items():
                if hasattr(model_instance, key):
                    setattr(model_instance, key, value)
        return True, None
    except Exception as e:
        return False, str(e)


def safe_delete(model_instance):
    """安全なレコード削除"""
    try:
        with safe_db_operation():
            db.session.delete(model_instance)
        return True, None
    except Exception as e:
        return False, str(e)
```

### 5. フロントエンドでのエラー処理

```html
<!-- app/templates/base.html に追加 -->
<!-- エラーメッセージ表示の改善 -->
{% with messages = get_flashed_messages(with_categories=true) %} {% if messages
%}
<div class="container mt-3">
  {% for category, message in messages %}
  <div
    class="alert alert-{{ 'danger' if category == 'error' else category }} alert-dismissible fade show"
    role="alert"
  >
    {% if category == 'error' or category == 'danger' %}
    <i class="fas fa-exclamation-triangle me-2"></i>
    {% elif category == 'success' %}
    <i class="fas fa-check-circle me-2"></i>
    {% elif category == 'warning' %}
    <i class="fas fa-exclamation-circle me-2"></i>
    {% else %}
    <i class="fas fa-info-circle me-2"></i>
    {% endif %} {{ message }}
    <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
  </div>
  {% endfor %}
</div>
{% endif %} {% endwith %}

<!-- JavaScript でのエラーハンドリング -->
<script>
  // フォーム送信時のエラーハンドリング
  document.addEventListener("DOMContentLoaded", function () {
    // 全てのフォームにエラーハンドリングを追加
    const forms = document.querySelectorAll("form");
    forms.forEach((form) => {
      form.addEventListener("submit", function (e) {
        // 必須フィールドのチェック
        const requiredFields = form.querySelectorAll("[required]");
        let hasError = false;

        requiredFields.forEach((field) => {
          if (!field.value.trim()) {
            field.classList.add("is-invalid");
            hasError = true;
          } else {
            field.classList.remove("is-invalid");
          }
        });

        if (hasError) {
          e.preventDefault();
          showErrorMessage("必須項目をすべて入力してください");
        }
      });
    });

    // Ajaxリクエストのエラーハンドリング
    function handleAjaxError(xhr, status, error) {
      let message = "通信エラーが発生しました";

      if (xhr.status === 403) {
        message = "アクセス権限がありません";
      } else if (xhr.status === 404) {
        message = "要求されたリソースが見つかりません";
      } else if (xhr.status >= 500) {
        message = "サーバーエラーが発生しました";
      }

      showErrorMessage(message);
    }

    // エラーメッセージ表示関数
    function showErrorMessage(message) {
      const alertDiv = document.createElement("div");
      alertDiv.className = "alert alert-danger alert-dismissible fade show";
      alertDiv.innerHTML = `
            <i class="fas fa-exclamation-triangle me-2"></i>
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;

      const container = document.querySelector(".container");
      if (container) {
        container.insertBefore(alertDiv, container.firstChild);
      }
    }

    // 成功メッセージの自動非表示
    setTimeout(() => {
      const successAlerts = document.querySelectorAll(".alert-success");
      successAlerts.forEach((alert) => {
        alert.style.transition = "opacity 0.5s";
        alert.style.opacity = "0";
        setTimeout(() => alert.remove(), 500);
      });
    }, 5000);
  });
</script>
```

---

## ポイント解説

### 1. エラーページの設計思想

**ユーザーフレンドリー**: 技術的な詳細ではなく、ユーザーが理解しやすい説明を提供。

**次のアクションの提示**: エラーが起きた後に「何をすればいいか」を明確に示す。

### 2. ログとデバッグ

**適切なログレベル**: INFO、WARNING、ERROR を使い分けて、問題の重要度を分類。

**詳細な情報記録**: エラー発生時の URL、ユーザー情報、時刻などを記録。

### 3. 防御的プログラミング

**入力検証**: ユーザーからの入力は信頼せず、必ず検証してからデータベースに保存。

**例外処理**: 想定外のエラーが発生しても、アプリケーション全体がクラッシュしないよう対策。

---

## 動作確認

### 1. エラーページの表示確認

1. 存在しない URL にアクセスして 404 ページが表示されることを確認
2. 権限のないページにアクセスして 403 ページが表示されることを確認

### 2. フォームバリデーションの確認

1. 必須項目を空にしてフォーム送信してエラーメッセージが表示されることを確認
2. 不正な文字を入力してバリデーションエラーが発生することを確認

---

## 今日の成果

🎉 **安定したアプリケーションが完成！**

**完成した機能**:

- カスタムエラーページ
- 包括的なエラーハンドリング
- フォームバリデーション強化
- 安全なデータベース操作

**実用性**: ★★★★★ - 本番運用に必須の安定性機能

**明日への期待**: Day 26 では個人専用のマイページ機能を作成して、ユーザー体験をさらに向上させます！

---

## まとめ

- エラー時の適切な案内でユーザビリティが向上した
- 包括的なエラーハンドリングでアプリケーションが安定した
- フォームバリデーションでデータの整合性が確保された
- 防御的プログラミングの重要性を学んだ

**プロフェッショナルな品質**: エラーハンドリングにより、商用アプリケーションレベルの安定性と信頼性を実現しました！
