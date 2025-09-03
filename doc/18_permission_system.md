---
marp: true
theme: default
class:
  - lead
  - invert

style: |
  .permission-hero {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    padding: 30px;
    border-radius: 15px;
    margin: 20px 0;
    text-align: center;
    box-shadow: 0 10px 30px rgba(102, 126, 234, 0.3);
  }
  .security-box {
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
  .principle-box {
    background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
    color: white;
    padding: 15px;
    border-radius: 8px;
    margin: 15px 0;
    box-shadow: 0 6px 20px rgba(79, 172, 254, 0.2);
  }
---

# Day 18: 🔐 シンプル権限システム

<div class="permission-hero">

## 今日学ぶこと 🎯

**既存のシンプルな権限システム（管理者・作成者・担当者）の動作を理解し、実際の使い方を学ぶ**

セキュリティとユーザビリティの完璧なバランス！

---

### 📊 実装ステップ一覧

| パート | 内容 | ステップ数 | 所要時間 |
|--------|------|-----------|----------|
| **Part 1** | 権限システム確認 | 2ステップ | 15分 |
| **Part 2** | タスク権限確認 | 2ステップ | 15分 |
| **Part 3** | プロジェクト権限確認 | 1ステップ | 10分 |
| **Part 4** | テンプレート権限確認 | 1ステップ | 10分 |
| **合計** | - | **6ステップ** | **約50分** |

---

### 🔒 権限システム概要

| 権限レベル | 対象ユーザー | 操作可能範囲 | 判定条件 |
|----------|------------|-------------|----------|
| **管理者** | is_admin=True | 全ての操作 | current_user.is_admin |
| **作成者** | タスク作成者 | 自分のタスクのみ | created_by == user_id |
| **担当者** | タスク担当者 | 担当タスクのみ | assignee_id == user_id |
| **一般ユーザー** | 上記以外 | 閲覧のみ | 上記以外 |

---

### 🚪 アクセス制御表

| 機能 | 管理者 | 作成者 | 担当者 | 一般 |
|------|-------|-------|-------|------|
| **タスク閲覧** | ✓ | ✓ | ✓ | ✓ |
| **タスク編集** | ✓ | ✓ | ✓ | × |
| **タスク削除** | ✓ | × | × | × |
| **プロジェクト編集** | ✓ | ✓ | × | × |
| **プロジェクト削除** | ✓ | × | × | × |
| **ユーザー管理** | ✓ | × | × | × |

---

### 🔍 セキュリティ原則

| 原則 | 実装方法 | 適用範囲 |
|------|----------|----------|
| **デフォルト拒否** | 権限なしは拒否 | 全操作 |
| **最小権限** | 必要最小限の権限のみ | 機能割り当て |
| **バックエンド検証** | サーバーサイドで確実に検証 | 全API |
| **フロントエンド制御** | UI表示・非表示制御 | ユーザビリティ |

</div>

---

## なぜこれを学ぶのか？

マルチユーザーアプリケーションでは、**誰が何をできるか**を適切に制御する必要があります。複雑すぎるシステムは管理が困難になるため、シンプルで効果的な権限設計を学びます。

---

## 実装内容

### ステップ 1: 現在の権限システムの確認

既存のコードを見てみましょう：

```python
# app/models/user.py から抜粋
class User(UserMixin, db.Model):
    # ...
    is_admin = db.Column(db.Boolean, default=False, nullable=False)
    # ...

    def has_permission(self, permission_type):
        """権限チェック"""
        if self.is_admin:
            return True  # 管理者は全ての権限を持つ

        # 一般ユーザーは基本的な操作のみ
        basic_permissions = ['view', 'create_own', 'edit_own']
        return permission_type in basic_permissions
```

---

### ステップ 2: タスク権限の実装例

```python
# app/routes/task.py から抜粋
@task_bp.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit(id):
    task = Task.query.get_or_404(id)

    # 権限チェック: 管理者、作成者、担当者のみ編集可能
    if not (current_user.is_admin or
            task.created_by == current_user.id or
            task.assignee_id == current_user.id):
        flash('このタスクを編集する権限がありません', 'danger')
        return redirect(url_for('task.detail', id=id))

    # 既存の編集処理...
```

---

### ステップ 3: プロジェクト権限の実装例

```python
# app/routes/project.py から抜粋
@project_bp.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit(id):
    project = Project.query.get_or_404(id)

    # 権限チェック: 管理者または作成者のみ編集可能
    if not (current_user.is_admin or project.created_by == current_user.id):
        flash('このプロジェクトを編集する権限がありません', 'danger')
        return redirect(url_for('project.detail', id=id))

    # 既存の編集処理...
```

---

### ステップ 4: テンプレートでの権限制御

```html
<!-- app/templates/task/detail.html から抜粋 -->
{% if current_user.is_admin or task.created_by == current_user.id or
task.assignee_id == current_user.id %}
<a href="{{ url_for('task.edit', id=task.id) }}" class="btn btn-primary">
  <i class="fas fa-edit"></i> 編集
</a>
{% endif %} {% if current_user.is_admin %}
<button
  type="button"
  class="btn btn-danger"
  data-bs-toggle="modal"
  data-bs-target="#deleteModal"
>
  <i class="fas fa-trash"></i> 削除
</button>
{% endif %}
```

---

## ポイント解説

**基本権限管理の重要な概念**

1. **管理者権限**: `is_admin` フラグによる最高権限
2. **作成者権限**: `created_by` による所有者ベースの権限
3. **担当者権限**: `assignee_id` による作業者権限
4. **権限チェック**: バックエンドでの確実な権限検証

往々にして、権限管理は厩舎の管理体制と同じですな。**適切な責任範囲を設定することで、システムの安全性と効率性が保たれる**というわけです。

---

## 今日の成果確認

このステップで学んだ機能の動作確認：

| 確認項目 | ユーザー種別 | 期待する動作 |
|---------|----------|-------------|
| **タスク編集権限** | 一般ユーザー | 他人のタスク編集で拒否される |
| **プロジェクト権限** | 作成者 | 自分のプロジェクトのみ編集・削除可能 |
| **管理者権限** | 管理者 | 全ての操作が可能 |
| **UI制御** | 全ユーザー | 権限に応じたボタンの表示・非表示 |
| **アクセスコントロール** | 全ユーザー | 権限のない操作でエラーメッセージ |

---

## まとめ

- **シンプルな権限設計**: 管理者・作成者・担当者の 3 層構造で十分実用的
- **バックエンド検証**: 全ての操作で確実な権限チェックを実施
- **フロントエンド制御**: ユーザビリティ向上のための表示制御
- **セキュリティ原則**: デフォルト拒否、最小権限の原則

明日はデプロイ準備で、本番環境での動作に向けた設定を学びます！
