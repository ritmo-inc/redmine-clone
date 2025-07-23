# Day 20: 📎 「資料も一緒に管理！」ファイル添付システム

---

## 今日のゴール

タスクに画像や文書ファイルを添付できるシステムを構築し、プロジェクトで必要な資料をすべて一箇所で管理できる機能を完成させる

---

## なぜこれを学ぶのか？

プロジェクトを進める上で、設計書、画像、資料は欠かせません。ファイル添付機能があることで、タスクに関連する全ての情報を一箇所で管理でき、メンバー間での情報共有も簡単になります。

**例え話**: プロジェクトファイルを机の引き出しに整理するようなもの。どのタスクにどの資料が関連しているかが明確になり、「あの資料どこにあったっけ？」がなくなります。

---

## 実装内容

### 1. ファイル添付モデルの実装

```python
# app/models/attachment.py
"""
Day 20: ファイル添付モデル

【初心者向け解説】
タスクに添付されるファイル情報を管理するモデルです。

Attachment = ファイルの情報（名前、サイズ、種類、保存場所など）を記録
例：task_123に「設計書.pdf」「画面デザイン.png」などを添付
"""

from datetime import datetime
import os
from pathlib import Path

from app import db


class Attachment(db.Model):
    """ファイル添付モデル"""

    __tablename__ = 'attachments'

    id = db.Column(db.Integer, primary_key=True)

    # 基本情報
    filename = db.Column(db.String(255), nullable=False, comment='元のファイル名')
    stored_filename = db.Column(db.String(255), nullable=False, comment='サーバー保存時のファイル名')
    file_size = db.Column(db.Integer, nullable=False, comment='ファイルサイズ（バイト）')
    mime_type = db.Column(db.String(100), nullable=False, comment='MIMEタイプ')
    file_extension = db.Column(db.String(10), nullable=False, comment='ファイル拡張子')

    # 関連付け
    task_id = db.Column(db.Integer, db.ForeignKey('tasks.id'), nullable=False, comment='関連タスクID')
    uploaded_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, comment='アップロード者ID')

    # 日時
    created_at = db.Column(db.DateTime, default=datetime.utcnow, comment='アップロード日時')

    # リレーション
    task = db.relationship('Task', backref=db.backref('attachments', lazy=True, cascade='all, delete-orphan'))
    uploader = db.relationship('User', backref=db.backref('uploaded_files', lazy=True))

    def __repr__(self):
        return f'<Attachment {self.filename}>'

    @property
    def file_size_human(self):
        """ファイルサイズを人間が読みやすい形式で返す"""
        size = self.file_size

        if size < 1024:
            return f"{size} B"
        elif size < 1024 * 1024:
            return f"{size / 1024:.1f} KB"
        elif size < 1024 * 1024 * 1024:
            return f"{size / (1024 * 1024):.1f} MB"
        else:
            return f"{size / (1024 * 1024 * 1024):.1f} GB"

    @property
    def is_image(self):
        """画像ファイルかどうかを判定"""
        image_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp']
        return self.file_extension.lower() in image_extensions

    @property
    def is_document(self):
        """文書ファイルかどうかを判定"""
        doc_extensions = ['.pdf', '.doc', '.docx', '.xls', '.xlsx', '.ppt', '.pptx', '.txt']
        return self.file_extension.lower() in doc_extensions

    @property
    def file_icon(self):
        """ファイルタイプに応じたアイコンを返す"""
        if self.is_image:
            return 'fas fa-image text-success'
        elif self.file_extension.lower() == '.pdf':
            return 'fas fa-file-pdf text-danger'
        elif self.file_extension.lower() in ['.doc', '.docx']:
            return 'fas fa-file-word text-primary'
        elif self.file_extension.lower() in ['.xls', '.xlsx']:
            return 'fas fa-file-excel text-success'
        elif self.file_extension.lower() in ['.ppt', '.pptx']:
            return 'fas fa-file-powerpoint text-warning'
        elif self.file_extension.lower() == '.txt':
            return 'fas fa-file-alt text-secondary'
        else:
            return 'fas fa-file text-muted'

    def get_file_path(self):
        """ファイルの保存パスを取得"""
        from flask import current_app
        upload_folder = current_app.config.get('UPLOAD_FOLDER', 'uploads')
        return os.path.join(upload_folder, self.stored_filename)

    def delete_file(self):
        """ファイルを物理削除"""
        try:
            file_path = self.get_file_path()
            if os.path.exists(file_path):
                os.remove(file_path)
                return True
        except Exception as e:
            print(f"File deletion error: {e}")
        return False

    @classmethod
    def get_allowed_extensions(cls):
        """許可されているファイル拡張子の一覧"""
        return {
            # 画像
            '.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp',
            # 文書
            '.pdf', '.doc', '.docx', '.xls', '.xlsx', '.ppt', '.pptx',
            '.txt', '.csv',
            # その他
            '.zip', '.rar', '.7z'
        }

    @classmethod
    def is_allowed_file(cls, filename):
        """ファイルが許可されているかチェック"""
        if not filename:
            return False

        file_ext = Path(filename).suffix.lower()
        return file_ext in cls.get_allowed_extensions()

    @classmethod
    def get_max_file_size(cls):
        """最大ファイルサイズ（バイト）"""
        return 10 * 1024 * 1024  # 10MB
```

### 2. ファイル管理サービスクラス

```python
# app/core/file_manager.py
"""
Day 20: ファイル管理サービス

【初心者向け解説】
ファイルのアップロード、ダウンロード、削除などを管理するサービスクラスです。

FileManager = ファイル操作の中心クラス
例：アップロード処理、サムネイル生成、ファイル形式チェックなど
"""

import os
import uuid
from pathlib import Path
from PIL import Image
from flask import current_app, url_for
from werkzeug.utils import secure_filename
from werkzeug.datastructures import FileStorage

from app import db
from app.models.attachment import Attachment


class FileManager:
    """ファイル管理サービスクラス"""

    def __init__(self, upload_folder=None):
        self.upload_folder = upload_folder or current_app.config.get('UPLOAD_FOLDER', 'uploads')
        self.thumbnail_folder = os.path.join(self.upload_folder, 'thumbnails')

        # フォルダ作成
        os.makedirs(self.upload_folder, exist_ok=True)
        os.makedirs(self.thumbnail_folder, exist_ok=True)

    def upload_file(self, file: FileStorage, task_id: int, user_id: int) -> Attachment:
        """
        ファイルをアップロード

        Args:
            file: アップロードされたファイル
            task_id: 関連タスクID
            user_id: アップロード者ID

        Returns:
            作成されたAttachmentオブジェクト

        Raises:
            ValueError: ファイルが無効な場合
            IOError: ファイル保存に失敗した場合
        """
        # ファイル検証
        if not file or not file.filename:
            raise ValueError("ファイルが選択されていません")

        if not Attachment.is_allowed_file(file.filename):
            raise ValueError(f"許可されていないファイル形式です: {Path(file.filename).suffix}")

        # ファイルサイズチェック
        file.seek(0, os.SEEK_END)
        file_size = file.tell()
        file.seek(0)

        if file_size > Attachment.get_max_file_size():
            raise ValueError(f"ファイルサイズが大きすぎます（最大: {Attachment.get_max_file_size() // (1024*1024)}MB）")

        # ファイル名の処理
        original_filename = secure_filename(file.filename)
        file_extension = Path(original_filename).suffix.lower()

        # 一意なファイル名を生成
        stored_filename = f"{uuid.uuid4().hex}{file_extension}"

        # ファイル保存
        file_path = os.path.join(self.upload_folder, stored_filename)

        try:
            file.save(file_path)
        except Exception as e:
            raise IOError(f"ファイル保存に失敗しました: {str(e)}")

        # MIMEタイプの決定
        mime_type = self._get_mime_type(file_extension)

        # Attachmentレコード作成
        attachment = Attachment(
            filename=original_filename,
            stored_filename=stored_filename,
            file_size=file_size,
            mime_type=mime_type,
            file_extension=file_extension,
            task_id=task_id,
            uploaded_by=user_id
        )

        db.session.add(attachment)
        db.session.commit()

        # 画像の場合はサムネイル生成
        if attachment.is_image:
            self._create_thumbnail(attachment)

        return attachment

    def delete_attachment(self, attachment_id: int, user_id: int) -> bool:
        """
        添付ファイルを削除

        Args:
            attachment_id: 添付ファイルID
            user_id: 削除実行者ID

        Returns:
            削除成功の可否
        """
        attachment = Attachment.query.get(attachment_id)

        if not attachment:
            return False

        # 削除権限チェック（アップロード者またはタスク作成者）
        if attachment.uploaded_by != user_id and attachment.task.created_by != user_id:
            return False

        # 物理ファイル削除
        attachment.delete_file()

        # サムネイル削除
        thumbnail_path = self._get_thumbnail_path(attachment)
        if os.path.exists(thumbnail_path):
            try:
                os.remove(thumbnail_path)
            except Exception:
                pass  # サムネイル削除失敗は無視

        # DBレコード削除
        db.session.delete(attachment)
        db.session.commit()

        return True

    def get_file_url(self, attachment: Attachment) -> str:
        """ファイルダウンロード用URLを生成"""
        return url_for('attachment.download', attachment_id=attachment.id)

    def get_thumbnail_url(self, attachment: Attachment) -> str:
        """サムネイル画像のURLを生成"""
        if not attachment.is_image:
            return None

        thumbnail_path = self._get_thumbnail_path(attachment)
        if os.path.exists(thumbnail_path):
            return url_for('attachment.thumbnail', attachment_id=attachment.id)

        return None

    def _create_thumbnail(self, attachment: Attachment, size=(200, 200)):
        """画像のサムネイルを生成"""
        if not attachment.is_image:
            return

        try:
            image_path = attachment.get_file_path()
            thumbnail_path = self._get_thumbnail_path(attachment)

            with Image.open(image_path) as img:
                # EXIF情報に基づいて回転を修正
                img = self._fix_image_orientation(img)

                # サムネイル生成
                img.thumbnail(size, Image.Resampling.LANCZOS)

                # 透明背景の場合は白背景に変換
                if img.mode in ('RGBA', 'LA', 'P'):
                    background = Image.new('RGB', img.size, (255, 255, 255))
                    if img.mode == 'P':
                        img = img.convert('RGBA')
                    background.paste(img, mask=img.split()[-1])
                    img = background

                # JPEG形式で保存（品質80%）
                img.save(thumbnail_path, 'JPEG', quality=80, optimize=True)

        except Exception as e:
            print(f"Thumbnail creation failed for {attachment.filename}: {e}")

    def _get_thumbnail_path(self, attachment: Attachment) -> str:
        """サムネイルファイルのパスを取得"""
        thumbnail_filename = f"thumb_{Path(attachment.stored_filename).stem}.jpg"
        return os.path.join(self.thumbnail_folder, thumbnail_filename)

    def _fix_image_orientation(self, img):
        """EXIF情報に基づいて画像の向きを修正"""
        try:
            from PIL.ExifTags import ORIENTATION

            exif = img._getexif()
            if exif is not None:
                orientation = exif.get(ORIENTATION)

                if orientation == 3:
                    img = img.rotate(180, expand=True)
                elif orientation == 6:
                    img = img.rotate(270, expand=True)
                elif orientation == 8:
                    img = img.rotate(90, expand=True)
        except (AttributeError, KeyError, TypeError):
            pass  # EXIF情報がない場合は無視

        return img

    def _get_mime_type(self, file_extension: str) -> str:
        """ファイル拡張子からMIMEタイプを決定"""
        mime_types = {
            # 画像
            '.jpg': 'image/jpeg',
            '.jpeg': 'image/jpeg',
            '.png': 'image/png',
            '.gif': 'image/gif',
            '.bmp': 'image/bmp',
            '.webp': 'image/webp',

            # 文書
            '.pdf': 'application/pdf',
            '.doc': 'application/msword',
            '.docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            '.xls': 'application/vnd.ms-excel',
            '.xlsx': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            '.ppt': 'application/vnd.ms-powerpoint',
            '.pptx': 'application/vnd.openxmlformats-officedocument.presentationml.presentation',
            '.txt': 'text/plain',
            '.csv': 'text/csv',

            # アーカイブ
            '.zip': 'application/zip',
            '.rar': 'application/x-rar-compressed',
            '.7z': 'application/x-7z-compressed'
        }

        return mime_types.get(file_extension.lower(), 'application/octet-stream')

    def get_storage_stats(self) -> dict:
        """ストレージ使用量の統計を取得"""
        total_size = db.session.query(db.func.sum(Attachment.file_size)).scalar() or 0
        total_files = Attachment.query.count()

        # ファイル形式別の統計
        format_stats = db.session.query(
            Attachment.file_extension,
            db.func.count(Attachment.id).label('count'),
            db.func.sum(Attachment.file_size).label('total_size')
        ).group_by(Attachment.file_extension).all()

        return {
            'total_size': total_size,
            'total_files': total_files,
            'total_size_human': self._format_file_size(total_size),
            'format_stats': [
                {
                    'extension': stat.file_extension,
                    'count': stat.count,
                    'size': stat.total_size,
                    'size_human': self._format_file_size(stat.total_size)
                }
                for stat in format_stats
            ]
        }

    def _format_file_size(self, size_bytes: int) -> str:
        """ファイルサイズを人間が読みやすい形式で返す"""
        if size_bytes < 1024:
            return f"{size_bytes} B"
        elif size_bytes < 1024 * 1024:
            return f"{size_bytes / 1024:.1f} KB"
        elif size_bytes < 1024 * 1024 * 1024:
            return f"{size_bytes / (1024 * 1024):.1f} MB"
        else:
            return f"{size_bytes / (1024 * 1024 * 1024):.1f} GB"
```

### 3. ファイル添付ルートの実装

```python
# app/routes/attachment.py
"""
Day 20: ファイル添付ルート

【初心者向け解説】
ファイルのアップロード、ダウンロード、削除に関するURL（ルート）を定義します。
"""

import os
from flask import (
    Blueprint, request, jsonify, send_file, abort,
    flash, redirect, url_for, current_app
)
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename

from app import db
from app.models.attachment import Attachment
from app.models.task import Task
from app.core.file_manager import FileManager

attachment_bp = Blueprint('attachment', __name__, url_prefix='/attachments')


@attachment_bp.route('/upload', methods=['POST'])
@login_required
def upload():
    """
    ファイルアップロード処理

    POST /attachments/upload
    Form data: file, task_id
    """
    task_id = request.form.get('task_id', type=int)

    if not task_id:
        return jsonify({'success': False, 'message': 'タスクIDが指定されていません'}), 400

    # タスクの存在確認とアクセス権チェック
    task = Task.query.get(task_id)
    if not task:
        return jsonify({'success': False, 'message': 'タスクが見つかりません'}), 404

    if not task.can_edit(current_user):
        return jsonify({'success': False, 'message': 'このタスクを編集する権限がありません'}), 403

    # ファイルチェック
    if 'file' not in request.files:
        return jsonify({'success': False, 'message': 'ファイルが選択されていません'}), 400

    file = request.files['file']

    if file.filename == '':
        return jsonify({'success': False, 'message': 'ファイルが選択されていません'}), 400

    try:
        # ファイルマネージャーでアップロード処理
        file_manager = FileManager()
        attachment = file_manager.upload_file(file, task_id, current_user.id)

        # レスポンス用データ生成
        response_data = {
            'success': True,
            'message': 'ファイルをアップロードしました',
            'attachment': {
                'id': attachment.id,
                'filename': attachment.filename,
                'file_size': attachment.file_size,
                'file_size_human': attachment.file_size_human,
                'file_extension': attachment.file_extension,
                'is_image': attachment.is_image,
                'file_icon': attachment.file_icon,
                'download_url': file_manager.get_file_url(attachment),
                'thumbnail_url': file_manager.get_thumbnail_url(attachment),
                'created_at': attachment.created_at.strftime('%Y-%m-%d %H:%M')
            }
        }

        return jsonify(response_data)

    except ValueError as e:
        return jsonify({'success': False, 'message': str(e)}), 400
    except IOError as e:
        return jsonify({'success': False, 'message': str(e)}), 500
    except Exception as e:
        current_app.logger.error(f"Upload error: {str(e)}")
        return jsonify({'success': False, 'message': 'アップロードに失敗しました'}), 500


@attachment_bp.route('/download/<int:attachment_id>')
@login_required
def download(attachment_id):
    """
    ファイルダウンロード処理

    GET /attachments/download/<attachment_id>
    """
    attachment = Attachment.query.get_or_404(attachment_id)

    # アクセス権チェック
    if not attachment.task.can_view(current_user):
        abort(403)

    file_path = attachment.get_file_path()

    if not os.path.exists(file_path):
        abort(404)

    return send_file(
        file_path,
        as_attachment=True,
        download_name=attachment.filename,
        mimetype=attachment.mime_type
    )


@attachment_bp.route('/thumbnail/<int:attachment_id>')
@login_required
def thumbnail(attachment_id):
    """
    サムネイル画像取得

    GET /attachments/thumbnail/<attachment_id>
    """
    attachment = Attachment.query.get_or_404(attachment_id)

    # アクセス権チェック
    if not attachment.task.can_view(current_user):
        abort(403)

    if not attachment.is_image:
        abort(400)

    file_manager = FileManager()
    thumbnail_path = file_manager._get_thumbnail_path(attachment)

    if not os.path.exists(thumbnail_path):
        abort(404)

    return send_file(thumbnail_path, mimetype='image/jpeg')


@attachment_bp.route('/delete/<int:attachment_id>', methods=['DELETE'])
@login_required
def delete(attachment_id):
    """
    ファイル削除処理

    DELETE /attachments/delete/<attachment_id>
    """
    attachment = Attachment.query.get_or_404(attachment_id)

    # 削除権限チェック（アップロード者またはタスク作成者）
    if (attachment.uploaded_by != current_user.id and
        attachment.task.created_by != current_user.id):
        return jsonify({'success': False, 'message': '削除権限がありません'}), 403

    try:
        file_manager = FileManager()
        success = file_manager.delete_attachment(attachment_id, current_user.id)

        if success:
            return jsonify({
                'success': True,
                'message': 'ファイルを削除しました'
            })
        else:
            return jsonify({
                'success': False,
                'message': 'ファイルの削除に失敗しました'
            }), 500

    except Exception as e:
        current_app.logger.error(f"Delete error: {str(e)}")
        return jsonify({
            'success': False,
            'message': 'ファイルの削除に失敗しました'
        }), 500


@attachment_bp.route('/task/<int:task_id>')
@login_required
def list_by_task(task_id):
    """
    タスクの添付ファイル一覧取得

    GET /attachments/task/<task_id>
    """
    task = Task.query.get_or_404(task_id)

    # アクセス権チェック
    if not task.can_view(current_user):
        return jsonify({'success': False, 'message': 'アクセス権限がありません'}), 403

    attachments = Attachment.query.filter_by(task_id=task_id)\
                                 .order_by(Attachment.created_at.desc())\
                                 .all()

    file_manager = FileManager()

    attachment_list = []
    for attachment in attachments:
        attachment_data = {
            'id': attachment.id,
            'filename': attachment.filename,
            'file_size': attachment.file_size,
            'file_size_human': attachment.file_size_human,
            'file_extension': attachment.file_extension,
            'is_image': attachment.is_image,
            'is_document': attachment.is_document,
            'file_icon': attachment.file_icon,
            'uploader_name': attachment.uploader.name,
            'created_at': attachment.created_at.strftime('%Y-%m-%d %H:%M'),
            'download_url': file_manager.get_file_url(attachment),
            'thumbnail_url': file_manager.get_thumbnail_url(attachment),
            'can_delete': (attachment.uploaded_by == current_user.id or
                         task.created_by == current_user.id)
        }
        attachment_list.append(attachment_data)

    return jsonify({
        'success': True,
        'attachments': attachment_list,
        'total_count': len(attachment_list)
    })


@attachment_bp.route('/stats')
@login_required
def storage_stats():
    """
    ストレージ使用量統計

    GET /attachments/stats
    """
    file_manager = FileManager()
    stats = file_manager.get_storage_stats()

    return jsonify({
        'success': True,
        'stats': stats
    })
```

### 4. ファイル添付 UI コンポーネント

```html
<!-- app/templates/components/file_attachment.html -->
<!-- タスク詳細ページに組み込むファイル添付コンポーネント -->

<div class="file-attachment-section mt-4">
  <div class="d-flex justify-content-between align-items-center mb-3">
    <h5>📎 添付ファイル</h5>
    {% if task.can_edit(current_user) %}
    <button class="btn btn-outline-primary btn-sm" onclick="showFileUpload()">
      <i class="fas fa-plus me-1"></i>
      ファイル追加
    </button>
    {% endif %}
  </div>

  <!-- ファイルアップロードエリア（初期状態は非表示） -->
  {% if task.can_edit(current_user) %}
  <div class="file-upload-area" id="fileUploadArea" style="display: none;">
    <div class="card border-2 border-dashed border-primary">
      <div class="card-body text-center">
        <div class="mb-3">
          <i class="fas fa-cloud-upload-alt fa-3x text-primary"></i>
        </div>

        <div class="upload-drop-zone" id="dropZone">
          <input
            type="file"
            id="fileInput"
            multiple
            style="display: none;"
            accept=".jpg,.jpeg,.png,.gif,.pdf,.doc,.docx,.xls,.xlsx,.ppt,.pptx,.txt,.csv,.zip"
          />
          <p class="mb-2">
            ファイルをドラッグ&ドロップするか、クリックして選択してください
          </p>
          <button
            type="button"
            class="btn btn-primary"
            onclick="document.getElementById('fileInput').click()"
          >
            ファイルを選択
          </button>
        </div>

        <div class="mt-3">
          <small class="text-muted">
            対応形式: JPG, PNG, PDF, Word, Excel, PowerPoint, TXT, ZIP など<br />
            最大ファイルサイズ: 10MB
          </small>
        </div>

        <div class="mt-2">
          <button
            type="button"
            class="btn btn-outline-secondary"
            onclick="hideFileUpload()"
          >
            キャンセル
          </button>
        </div>
      </div>
    </div>

    <!-- アップロード進行状況 -->
    <div class="upload-progress" id="uploadProgress" style="display: none;">
      <div class="card mt-3">
        <div class="card-body">
          <h6>📤 アップロード中...</h6>
          <div class="progress">
            <div
              class="progress-bar progress-bar-striped progress-bar-animated"
              role="progressbar"
              style="width: 0%"
              id="progressBar"
            ></div>
          </div>
          <div class="mt-2">
            <span id="uploadStatus">ファイルを準備中...</span>
          </div>
        </div>
      </div>
    </div>
  </div>
  {% endif %}

  <!-- 添付ファイル一覧 -->
  <div class="attachments-list" id="attachmentsList">
    <!-- JavaScript で動的に更新 -->
  </div>
</div>

<style>
  .file-attachment-section {
    border-top: 1px solid #e9ecef;
    padding-top: 1rem;
  }

  .upload-drop-zone {
    padding: 2rem;
    border: 2px dashed #e9ecef;
    border-radius: 8px;
    cursor: pointer;
    transition: all 0.3s;
  }

  .upload-drop-zone:hover {
    border-color: #4facfe;
    background-color: #f8f9ff;
  }

  .upload-drop-zone.dragover {
    border-color: #4facfe;
    background-color: #f0f8ff;
    transform: scale(1.02);
  }

  .attachment-item {
    border: 1px solid #e9ecef;
    border-radius: 8px;
    padding: 15px;
    margin-bottom: 10px;
    display: flex;
    align-items: center;
    transition: all 0.2s;
  }

  .attachment-item:hover {
    border-color: #4facfe;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  }

  .attachment-icon {
    font-size: 2rem;
    margin-right: 15px;
    flex-shrink: 0;
  }

  .attachment-info {
    flex-grow: 1;
    min-width: 0;
  }

  .attachment-name {
    font-weight: 600;
    color: #495057;
    text-decoration: none;
    display: block;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }

  .attachment-name:hover {
    color: #4facfe;
    text-decoration: underline;
  }

  .attachment-meta {
    color: #6c757d;
    font-size: 0.9rem;
    margin-top: 2px;
  }

  .attachment-actions {
    flex-shrink: 0;
    margin-left: 15px;
  }

  .thumbnail-preview {
    width: 60px;
    height: 60px;
    object-fit: cover;
    border-radius: 4px;
    margin-right: 15px;
    flex-shrink: 0;
  }

  .attachment-empty {
    text-align: center;
    color: #6c757d;
    padding: 2rem;
    background-color: #f8f9fa;
    border-radius: 8px;
  }
</style>

<script>
  let currentTaskId = {{ task.id }};

  // 初期化
  document.addEventListener('DOMContentLoaded', function() {
      loadAttachments();
      setupFileUpload();
  });

  // ファイルアップロード機能の設定
  function setupFileUpload() {
      const fileInput = document.getElementById('fileInput');
      const dropZone = document.getElementById('dropZone');

      // ファイル選択時の処理
      fileInput.addEventListener('change', function(e) {
          handleFiles(e.target.files);
      });

      // ドラッグ&ドロップの設定
      dropZone.addEventListener('dragover', function(e) {
          e.preventDefault();
          e.stopPropagation();
          this.classList.add('dragover');
      });

      dropZone.addEventListener('dragleave', function(e) {
          e.preventDefault();
          e.stopPropagation();
          this.classList.remove('dragover');
      });

      dropZone.addEventListener('drop', function(e) {
          e.preventDefault();
          e.stopPropagation();
          this.classList.remove('dragover');

          const files = e.dataTransfer.files;
          handleFiles(files);
      });

      // クリック時の処理
      dropZone.addEventListener('click', function() {
          fileInput.click();
      });
  }

  // ファイル処理
  function handleFiles(files) {
      if (files.length === 0) return;

      // 複数ファイルを順次アップロード
      Array.from(files).forEach(file => {
          uploadFile(file);
      });
  }

  // ファイルアップロード実行
  async function uploadFile(file) {
      // ファイル検証
      if (!isValidFile(file)) {
          showAlert('error', `${file.name}: 対応していないファイル形式、またはサイズが大きすぎます`);
          return;
      }

      const formData = new FormData();
      formData.append('file', file);
      formData.append('task_id', currentTaskId);

      // アップロード状況表示
      showUploadProgress(file.name);

      try {
          const response = await fetch('/attachments/upload', {
              method: 'POST',
              body: formData
          });

          const result = await response.json();

          if (result.success) {
              hideUploadProgress();
              hideFileUpload();
              showAlert('success', `${file.name} をアップロードしました`);
              loadAttachments(); // 一覧を再読み込み
          } else {
              hideUploadProgress();
              showAlert('error', result.message || 'アップロードに失敗しました');
          }

      } catch (error) {
          hideUploadProgress();
          showAlert('error', 'アップロードに失敗しました');
          console.error('Upload error:', error);
      }
  }

  // ファイル検証
  function isValidFile(file) {
      const allowedTypes = [
          'image/jpeg', 'image/png', 'image/gif',
          'application/pdf',
          'application/msword', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
          'application/vnd.ms-excel', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
          'text/plain', 'text/csv',
          'application/zip'
      ];

      const maxSize = 10 * 1024 * 1024; // 10MB

      return allowedTypes.includes(file.type) && file.size <= maxSize;
  }

  // 添付ファイル一覧の読み込み
  async function loadAttachments() {
      try {
          const response = await fetch(`/attachments/task/${currentTaskId}`);
          const result = await response.json();

          if (result.success) {
              displayAttachments(result.attachments);
          } else {
              console.error('Failed to load attachments:', result.message);
          }

      } catch (error) {
          console.error('Load attachments error:', error);
      }
  }

  // 添付ファイル一覧の表示
  function displayAttachments(attachments) {
      const container = document.getElementById('attachmentsList');

      if (attachments.length === 0) {
          container.innerHTML = `
              <div class="attachment-empty">
                  <i class="fas fa-folder-open fa-2x mb-2"></i>
                  <p>添付ファイルはありません</p>
              </div>
          `;
          return;
      }

      const html = attachments.map(attachment => {
          let previewHtml = '';

          if (attachment.is_image && attachment.thumbnail_url) {
              previewHtml = `<img src="${attachment.thumbnail_url}" class="thumbnail-preview" alt="Thumbnail">`;
          } else {
              previewHtml = `<i class="${attachment.file_icon} attachment-icon"></i>`;
          }

          return `
              <div class="attachment-item">
                  ${previewHtml}
                  <div class="attachment-info">
                      <a href="${attachment.download_url}" class="attachment-name" target="_blank">
                          ${attachment.filename}
                      </a>
                      <div class="attachment-meta">
                          ${attachment.file_size_human} • ${attachment.uploader_name} • ${attachment.created_at}
                      </div>
                  </div>
                  <div class="attachment-actions">
                      <a href="${attachment.download_url}" class="btn btn-outline-primary btn-sm me-1" title="ダウンロード">
                          <i class="fas fa-download"></i>
                      </a>
                      ${attachment.can_delete ? `
                          <button class="btn btn-outline-danger btn-sm" onclick="deleteAttachment(${attachment.id})" title="削除">
                              <i class="fas fa-trash"></i>
                          </button>
                      ` : ''}
                  </div>
              </div>
          `;
      }).join('');

      container.innerHTML = html;
  }

  // ファイル削除
  async function deleteAttachment(attachmentId) {
      if (!confirm('このファイルを削除しますか？')) {
          return;
      }

      try {
          const response = await fetch(`/attachments/delete/${attachmentId}`, {
              method: 'DELETE'
          });

          const result = await response.json();

          if (result.success) {
              showAlert('success', 'ファイルを削除しました');
              loadAttachments(); // 一覧を再読み込み
          } else {
              showAlert('error', result.message || '削除に失敗しました');
          }

      } catch (error) {
          showAlert('error', '削除に失敗しました');
          console.error('Delete error:', error);
      }
  }

  // UI制御関数
  function showFileUpload() {
      document.getElementById('fileUploadArea').style.display = 'block';
  }

  function hideFileUpload() {
      document.getElementById('fileUploadArea').style.display = 'none';
      document.getElementById('fileInput').value = '';
  }

  function showUploadProgress(filename) {
      document.getElementById('uploadProgress').style.display = 'block';
      document.getElementById('uploadStatus').textContent = `${filename} をアップロード中...`;

      // プログレスバーアニメーション
      const progressBar = document.getElementById('progressBar');
      progressBar.style.width = '0%';

      setTimeout(() => {
          progressBar.style.width = '100%';
      }, 100);
  }

  function hideUploadProgress() {
      document.getElementById('uploadProgress').style.display = 'none';
  }

  // アラート表示
  function showAlert(type, message) {
      // 既存のアラートがあれば削除
      const existingAlert = document.querySelector('.alert-auto-dismiss');
      if (existingAlert) {
          existingAlert.remove();
      }

      const alertClass = type === 'success' ? 'alert-success' : 'alert-danger';
      const iconClass = type === 'success' ? 'fas fa-check-circle' : 'fas fa-exclamation-triangle';

      const alertHtml = `
          <div class="alert ${alertClass} alert-dismissible fade show alert-auto-dismiss" role="alert">
              <i class="${iconClass} me-2"></i>
              ${message}
              <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
          </div>
      `;

      // ファイル添付セクションの前に挿入
      const section = document.querySelector('.file-attachment-section');
      section.insertAdjacentHTML('beforebegin', alertHtml);

      // 5秒後に自動削除
      setTimeout(() => {
          const alert = document.querySelector('.alert-auto-dismiss');
          if (alert) {
              alert.remove();
          }
      }, 5000);
  }
</script>
```

---

## ポイント解説

### 1. セキュアなファイル管理

**ファイル検証**: 拡張子と MIME タイプを両方チェック。

**一意なファイル名**: UUID で重複を防止し、ディレクトリトラバーサル攻撃を防ぐ。

**アクセス制御**: ファイルのダウンロード時に権限を確認。

### 2. 使いやすい UI/UX

**ドラッグ&ドロップ**: 直感的なファイルアップロード。

**サムネイル生成**: 画像ファイルの内容を一目で確認可能。

**進捗表示**: アップロード中の状況を視覚的に表示。

### 3. 実用的な機能

**複数ファイル対応**: 一度に複数のファイルをアップロード可能。

**ファイル形式判定**: アイコンで形式を判別しやすく表示。

**統計機能**: ストレージ使用量を可視化。

---

## 動作確認

### 1. ファイルアップロードの確認

1. タスク詳細ページでファイル追加ボタンをクリック
2. ファイルをドラッグ&ドロップまたは選択
3. アップロード完了後に一覧に表示されることを確認

### 2. ダウンロード機能の確認

1. 添付ファイル一覧でダウンロードボタンをクリック
2. ファイルが正しくダウンロードされることを確認
3. 画像ファイルの場合はサムネイルが表示されることを確認

---

## 今日の成果

🎉 **完全なファイル管理システムが完成！**

**完成した機能**:

- ドラッグ&ドロップによる直感的アップロード
- 画像のサムネイル自動生成
- セキュアなファイル管理
- 使いやすいファイル一覧表示

**実用性**: ★★★★★ - 資料管理が圧倒的に便利になる重要機能

**明日への期待**: Day 21 では最終週の総仕上げとして、パフォーマンス最適化を行います！

---

## まとめ

- セキュリティを重視したファイル管理システム
- 直感的なドラッグ&ドロップインターフェース
- 画像のサムネイル生成で視認性を向上
- 適切なアクセス制御でデータを保護

**Week 3 のフィナーレ**: これでタスク管理に必要な全ての資料を一箇所で管理できる、完全なプロジェクト管理システムが完成しました！
