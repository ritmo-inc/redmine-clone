---
marp: true
theme: default
class:
  - lead
  - invert

style: |
  .status-hero {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    padding: 30px;
    border-radius: 15px;
    margin: 20px 0;
    text-align: center;
    box-shadow: 0 10px 30px rgba(102, 126, 234, 0.3);
  }
  .concept-box {
    background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
    color: white;
    padding: 20px;
    border-radius: 12px;
    margin: 20px 0;
    box-shadow: 0 8px 25px rgba(240, 147, 251, 0.25);
  }
  .code-elegant {
    background: linear-gradient(135deg, #2d3748 0%, #1a1a1a 100%);
    color: #f7fafc;
    padding: 20px;
    border-radius: 10px;
    margin: 15px 0;
    border-left: 4px solid #667eea;
  }
  .insight-box {
    background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
    color: white;
    padding: 15px;
    border-radius: 8px;
    margin: 15px 0;
    box-shadow: 0 6px 20px rgba(79, 172, 254, 0.2);
  }
---

# Day 15: ✅ ステータス管理の理解と活用

<div class="status-hero">

## 今日学ぶこと 🎯

**既に実装されているタスクステータス機能を理解して、効果的な進捗管理ができるようにする**

ステータスの力で、プロジェクトの流れを完全にコントロール！

---

### 📊 実装ステップ一覧

| パート | 内容 | ステップ数 | 所要時間 |
|--------|------|-----------|----------|
| **Part 1** | ステータス機能確認 | 2ステップ | 15分 |
| **Part 2** | ステータス変更機能 | 2ステップ | 10分 |
| **Part 3** | フィルタリング機能 | 2ステップ | 15分 |
| **Part 4** | 統計情報表示 | 2ステップ | 15分 |
| **合計** | - | **8ステップ** | **約55分** |

---

### ✅ ステータス管理概要

| ステータス | 日本語表示 | 色コード | 用途 |
|---------|------------|----------|------|
| **todo** | 未対応 | secondary | 新規作成時 |
| **in_progress** | 進行中 | primary | 作業開始時 |
| **done** | 完了 | success | 作業完了時 |

---

### 📈 ステータス管理機能

| 機能名 | 用途 | 実装方法 | 表示場所 |
|--------|------|----------|----------|
| **ステータス変更** | 進捗状態更新 | フォーム選択 | タスク編集画面 |
| **ステータスフィルタ** | 絞り込み表示 | URLパラメータ | プロジェクト詳細 |
| **統計表示** | 進捗可視化 | ダッシュボード | メイン画面 |
| **バッジ表示** | 一目で状態把握 | Bootstrapバッジ | 一覧画面 |

</div>

---

## なぜこれを学ぶのか？ 🤔

実際のプロジェクト管理では、**ステータス管理**が成功の鍵を握ります。

<div class="concept-box">

**🎯 ステータス管理の魅力**

**例え話**: 料理の進捗管理と同じ！

- 🥕 **未対応** = 材料の準備段階
- 🔥 **進行中** = 調理中
- 🍽️ **完了** = 料理完成！

プロジェクトでも、各タスクの状態を明確にすることで、チーム全体の進捗が見えるようになります。

</div>

---

## 実装内容 🛠️

### ステップ 1: 既存ステータス機能の確認

<div class="code-elegant">

まずは、既に実装されているステータス機能を確認しましょう。

```python
# app/models/task.py の TaskStatus を確認
class TaskStatus(str, Enum):
    """Task status enum class"""

    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DONE = "done"

    @property
    def label(self) -> str:
        return {
            self.TODO: "未対応",
            self.IN_PROGRESS: "進行中",
            self.DONE: "完了",
        }[self]

    @property
    def badge_color(self) -> str:
        return {
            self.TODO: "secondary",
            self.IN_PROGRESS: "primary",
            self.DONE: "success",
        }[self]
```

**重要なポイント**：

- シンプルな 3 段階のステータス（未対応、進行中、完了）
- 各ステータスに応じた日本語ラベル
- Bootstrap 用のカラークラス

---

### ステップ 2: ステータス変更機能の確認

タスク編集画面で、ステータスを変更する機能を確認します。

```python
# app/forms/task.py のステータス選択部分
status = SelectField(
    'ステータス',
    choices=[
        ('todo', '未対応'),
        ('in_progress', '進行中'),
        ('done', '完了')
    ],
    default='todo'
)
```

**動作確認**：

1. タスク編集画面でステータスを変更
2. タスク一覧でステータスバッジが更新される
3. ダッシュボードの統計が正しく反映される

---

### ステップ 3: ステータス別フィルタリング機能

プロジェクト詳細画面で、ステータス別にタスクをフィルタリングできる機能を確認します。

```python
# app/routes/project.py のフィルタリング部分
status_filter = request.args.get('status', '')

if status_filter:
    query = query.filter(Task.status == TaskStatus(status_filter))
```

**使い方**：

- プロジェクト詳細画面で「進行中のみ」「完了のみ」などでフィルタリング
- URL パラメータでステータス指定が可能

---

### ステップ 4: ダッシュボードでのステータス統計

ダッシュボードで、ステータス別の統計を表示する機能を確認します。

```python
# app/routes/dashboard.py の統計処理
todo_tasks = Task.query.filter_by(
    user_id=current_user.id,
    status=TaskStatus.TODO
).count()

in_progress_tasks = Task.query.filter_by(
    user_id=current_user.id,
    status=TaskStatus.IN_PROGRESS
).count()

completed_tasks = Task.query.filter_by(
    user_id=current_user.id,
    status=TaskStatus.DONE
).count()
```

**確認ポイント**：

- 各ステータスの件数が正しく表示される
- 円グラフや進捗バーでの視覚化
- プロジェクト別の統計表示
  color_map = {
  self.NOT_STARTED: "secondary",
  self.IN_PROGRESS: "primary",
  self.COMPLETED: "success",
  self.ON_HOLD: "warning",
  self.BLOCKED: "danger",
  self.REVIEW: "info",
  self.TESTING: "light",
  self.REJECTED: "danger"
  }
  return color_map.get(self, "secondary")

  @property
  def icon(self):
  """ステータスに応じたアイコンを返す"""
  icon_map = {
  self.NOT_STARTED: "fas fa-circle",
  self.IN_PROGRESS: "fas fa-play-circle",
  self.COMPLETED: "fas fa-check-circle",
  self.ON_HOLD: "fas fa-pause-circle",
  self.BLOCKED: "fas fa-stop-circle",
  self.REVIEW: "fas fa-eye",
  self.TESTING: "fas fa-flask",
  self.REJECTED: "fas fa-times-circle"
  }
  return icon_map.get(self, "fas fa-circle")

````

---

<div class="concept-box">

**🎯 ステータス設計の思想**

**実務に即したステータス管理**:

- 基本ステータス: どんなプロジェクトでも使える
- 詳細ステータス: 開発プロジェクト特有の状況
- 視覚的識別: 色とアイコンで直感的理解
- フィルタリング: ステータス別での絞り込み

</div>

---

### ステップ 2: Task モデルの更新

ステータス関連のメソッドを追加します。

```python
# app/models/task.py の拡張
from app.models.task_status import TaskStatus
from datetime import datetime, timedelta

class Task(db.Model):
    # ... 既存のフィールド ...

    # ステータス関連
    status = db.Column(db.String(20), default=TaskStatus.NOT_STARTED.value)
    status_updated_at = db.Column(db.DateTime, default=datetime.utcnow)

    @property
    def status_enum(self):
        """ステータスをEnumオブジェクトとして返す"""
        try:
            return TaskStatus(self.status)
        except ValueError:
            return TaskStatus.NOT_STARTED

---

## ポイント解説

**ステータス管理の重要な概念**

1. **Enumによる型安全性**: 文字列の直接比較ではなく、Enumで型安全なステータス管理
2. **ラベルとバッジカラー**: ユーザビリティを考慮した表示形式
3. **フィルタリング機能**: プロジェクト管理での効率的なタスク絞り込み
4. **統計情報**: データベース集計による進捗の可視化

往々にして、ステータス管理は馬の調教記録と同じで、**現在の状態を正確に把握することが次のアクションを決める鍵**となります。

---

## 今日の成果確認

このステップで学んだ機能の動作確認：

| 確認項目 | URL | 期待する動作 |
|---------|-----|-------------|
| **ステータスバッジ** | http://localhost:5000/tasks | 各タスクのステータスバッジが正しく色分け |
| **ステータス変更** | タスク編集画面 | ステータスを変更できる |
| **フィルタリング** | プロジェクト詳細画面 | ステータス別フィルタリングが動作 |
| **統計表示** | ダッシュボード | ステータス別統計が表示される |

---

## まとめ

- **シンプルなステータス設計**: 3段階（未対応、進行中、完了）で十分実用的
- **Enumパターン**: 型安全で拡張しやすいステータス管理
- **視覚的表現**: バッジカラーとラベルでの直感的な理解
- **フィルタリング**: プロジェクト管理での効率的な作業

明日はユーザー管理機能で、チームメンバーの情報管理を学びます！
  </div>
  {% endif %} {% if overdue_active_tasks %}
  <div class="col-md-6">
    <div class="card border-danger">
      <div class="card-header bg-danger text-white">
        <h6 class="mb-0">
          <i class="fas fa-exclamation-triangle"></i> 期限切れ（未完了）
        </h6>
      </div>
      <div class="list-group list-group-flush">
        {% for task in overdue_active_tasks[:5] %}
        <div class="list-group-item">
          <a
            href="{{ url_for('task.detail', id=task.id) }}"
            class="text-decoration-none"
          >
            {{ task.title }}
          </a>
          <small class="text-muted d-block">
            期限: {{ task.due_date.strftime('%Y-%m-%d') }}
          </small>
        </div>
        {% endfor %}
      </div>
    </div>
  </div>
  {% endif %}
</div>
{% endif %}
````

---

## ポイント解説

<div class="concept-box">

**📊 ステータス管理システムの設計**

1. **詳細ステータス**: 実務に即した詳細な状態管理
2. **履歴追跡**: 変更履歴で透明性確保
3. **視覚的識別**: 色とアイコンでの直感的理解
4. **アラート機能**: 長期未更新タスクの検出

</div>

---

<div class="checkpoint">

**✅ 動作確認のチェックポイント**

1. ステータス変更が正常に動作するか
2. ステータス履歴が記録されるか
3. ダッシュボードでステータス統計が表示されるか
4. 長期未更新タスクが正しく検出されるか

</div>

---

## 今日の成果

```bash
# データベースマイグレーション実行
task db-upgrade

# サーバー起動
task run
```

**確認すること:**

1. http://localhost:5000/status/change/1 でステータス変更ができる
2. ダッシュボードでステータス統計が表示される
3. 長期未更新タスクが警告表示される
4. ステータス変更履歴が記録・表示される

---

## まとめ

- **詳細管理**: 実務に即したステータス種別の実装
- **履歴管理**: 変更履歴による透明性の確保
- **可視化**: ダッシュボードでの統計とアラート
- **ユーザビリティ**: 直感的なステータス変更インターフェース

**明日**: ユーザー管理機能でチームメンバーの管理を強化！

---

**✅ ステータス管理機能完成！プロジェクトの進捗が詳細に把握できるようになりました！**
