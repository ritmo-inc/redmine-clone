# 🔧 上級者向けトラブルシューティング

## 🎯 このページについて

30 日間の学習で遭遇する**より高度な問題**と解決方法をまとめました。基本的な FAQ で解決しない場合は、こちらを確認してください。

---

## 🏗️ **アーキテクチャ・設計に関する問題**

### ❓ A1: Blueprint 登録エラー

**症状**:

```
AssertionError: View function mapping is overwriting an existing endpoint function
```

**原因**: 同じ名前のルート関数が複数の Blueprint で定義されている

**解決方法**:

```python
# ❌ 間違い（複数のBlueprintで同じ関数名）
# user.py
@user_bp.route('/list')
def list():
    pass

# task.py
@task_bp.route('/list')
def list():  # 同じ名前でエラー
    pass

# ✅ 正しい（Blueprint毎に固有の関数名）
# user.py
@user_bp.route('/list')
def user_list():
    pass

# task.py
@task_bp.route('/list')
def task_list():
    pass
```

---

### ❓ A2: データベース関連付けエラー

**症状**:

```
sqlalchemy.exc.InvalidRequestError: Object '<Task at 0x...>' is already attached to session
```

**原因**: セッション管理の問題

**解決方法**:

```python
# ❌ 間違い
def update_task(task_id, data):
    task = Task.query.get(task_id)
    # 別のセッションで再度追加している
    db.session.add(task)  # エラーの原因

# ✅ 正しい
def update_task(task_id, data):
    task = Task.query.get(task_id)
    # オブジェクトは既にセッションに含まれている
    task.title = data['title']
    db.session.commit()  # addは不要
```

---

## 🔐 **セキュリティ関連の問題**

### ❓ A3: CSRF Token エラーが頻発する

**症状**: フォーム送信時に「CSRF Token missing」エラー

**詳細解決方法**:

1. **環境固有の問題**

```python
# config.py の確認
class DevelopmentConfig(Config):
    WTF_CSRF_ENABLED = True  # 必ずTrue
    WTF_CSRF_TIME_LIMIT = 3600  # タイムアウト時間（秒）
```

2. **Ajax 通信での CSRF 対応**

```javascript
// CSRFトークンをヘッダーに含める
function getCSRFToken() {
  return document
    .querySelector('meta[name="csrf-token"]')
    .getAttribute("content");
}

// Ajax送信時
fetch("/api/task", {
  method: "POST",
  headers: {
    "Content-Type": "application/json",
    "X-CSRFToken": getCSRFToken(),
  },
  body: JSON.stringify(data),
});
```

3. **テンプレートでのメタタグ設定**

```html
<!-- base.html のheadセクション -->
<meta name="csrf-token" content="{{ csrf_token() }}" />
```

---

### ❓ A4: ファイルアップロード時のセキュリティ問題

**症状**: ファイルアップロード機能で危険なファイルがアップロードされる可能性

**セキュアな実装方法**:

```python
import os
from werkzeug.utils import secure_filename

ALLOWED_EXTENSIONS = {'txt', 'pdf', 'png', 'jpg', 'jpeg', 'gif', 'doc', 'docx'}
MAX_FILE_SIZE = 16 * 1024 * 1024  # 16MB

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def validate_file_size(file):
    """ファイルサイズの検証"""
    file.seek(0, os.SEEK_END)
    size = file.tell()
    file.seek(0)
    return size <= MAX_FILE_SIZE

@task_bp.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        flash('ファイルが選択されていません', 'error')
        return redirect(request.url)

    file = request.files['file']

    # セキュリティチェック
    if not allowed_file(file.filename):
        flash('許可されていないファイル形式です', 'error')
        return redirect(request.url)

    if not validate_file_size(file):
        flash('ファイルサイズが大きすぎます（最大16MB）', 'error')
        return redirect(request.url)

    # ファイル名をセキュアにする
    filename = secure_filename(file.filename)

    # 一意のファイル名を生成
    unique_filename = f"{uuid.uuid4().hex}_{filename}"

    file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], unique_filename)
    file.save(file_path)
```

---

## ⚡ **パフォーマンス最適化**

### ❓ A5: データベースクエリが遅い

**症状**: ページの読み込みが遅い、N+1 クエリ問題

**最適化方法**:

1. **N+1 クエリの解決**

```python
# ❌ N+1クエリ問題（遅い）
def get_tasks_with_projects():
    tasks = Task.query.all()
    result = []
    for task in tasks:
        result.append({
            'task': task,
            'project': task.project  # 各タスクごとにクエリが発生
        })
    return result

# ✅ Eager Loadingで最適化（速い）
def get_tasks_with_projects():
    tasks = Task.query.options(
        db.joinedload(Task.project)
    ).all()
    return tasks
```

2. **インデックスの追加**

```python
# models/task.py
class Task(db.Model):
    # よく検索される列にインデックスを追加
    created_at = db.Column(db.DateTime, index=True, default=datetime.utcnow)
    status = db.Column(db.Enum(TaskStatus), index=True, default=TaskStatus.TODO)
    project_id = db.Column(db.Integer, db.ForeignKey('project.id'), index=True)
```

3. **クエリの最適化**

```python
# ❌ 非効率（全件取得後にPythonでフィルタ）
def get_urgent_tasks():
    all_tasks = Task.query.all()
    return [task for task in all_tasks if task.priority == 'high']

# ✅ 効率的（データベースレベルでフィルタ）
def get_urgent_tasks():
    return Task.query.filter(Task.priority == 'high').all()
```

---

### ❓ A6: メモリ使用量が多い

**症状**: アプリケーションのメモリ使用量が増え続ける

**解決方法**:

1. **大量データの処理最適化**

```python
# ❌ メモリ効率が悪い
def export_all_tasks():
    tasks = Task.query.all()  # 全データをメモリに読み込み
    return render_template('export.html', tasks=tasks)

# ✅ メモリ効率が良い
def export_all_tasks():
    # ページネーションまたはチャンク処理
    tasks = Task.query.paginate(
        page=1, per_page=100, error_out=False
    )
    return render_template('export.html', tasks=tasks.items)
```

2. **セッション管理の最適化**

```python
# 長時間動作する処理の後はセッションをクリア
def bulk_import_tasks(data):
    try:
        for item in data:
            task = Task(**item)
            db.session.add(task)

            # 一定件数ごとにコミット
            if len(db.session.new) >= 100:
                db.session.commit()

        db.session.commit()
    finally:
        db.session.remove()  # セッションのクリーンアップ
```

---

## 🌐 **本番環境・デプロイメント問題**

### ❓ A7: 本番環境でスタイルが崩れる

**症状**: 開発環境では正常だが、本番環境で CSS が効かない

**解決方法**:

1. **静的ファイルの配信設定**

```python
# config.py
class ProductionConfig(Config):
    # 静的ファイルのバージョニング
    SEND_FILE_MAX_AGE_DEFAULT = 31536000  # 1年

    # CDNやリバースプロキシ使用時
    PREFERRED_URL_SCHEME = 'https'
    APPLICATION_ROOT = '/app'  # サブパスでの運用時
```

2. **Nginx の設定例**

```nginx
# /etc/nginx/sites-available/taskmaster
server {
    listen 80;
    server_name your-domain.com;

    # 静的ファイルの直接配信
    location /static {
        alias /path/to/app/static;
        expires 1y;
        add_header Cache-Control "public, immutable";
    }

    # アプリケーションへのプロキシ
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

---

### ❓ A8: データベース接続エラー

**症状**: 本番環境でデータベース接続が不安定

**解決方法**:

1. **接続プールの設定**

```python
# config.py
class ProductionConfig(Config):
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_pre_ping': True,  # 接続の事前確認
        'pool_recycle': 3600,   # 1時間で接続をリサイクル
        'pool_size': 10,        # 接続プールサイズ
        'max_overflow': 20      # 最大オーバーフロー
    }
```

2. **リトライ機能の実装**

```python
import time
from functools import wraps

def retry_db_operation(max_retries=3, delay=1):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    if attempt == max_retries - 1:
                        raise
                    time.sleep(delay * (2 ** attempt))  # 指数バックオフ
            return None
        return wrapper
    return decorator

@retry_db_operation()
def get_user_tasks(user_id):
    return Task.query.filter_by(user_id=user_id).all()
```

---

## 🧪 **テスト関連の問題**

### ❓ A9: テストの並行実行でエラー

**症状**: `pytest -n auto` で並行テスト実行時にエラー

**解決方法**:

1. **テスト用データベースの分離**

```python
# conftest.py
import tempfile
import os

@pytest.fixture(scope='session')
def app():
    # テストプロセス毎に異なるデータベースファイル
    db_fd, db_path = tempfile.mkstemp()

    app = create_app({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': f'sqlite:///{db_path}',
        'WTF_CSRF_ENABLED': False
    })

    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()

    os.close(db_fd)
    os.unlink(db_path)
```

2. **リソースのクリーンアップ**

```python
@pytest.fixture(autouse=True)
def cleanup_test_data():
    """各テスト後にデータをクリーンアップ"""
    yield  # テスト実行

    # クリーンアップ処理
    db.session.remove()
    for table in reversed(db.metadata.sorted_tables):
        db.session.execute(table.delete())
    db.session.commit()
```

---

## 📊 **監視・ログ管理**

### ❓ A10: ログが適切に記録されない

**解決方法**:

1. **構造化ログの実装**

```python
import logging
import json
from datetime import datetime

class StructuredLogger:
    def __init__(self, name):
        self.logger = logging.getLogger(name)

    def log_user_action(self, user_id, action, details=None):
        log_data = {
            'timestamp': datetime.utcnow().isoformat(),
            'user_id': user_id,
            'action': action,
            'details': details or {},
            'level': 'INFO'
        }
        self.logger.info(json.dumps(log_data))

# 使用例
logger = StructuredLogger('app.user_actions')
logger.log_user_action(
    user_id=current_user.id,
    action='task_created',
    details={'task_id': task.id, 'project_id': task.project_id}
)
```

2. **パフォーマンス監視**

```python
from time import time
from functools import wraps

def monitor_performance(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time()
        try:
            result = func(*args, **kwargs)
            duration = time() - start_time

            # 遅いクエリの警告
            if duration > 1.0:
                current_app.logger.warning(
                    f"Slow query detected: {func.__name__} took {duration:.2f}s"
                )

            return result
        except Exception as e:
            duration = time() - start_time
            current_app.logger.error(
                f"Function {func.__name__} failed after {duration:.2f}s: {str(e)}"
            )
            raise
    return wrapper

# 使用例
@monitor_performance
def complex_query():
    return Task.query.join(Project).filter(...).all()
```

---

## 🔄 **継続的改善**

### 📈 **パフォーマンス測定スクリプト**

```python
# scripts/performance_check.py
import time
import requests
from concurrent.futures import ThreadPoolExecutor
import statistics

def measure_response_time(url, num_requests=10):
    """レスポンス時間の測定"""
    times = []

    def single_request():
        start = time.time()
        response = requests.get(url)
        end = time.time()
        return end - start, response.status_code

    with ThreadPoolExecutor(max_workers=5) as executor:
        futures = [executor.submit(single_request) for _ in range(num_requests)]
        for future in futures:
            duration, status = future.result()
            if status == 200:
                times.append(duration)

    return {
        'average': statistics.mean(times),
        'median': statistics.median(times),
        'min': min(times),
        'max': max(times)
    }

# 使用例
if __name__ == '__main__':
    urls = [
        'http://localhost:5000/',
        'http://localhost:5000/tasks/',
        'http://localhost:5000/projects/'
    ]

    for url in urls:
        stats = measure_response_time(url)
        print(f"{url}: Average {stats['average']:.3f}s")
```

---

## 🎯 **まとめ**

このトラブルシューティングガイドは、30 日間の学習を超えて、**実際の開発現場で遭遇する問題**にも対応できるよう設計されています。

**重要なポイント**:

1. **エラーログを詳しく読む**
2. **段階的にデバッグする**
3. **パフォーマンスを意識する**
4. **セキュリティを軽視しない**
5. **テストの重要性を理解する**

**磯貝さんからのアドバイス**: 往々にして、複雑な問題の解決策は意外とシンプルなものです。馬術でも、難しい技術の基本は正しい姿勢にあるように、プログラミングも基本に立ち返ることが大切ですね。

---

**更新日**: 2025 年 7 月 25 日
**バージョン**: v1.0
**作成者**: 内田祐貴（うちだ ゆうき）
