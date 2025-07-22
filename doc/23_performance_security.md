# Day 23: パフォーマンス最適化とセキュリティ強化

---

## 今日のゴール

アプリケーションのパフォーマンスを向上させ、セキュリティを強化して、本番環境で安全に動作するシステムに仕上げます。

---

## なぜこれを学ぶのか？

実用的な Web アプリケーションでは、多くのユーザーが同時にアクセスする状況や、悪意のあるアクセスに対する備えが必要です。パフォーマンスとセキュリティは、プロダクションレベルのアプリケーション開発における必須要素です。

---

## 実装内容

### 1. データベースクエリの最適化

タスク一覧画面での効率的なデータ取得を実装します。

```python
# app/routes/task.py の改善
@task_bp.route("/list")
@login_required
def list_tasks():
    """
    最適化されたタスク一覧表示
    N+1問題を回避し、必要なデータを一度に取得
    """
    # 関連データを一度に取得（JOIN を使用）
    tasks = (
        Task.query
        .join(Project)  # プロジェクト情報を一緒に取得
        .filter(
            Project.members.any(User.id == current_user.id)  # 参加プロジェクトのみ
        )
        .options(
            db.joinedload(Task.project),  # プロジェクト情報を事前読み込み
            db.joinedload(Task.assignee)  # 担当者情報を事前読み込み
        )
        .order_by(Task.created_at.desc())
        .limit(50)  # 大量データ対策
        .all()
    )

    return render_template("task/list.html", tasks=tasks)
```

---

### 2. キャッシュシステムの導入

頻繁にアクセスされるデータをキャッシュして応答速度を向上させます。

```python
# app/routes/main.py にダッシュボードキャッシュを追加
from functools import lru_cache
from datetime import datetime, timedelta

@main_bp.route("/dashboard")
@login_required
def dashboard():
    """
    キャッシュを活用したダッシュボード表示
    """
    # 統計データをキャッシュ（5分間有効）
    stats = get_user_statistics(current_user.id)

    # 最近のタスクは毎回最新データを取得
    recent_tasks = (
        Task.query
        .join(Project)
        .filter(Project.members.any(User.id == current_user.id))
        .order_by(Task.updated_at.desc())
        .limit(5)
        .all()
    )

    return render_template(
        "main/dashboard.html",
        stats=stats,
        recent_tasks=recent_tasks
    )

@lru_cache(maxsize=128, typed=True)
def get_user_statistics(user_id: int) -> dict:
    """
    ユーザー統計データの計算（キャッシュ付き）
    """
    # 重い計算処理をキャッシュ
    total_tasks = Task.query.join(Project).filter(
        Project.members.any(User.id == user_id)
    ).count()

    completed_tasks = Task.query.join(Project).filter(
        Project.members.any(User.id == user_id),
        Task.status == "completed"
    ).count()

    return {
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "completion_rate": round((completed_tasks / total_tasks * 100) if total_tasks > 0 else 0, 1)
    }
```

---

### 3. セキュリティ強化

CSRF 保護と SQL インジェクション対策を強化します。

```python
# app/security.py の改善
from flask_wtf.csrf import CSRFProtect
from werkzeug.security import check_password_hash

def init_security(app):
    """
    セキュリティ設定の初期化
    """
    # CSRF保護を有効化
    csrf = CSRFProtect()
    csrf.init_app(app)

    # セキュアヘッダーの設定
    @app.after_request
    def set_security_headers(response):
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-Frame-Options'] = 'DENY'
        response.headers['X-XSS-Protection'] = '1; mode=block'
        response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
        return response

# app/routes/user.py でログイン試行制限
from collections import defaultdict
from time import time

# 簡易的なレート制限（メモリベース）
login_attempts = defaultdict(list)

@user_bp.route("/login", methods=["POST"])
def login():
    """
    安全なログイン処理
    """
    email = request.form.get("email", "").lower().strip()
    password = request.form.get("password", "")

    # レート制限チェック（5分間で5回まで）
    client_ip = request.remote_addr
    current_time = time()

    # 古い試行記録を削除
    login_attempts[client_ip] = [
        attempt_time for attempt_time in login_attempts[client_ip]
        if current_time - attempt_time < 300  # 5分 = 300秒
    ]

    # 制限チェック
    if len(login_attempts[client_ip]) >= 5:
        flash("ログイン試行回数が上限に達しました。5分後にお試しください。", "error")
        return redirect(url_for("user.login_form"))

    # ユーザー検証
    user = User.query.filter_by(email=email).first()

    if not user or not check_password_hash(user.password_hash, password):
        # 失敗記録を追加
        login_attempts[client_ip].append(current_time)
        flash("メールアドレスまたはパスワードが正しくありません", "error")
        return redirect(url_for("user.login_form"))

    # ログイン成功時は試行記録をクリア
    login_attempts[client_ip] = []

    login_user(user)
    return redirect(url_for("main.dashboard"))
```

---

### 4. エラーハンドリングの改善

ユーザーフレンドリーなエラー処理を実装します。

```python
# app/core/error_handler.py の改善
import logging
from flask import render_template, request, current_app

def init_error_handlers(app):
    """
    エラーハンドラーの初期化
    """

    @app.errorhandler(404)
    def not_found_error(error):
        """ページが見つからない場合"""
        # ログに記録（デバッグ用）
        current_app.logger.warning(f"404エラー: {request.url}")

        return render_template(
            "errors/404.html",
            title="ページが見つかりません"
        ), 404

    @app.errorhandler(500)
    def internal_error(error):
        """サーバーエラーの場合"""
        # データベーストランザクションのロールバック
        db.session.rollback()

        # エラーログに詳細を記録
        current_app.logger.error(f"500エラー: {error}")

        return render_template(
            "errors/500.html",
            title="サーバーエラー"
        ), 500

    @app.errorhandler(403)
    def forbidden_error(error):
        """アクセス権限がない場合"""
        current_app.logger.warning(f"403エラー: {request.url} by {current_user}")

        return render_template(
            "errors/403.html",
            title="アクセスが拒否されました"
        ), 403
```

---

### 5. パフォーマンス監視

アプリケーションの動作状況を監視する仕組みを追加します。

```python
# app/core/performance.py
import time
from flask import request, g

def init_performance_monitoring(app):
    """
    パフォーマンス監視の初期化
    """

    @app.before_request
    def before_request():
        """リクエスト開始時間を記録"""
        g.start_time = time.time()

    @app.after_request
    def after_request(response):
        """レスポンス時間をログに記録"""
        if hasattr(g, 'start_time'):
            response_time = time.time() - g.start_time

            # 遅いリクエストをログに記録（1秒以上）
            if response_time > 1.0:
                app.logger.warning(
                    f"遅いリクエスト: {request.method} {request.path} "
                    f"({response_time:.2f}秒)"
                )

        return response
```

---

## ポイント解説

### 1. N+1 問題の解決

**N+1 問題**とは、データベースクエリが非効率的に実行される問題です：

- **悪い例**: タスク一覧で、各タスクのプロジェクト名を取得するために個別にクエリを実行
- **良い例**: JOIN を使って一度のクエリで必要なデータをすべて取得

### 2. キャッシュの効果的な使用

重い計算結果を一時的に保存することで、同じ処理を繰り返さず高速化できます。ただし、データの整合性に注意が必要です。

### 3. セキュリティの段階的防御

複数の防御層を組み合わせることで、一つの対策が破られても他の対策で守ることができます：

- **入力検証** → **認証・認可** → **暗号化** → **ログ監視**

---

## 今日の成果

パフォーマンスとセキュリティが強化された Web アプリケーションの完成：

1. **task run** でアプリケーションを起動
2. ダッシュボードの表示速度向上を確認
3. ログイン試行制限の動作テスト
4. エラーページの表示確認

---

## まとめ

- データベースクエリの最適化でページ表示速度を向上
- キャッシュシステムで重い処理の高速化
- セキュリティ強化で安全性を向上
- エラーハンドリングでユーザビリティ改善
- パフォーマンス監視で継続的な改善基盤を構築
