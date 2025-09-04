---
marp: true
theme: default
class:
  - lead
  - invert

style: |
  .task-hero {
    background: linear-gradient(135deg, #06b6d4 0%, #3b82f6 100%);
    color: white;
    padding: 30px;
    border-radius: 15px;
    margin: 20px 0;
    text-align: center;
    box-shadow: 0 8px 32px rgba(6, 182, 212, 0.3);
  }
  .feature-card {
    background: linear-gradient(135deg, #1e293b 0%, #334155 100%);
    border: 2px solid #06b6d4;
    border-radius: 12px;
    padding: 20px;
    margin: 15px 0;
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.2);
  }
  .code-block {
    background: #0f172a;
    border: 1px solid #334155;
    border-radius: 8px;
    padding: 20px;
    margin: 15px 0;
    font-family: 'JetBrains Mono', monospace;
  }
  .workflow {
    background: linear-gradient(135deg, #8b5cf6 0%, #a855f7 100%);
    color: white;
    padding: 20px;
    border-radius: 10px;
    margin: 15px 0;
  }
  .tip {
    background: linear-gradient(135deg, #10b981 0%, #059669 100%);
    color: white;
    padding: 15px;
    border-radius: 8px;
    margin: 15px 0;
  }
---

# Day 3: 📝 タスク作成機能

<div class="task-hero">
  <h2>✨ タスク管理の始まり</h2>
  <p>アイデアを形にする最初のステップ</p>
</div>

---

### 🎯 今日の学習目標

この1日の学習を完了すると、以下のスキルが身につきます：

| 学習目標 | 実務での活用場面 | 習得レベル |
|---------|---------------|----------|
| **SQLAlchemyモデル設計** | データベース設計・管理システム開発 | ✅ エンティティとリレーションが理解できる |
| **Enum型活用** | ステータス管理・マスターデータ設計 | ✅ 選択肢型データの設計ができる |
| **外部キー制約** | 正規化されたDB設計 | ✅ テーブル間の関連付けができる |
| **CRUD操作実装** | 基本的なWebアプリ機能 | ✅ 作成・読取・更新・削除が実装できる |
| **フォームバリデーション** | 堅牢な入力システム | ✅ 適切な入力チェックができる |
| **テンプレート動的表示** | 柔軟なWebUI設計 | ✅ データに応じた画面表示ができる |

### 💼 実務での価値

**なぜタスク作成機能を学ぶのか？**
- **CRUD操作**はあらゆるWebアプリの基礎（ECサイトの商品管理、顧客管理システム等）
- **データモデル設計**は大規模システム開発の要
- **ステータス管理**は業務システムで必須のパターン
- **リレーション設計**でスケーラブルなシステム構築力が身につく

---

## 今日のゴール 🎯

基本的なタスク作成機能を完成させ、ログインユーザーが自分専用のタスクを作成・保存できるシステムを作る

---

## なぜこれを学ぶのか？

タスク管理アプリの中核となる「タスクの作成」機能です。ユーザーが「やりたいこと」「やるべきこと」をアプリに記録できることで、初めて実用的なアプリとして機能し始めます。

**例え話**: メモ帳に「買い物リスト」を書くように、デジタルのメモ帳（アプリ）に「やることリスト」を記録する機能です。頭の中にあることを外に出すことで、忘れずに管理できます。

---

## 実装内容

### 📊 実装ステップ一覧（全25ステップ）

| カテゴリ | ステップ番号 | 内容 | 所要時間 |
|---------|------------|------|----------|
| **モデル定義** | 3.1～3.6 | タスクモデルの作成と設定 | 25分 |
| **フォーム定義** | 3.7～3.10 | 入力フォームの作成 | 13分 |
| **ルート実装** | 3.11～3.17 | CRUD機能の実装 | 34分 |
| **テンプレート** | 3.18～3.24 | 画面HTMLの作成 | 38分 |
| **初期化** | 3.25 | アプリケーション設定 | 5分 |
| **合計** | - | - | **約115分** |

### Step 3.1: タスクモデルファイルの作成（所要時間：2分）

**このステップで学ぶこと**: タスク情報を保存するためのモデルファイルを作成します

**なぜ必要？**:
タスク情報（タイトル、詳細、ステータスなど）をデータベースに保存するための「設計図」が必要です。

**モデルとは**:
- データベースのテーブル構造を定義するクラス
- どんな情報を保存するかを決める設計書
- SQLAlchemyというライブラリを使って定義

**例え話**: ノートにメモを書く時、「日付」「タイトル」「内容」などの欄を決めるのと同じです。どんな情報を記録するかを先に決めておきます。

```python
# filepath: app/models/task.py
from datetime import datetime
from enum import Enum
from sqlalchemy import Integer, String, Text, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import mapped_column, relationship

from app import db
```

**確認方法**:
1. `app/models/` フォルダに `task.py` ファイルが作成される
2. エラーが出ないことを確認

**よくあるエラー**: `ModuleNotFoundError: No module named 'app'`
- 原因: appモジュールが正しく設定されていない
- 解決: プロジェクトのルートディレクトリから実行する

---

### Step 3.2: タスクステータスの定義（所要時間：3分）

**このステップで学ぶこと**: タスクの状態（未着手、進行中、完了）を表すEnum（列挙型）を定義します

**なぜ必要？**:
タスクには「まだやってない」「今やってる」「終わった」という状態があります。これを明確に定義することで、管理しやすくなります。

**Enum（列挙型）とは**:
- 決まった選択肢の中から選ぶための仕組み
- タイプミスを防ぎ、コードを読みやすくする
- 後から表示名や色を追加できる

**例え話**: 信号機が「赤・黄・青」の3つしかないのと同じ。タスクも「未着手・進行中・完了」の3つの状態だけを持ちます。

```python
# filepath: app/models/task.py
# ...既存のインポート文...

class TaskStatus(Enum):
  """タスクステータス（最終形）"""
  TODO = "todo"
  IN_PROGRESS = "in_progress"
  DONE = "done"

    @property
    def label(self):
        """日本語表示名を返す"""
        labels = {
            self.TODO: "未着手",
            self.IN_PROGRESS: "進行中",
            self.DONE: "完了"
        }
        return labels.get(self, "不明")

    @property
    def badge_color(self):
        """バッジ表示用の色を返す"""
        colors = {
            self.TODO: "secondary",
            self.IN_PROGRESS: "primary",
            self.DONE: "success"
        }
        return colors.get(self, "secondary")
```

**確認方法**:
1. Pythonインタープリタで `from app.models.task import TaskStatus` を実行
2. `TaskStatus.TODO.label` で「未着手」が表示される

**よくあるエラー**: `NameError: name 'Enum' is not defined`
- 原因: enumモジュールのインポート忘れ
- 解決: `from enum import Enum` を追加

---

### Step 3.3: タスク優先度の定義（所要時間：3分）

**このステップで学ぶこと**: タスクの優先度（低、中、高）を表すEnumを定義し、表示名や色を設定します

**なぜ必要？**:
重要なタスクと、そうでないタスクを区別することで、何から手をつけるべきかが明確になります。

**優先度の使い方**:
- HIGH（高）: 今すぐやるべき緊急タスク
- MEDIUM（中）: 通常のタスク
- LOW（低）: 時間があるときにやるタスク

**例え話**: 宿題の提出期限のようなもの。「明日まで」は高優先度、「来週まで」は中優先度、「いつか」は低優先度です。

```python
# filepath: app/models/task.py
# ...既存のコード...

class TaskPriority(Enum):
    """タスク優先度"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

    @property
    def label(self):
        """日本語表示名を返す"""
        labels = {
            self.LOW: "低",
            self.MEDIUM: "中",
            self.HIGH: "高"
        }
        return labels.get(self, "不明")

    @property
    def badge_color(self):
        """バッジ表示用の色を返す"""
        colors = {
            self.LOW: "success",    # 緑（余裕あり）
            self.MEDIUM: "warning", # 黄（通常）
            self.HIGH: "danger"     # 赤（緊急）
        }
        return colors.get(self, "secondary")
```

**確認方法**:
1. `TaskPriority.HIGH.label` で「高」が表示される
2. `TaskPriority.HIGH.badge_color` で "danger" が返される

**よくあるエラー**: 優先度の値が逆になる
- 原因: 直感と異なる色の割り当て
- 解決: HIGH=danger（赤）、LOW=success（緑）という関係を覚える

### 📋 ステータスと優先度の一覧

| 項目 | 値 | ラベル | 色 | 用途 |
|------|-----|--------|-----|------|
| **ステータス** | | | | |
| `TODO` | 1 | 未着手 | info（青） | まだ手をつけていないタスク |
| `IN_PROGRESS` | 2 | 進行中 | warning（黄） | 現在作業中のタスク |
| `DONE` | 3 | 完了 | success（緑） | 完了したタスク |
| **優先度** | | | | |
| `LOW` | 1 | 低 | success（緑） | 急がないタスク |
| `MEDIUM` | 2 | 中 | warning（黄） | 通常のタスク |
| `HIGH` | 3 | 高 | danger（赤） | 緊急のタスク |

---

### Step 3.4: タスクモデルの基本構造（所要時間：5分）

**このステップで学ぶこと**: タスクのデータベーステーブル構造を定義します

**なぜ必要？**:
タスクの情報（タイトル、説明、ステータスなど）を保存する「箱」を作る必要があります。

### 📊 Taskモデルのフィールド構成

| フィールド名 | データ型 | 必須 | デフォルト値 | 説明 |
|-------------|---------|------|-------------|------|
| `id` | Integer | ✓ | 自動採番 | タスクID（主キー） |
| `title` | String(200) | ✓ | - | タスクのタイトル |
| `description` | Text | × | - | 詳細説明 |
| `status` | Enum | ✓ | TODO | ステータス（未着手/進行中/完了） |
| `priority` | Enum | ✓ | MEDIUM | 優先度（低/中/高） |
| `created_at` | DateTime | ✓ | 現在時刻 | 作成日時 |
| `updated_at` | DateTime | ✓ | 現在時刻 | 更新日時 |
| `completed_at` | DateTime | × | NULL | 完了日時 |
| `created_by` | Integer | ✓ | - | 作成者ID（外部キー） |

**例え話**: 図書館の本の管理カードのようなもの。「書名」「著者」「分類」などの項目があるように、タスクも決まった項目で管理します。

```python
# filepath: app/models/task.py
# ...既存のコード...

class Task(db.Model):
    """タスクモデル"""
    __tablename__ = 'tasks'

    # 基本情報
    id = mapped_column(Integer, primary_key=True)
    title = mapped_column(String(200), nullable=False)
    description = mapped_column(Text)
    
    # ステータスと優先度
    status = mapped_column(
        SQLEnum(TaskStatus), 
        default=TaskStatus.TODO, 
        nullable=False
    )
    priority = mapped_column(
        SQLEnum(TaskPriority), 
        default=TaskPriority.MEDIUM, 
        nullable=False
    )
```

**確認方法**:
1. `Task.__tablename__` で "tasks" が表示される
2. モデルの定義にエラーが出ない

**よくあるエラー**: `NameError: name 'db' is not defined`
- 原因: データベースインスタンスのインポート忘れ
- 解決: `from app import db` を確認

---

### Step 3.5: 日時管理と作成者情報の追加（所要時間：5分）

**このステップで学ぶこと**: タスクの作成日時、更新日時、完了日時と作成者情報を追加します

**なぜ必要？**:
「いつ作った」「誰が作った」「いつ完了した」という情報は、タスク管理において重要な記録です。

**日時フィールドの説明**:
- `created_at`: 作成日時（自動設定）
- `updated_at`: 更新日時（自動更新）
- `completed_at`: 完了日時（完了時に設定）
- `created_by`: 作成者のユーザーID

**例え話**: 日記を書くときに日付を書くのと同じ。後から「いつやったか」を振り返れるように記録します。

```python
# filepath: app/models/task.py
# ...既存のコード（class Task内）...
    
    # 日時管理
    created_at = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
  # 完了日時は保持しない（ステータスで 0/50/100% を派生表示）

    # 作成者（必須）
    created_by = mapped_column(
        Integer, 
        ForeignKey('users.id'), 
        nullable=False
    )
    creator = relationship(
        'User', 
        foreign_keys=[created_by], 
        backref='created_tasks'
    )

    def __repr__(self):
        return f'<Task {self.title}>'
```

**確認方法**:
1. タスクモデルに日時フィールドが追加されている
2. ForeignKeyでユーザーテーブルと関連付けられている

**よくあるエラー**: `ForeignKeyConstraintError`
- 原因: usersテーブルが存在しない
- 解決: Day 2でユーザーモデルを先に作成しておく

---

### Step 3.6: 便利なプロパティとメソッドの追加（所要時間：5分）

**このステップで学ぶこと**: タスクモデルに便利な機能（日時フォーマット、完了チェック、権限確認）を追加します

**なぜ必要？**:
よく使う処理をモデルに定義しておくことで、コードの重複を防ぎ、保守性が向上します。

**追加する機能**:
- `created_at_formatted`: 日本語形式の作成日時
- `is_completed`: 完了済みかのチェック
- `complete()`: タスクを完了にする
- `can_edit()`: 編集権限のチェック

**例え話**: スマホのショートカット機能のようなもの。よく使う機能をワンタップで使えるようにしておきます。

```python
# filepath: app/models/task.py
# ...既存のコード（class Task内）...

    @property
    def created_at_formatted(self):
        """作成日時を日本語形式で返す"""
        return self.created_at.strftime('%Y年%m月%d日 %H:%M')

    @property
  def is_done(self):
    """完了済みかどうか"""
    return self.status == TaskStatus.DONE

  def complete(self):
    """タスクを完了状態にする（日時保存は省略）"""
    self.status = TaskStatus.DONE
    self.updated_at = datetime.utcnow()

    def can_edit(self, user):
        """指定されたユーザーが編集可能かチェック"""
        return self.created_by == user.id
```

**確認方法**:
1. `task.created_at_formatted` で日本語形式の日時が表示
2. `task.is_completed` でTrue/Falseが返される
3. `task.complete()` でステータスが完了に変わる

**よくあるエラー**: `AttributeError: 'NoneType' object has no attribute 'strftime'`
- 原因: created_atがNoneの場合
- 解決: if文でNoneチェックを追加

---

### Step 3.7: タスクフォームファイルの作成（所要時間：2分）

**このステップで学ぶこと**: タスク作成・編集用のフォームファイルを作成します

**なぜ必要？**:
ユーザーからの入力を受け取り、検証（バリデーション）するためのフォームが必要です。

**WTFormsとは**:
- Flaskでフォームを扱うためのライブラリ
- 入力値の検証を自動化
- セキュリティ対策（CSRF保護）も自動

**例え話**: アンケート用紙のようなもの。質問項目と回答欄を決めて、記入漏れがないかをチェックします。

```python
# filepath: app/forms/task.py
from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, SubmitField
from wtforms.validators import DataRequired, Length
from app.models.task import TaskStatus, TaskPriority
```

**確認方法**:
1. `app/forms/` フォルダに `task.py` ファイルが作成される
2. インポートエラーが出ない

**よくあるエラー**: `ImportError: cannot import name 'TaskStatus'`
- 原因: タスクモデルが正しく作成されていない
- 解決: Step 3.1〜3.6を完了してから実行

---

### Step 3.8: タスク作成フォームの定義（所要時間：5分）

**このステップで学ぶこと**: タスク作成時に使用するフォームクラスを定義し、バリデーションを設定します

**なぜ必要？**:
ユーザーが入力する項目（タイトル、説明、優先度）を定義し、入力チェックのルールを設定します。

**バリデーター（検証ルール）の説明**:
- `DataRequired`: 必須入力チェック
- `Length`: 文字数制限チェック
- エラーメッセージも日本語で設定

**例え話**: 申込書の記入欄のようなもの。「氏名（必須）」「電話番号（10-11桁）」のようにルールを決めます。

```python
# filepath: app/forms/task.py
# ...既存のインポート文...

class TaskForm(FlaskForm):
    """タスク作成フォーム"""
    
    title = StringField('タスク名', validators=[
        DataRequired(message='タスク名は必須です'),
        Length(min=1, max=200, 
               message='タスク名は200文字以下で入力してください')
    ])

    description = TextAreaField('詳細説明', validators=[
        Length(max=1000, 
               message='詳細説明は1000文字以下で入力してください')
    ])

    priority = SelectField('優先度',
        choices=[],  # 後で動的に設定
        default=TaskPriority.MEDIUM.value,
        validators=[DataRequired()]
    )

    submit = SubmitField('タスクを作成')
```

**確認方法**:
1. `TaskForm` クラスが正しく定義される
2. 各フィールドにバリデーターが設定されている

**よくあるエラー**: `choices` が空のままだとエラー
- 原因: SelectFieldのchoicesが未設定
- 解決: 次のステップで選択肢を追加

---

### Step 3.9: 優先度の選択肢を設定（所要時間：3分）

**このステップで学ぶこと**: 優先度フィールドに選択肢（低・中・高）を設定します

**なぜ必要？**:
ドロップダウンリストで選べる選択肢を明確に定義する必要があります。

**選択肢の構造**:
- タプル形式: (値, 表示名)
- Enumから動的に取得して設定

**例え話**: 自動販売機のボタンのようなもの。「コーラ」「お茶」「水」という選択肢を用意します。

```python
# filepath: app/forms/task.py
# TaskFormクラスのpriorityフィールドを更新

    priority = SelectField('優先度',
        choices=[
            (TaskPriority.LOW.value, TaskPriority.LOW.label),
            (TaskPriority.MEDIUM.value, TaskPriority.MEDIUM.label),
            (TaskPriority.HIGH.value, TaskPriority.HIGH.label)
        ],
        default=TaskPriority.MEDIUM.value,
        validators=[DataRequired()]
    )
```

**確認方法**:
1. フォームの優先度フィールドに3つの選択肢が表示される
2. デフォルトで「中」が選択されている

**よくあるエラー**: 選択肢の値と表示名が逆
- 原因: タプルの順序を間違えた
- 解決: (値, 表示名)の順序を確認

### 📝 フォームフィールドとバリデーション

| フィールド | タイプ | 必須 | バリデーション | エラーメッセージ例 |
|-----------|--------|------|--------------|------------------|
| `title` | StringField | ✓ | 1～200文字 | 「タイトルは必須です」 |
| `description` | TextAreaField | × | 制限なし | - |
| `priority` | SelectField | ✓ | 選択肢から選択 | 「優先度を選択してください」 |
| `status` | SelectField | × | 選択肢から選択 | - |
| `submit` | SubmitField | - | - | - |

---

### Step 3.10: タスク編集フォームの作成（所要時間：3分）

**このステップで学ぶこと**: タスク編集時に使用する専用フォームを作成し、ステータス変更機能を追加します

**なぜ必要？**:
編集時はステータス（未着手→進行中→完了）も変更できるようにする必要があります。

**継承の活用**:
- TaskFormを継承して再利用
- ステータスフィールドだけを追加
- ボタンのラベルを「更新」に変更

**例え話**: 基本のピザに追加トッピングをするようなもの。基本フォームに編集用の機能を追加します。

```python
# filepath: app/forms/task.py
# ...既存のコード...

class TaskEditForm(TaskForm):
    """タスク編集専用フォーム"""
    
    status = SelectField('ステータス',
        choices=[
            (TaskStatus.TODO.value, TaskStatus.TODO.label),
            (TaskStatus.IN_PROGRESS.value, TaskStatus.IN_PROGRESS.label),
            (TaskStatus.DONE.value, TaskStatus.DONE.label)
        ],
        validators=[DataRequired()]
    )

    submit = SubmitField('タスクを更新')  # ボタンラベルを変更
```

**確認方法**:
1. TaskEditFormがTaskFormの全機能を持っている
2. ステータスフィールドが追加されている
3. 送信ボタンが「タスクを更新」になっている

**よくあるエラー**: `submit`ボタンが重複
- 原因: 親クラスのsubmitを上書きしていない
- 解決: submitフィールドを再定義して上書き

---

### Step 3.11: タスクルートファイルの作成（所要時間：2分）

**このステップで学ぶこと**: タスク関連の処理を行うルートファイルを作成します

**なぜ必要？**:
URLと処理を結びつける「ルート」を定義することで、ブラウザからアクセスできるようになります。

**ルート（Route）とは**:
- URLパスと処理関数を結びつける仕組み
- `/tasks`にアクセスしたら一覧表示、など
- Blueprintで機能ごとにファイル分割

**例え話**: レストランのメニューのようなもの。「ハンバーグ」を注文したら厨房でハンバーグを作る、という対応関係です。

```python
# filepath: app/routes/task.py
from flask import Blueprint, render_template, redirect, url_for, flash, abort
from flask_login import login_required, current_user
from app import db
from app.models.task import Task, TaskStatus, TaskPriority
from app.forms.task import TaskForm, TaskEditForm

task_bp = Blueprint('task', __name__)
```

**確認方法**:
1. `app/routes/` フォルダに `task.py` ファイルが作成される
2. 必要なモジュールがインポートされている

**よくあるエラー**: `ImportError: cannot import name 'TaskForm'`
- 原因: フォームファイルが作成されていない
- 解決: Step 3.7〜3.10を完了してから実行

---

### Step 3.12: タスク一覧表示機能（所要時間：5分）

**このステップで学ぶこと**: ログインユーザーのタスク一覧を表示する機能を実装します

**なぜ必要？**:
自分が作成したタスクを一覧で確認できる画面が必要です。

**処理の流れ**:
1. ログインチェック（@login_required）
2. 現在のユーザーのタスクを取得
3. 作成日時の新しい順に並べる
4. テンプレートに渡して表示

**例え話**: 自分の本棚から自分の本だけを取り出して、新しい順に並べて見るようなものです。

```python
# filepath: app/routes/task.py
# ...既存のコード...

@task_bp.route('/tasks')
@login_required
def index():
    """タスク一覧表示"""
    # 現在のユーザーが作成したタスクを取得
    tasks = Task.query.filter_by(
        created_by=current_user.id
    ).order_by(
        Task.created_at.desc()  # 新しい順
    ).all()
    
    return render_template(
        'task/index.html', 
        title='タスク一覧', 
        tasks=tasks
    )
```

**確認方法**:
1. `/tasks` にアクセスするとタスク一覧が表示される
2. ログインしていない場合はログインページにリダイレクト

**よくあるエラー**: `TemplateNotFound`
- 原因: テンプレートファイルが存在しない
- 解決: 後のステップでテンプレートを作成

---

### Step 3.13: タスク作成機能（所要時間：7分）

**このステップで学ぶこと**: 新しいタスクを作成してデータベースに保存する機能を実装します

**なぜ必要？**:
ユーザーが入力したタスク情報をデータベースに保存する処理が必要です。

**処理の流れ**:
1. GETリクエスト: フォームを表示
2. POSTリクエスト: フォームデータを検証
3. 検証OK: データベースに保存
4. 完了メッセージを表示して一覧へ

**例え話**: メモ帳に新しいメモを書いて、保存ボタンを押すと保存される流れと同じです。

@task_bp.route('/tasks')
@login_required
def index():
    """タスク一覧表示"""
    tasks = Task.query.filter_by(created_by=current_user.id).order_by(Task.created_at.desc()).all()
    return render_template('task/index.html', title='タスク一覧', tasks=tasks)

```python
# filepath: app/routes/task.py
# ...既存のコード...

@task_bp.route('/tasks/create', methods=['GET', 'POST'])
@login_required
def create():
    """タスク作成"""
    form = TaskForm()
    
    if form.validate_on_submit():
        # フォームからタスクオブジェクトを作成
        task = Task(
            title=form.title.data,
            description=form.description.data,
            priority=TaskPriority(form.priority.data),
            created_by=current_user.id  # 現在のユーザーを作成者に
        )
        
        # データベースに保存
        db.session.add(task)
        db.session.commit()
        
        # 成功メッセージを表示
        flash(f'タスク「{task.title}」を作成しました！', 'success')
        return redirect(url_for('task.index'))
    
    return render_template(
        'task/create.html', 
        title='タスク作成', 
        form=form
    )
```

**確認方法**:
1. `/tasks/create` でフォームが表示される
2. フォーム送信後、タスク一覧にリダイレクト
3. 成功メッセージが表示される

**よくあるエラー**: `IntegrityError`
- 原因: 必須フィールドが未入力
- 解決: フォームのバリデーションを確認

---

### Step 3.14: タスク詳細表示機能（所要時間：5分）

**このステップで学ぶこと**: 個別のタスクの詳細情報を表示する機能を実装します

**なぜ必要？**:
タスクの全情報（説明文全体、作成日時など）を確認できる詳細画面が必要です。

**処理の流れ**:
1. URLからタスクIDを取得
2. データベースからタスクを検索
3. 権限チェック（作成者のみ閲覧可）
4. 詳細画面を表示

**例え話**: 図書館で本の背表紙だけでなく、中身を開いて詳しく読むようなものです。

```python
# filepath: app/routes/task.py
# ...既存のコード...

@task_bp.route('/tasks/<int:task_id>')
@login_required
def detail(task_id):
    """タスク詳細表示"""
    # タスクを取得（存在しない場合は404エラー）
    task = Task.query.get_or_404(task_id)
    
    # 作成者のみ閲覧可能（権限チェック）
    if not task.can_edit(current_user):
        abort(403)  # アクセス拒否
    
    return render_template(
        'task/detail.html', 
        title=f'タスク詳細 - {task.title}', 
        task=task
    )
```

**確認方法**:
1. `/tasks/1` のようなURLでタスク詳細が表示される
2. 他人のタスクにアクセスすると403エラー

**よくあるエラー**: `404 Not Found`
- 原因: 指定したIDのタスクが存在しない
- 解決: 存在するタスクIDを指定

---

### Step 3.15: タスク編集機能（所要時間：7分）

**このステップで学ぶこと**: 既存のタスクを編集して更新する機能を実装します

**なぜ必要？**:
タスクの内容やステータスを後から変更できる機能が必要です。

**処理の流れ**:
1. 既存タスクのデータをフォームに表示
2. 編集内容を受け取って検証
3. データベースを更新
4. 完了時は完了日時も記録

**例え話**: 書いたメモを後から修正するようなもの。消しゴムで消して書き直す作業です。

```python
# filepath: app/routes/task.py
# ...既存のコード...

@task_bp.route('/tasks/<int:task_id>/edit', methods=['GET', 'POST'])
@login_required
def edit(task_id):
    """タスク編集"""
    task = Task.query.get_or_404(task_id)
    
    # 作成者のみ編集可能
    if not task.can_edit(current_user):
        abort(403)
    
    # 既存データをフォームに設定
    form = TaskEditForm(obj=task)
    
    if form.validate_on_submit():
        # フォームデータで更新
        task.title = form.title.data
        task.description = form.description.data
        task.priority = TaskPriority(form.priority.data)
        task.status = TaskStatus(form.status.data)

  # 完了状態は status のみで管理（完了日時は保持しない）

        db.session.commit()
        
        flash(f'タスク「{task.title}」を更新しました！', 'success')
        return redirect(url_for('task.detail', task_id=task.id))
    
    return render_template(
        'task/edit.html', 
        title=f'タスク編集 - {task.title}', 
        form=form, 
        task=task
    )
```

**確認方法**:
1. `/tasks/1/edit` で編集フォームが表示される
2. 既存のデータがフォームに入っている
3. 更新後、詳細ページにリダイレクト

**よくあるエラー**: 完了日時が更新されない
- 原因: complete()メソッドの呼び忘れ
- 解決: ステータス変更時の処理を確認

---

### Step 3.16: タスク削除機能（所要時間：5分）

**このステップで学ぶこと**: タスクをデータベースから削除する機能を実装します

**なぜ必要？**:
不要になったタスクを削除できる機能が必要です。

**処理の流れ**:
1. POSTリクエストのみ受け付け（安全対策）
2. 権限チェック
3. データベースから削除
4. 削除完了メッセージを表示

**例え話**: ゴミ箱にメモを捨てるようなもの。一度削除したら戻せないので、POSTメソッドで確実に削除します。

```python
# filepath: app/routes/task.py
# ...既存のコード...

@task_bp.route('/tasks/<int:task_id>/delete', methods=['POST'])
@login_required
def delete(task_id):
    """タスク削除"""
    task = Task.query.get_or_404(task_id)
    
    # 作成者のみ削除可能
    if not task.can_edit(current_user):
        abort(403)
    
    # 削除前にタイトルを保存（メッセージ用）
    task_title = task.title
    
    # データベースから削除
    db.session.delete(task)
    db.session.commit()
    
    flash(f'タスク「{task_title}」を削除しました', 'info')
    return redirect(url_for('task.index'))
```

**確認方法**:
1. 削除ボタンをクリックすると確認ダイアログが表示
2. OKを押すとタスクが削除される
3. 一覧画面に戻る

**よくあるエラー**: `Method Not Allowed`
- 原因: GETリクエストで削除しようとした
- 解決: フォームのmethod="POST"を確認

---

### Step 3.17: タスク完了切り替え機能（所要時間：5分）

**このステップで学ぶこと**: タスクの完了/未完了をワンクリックで切り替える機能を実装します

**なぜ必要？**:
タスクを完了したとき、また未完了に戻したいときに簡単に切り替えられる機能が便利です。

**処理の流れ**:
1. 現在の完了状態をチェック
2. 完了→未完了、または未完了→完了に切り替え
3. 適切なメッセージを表示

**例え話**: チェックボックスの✓を付けたり外したりするようなもの。ワンクリックで状態を切り替えます。

```python
# filepath: app/routes/task.py
# ...既存のコード...

@task_bp.route('/tasks/<int:task_id>/toggle-complete', methods=['POST'])
@login_required
def toggle_complete(task_id):
    """タスクの完了状態切り替え"""
    task = Task.query.get_or_404(task_id)
    
    if not task.can_edit(current_user):
        abort(403)

  if task.is_done:
    task.status = TaskStatus.TODO
    message = f'タスク「{task.title}」を未完了に戻しました'
  else:
    task.complete()
    message = f'タスク「{task.title}」を完了しました！'

    db.session.commit()
    flash(message, 'success')
    
    return redirect(url_for('task.index'))
```

**確認方法**:
1. 「完了」ボタンをクリックでタスクが完了状態に
2. 「未完了に戻す」ボタンで元に戻る
3. 適切なメッセージが表示される

**よくあるエラー**: 完了日時が正しく設定されない
- 原因: complete()メソッドが正しく実装されていない
- 解決: Step 3.6のcomplete()メソッドを確認

### 🌐 タスク管理のルート（URL）一覧

| URL | メソッド | 機能 | 必要な権限 | 画面/処理 |
|-----|---------|------|------------|-----------|
| `/tasks` | GET | タスク一覧表示 | ログイン | 一覧画面 |
| `/tasks/new` | GET | 作成フォーム表示 | ログイン | 作成画面 |
| `/tasks/new` | POST | タスク作成処理 | ログイン | DBに保存 |
| `/tasks/<id>` | GET | タスク詳細表示 | ログイン | 詳細画面 |
| `/tasks/<id>/edit` | GET | 編集フォーム表示 | ログイン | 編集画面 |
| `/tasks/<id>/edit` | POST | タスク更新処理 | ログイン | DB更新 |
| `/tasks/<id>/delete` | POST | タスク削除処理 | ログイン | DB削除 |
| `/tasks/<id>/toggle` | POST | 完了/未完了切替 | ログイン | ステータス更新 |

---

### Step 3.18: テンプレートフォルダの作成（所要時間：2分）

**このステップで学ぶこと**: タスク関連のテンプレートを格納するフォルダを作成します

**なぜ必要？**:
HTMLテンプレートを整理して管理するために、機能ごとのフォルダが必要です。

**テンプレートの構成**:
- `templates/task/` フォルダを作成
- タスク関連のHTMLファイルを格納
- index.html、create.html、detail.html、edit.html

**例え話**: 書類を整理するフォルダのようなもの。「タスク関係」「ユーザー関係」というように分けて整理します。

```bash
# テンプレートフォルダの作成
mkdir -p app/templates/task
```

**確認方法**:
1. `app/templates/task/` フォルダが作成される
2. エラーが出ない

**よくあるエラー**: `Permission denied`
- 原因: フォルダ作成権限がない
- 解決: プロジェクトフォルダの権限を確認

---

### Step 3.19: タスク作成フォームのHTML作成（所要時間：7分）

**このステップで学ぶこと**: タスク作成用の入力フォーム画面をHTMLで作成します

**なぜ必要？**:
ユーザーがタスク情報を入力できる画面が必要です。

**HTMLテンプレートの構成**:
- Bootstrapを使った美しいデザイン
- フォームフィールドの自動生成
- エラーメッセージの表示
- CSRFトークンの含有

**例え話**: 申込用紙のようなもの。必要な項目を記入して、送信ボタンを押すとデータが送られます。

```html
<!-- filepath: app/templates/task/create.html -->
{% extends "base.html" %}
{% block content %}
<div class="row justify-content-center">
  <div class="col-md-8">
    <div class="card">
      <div class="card-header">
        <h4 class="mb-0">📝 新しいタスクを作成</h4>
      </div>
      <div class="card-body">
        <form method="POST">
          <!-- CSRFトークン（セキュリティ対策） -->
          {{ form.hidden_tag() }}
          
          <!-- タスク名入力 -->
          <div class="mb-3">
            {{ form.title.label(class="form-label") }}
            {{ form.title(class="form-control", 
               placeholder="例：プレゼン資料を作成する") }}
            {% if form.title.errors %}
            <div class="text-danger">
              {% for error in form.title.errors %}
              <small>{{ error }}</small>
              {% endfor %}
            </div>
            {% endif %}
          </div>
        </form>
      </div>
    </div>
  </div>
</div>
{% endblock %}
```

**確認方法**:
1. `/tasks/create` にアクセスしてフォームが表示される
2. タスク名入力欄が正しく表示される

**よくあるエラー**: `form.hidden_tag is not defined`
- 原因: フォームオブジェクトが渡されていない
- 解決: ルートでformをテンプレートに渡しているか確認

---

### Step 3.20: フォームの詳細説明と優先度フィールド追加（所要時間：5分）

**このステップで学ぶこと**: タスク作成フォームに詳細説明と優先度の入力欄を追加します

**なぜ必要？**:
タスクの詳細情報や優先度を設定できるようにすることで、より使いやすいアプリになります。

**追加するフィールド**:
- 詳細説明: テキストエリア（複数行入力可）
- 優先度: ドロップダウンリスト
- 送信ボタンとキャンセルボタン

**例え話**: アンケート用紙の「その他ご意見」欄のように、追加情報を書けるスペースを用意します。

```html
<!-- filepath: app/templates/task/create.html -->
<!-- ...既存のコード（formタグ内）... -->
          
          <!-- 詳細説明入力 -->
          <div class="mb-3">
            {{ form.description.label(class="form-label") }}
            {{ form.description(class="form-control", rows="4",
               placeholder="タスクの詳細内容や注意点を記入してください（任意）") }}
            {% if form.description.errors %}
            <div class="text-danger">
              {% for error in form.description.errors %}
              <small>{{ error }}</small>
              {% endfor %}
            </div>
            {% endif %}
          </div>
          
          <!-- 優先度選択 -->
          <div class="mb-3">
            {{ form.priority.label(class="form-label") }}
            {{ form.priority(class="form-select") }}
            {% if form.priority.errors %}
            <div class="text-danger">
              {% for error in form.priority.errors %}
              <small>{{ error }}</small>
              {% endfor %}
            </div>
            {% endif %}
            <div class="form-text">💡 優先度は後から変更できます</div>
          </div>
          
          <!-- ボタン -->
          <div class="d-flex justify-content-between">
            <a href="{{ url_for('task.index') }}" 
               class="btn btn-outline-secondary">
              ← キャンセル
            </a>
            {{ form.submit(class="btn btn-primary") }}
          </div>
```

**確認方法**:
1. 詳細説明のテキストエリアが表示される
2. 優先度のドロップダウンに3つの選択肢がある
3. キャンセルボタンで一覧に戻れる

**よくあるエラー**: ボタンが横に並ばない
- 原因: Bootstrapのクラスが適用されていない
- 解決: `d-flex justify-content-between`クラスを確認

---

### Step 3.21: タスク一覧画面の基本構造（所要時間：5分）

**このステップで学ぶこと**: タスク一覧を表示するHTMLテンプレートの基本部分を作成します

**なぜ必要？**:
作成したタスクを一覧で見やすく表示する画面が必要です。

**一覧画面の構成**:
- タイトルと作成ボタン
- タスクがある場合：カード形式で表示
- タスクがない場合：「タスクがありません」メッセージ

**例え話**: フォトアルバムのようなもの。写真（タスク）を一覧で見やすく配置し、クリックで詳細を見られるようにします。

```html
<!-- filepath: app/templates/task/index.html -->
{% extends "base.html" %}
{% block content %}
<div class="d-flex justify-content-between align-items-center mb-4">
  <h1>📋 タスク一覧</h1>
  <a href="{{ url_for('task.create') }}" class="btn btn-primary">
    ➕ 新しいタスクを作成
  </a>
</div>

{% if tasks %}
<div class="row">
  {% for task in tasks %}
  <div class="col-md-6 col-lg-4 mb-4">
    <div class="card h-100 {% if task.is_done %}border-success{% endif %}">
      <div
        class="card-header d-flex justify-content-between align-items-center"
      >
        <span class="badge bg-{{ task.priority.badge_color }}">
          {% if task.priority.value == 'high' %}🔥{% elif task.priority.value ==
          'medium' %}⚡{% else %}📋{% endif %} {{ task.priority.label }}
        </span>
        <span class="badge bg-{{ task.status.badge_color }}">
          {% if task.is_done %}✅{% elif task.status.value == 'in_progress'
          %}🔄{% else %}📝{% endif %} {{ task.status.label }}
        </span>
      </div>
      <div class="card-body">
        <h5
          class="card-title {% if task.is_done %}text-decoration-line-through text-muted{% endif %}"
        >
          {{ task.title }}
        </h5>
        {% if task.description %}
        <p class="card-text text-muted">
          {{ task.description[:100] }}{% if task.description|length > 100
          %}...{% endif %}
        </p>
        {% endif %}
        <small class="text-muted">
          作成日：{{ task.created_at_formatted }}
        </small>
      </div>
      <div class="card-footer">
        <div class="btn-group w-100" role="group">
          <a
            href="{{ url_for('task.detail', task_id=task.id) }}"
            class="btn btn-outline-info btn-sm"
          >
            👁️ 詳細
          </a>
          {% if not task.is_done %}
          <form
            method="POST"
            action="{{ url_for('task.toggle_complete', task_id=task.id) }}"
            class="d-inline"
          >
            <button type="submit" class="btn btn-outline-success btn-sm">
              ✅ 完了
            </button>
          </form>
          {% else %}
          <form
            method="POST"
            action="{{ url_for('task.toggle_complete', task_id=task.id) }}"
            class="d-inline"
          >
            <button type="submit" class="btn btn-outline-warning btn-sm">
              🔄 未完了に戻す
            </button>
          </form>
          {% endif %}
        </div>
      </div>
    </div>
  </div>
  {% endfor %}
</div>
{% else %}
<!-- タスクがない場合の表示 -->
<div class="text-center py-5">
  <div class="mb-4">
    <div class="display-1">📝</div>
    <h3 class="text-muted">まだタスクがありません</h3>
    <p class="text-muted">最初のタスクを作成してみましょう！</p>
  </div>
  <a href="{{ url_for('task.create') }}" class="btn btn-primary btn-lg">
    ➕ 最初のタスクを作成
  </a>
</div>
{% endif %}
{% endblock %}
```

**確認方法**:
1. `/tasks` にアクセスして一覧画面が表示される
2. タスクがない場合は「まだタスクがありません」メッセージ
3. 「新しいタスクを作成」ボタンが機能する

**よくあるエラー**: `url_for` が定義されていない
- 原因: Flaskのurl_for関数がインポートされていない
- 解決: Jinja2テンプレートでは自動的に使用可能

---

### Step 3.22: タスクカードの表示（所要時間：7分）

**このステップで学ぶこと**: 各タスクをカード形式で表示する部分を実装します

**なぜ必要？**:
タスクの情報を視覚的に分かりやすく表示するため、カード形式が最適です。

**カードの構成要素**:
- ヘッダー: 優先度とステータスのバッジ
- ボディ: タイトル、説明、作成日
- フッター: アクションボタン（詳細、完了）

**例え話**: 付箋のようなもの。一枚の紙に「件名」「内容」「期限」などを書いて、壁に貼って管理します。

```html
<!-- filepath: app/templates/task/index.html -->
<!-- ...既存のコード（{% if tasks %}内）... -->
<div class="row">
  {% for task in tasks %}
  <div class="col-md-6 col-lg-4 mb-4">
    <div class="card h-100 {% if task.is_completed %}border-success{% endif %}">
      <!-- カードヘッダー -->
      <div class="card-header d-flex justify-content-between align-items-center">
        <span class="badge bg-{{ task.priority.badge_color }}">
          {% if task.priority.value == 'high' %}🔥
          {% elif task.priority.value == 'medium' %}⚡
          {% else %}📋{% endif %}
          {{ task.priority.label }}
        </span>
        <span class="badge bg-{{ task.status.badge_color }}">
          {% if task.is_completed %}✅
          {% elif task.status.value == 'in_progress' %}🔄
          {% else %}📝{% endif %}
          {{ task.status.label }}
        </span>
      </div>
      
      <!-- カードボディ -->
      <div class="card-body">
        <h5 class="card-title {% if task.is_completed %}text-decoration-line-through text-muted{% endif %}">
          {{ task.title }}
        </h5>
        {% if task.description %}
        <p class="card-text text-muted">
          {{ task.description[:100] }}{% if task.description|length > 100 %}...{% endif %}
        </p>
        {% endif %}
        <small class="text-muted">
          作成日：{{ task.created_at_formatted }}
        </small>
      </div>
    </div>
  </div>
  {% endfor %}
</div>
```

**確認方法**:
1. タスクがカード形式で表示される
2. 優先度とステータスのバッジが正しく表示
3. 完了タスクは取り消し線が入る

**よくあるエラー**: カードの高さが不揃い
- 原因: 内容量が異なるため
- 解決: `h-100`クラスで高さを揃える

---

### Step 3.23: カードのアクションボタン追加（所要時間：5分）

**このステップで学ぶこと**: 各タスクカードにアクションボタン（詳細、完了切り替え）を追加します

**なぜ必要？**:
一覧画面から直接タスクを操作できるようにすることで、使い勝手が向上します。

**ボタンの種類**:
- 詳細ボタン: タスクの詳細ページへ
- 完了ボタン: タスクを完了にする
- 未完了に戻すボタン: 完了を取り消す

**例え話**: リモコンのボタンのようなもの。直接操作できるボタンを用意して、いちいち詳細ページに移動しなくても済むようにします。

```html
<!-- filepath: app/templates/task/index.html -->
<!-- ...既存のコード（cardタグ内）... -->
      
      <!-- カードフッター -->
      <div class="card-footer">
        <div class="btn-group w-100" role="group">
          <a href="{{ url_for('task.detail', task_id=task.id) }}"
             class="btn btn-outline-info btn-sm">
            👁️ 詳細
          </a>
          {% if not task.is_completed %}
          <form method="POST" 
                action="{{ url_for('task.toggle_complete', task_id=task.id) }}"
                class="d-inline">
            <button type="submit" class="btn btn-outline-success btn-sm">
              ✅ 完了
            </button>
          </form>
          {% else %}
          <form method="POST"
                action="{{ url_for('task.toggle_complete', task_id=task.id) }}"
                class="d-inline">
            <button type="submit" class="btn btn-outline-warning btn-sm">
              🔄 未完了に戻す
            </button>
          </form>
          {% endif %}
        </div>
      </div>
```

**確認方法**:
1. 各タスクカードにボタンが表示される
2. 「詳細」ボタンで詳細ページに移動
3. 「完了」ボタンでタスクが完了状態に変わる

**よくあるエラー**: ボタンが正しく配置されない
- 原因: Bootstrapのボタングループが機能していない
- 解決: `btn-group`と`role="group"`を確認

---

### Step 3.24: タスク詳細画面の作成（所要時間：7分）

**このステップで学ぶこと**: タスクの詳細情報を表示するHTMLテンプレートを作成します

**なぜ必要？**:
タスクの全情報（完全な説明文、作成日時、完了日時など）を確認できる詳細画面が必要です。

**詳細画面の構成**:
- タスクのタイトルとステータス
- 詳細説明の全文
- 作成日時、完了日時
- 編集、削除、完了切り替えボタン

**例え話**: 商品の詳細ページのようなもの。一覧では見えなかった詳しい情報をすべて表示します。

```html
<!-- filepath: app/templates/task/detail.html -->
{% extends "base.html" %}
{% block content %}
<div class="row">
  <div class="col-md-8">
    <div class="card">
      <div
        class="card-header d-flex justify-content-between align-items-center"
      >
        <h4
          class="mb-0 {% if task.is_done %}text-decoration-line-through text-muted{% endif %}"
        >
          {{ task.title }}
        </h4>
        <div>
          <span class="badge bg-{{ task.priority.badge_color }} me-2">
            {% if task.priority.value == 'high' %}🔥
            {% elif task.priority.value == 'medium' %}⚡
            {% else %}📋{% endif %}
            {{ task.priority.label }}
          </span>
          <span class="badge bg-{{ task.status.badge_color }}">
            {% if task.is_done %}✅{% elif task.status.value == 'in_progress'
            %}🔄{% else %}📝{% endif %} {{ task.status.label }}
          </span>
        </div>
      </div>
      
      <!-- カードボディ -->
      <div class="card-body">
        {% if task.description %}
        <h6>詳細説明</h6>
        <p class="text-muted">{{ task.description|nl2br|safe }}</p>
        {% endif %}
        
        <hr>
        
        <div class="row">
          <div class="col-md-6">
            <h6>作成日時</h6>
            <p>{{ task.created_at_formatted }}</p>
          </div>
          {# 完了日時は保持しない設計のため表示なし #}
        </div>
      </div>
      
      <!-- カードフッター -->
      <div class="card-footer">
        <div class="btn-group" role="group">
          <a href="{{ url_for('task.edit', task_id=task.id) }}"
             class="btn btn-outline-primary">
            ✏️ 編集
          </a>
          {% if not task.is_done %}
          <form
            method="POST"
            action="{{ url_for('task.toggle_complete', task_id=task.id) }}"
            class="d-inline"
          >
            <button type="submit" class="btn btn-outline-success">
              ✅ 完了
            </button>
          </form>
          {% else %}
          <form method="POST"
                action="{{ url_for('task.toggle_complete', task_id=task.id) }}"
                class="d-inline">
            <button type="submit" class="btn btn-outline-warning">
              🔄 未完了に戻す
            </button>
          </form>
          {% endif %}
          <form method="POST"
                action="{{ url_for('task.delete', task_id=task.id) }}"
                class="d-inline"
                onsubmit="return confirm('本当に削除しますか？')">
            <button type="submit" class="btn btn-outline-danger">
              🗑️ 削除
            </button>
          </form>
        </div>
        <a href="{{ url_for('task.index') }}"
           class="btn btn-outline-secondary ms-3">
          ← タスク一覧に戻る
        </a>
      </div>
    </div>
  </div>
</div>
{% endblock %}
```

**確認方法**:
1. `/tasks/1` のようなURLで詳細画面が表示される
2. タスクの全情報が正しく表示される
3. 各ボタンが正しく動作する

**よくあるエラー**: `nl2br` フィルターが定義されていない
- 原因: カスタムフィルターが未登録
- 解決: Step 3.25でフィルターを登録

---

### Step 3.25: アプリケーション初期化の更新（所要時間：5分）

**このステップで学ぶこと**: Flaskアプリケーションにタスク機能を統合します

**なぜ必要？**:
作成したタスク機能をアプリケーションに登録して、実際に動くようにする必要があります。

**更新内容**:
- タスクのBlueprintを登録
- カスタムフィルターの追加（改行→<br>変換）
- ログイン設定の確認

**例え話**: ゲームに新しいステージを追加するようなもの。作った機能をメインシステムに組み込みます。

```python
# filepath: app/__init__.py
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

db = SQLAlchemy()
login_manager = LoginManager()

def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'dev-secret-key-change-later'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'user.login'
    login_manager.login_message = 'このページにアクセスするにはログインが必要です'
    login_manager.login_message_category = 'warning'
    
    @login_manager.user_loader
    def load_user(user_id):
        from app.models.user import User
        return User.query.get(int(user_id))
    
    # カスタムフィルターの追加
    @app.template_filter('nl2br')
    def nl2br_filter(text):
        """改行文字をHTMLの<br>タグに変換"""
        return text.replace('\n', '<br>')
    
    # ブループリントの登録
    from app.routes.main import main_bp
    from app.routes.user import user_bp
    from app.routes.task import task_bp
    app.register_blueprint(main_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(task_bp)
    
    return app
```

**確認方法**:
1. Flaskアプリケーションが正常に起動する
2. `/tasks` URLにアクセスできる
3. タスクの作成・編集・削除が動作する

**よくあるエラー**: `ImportError: cannot import name 'task_bp'`
- 原因: タスクルートファイルが存在しない
- 解決: Step 3.11〜3.17を完了してから実行

---

## 🎆 完成！タスク管理機能のまとめ

### 🏁 25ステップで学んだこと

#### 📦 モデル編（Step 3.1〜3.6）
- タスクモデルの作成
- Enumを使ったステータスと優先度の定義
- 日時管理とユーザー関連付け
- 便利なメソッドの実装

#### 📝 フォーム編（Step 3.7〜3.10）
- WTFormsを使ったフォーム作成
- バリデーションの設定
- 作成用と編集用フォームの分離

#### 🔗 ルート編（Step 3.11〜3.17）
- Blueprintを使ったルート定義
- CRUD操作の実装
- 権限チェックの実装
- 完了切り替え機能

#### 🎨 テンプレート編（Step 3.18〜3.24）
- Bootstrapを使った美しいUI
- カード形式のタスク表示
- アクションボタンの実装
- 詳細画面の作成

#### ⚙️ 統合編（Step 3.25）
- Flaskアプリへの統合
- カスタムフィルターの追加

### 🔑 重要な概念

#### Enum（列挙型）の活用
**Enum**は、決まった選択肢を定義するのに便利です。タスクのステータス（未着手、進行中、完了）のように、固定の値を扱う時に使います。

#### モデルのメソッド
**モデルのメソッド**（`can_edit`、`complete` など）を定義することで、ビジネスロジックをモデルに集約できます。

#### 権限チェック
**権限チェック**により、他人のタスクを勝手に編集できないようにしています。基本的なセキュリティ対策です。

---

## 🚀 動作確認手順

### Step 1: データベースの初期化
```bash
python init_db.py
```
成功メッセージが表示されることを確認

### Step 2: アプリケーションの起動
```bash
python run.py
```
`Running on http://127.0.0.1:5000` が表示されることを確認

### Step 3: ブラウザでテスト

#### 🔸 テスト順序
1. **ログイン**: `http://localhost:5000/login`
2. **タスク一覧**: `http://localhost:5000/tasks`
3. **タスク作成**: `http://localhost:5000/tasks/create`
4. **タスク詳細**: 作成したタスクをクリック
5. **タスク編集**: 編集ボタンをクリック
6. **完了切り替え**: 完了/未完了ボタンをテスト
7. **タスク削除**: 削除ボタンをテスト

#### 🧪 テストデータ例
- **タスク名**: 「プレゼン資料を作成する」
- **詳細説明**: 「月曜日の会議用の資料を作成」
- **優先度**: 「高」

### ✅ 確認ポイント
- [ ] タスクが作成できる
- [ ] タスク一覧に表示される
- [ ] カード形式で見やすい
- [ ] 完了/未完了が切り替えられる
- [ ] 編集・削除ができる

### 🛠️ トラブルシューティング総合表

| エラー種別 | エラーメッセージ | 原因 | 解決方法 |
|-----------|---------------|------|----------|
| **インポートエラー** | | | |
| ModuleNotFoundError | `No module named 'app.models.task'` | ファイルが作成されていない | `app/models/task.py`を作成 |
| ImportError | `cannot import name 'Task'` | クラス定義が不完全 | Task クラスの定義を確認 |
| **データベースエラー** | | | |
| OperationalError | `no such table: tasks` | テーブルが作成されていない | `task db:setup`を実行 |
| IntegrityError | `NOT NULL constraint failed` | 必須フィールドが空 | title, created_by を確認 |
| **フォームエラー** | | | |
| ValidationError | `This field is required` | 必須項目が未入力 | タイトルを入力 |
| TypeError | `coerce() takes 1 positional argument` | SelectFieldの型エラー | `coerce=int`を追加 |
| **ルートエラー** | | | |
| 404 Not Found | `The requested URL was not found` | ルートが登録されていない | Blueprintの登録を確認 |
| 403 Forbidden | `You don't have permission` | 権限チェックで拒否 | ログイン状態とユーザーIDを確認 |
| **テンプレートエラー** | | | |
| TemplateNotFound | `template not found` | テンプレートファイルがない | `templates/tasks/`フォルダを確認 |
| UndefinedError | `'task' is undefined` | 変数が渡されていない | render_templateの引数を確認 |

---

## 🎉 まとめ

### 📚 今日学んだこと
- タスクモデルと Enum（ステータス、優先度）
- タスクの作成・一覧・詳細・編集・削除機能（CRUD）
- 権限チェックによるセキュリティ対策
- 直感的で使いやすい UI 設計
- WTFormsを使ったフォームバリデーション

### 🎯 明日の予告
**Day 4: タスク一覧・詳細表示の改善**
- フィルタリング機能
- ソート機能
- ページネーション
- 検索機能の基礎

### 💪 ここまでの進捗
```
Day 1: ✅ 環境構築
Day 2: ✅ ユーザー認証
Day 3: ✅ タスク管理基本機能  ← 今ここ！
Day 4: 🔜 一覧・詳細改善
...
Day 21: 🎯 完成！
```

---

### 🧠 理解度チェック（5分）

以下の質問に答えて、今日の学習内容を確認しましょう：

| 質問 | 回答欄 | 解答例 |
|------|--------|--------|
| タスクの状態を管理する仕組みの名前は？ | _____________ | Enum（列挙型） |
| データベースのテーブル構造を定義するクラスは？ | _____________ | Model |
| ユーザーとタスクの関連を作る制約は？ | _____________ | 外部キー（ForeignKey） |
| CRUD操作のうち「R」は何を表す？ | _____________ | Read（読み取り） |
| フォームの必須入力チェックを行うバリデータは？ | _____________ | DataRequired() |

### ✅ セルフチェックリスト

今日の学習で以下ができるようになったかチェック：
- [ ] SQLAlchemyでモデルを定義できる
- [ ] Enum型でステータスや優先度を管理できる
- [ ] 外部キー制約でテーブル間の関連を作れる
- [ ] タスクの作成機能を実装できる
- [ ] 一覧表示機能を実装できる
- [ ] 詳細表示機能を実装できる
- [ ] 編集・削除機能を実装できる
- [ ] フォームバリデーションが理解できた
- [ ] ユーザー権限チェックの重要性が理解できた
- [ ] 明日の一覧・詳細改善が楽しみになった

**実務レベル到達度**: 今日の内容で、基本的なCRUDアプリケーションが作れるレベルに到達しました！

**🎆 お疲れさまでした！**

25ステップに分けて、タスク管理の基本機能を実装しました。小さなステップを積み重ねることで、確実に機能を完成させることができました。

明日は、より使いやすい一覧表示と詳細ページを作りましょう！🚀
