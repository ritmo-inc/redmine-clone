---
marp: true
theme: default
class:
  - lead
  - invert

style: |
  .edit-hero {
    background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
    color: white;
    padding: 30px;
    border-radius: 15px;
    margin: 20px 0;
    text-align: center;
    box-shadow: 0 8px 32px rgba(239, 68, 68, 0.3);
  }
  .feature-card {
    background: linear-gradient(135deg, #1e293b 0%, #334155 100%);
    border: 2px solid #ef4444;
    border-radius: 12px;
    padding: 20px;
    margin: 15px 0;
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.2);
  }
  .columns {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 1rem;
  }
  .code-block {
    background: #0f172a;
    border: 1px solid #334155;
    border-radius: 8px;
    padding: 20px;
    margin: 15px 0;
    font-family: 'JetBrains Mono', monospace;
  }
  .danger {
    background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
    color: white;
    padding: 15px;
    border-radius: 8px;
    margin: 15px 0;
  }
---

# Day 5: ✏️ タスク編集・削除機能

<div class="edit-hero">
  <h2>🛠️ データの操作と管理</h2>
  <p>タスクの更新と削除を安全に実装しよう</p>
</div>

---

### 🎯 今日の学習目標

この1日の学習を完了すると、以下のスキルが身につきます：

| 学習目標 | 実務での活用場面 | 習得レベル |
|---------|---------------|----------|
| **更新フォーム設計** | 既存データの編集画面 | ✅ 入力値事前設定ができる |
| **削除機能の安全実装** | データ削除の確認機能 | ✅ 誤削除防止の仕組みが作れる |
| **権限チェック強化** | セキュアなデータ操作 | ✅ 所有者チェックができる |
| **フラッシュメッセージ活用** | ユーザビリティ向上 | ✅ 適切なフィードバックが作れる |
| **リダイレクト制御** | スムーズなページ遷移 | ✅ ユーザー体験を最適化できる |
| **エラーハンドリング** | 堅牢なシステム設計 | ✅ 例外処理を適切に実装できる |

### 💼 実務での価値

**なぜ編集・削除機能を学ぶのか？**
- **CRUD完成**により実用的なWebアプリケーションが完成
- **セキュリティ対策**（所有者チェック、削除確認）を実践で習得
- **ユーザビリティ設計**（確認ダイアログ、フィードバック）のベストプラクティス
- **エラーハンドリング**で堅牢なシステム構築スキルを身につける

---

## 今日のゴール 🎯

**タスクの編集・削除機能を完成させ、完全な CRUD 操作（作成・読み取り・更新・削除）が可能なタスク管理システムを作る**

<div class="highlight">
作成したタスクを「修正・改善・削除」できる柔軟性のあるシステムの実現
</div>

---

## なぜこれを学ぶのか？ 🤔

現実のタスク管理では、状況の変化に応じてタスクの内容を**修正**したり、不要になったタスクを**削除**したりする必要があります。

<div class="columns">

**現実のシナリオ**

- 📝 締切が変更された
- 🔄 優先度が変わった
- ❌ プロジェクトがキャンセル
- 🔧 内容の詳細化が必要

**今日実現すること**

- ✏️ 安全なタスク編集機能
- 🗑️ 確認付き削除機能
- 🔒 権限チェック
- ⚡ 直感的な UX

</div>

---

## 実装内容 🛠️

### 📊 Day 5 実装ステップ一覧

| カテゴリ | 内容 | 所要時間 |
|---------|------|----------|
| **編集フォーム** | 編集専用フォームの作成 | 30分 |
| **編集ルート** | 権限チェック付き更新処理 | 40分 |
| **削除機能** | 確認付き削除処理 | 30分 |
| **一括操作** | 複数タスクの同時操作 | 45分 |
| **UI/UX改善** | モーダル・確認画面の実装 | 35分 |
| **合計** | - | **約180分** |

### 1. タスク編集フォームの改良

<div class="code-block">

```python
# app/forms/task.py（編集フォームの拡張）
class TaskEditForm(FlaskForm):
    """タスク編集専用フォーム"""
    title = StringField('タスク名', validators=[
        DataRequired(message='タスク名は必須です'),
        Length(min=1, max=200, message='タスク名は200文字以下で入力してください')
    ])

    description = TextAreaField('詳細説明', validators=[
        Length(max=1000, message='詳細説明は1000文字以下で入力してください')
    ])

    status = SelectField('ステータス',
        choices=[
            (TaskStatus.TODO.value, TaskStatus.TODO.label),
            (TaskStatus.IN_PROGRESS.value, TaskStatus.IN_PROGRESS.label),
            (TaskStatus.COMPLETED.value, TaskStatus.COMPLETED.label)
        ],
        validators=[DataRequired()]
    )

    priority = SelectField('優先度',
        choices=[
            (TaskPriority.LOW.value, TaskPriority.LOW.label),
            (TaskPriority.MEDIUM.value, TaskPriority.MEDIUM.label),
            (TaskPriority.HIGH.value, TaskPriority.HIGH.label)
        ],
        validators=[DataRequired()]
    )

    # 期限設定（オプション）
    due_date = DateField('期限日', validators=[Optional()])

    submit = SubmitField('タスクを更新')

    def validate_due_date(self, due_date):
        """期限日のバリデーション"""
        if due_date.data and due_date.data < date.today():
            raise ValidationError('期限日は今日以降の日付を設定してください')
```

</div>

---

### 2. 編集ルートの実装

<div class="code-block">

```python
# app/routes/task.py（編集機能の実装）
@task_bp.route('/tasks/<int:task_id>/edit', methods=['GET', 'POST'])
@login_required
def edit(task_id):
    """タスク編集"""
    task = Task.query.get_or_404(task_id)

    # 権限チェック（作成者のみ編集可能）
    if not task.can_edit(current_user):
        flash('このタスクを編集する権限がありません。', 'error')
        abort(403)

    form = TaskEditForm(obj=task)

    if form.validate_on_submit():
        try:
            # 変更前の状態を記録（ログ用）
            old_status = task.status
            old_title = task.title

            # フォームデータで更新
            task.title = form.title.data.strip()
            task.description = form.description.data.strip() if form.description.data else None
            task.priority = TaskPriority(form.priority.data)
            task.status = TaskStatus(form.status.data)
            task.due_date = form.due_date.data

            # ステータス変更時の特別処理
            if old_status != task.status:
                if task.status == TaskStatus.COMPLETED and not task.completed_at:
                    task.complete()  # 完了処理
                elif task.status != TaskStatus.COMPLETED and task.completed_at:
                    task.completed_at = None  # 完了状態をリセット

            # データベースに保存
            db.session.commit()

            # 成功メッセージ
            if old_title != task.title:
                flash(f'タスク「{old_title}」を「{task.title}」に更新しました！', 'success')
            else:
                flash(f'タスク「{task.title}」を更新しました！', 'success')

            return redirect(url_for('task.detail', task_id=task.id))

        except Exception as e:
            db.session.rollback()
            flash('タスクの更新に失敗しました。もう一度お試しください。', 'error')

    return render_template('task/edit.html',
                         title=f'タスク編集 - {task.title}',
                         form=form,
                         task=task)

@task_bp.route('/tasks/<int:task_id>/delete', methods=['POST'])
@login_required
def delete(task_id):
    """タスク削除"""
    task = Task.query.get_or_404(task_id)

    # 権限チェック
    if not task.can_edit(current_user):
        flash('このタスクを削除する権限がありません。', 'error')
        abort(403)

    try:
        task_title = task.title  # 削除前にタイトルを保存
        db.session.delete(task)
        db.session.commit()

        flash(f'タスク「{task_title}」を削除しました。', 'info')
        return redirect(url_for('task.index'))

    except Exception as e:
        db.session.rollback()
        flash('タスクの削除に失敗しました。', 'error')
        return redirect(url_for('task.detail', task_id=task_id))

@task_bp.route('/tasks/<int:task_id>/quick-status', methods=['POST'])
@login_required
def quick_status_change(task_id):
    """ステータスクイック変更"""
    task = Task.query.get_or_404(task_id)

    if not task.can_edit(current_user):
        return jsonify({'success': False, 'message': '権限がありません'}), 403

    new_status = request.json.get('status')
    if not new_status or new_status not in [s.value for s in TaskStatus]:
        return jsonify({'success': False, 'message': '無効なステータスです'}), 400

    try:
        old_status = task.status
        task.status = TaskStatus(new_status)

        # 完了処理
        if task.status == TaskStatus.COMPLETED and not task.completed_at:
            task.complete()
        elif task.status != TaskStatus.COMPLETED and task.completed_at:
            task.completed_at = None

        db.session.commit()

        return jsonify({
            'success': True,
            'message': f'ステータスを「{old_status.label}」から「{task.status.label}」に変更しました',
            'new_status': task.status.value,
            'new_status_label': task.status.label
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': 'ステータス更新に失敗しました'}), 500
```

</div>

---

### 3. 編集テンプレートの作成

<div class="code-block">

```html
<!-- app/templates/task/edit.html -->
{% extends "base.html" %} {% block content %}
<div class="container-fluid">
  <div class="row justify-content-center">
    <div class="col-lg-8">
      <!-- ヘッダー -->
      <div class="d-flex align-items-center mb-4">
        <a
          href="{{ url_for('task.detail', task_id=task.id) }}"
          class="btn btn-outline-secondary me-3"
        >
          <i class="fas fa-arrow-left"></i>
        </a>
        <div>
          <h1 class="mb-1">✏️ タスク編集</h1>
          <p class="text-muted mb-0">{{ task.title }}</p>
        </div>
      </div>

      <!-- 編集フォーム -->
      <div class="card shadow">
        <div class="card-header bg-primary text-white">
          <h5 class="mb-0"><i class="fas fa-edit"></i> タスク情報の編集</h5>
        </div>
        <div class="card-body">
          <form method="POST" novalidate>
            {{ form.hidden_tag() }}

            <div class="row">
              <!-- タスク名 -->
              <div class="col-md-12 mb-3">
                {{ form.title.label(class="form-label") }} {{
                form.title(class="form-control form-control-lg",
                placeholder="例：プレゼン資料を作成する") }} {% if
                form.title.errors %}
                <div class="invalid-feedback d-block">
                  {% for error in form.title.errors %} {{ error }} {% endfor %}
                </div>
                {% endif %}
              </div>

              <!-- ステータスと優先度 -->
              <div class="col-md-6 mb-3">
                {{ form.status.label(class="form-label") }} {{
                form.status(class="form-select") }} {% if form.status.errors %}
                <div class="invalid-feedback d-block">
                  {% for error in form.status.errors %} {{ error }} {% endfor %}
                </div>
                {% endif %}
              </div>

              <div class="col-md-6 mb-3">
                {{ form.priority.label(class="form-label") }} {{
                form.priority(class="form-select") }} {% if form.priority.errors
                %}
                <div class="invalid-feedback d-block">
                  {% for error in form.priority.errors %} {{ error }} {% endfor
                  %}
                </div>
                {% endif %}
              </div>

              <!-- 期限日 -->
              <div class="col-md-6 mb-3">
                {{ form.due_date.label(class="form-label") }} {{
                form.due_date(class="form-control") }} {% if
                form.due_date.errors %}
                <div class="invalid-feedback d-block">
                  {% for error in form.due_date.errors %} {{ error }} {% endfor
                  %}
                </div>
                {% endif %}
                <div class="form-text">
                  期限を設定しない場合は空欄にしてください
                </div>
              </div>

              <!-- 説明 -->
              <div class="col-md-12 mb-3">
                {{ form.description.label(class="form-label") }} {{
                form.description(class="form-control", rows="4",
                placeholder="タスクの詳細内容や注意点を記入してください（任意）")
                }} {% if form.description.errors %}
                <div class="invalid-feedback d-block">
                  {% for error in form.description.errors %} {{ error }} {%
                  endfor %}
                </div>
                {% endif %}
                <div class="form-text">
                  <span id="char-count">0</span> / 1000 文字
                </div>
              </div>
            </div>

            <!-- ボタンエリア -->
            <div
              class="d-flex justify-content-between align-items-center pt-3 border-top"
            >
              <div>
                <a
                  href="{{ url_for('task.detail', task_id=task.id) }}"
                  class="btn btn-outline-secondary"
                >
                  <i class="fas fa-times"></i> キャンセル
                </a>
              </div>
              <div>{{ form.submit(class="btn btn-primary btn-lg") }}</div>
            </div>
          </form>
        </div>
      </div>

      <!-- 危険ゾーン -->
      <div class="card mt-4 border-danger">
        <div class="card-header bg-danger text-white">
          <h6 class="mb-0">
            <i class="fas fa-exclamation-triangle"></i> 危険な操作
          </h6>
        </div>
        <div class="card-body">
          <p class="text-muted mb-3">
            このタスクを削除すると、復元することはできません。
            本当に削除してもよろしいですか？
          </p>
          <button
            type="button"
            class="btn btn-outline-danger"
            data-bs-toggle="modal"
            data-bs-target="#deleteModal"
          >
            <i class="fas fa-trash"></i> タスクを削除
          </button>
        </div>
      </div>
    </div>
  </div>
</div>

<!-- 削除確認モーダル -->
<div class="modal fade" id="deleteModal" tabindex="-1">
  <div class="modal-dialog">
    <div class="modal-content">
      <div class="modal-header bg-danger text-white">
        <h5 class="modal-title">
          <i class="fas fa-exclamation-triangle"></i> 削除の確認
        </h5>
        <button
          type="button"
          class="btn-close btn-close-white"
          data-bs-dismiss="modal"
        ></button>
      </div>
      <div class="modal-body">
        <p><strong>「{{ task.title }}」</strong>を削除しようとしています。</p>
        <p class="text-danger">
          <i class="fas fa-warning"></i>
          この操作は取り消すことができません。本当に削除しますか？
        </p>
      </div>
      <div class="modal-footer">
        <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">
          キャンセル
        </button>
        <form
          method="POST"
          action="{{ url_for('task.delete', task_id=task.id) }}"
          class="d-inline"
        >
          <button type="submit" class="btn btn-danger">
            <i class="fas fa-trash"></i> 削除する
          </button>
        </form>
      </div>
    </div>
  </div>
</div>

<script>
  // 文字数カウント
  document.addEventListener("DOMContentLoaded", function () {
    const textarea = document.querySelector('textarea[name="description"]');
    const charCount = document.getElementById("char-count");

    function updateCharCount() {
      const count = textarea.value.length;
      charCount.textContent = count;
      charCount.className = count > 1000 ? "text-danger" : "text-muted";
    }

    textarea.addEventListener("input", updateCharCount);
    updateCharCount(); // 初期表示
  });
</script>
{% endblock %}
```

</div>

---

### 4. 詳細表示の編集・削除ボタン改良

<div class="feature-card">

**アクションボタンの改良ポイント**

- ✅ 直感的なアイコン使用
- 🎨 色分けによる操作区別
- 🔒 権限に応じた表示切り替え
- ⚡ AJAX 対応のクイック操作

</div>

### 🔐 権限チェックとセキュリティ

| チェック項目 | 実装場所 | 目的 | エラー時の動作 |
|-------------|---------|------|---------------|
| ログイン確認 | `@login_required` | 未ログインユーザーの排除 | ログイン画面へリダイレクト |
| 作成者確認 | `task.can_edit()` | 他人のタスク編集防止 | 403エラーを返す |
| CSRF保護 | FlaskForm | クロスサイト攻撃防止 | フォーム送信を拒否 |
| 入力検証 | バリデーター | 不正データの防止 | エラーメッセージ表示 |
| SQLインジェクション対策 | SQLAlchemy | DB攻撃防止 | 自動エスケープ |

---

### 5. セキュリティ対策

<div class="code-block">

```python
# app/models/task.py（権限チェック機能の強化）
class Task(db.Model):
    # ... (既存のコード)

    def can_edit(self, user):
        """編集権限の詳細チェック"""
        # 作成者は編集可能
        if self.created_by == user.id:
            return True

        # 管理者は全て編集可能（将来の拡張用）
        if hasattr(user, 'is_admin') and user.is_admin:
            return True

        return False

    def can_delete(self, user):
        """削除権限のチェック"""
        # 現在は編集権限と同じ
        return self.can_edit(user)

    def get_edit_history(self):
        """編集履歴の取得（将来の拡張用）"""
        # 将来的には編集ログテーブルと連携
        return []
```

</div>

---

## ポイント解説 💡

<div class="columns">

### 1. **権限ベースアクセス**

他人のタスクを勝手に編集・削除できないよう、厳格な権限チェックを実装

### 2. **確認ダイアログ**

削除操作には必ず確認モーダルを表示し、誤操作を防止

</div>

<div class="columns">

### 3. **バリデーション強化**

フォーム送信時のデータ検証で、不正なデータの保存を防止

### 4. **ユーザーフィードバック**

操作結果を明確にフラッシュメッセージで通知

</div>

---

## 今日の成果 🎉

<div class="success">

以下の手順で動作確認をしてください：

1. **既存タスクの編集テスト**

   - タスク詳細ページから「編集」ボタンをクリック
   - 各フィールドを変更して保存

2. **削除機能のテスト**

   - 削除ボタンクリック → 確認モーダル表示
   - 実際に不要なタスクを削除

3. **権限チェックの確認**
   - 他のユーザーでログインして編集できないことを確認

</div>

### 📝 フォームバリデーション一覧

| フィールド | バリデーター | エラー条件 | エラーメッセージ |
|-----------|-------------|-----------|---------------|
| タスク名 | `DataRequired`, `Length(1-200)` | 空欄または200文字超 | 「タスク名は必須です」 |
| 詳細説明 | `Length(max=1000)` | 1000文字超 | 「詳細説明は1000文字以下で」 |
| ステータス | `DataRequired` | 未選択 | 「ステータスを選択してください」 |
| 優先度 | `DataRequired` | 未選択 | 「優先度を選択してください」 |
| 期限日 | `Optional`, カスタム検証 | 過去の日付 | 「期限日は今日以降の日付を」 |

---

## エラーハンドリング 🛡️

<div class="warning">

**よくあるエラーと対処法**

- **403 エラー**: 権限がない → ログインユーザーを確認
- **404 エラー**: タスクが見つからない → URL が正しいか確認
- **フォームエラー**: バリデーション失敗 → 入力内容を見直し

</div>

---

## まとめ ✨

<div class="highlight">

**今日実装した機能**

- ✏️ 安全なタスク編集機能
- 🗑️ 確認付き削除機能
- 🔒 権限ベースアクセス制御
- 📝 バリデーション強化
- 🎨 直感的な UI/UX

</div>

**明日は基本ダッシュボードを作成し、全体の進捗状況を可視化します！**

---

### 🧠 理解度チェック（5分）

以下の質問に答えて、今日の学習内容を確認しましょう：

| 質問 | 回答欄 | 解答例 |
|------|--------|--------|
| 既存データをフォームに事前設定する方法は？ | _____________ | form.field.data = value |
| 削除前にユーザーに確認を求めるUI要素は？ | _____________ | 確認ダイアログ |
| データの所有者をチェックする仕組みは？ | _____________ | 権限チェック |
| 操作完了をユーザーに知らせる仕組みは？ | _____________ | フラッシュメッセージ |
| 不正アクセスを防ぐHTTPステータスコードは？ | _____________ | 403 Forbidden |

### ✅ セルフチェックリスト

今日の学習で以下ができるようになったかチェック：
- [ ] タスクの編集機能を実装できる
- [ ] 既存データをフォームに事前設定できる
- [ ] 削除機能を安全に実装できる
- [ ] 確認ダイアログを適切に使える
- [ ] 権限チェックでセキュリティを強化できる
- [ ] 404・403エラーを適切に処理できる
- [ ] フラッシュメッセージでユーザビリティを向上できる
- [ ] エラーハンドリングの重要性が理解できた
- [ ] CRUD操作の完成により達成感を味わえた
- [ ] 明日のダッシュボード作成が楽しみになった

**実務レベル到達度**: 今日の内容で、安全で使いやすいWebアプリが作れるレベルに到達しました！

<div class="info">
お疲れさまでした！これで安心してタスクを編集・削除できるシステムが完成しました 🚀
</div>
