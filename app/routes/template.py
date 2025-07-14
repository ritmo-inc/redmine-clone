"""テンプレート管理ルート"""

from flask import Blueprint, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app import db
from app.core.workflow_service import TaskTemplateService, WorkflowService
from app.forms.task_template import TaskTemplateForm, TemplateWorkflowForm
from app.models.project import Project
from app.models.task_template import TaskTemplate, TemplateWorkflow
from app.models.user import User

template_bp = Blueprint("template", __name__, url_prefix="/template")


@template_bp.route("/")
@login_required
def index():
    """テンプレート一覧画面"""
    # ユーザーのテンプレート
    user_templates = (
        TaskTemplate.query.filter_by(created_by=current_user.id)
        .order_by(TaskTemplate.name)
        .all()
    )

    # 公開テンプレート
    public_templates = TaskTemplate.get_public_templates()

    # 人気のテンプレート
    popular_templates = TaskTemplateService.get_popular_templates()

    # ワークフローテンプレート
    workflow_templates = WorkflowService.get_workflow_templates_for_user(
        current_user.id
    )

    return render_template(
        "template/index.html",
        user_templates=user_templates,
        public_templates=public_templates,
        popular_templates=popular_templates,
        workflow_templates=workflow_templates,
    )


@template_bp.route("/new", methods=["GET", "POST"])
@login_required
def new():
    """新規テンプレート作成"""
    form = TaskTemplateForm()

    # プロジェクト選択肢を設定
    projects = Project.query.filter(
        db.or_(
            Project.created_by == current_user.id,
            Project.members.any(id=current_user.id),
        )
    ).all()
    form.project_id.choices = [(0, "プロジェクトを選択")] + [
        (p.id, p.title) for p in projects
    ]

    if form.validate_on_submit():
        template = TaskTemplate(
            name=form.name.data,
            title=form.title.data,
            description=form.description.data,
            estimated_hours=form.estimated_hours.data,
            is_public=form.is_public.data,
            project_id=form.project_id.data if form.project_id.data > 0 else None,
            created_by=current_user.id,
        )

        db.session.add(template)
        db.session.commit()

        flash(f"テンプレート「{template.name}」を作成しました", "success")
        return redirect(url_for("template.index"))

    return render_template(
        "template/form.html", form=form, title="新規テンプレート作成"
    )


@template_bp.route("/<int:template_id>/edit", methods=["GET", "POST"])
@login_required
def edit(template_id):
    """テンプレート編集"""
    template = TaskTemplate.query.get_or_404(template_id)

    # 権限チェック
    if template.created_by != current_user.id and not current_user.is_admin:
        flash("このテンプレートを編集する権限がありません", "danger")
        return redirect(url_for("template.index"))

    form = TaskTemplateForm(obj=template)

    # プロジェクト選択肢を設定
    projects = Project.query.filter(
        db.or_(
            Project.created_by == current_user.id,
            Project.members.any(id=current_user.id),
        )
    ).all()
    form.project_id.choices = [(0, "プロジェクトを選択")] + [
        (p.id, p.title) for p in projects
    ]

    if form.validate_on_submit():
        template.name = form.name.data
        template.title = form.title.data
        template.description = form.description.data
        template.estimated_hours = form.estimated_hours.data
        template.is_public = form.is_public.data
        template.project_id = form.project_id.data if form.project_id.data > 0 else None

        db.session.commit()

        flash(f"テンプレート「{template.name}」を更新しました", "success")
        return redirect(url_for("template.index"))

    return render_template(
        "template/form.html", form=form, template=template, title="テンプレート編集"
    )


@template_bp.route("/<int:template_id>/use", methods=["POST"])
@login_required
def use_template(template_id):
    """テンプレートからタスクを作成"""
    template = TaskTemplate.query.get_or_404(template_id)
    project_id = request.form.get("project_id", type=int)

    if not project_id:
        flash("プロジェクトを選択してください", "warning")
        return redirect(url_for("template.index"))

    # プロジェクトの権限チェック
    project = Project.query.get_or_404(project_id)
    if not (
        project.created_by == current_user.id
        or current_user in project.members
        or current_user.is_admin
    ):
        flash("このプロジェクトにタスクを作成する権限がありません", "danger")
        return redirect(url_for("template.index"))

    task = TaskTemplateService.create_task_from_template(
        template_id, project_id, current_user.id
    )

    flash(f"テンプレート「{template.name}」からタスクを作成しました", "success")
    return redirect(url_for("task.detail", task_id=task.id))


@template_bp.route("/workflow/new", methods=["GET", "POST"])
@login_required
def new_workflow():
    """新規ワークフローテンプレート作成"""
    form = TemplateWorkflowForm()

    # プロジェクト選択肢を設定
    projects = Project.query.filter(
        db.or_(
            Project.created_by == current_user.id,
            Project.members.any(id=current_user.id),
        )
    ).all()
    form.project_id.choices = [(0, "プロジェクトを選択")] + [
        (p.id, p.title) for p in projects
    ]

    if form.validate_on_submit():
        # フォームデータからテンプレートデータを構築
        template_data = []
        for i in range(5):  # 最大5つのタスクテンプレート
            title_field = getattr(form, f"task_{i+1}_title", None)
            if title_field and title_field.data:
                task_template = {
                    "title": title_field.data,
                    "description": getattr(form, f"task_{i+1}_description").data or "",
                    "estimated_hours": getattr(
                        form, f"task_{i+1}_estimated_hours"
                    ).data,
                    "due_days_offset": getattr(form, f"task_{i+1}_due_days").data or 0,
                    "priority": getattr(form, f"task_{i+1}_priority").data or "中",
                    "status": "新規",
                }
                template_data.append(task_template)

        workflow = TemplateWorkflow(
            name=form.name.data,
            description=form.description.data,
            is_public=form.is_public.data,
            project_id=form.project_id.data if form.project_id.data > 0 else None,
            created_by=current_user.id,
        )
        workflow.set_template_data(template_data)

        db.session.add(workflow)
        db.session.commit()

        flash(f"ワークフローテンプレート「{workflow.name}」を作成しました", "success")
        return redirect(url_for("template.index"))

    return render_template(
        "template/workflow_form.html", form=form, title="新規ワークフロー作成"
    )


@template_bp.route("/workflow/<int:workflow_id>/use", methods=["POST"])
@login_required
def use_workflow(workflow_id):
    """ワークフローテンプレートから複数タスクを一括作成"""
    workflow = TemplateWorkflow.query.get_or_404(workflow_id)
    project_id = request.form.get("project_id", type=int)

    if not project_id:
        flash("プロジェクトを選択してください", "warning")
        return redirect(url_for("template.index"))

    # プロジェクトの権限チェック
    project = Project.query.get_or_404(project_id)
    if not (
        project.created_by == current_user.id
        or current_user in project.members
        or current_user.is_admin
    ):
        flash("このプロジェクトにタスクを作成する権限がありません", "danger")
        return redirect(url_for("template.index"))

    tasks = WorkflowService.create_tasks_from_template_workflow(
        workflow, project_id, current_user.id
    )

    flash(
        f"ワークフロー「{workflow.name}」から{len(tasks)}件のタスクを作成しました",
        "success",
    )
    return redirect(url_for("project.detail", project_id=project_id))


@template_bp.route("/<int:template_id>/delete", methods=["POST"])
@login_required
def delete(template_id):
    """テンプレート削除"""
    template = TaskTemplate.query.get_or_404(template_id)

    # 権限チェック
    if template.created_by != current_user.id and not current_user.is_admin:
        flash("このテンプレートを削除する権限がありません", "danger")
        return redirect(url_for("template.index"))

    template_name = template.name
    db.session.delete(template)
    db.session.commit()

    flash(f"テンプレート「{template_name}」を削除しました", "success")
    return redirect(url_for("template.index"))


@template_bp.route("/api/user-projects")
@login_required
def api_user_projects():
    """ユーザーが参加可能なプロジェクト一覧API"""
    projects = Project.query.filter(
        db.or_(
            Project.created_by == current_user.id,
            Project.members.any(id=current_user.id),
        )
    ).all()

    return jsonify([{"id": p.id, "title": p.title} for p in projects])
