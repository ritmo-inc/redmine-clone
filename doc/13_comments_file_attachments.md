# Day 13: タスクのコメント機能とファイル添付機能

## 今日のゴール

タスクへのコメント機能とファイル添付機能を実装し、チーム間のコミュニケーションと情報共有を促進する機能を構築します。

## なぜこれを学ぶのか？

プロジェクト管理において、コミュニケーションは成功の鍵となります。タスクに関する議論、進捗報告、資料の共有などを一元化することで、情報の散逸を防ぎ、チーム全体の生産性を向上させることができます。これは、**タスクごとに設置された掲示板**のように、関連する全ての情報が一箇所に集約される仕組みです。

## 実装内容

### 1. コメント機能のデータモデル作成

タスクにコメントを投稿できるデータベース構造を構築します。

```python
# app/models/task_comment.py
class TaskComment(db.Model):
    """Task comment model definition"""

    __tablename__ = "task_comment"

    id: Mapped[int] = mapped_column(db.Integer, primary_key=True)
    content: Mapped[str] = mapped_column(db.Text, nullable=False)
    task_id: Mapped[int] = mapped_column(
        db.Integer, db.ForeignKey("task.id", ondelete="CASCADE"), nullable=False
    )
    user_id: Mapped[int] = mapped_column(
        db.Integer, db.ForeignKey("user.id", ondelete="CASCADE"), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        db.DateTime, nullable=False, default=datetime.utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    # リレーション
    task: Mapped["Task"] = relationship("Task", back_populates="comments")
    user: Mapped["User"] = relationship("User", back_populates="task_comments")
```

### 2. ファイル添付機能のデータモデル作成

タスクにファイルを添付できるデータベース構造を構築します。

```python
# app/models/task_comment.py（続き）
class TaskAttachment(db.Model):
    """Task attachment model definition"""

    __tablename__ = "task_attachment"

    id: Mapped[int] = mapped_column(db.Integer, primary_key=True)
    filename: Mapped[str] = mapped_column(db.String(255), nullable=False)
    original_filename: Mapped[str] = mapped_column(db.String(255), nullable=False)
    file_path: Mapped[str] = mapped_column(db.String(500), nullable=False)
    file_size: Mapped[int] = mapped_column(db.Integer, nullable=False)
    mime_type: Mapped[Optional[str]] = mapped_column(db.String(100))
    task_id: Mapped[int] = mapped_column(
        db.Integer, db.ForeignKey("task.id", ondelete="CASCADE"), nullable=False
    )
    user_id: Mapped[int] = mapped_column(
        db.Integer, db.ForeignKey("user.id", ondelete="CASCADE"), nullable=False
    )

    @property
    def file_size_human(self) -> str:
        """ファイルサイズを人間が読みやすい形式で返す"""
        if self.file_size < 1024:
            return f"{self.file_size} B"
        elif self.file_size < 1024 * 1024:
            return f"{self.file_size / 1024:.1f} KB"
        elif self.file_size < 1024 * 1024 * 1024:
            return f"{self.file_size / (1024 * 1024):.1f} MB"
        else:
            return f"{self.file_size / (1024 * 1024 * 1024):.1f} GB"
```

### 3. コメント投稿フォームの実装

WTForms を使用してコメント投稿とファイルアップロードのフォームを作成します。

```python
# app/forms/task_comment.py
class TaskCommentForm(FlaskForm):
    """タスクコメントフォーム"""

    content = TextAreaField(
        "コメント",
        [
            validators.DataRequired(message="コメントは必須です"),
            validators.Length(
                min=1, max=1000, message="コメントは1文字以上1000文字以内で入力してください"
            ),
        ],
        render_kw={"rows": 4, "placeholder": "コメントを入力してください..."},
    )


class TaskAttachmentForm(FlaskForm):
    """タスク添付ファイルフォーム"""

    file = FileField(
        "ファイル",
        [
            validators.DataRequired(message="ファイルを選択してください"),
            FileAllowed(
                ["txt", "pdf", "png", "jpg", "jpeg", "gif", "doc", "docx", "xls", "xlsx"],
                message="許可されていないファイル形式です。",
            ),
        ],
    )
```

### 4. コメント投稿のルート実装

コメントを投稿するためのルートとロジックを実装します。

```python
# app/routes/task.py（追加部分）
@task_bp.route('/<int:task_id>/comments', methods=['POST'])
@login_required
def add_comment(task_id: int) -> ResponseType:
    """タスクにコメントを追加"""
    try:
        task = Task.query.get_or_404(task_id)

        # 権限チェック
        if not task_access_required(task):
            abort(403)

        form = TaskCommentForm()
        if form.validate_on_submit():
            comment = TaskComment(
                content=form.content.data.strip(),
                task_id=task_id,
                user_id=current_user.id
            )

            db.session.add(comment)
            db.session.commit()

            flash("コメントを追加しました", "success")

        return redirect(url_for('task.detail', task_id=task_id))

    except Exception as e:
        current_app.logger.error(f"Add comment error: {e}")
        flash("コメントの追加でエラーが発生しました", "error")
        return redirect(url_for('task.detail', task_id=task_id))
```

### 5. ファイル添付のルート実装

安全なファイルアップロードとダウンロード機能を実装します。

```python
@task_bp.route('/<int:task_id>/attachments', methods=['POST'])
@login_required
def add_attachment(task_id: int) -> ResponseType:
    """タスクにファイルを添付"""
    try:
        task = Task.query.get_or_404(task_id)

        form = TaskAttachmentForm()
        if form.validate_on_submit():
            file = form.file.data
            if file and file.filename:
                # ファイル名を安全にする
                original_filename = secure_filename(file.filename)

                # ユニークなファイル名を生成
                file_id = str(uuid.uuid4())
                file_extension = os.path.splitext(original_filename)[1]
                filename = f"{file_id}{file_extension}"

                # アップロードディレクトリを作成
                upload_dir = os.path.join(
                    current_app.root_path, 'static', 'uploads', 'tasks'
                )
                os.makedirs(upload_dir, exist_ok=True)

                # ファイルを保存
                file_path = os.path.join(upload_dir, filename)
                file.save(file_path)

                # ファイル情報をデータベースに保存
                attachment = TaskAttachment(
                    filename=filename,
                    original_filename=original_filename,
                    file_path=file_path,
                    file_size=os.path.getsize(file_path),
                    mime_type=file.mimetype,
                    task_id=task_id,
                    user_id=current_user.id
                )

                db.session.add(attachment)
                db.session.commit()

                flash("ファイルを添付しました", "success")

        return redirect(url_for('task.detail', task_id=task_id))
```

### 6. タスク詳細ページの拡張

コメント一覧とファイル添付機能を含む、充実したタスク詳細ページを作成します。

```html
<!-- app/templates/task_detail.html（抜粋） -->
<!-- コメント一覧 -->
<div class="card shadow-sm mb-4">
  <div class="card-header bg-light">
    <h5 class="card-title mb-0">
      <i class="fas fa-comments"></i> コメント ({{ task.comments|length }})
    </h5>
  </div>
  <div class="card-body">
    {% for comment in task.comments %}
    <div
      class="comment-item mb-3 pb-3 {% if not loop.last %}border-bottom{% endif %}"
    >
      <div class="d-flex justify-content-between align-items-start mb-2">
        <div>
          <strong>{{ comment.user.name }}</strong>
          <small class="text-muted"
            >{{ comment.created_at.strftime('%Y-%m-%d %H:%M') }}</small
          >
        </div>
      </div>
      <div class="comment-content">{{ comment.content|nl2br|safe }}</div>
    </div>
    {% endfor %}
  </div>
</div>

<!-- コメント投稿フォーム -->
<div class="card shadow-sm">
  <div class="card-header bg-light">
    <h5 class="card-title mb-0">
      <i class="fas fa-comment-plus"></i> コメント投稿
    </h5>
  </div>
  <div class="card-body">
    <form
      method="post"
      action="{{ url_for('task.add_comment', task_id=task.id) }}"
    >
      <input type="hidden" name="csrf_token" value="{{ csrf_token() }}" />
      <div class="mb-3">
        <textarea
          class="form-control"
          name="content"
          rows="4"
          placeholder="コメントを入力してください..."
          required
        ></textarea>
      </div>
      <div class="d-flex justify-content-end">
        <button type="submit" class="btn btn-primary">
          <i class="fas fa-paper-plane"></i> コメント投稿
        </button>
      </div>
    </form>
  </div>
</div>
```

## ポイント解説

### 1. セキュアなファイルアップロード

ファイルアップロード機能では、以下のセキュリティ対策を実装しています：

- **ファイル名のサニタイズ**: `secure_filename()`でファイル名を安全にする
- **ユニークなファイル名生成**: UUID を使用して重複を防ぐ
- **ファイル形式制限**: 許可されたファイルタイプのみアップロード可能
- **アップロード先の制限**: 指定されたディレクトリ以外には保存しない

### 2. データベースリレーション

TaskComment、TaskAttachment テーブルは、Task と User テーブルとの適切な外部キー関係を持ち、`CASCADE DELETE`により親レコードが削除された際に自動的に関連レコードも削除されます。

### 3. ファイルサイズの表示

`file_size_human`プロパティにより、バイト数を人間が読みやすい形式（KB、MB、GB）で表示できます。

### 4. エラーハンドリング

各ルートで適切な例外処理を行い、エラー発生時にもユーザーに分かりやすいメッセージを表示します。

## 今日の成果

コメント機能とファイル添付機能により、以下が実現できました：

1. **コミュニケーション促進**: タスクに関する議論を一元管理
2. **情報共有**: 関連資料をタスクに直接添付可能
3. **履歴管理**: コメントと添付ファイルの追加日時・ユーザーを記録
4. **セキュリティ**: 安全なファイルアップロード機能

### 動作確認手順

1. サーバーを起動（ポート 5001）
2. タスク詳細ページにアクセス
3. コメント投稿フォームからコメントを投稿
4. ファイル添付フォームからファイルをアップロード
5. 添付されたファイルをダウンロードして確認
6. 複数のコメントが時系列で表示されることを確認

## まとめ

- TaskComment と TaskAttachment モデルでコメントとファイル機能を実装
- セキュアなファイルアップロード機能で安全な資料共有を実現
- リレーションによるデータ整合性の確保
- 直感的で使いやすい UI でチームコミュニケーションを促進

## 更新履歴

- Day 13: 初版作成
