"""
Day 2-5: 段階的に成長するシンプル機能ルート
初心者が理解しやすいように、毎日少しずつ機能を追加していきます
"""

from flask import Blueprint, flash, redirect, render_template, request, url_for

from app import db
from app.models.simple_models import SimpleNote, SimpleTodo

# Day 2-5専用のBlueprint
simple_bp = Blueprint("simple", __name__, url_prefix="/simple")


# ============================
# Day 2: 📝 自分だけのメモ帳
# ============================


@simple_bp.route("/notes")
def notes_list():
    """
    Day 2: メモ一覧ページ

    まだユーザー機能がないので、みんなが共有するメモ帳です
    明日（Day 3）でユーザー機能を追加予定
    """
    notes = SimpleNote.query.order_by(SimpleNote.created_at.desc()).all()
    return render_template("simple/notes_list.html", notes=notes)


@simple_bp.route("/notes/new", methods=["GET", "POST"])
def notes_new():
    """
    Day 2: 新しいメモを作成

    フォームの基本的な使い方を学びます
    """
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        content = request.form.get("content", "").strip()

        # 基本的なバリデーション
        if not title:
            title = "無題のメモ"

        # 新しいメモを作成
        note = SimpleNote()
        note.title = title
        note.content = content

        # データベースに保存
        db.session.add(note)
        db.session.commit()

        flash(f"📝 メモ「{title}」を保存しました！", "success")
        return redirect(url_for("simple.notes_list"))

    return render_template("simple/notes_new.html")


@simple_bp.route("/notes/<int:note_id>")
def notes_view(note_id):
    """
    Day 2: メモの詳細表示
    """
    note = db.get_or_404(SimpleNote, note_id)
    return render_template("simple/notes_view.html", note=note)


@simple_bp.route("/notes/<int:note_id>/edit", methods=["GET", "POST"])
def notes_edit(note_id):
    """
    Day 2: メモの編集
    """
    note = db.get_or_404(SimpleNote, note_id)

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        content = request.form.get("content", "").strip()

        if not title:
            title = "無題のメモ"

        note.title = title
        note.content = content

        db.session.commit()

        flash(f"📝 メモ「{title}」を更新しました！", "success")
        return redirect(url_for("simple.notes_view", note_id=note.id))

    return render_template("simple/notes_edit.html", note=note)


@simple_bp.route("/notes/<int:note_id>/delete", methods=["POST"])
def notes_delete(note_id):
    """
    Day 2: メモの削除
    """
    note = db.get_or_404(SimpleNote, note_id)
    title = note.title

    db.session.delete(note)
    db.session.commit()

    flash(f"🗑️ メモ「{title}」を削除しました", "info")
    return redirect(url_for("simple.notes_list"))


# ============================
# Day 5: ✅ 初めての To-Do リスト
# ============================


@simple_bp.route("/todos")
def todos_list():
    """
    Day 5: To-Do一覧ページ

    完了・未完了の状態管理を学びます
    """
    todos = SimpleTodo.query.order_by(SimpleTodo.created_at.desc()).all()

    # 統計情報（初心者にとって「動いてる感」が大事）
    total_count = len(todos)
    completed_count = sum(1 for todo in todos if todo.is_completed)
    remaining_count = total_count - completed_count

    stats = {
        "total": total_count,
        "completed": completed_count,
        "remaining": remaining_count,
        "completion_rate": (
            (completed_count / total_count * 100) if total_count > 0 else 0
        ),
    }

    return render_template("simple/todos_list.html", todos=todos, stats=stats)


@simple_bp.route("/todos/new", methods=["GET", "POST"])
def todos_new():
    """
    Day 5: 新しいTo-Doを作成
    """
    if request.method == "POST":
        text = request.form.get("text", "").strip()

        if not text:
            flash("❌ To-Doの内容を入力してください", "error")
            return render_template("simple/todos_new.html")

        # 新しいTo-Doを作成
        todo = SimpleTodo()
        todo.text = text

        db.session.add(todo)
        db.session.commit()

        flash(f"✅ To-Do「{text}」を追加しました！", "success")
        return redirect(url_for("simple.todos_list"))

    return render_template("simple/todos_new.html")


@simple_bp.route("/todos/<int:todo_id>/toggle", methods=["POST"])
def todos_toggle(todo_id):
    """
    Day 5: To-Doの完了状態を切り替え

    これがTo-Doアプリの核心機能です！
    """
    todo = db.get_or_404(SimpleTodo, todo_id)

    if todo.is_completed:
        todo.mark_incomplete()
        flash(f"⭕ 「{todo.text}」を未完了に戻しました", "info")
    else:
        todo.mark_complete()
        flash(f"🎉 「{todo.text}」完了です！お疲れさまでした！", "success")

    db.session.commit()
    return redirect(url_for("simple.todos_list"))


@simple_bp.route("/todos/<int:todo_id>/delete", methods=["POST"])
def todos_delete(todo_id):
    """
    Day 5: To-Doの削除
    """
    todo = db.get_or_404(SimpleTodo, todo_id)
    text = todo.text

    db.session.delete(todo)
    db.session.commit()

    flash(f"🗑️ To-Do「{text}」を削除しました", "info")
    return redirect(url_for("simple.todos_list"))


# ============================
# Day 2-5: 共通機能
# ============================


@simple_bp.route("/")
def index():
    """
    Day 2-5: シンプル機能のホーム

    今日実装した機能へのナビゲーション
    """
    # 簡単な統計
    notes_count = SimpleNote.query.count()
    todos_count = SimpleTodo.query.count()
    completed_todos = SimpleTodo.query.filter_by(is_completed=True).count()

    stats = {
        "notes": notes_count,
        "todos": todos_count,
        "completed_todos": completed_todos,
    }

    return render_template("simple/index.html", stats=stats)
