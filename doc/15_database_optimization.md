# Day 15: データベース最適化と関係性の理解

---

## 今日のゴール

データベースのクエリを効率化し、テーブル間の関係性を深く理解して、より高速なアプリケーションを作成する

---

## なぜこれを学ぶのか？

アプリケーションが成長すると、データ量も増加します。効率的なデータベース設計と最適化されたクエリにより、ユーザーの待ち時間を短縮し、快適な操作体験を提供できます。

---

## 実装内容

### 1. インデックスの追加

よく検索される項目にインデックスを追加して、検索速度を向上させます。

```python
# migration file
def upgrade():
    # メールアドレスとユーザー名の検索を高速化
    op.create_index('idx_user_email', 'user', ['email'])
    op.create_index('idx_user_name', 'user', ['name'])

    # タスクの検索を高速化
    op.create_index('idx_task_status', 'task', ['status'])
    op.create_index('idx_task_project_id', 'task', ['project_id'])
```

### 2. N+1 問題の解決

```python
# 改善前（N+1問題）
projects = Project.query.all()
for project in projects:
    print(project.tasks)  # 各プロジェクトでクエリが実行される

# 改善後（eager loading）
projects = Project.query.options(joinedload(Project.tasks)).all()
for project in projects:
    print(project.tasks)  # 一度のクエリですべて取得
```

### 3. クエリの最適化

```python
# app/models/user.py の改善
@property
def active_tasks(self):
    """未完了のタスク一覧（最適化版）"""
    return Task.query.filter(
        Task.user_id == self.id,
        Task.status != TaskStatus.COMPLETED
    ).all()

@property
def project_count(self):
    """参加プロジェクト数（効率的カウント）"""
    return db.session.query(project_members).filter(
        project_members.c.user_id == self.id
    ).count()
```

---

## ポイント解説

### 1. データベースパフォーマンスの基本

- **インデックス**: 辞書の索引のように、検索を高速化
- **正規化**: データの重複を避けて整理
- **クエリ最適化**: 必要なデータのみを効率的に取得

### 2. 関係性の種類

会社の組織のように、データベースのテーブル間にも様々な関係があります：

- **1 対多**: 1 つのプロジェクトに複数のタスク
- **多対多**: ユーザーは複数のプロジェクトに参加可能

### 3. パフォーマンス測定

変更前後でクエリ実行時間を計測し、改善効果を確認することが重要です。

---

## 今日の成果

`task run` でサーバーを起動し、以下を確認してください：

1. プロジェクト一覧の表示が高速化されている
2. ユーザー検索が素早く動作する
3. タスク一覧のフィルタリングがスムーズ

---

## まとめ

- インデックスで検索性能を向上
- eager loading で N+1 問題を解決
- 適切な関係性設計でデータ整合性を保持
