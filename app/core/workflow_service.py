"""ワークフロー自動化サービス"""

import json
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from flask import current_app
from sqlalchemy import text

from app import db
from app.core.notification_service import NotificationService
from app.models.task import Task
from app.models.task_template import TemplateWorkflow, WorkflowRule
from app.models.user import User


class WorkflowService:
    """ワークフロー自動化サービス"""

    @staticmethod
    def execute_workflow_rules(
        task: Task, event: str, old_status: Optional[str] = None
    ) -> None:
        """タスクイベントに対してワークフロールールを実行"""
        try:
            # 該当するワークフロールールを取得
            rules = WorkflowRule.query.filter(
                WorkflowRule.trigger_event == event, WorkflowRule.is_active.is_(True)
            ).all()

            if task.project_id:
                project_rules = WorkflowRule.query.filter(
                    WorkflowRule.trigger_event == event,
                    WorkflowRule.project_id == task.project_id,
                    WorkflowRule.is_active.is_(True),
                ).all()
                rules.extend(project_rules)

            for rule in rules:
                if WorkflowService._check_rule_conditions(task, rule, old_status):
                    WorkflowService._execute_action(task, rule)

        except Exception as e:
            current_app.logger.error(f"Workflow execution error: {e}")

    @staticmethod
    def _check_rule_conditions(
        task: Task, rule: WorkflowRule, old_status: Optional[str] = None
    ) -> bool:
        """ルールの条件をチェック"""
        # ステータス変更イベントの場合
        if rule.trigger_event == "status_change":
            if rule.trigger_from_status and old_status != rule.trigger_from_status:
                return False
            if rule.trigger_to_status and task.status != rule.trigger_to_status:
                return False

        # プロジェクト指定がある場合
        if rule.project_id and task.project_id != rule.project_id:
            return False

        return True

    @staticmethod
    def _execute_action(task: Task, rule: WorkflowRule) -> None:
        """アクションを実行"""
        try:
            action_data = json.loads(rule.action_data) if rule.action_data else {}

            if rule.action_type == "assign_user":
                # ユーザー自動アサイン
                user_id = action_data.get("user_id")
                if user_id:
                    task.assignee_id = user_id
                    task.updated_at = datetime.utcnow()
                    db.session.commit()

            elif rule.action_type == "send_notification":
                # 通知送信
                message = action_data.get(
                    "message", f"タスク「{task.title}」が更新されました"
                )
                recipient_ids = action_data.get("recipient_ids", [])

                for recipient_id in recipient_ids:
                    NotificationService.create_notification(
                        user_id=recipient_id,
                        title="ワークフロー通知",
                        message=message,
                        notification_type="workflow",
                        task_id=task.id,
                    )

            elif rule.action_type == "change_status":
                # ステータス自動変更
                new_status = action_data.get("status")
                if new_status and new_status != task.status:
                    task.status = new_status
                    task.updated_at = datetime.utcnow()
                    db.session.commit()

            elif rule.action_type == "add_comment":
                # コメント自動追加
                from app.models.task_comment import TaskComment

                comment_text = action_data.get("comment", "自動コメント")
                system_user_id = action_data.get(
                    "system_user_id", 1
                )  # システムユーザー

                comment = TaskComment(
                    task_id=task.id,
                    user_id=system_user_id,
                    content=comment_text,
                    is_system_comment=True,
                )
                db.session.add(comment)
                db.session.commit()

        except Exception as e:
            current_app.logger.error(f"Action execution error: {e}")

    @staticmethod
    def create_tasks_from_template_workflow(
        workflow: TemplateWorkflow,
        project_id: int,
        creator_id: int,
        start_date: Optional[datetime] = None,
    ) -> List[Task]:
        """テンプレートワークフローから複数タスクを一括作成"""
        created_tasks = []

        try:
            template_data = workflow.get_template_data()
            base_date = start_date or datetime.utcnow()

            for i, template_info in enumerate(template_data):
                task = Task(
                    title=template_info.get("title", f"タスク{i+1}"),
                    description=template_info.get("description"),
                    project_id=project_id,
                    user_id=creator_id,
                    assignee_id=template_info.get("assignee_id"),
                    status=template_info.get("status", "新規"),
                    priority=template_info.get("priority", "中"),
                    estimated_hours=template_info.get("estimated_hours"),
                )

                # 期限日の設定（相対日数で指定）
                days_offset = template_info.get("due_days_offset", 0)
                if days_offset:
                    task.due_at = base_date + timedelta(days=days_offset)

                db.session.add(task)
                created_tasks.append(task)

            db.session.commit()

            # 作成後のワークフロー実行
            for task in created_tasks:
                WorkflowService.execute_workflow_rules(task, "task_create")

        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"Template workflow creation error: {e}")
            raise

        return created_tasks

    @staticmethod
    def get_workflow_templates_for_user(user_id: int) -> List[TemplateWorkflow]:
        """ユーザーが使用可能なワークフローテンプレートを取得"""
        return (
            TemplateWorkflow.query.filter(
                db.or_(
                    TemplateWorkflow.created_by == user_id,
                    TemplateWorkflow.is_public.is_(True),
                )
            )
            .order_by(TemplateWorkflow.name)
            .all()
        )


class TaskTemplateService:
    """タスクテンプレートサービス"""

    @staticmethod
    def create_task_from_template(
        template_id: int, project_id: int, creator_id: int
    ) -> Task:
        """テンプレートから単一タスクを作成"""
        from app.models.task_template import TaskTemplate

        template = TaskTemplate.query.get_or_404(template_id)

        task = Task(
            title=template.title,
            description=template.description,
            project_id=project_id,
            user_id=creator_id,
            estimated_hours=template.estimated_hours,
            status="新規",
            priority="中",
        )

        db.session.add(task)
        db.session.commit()

        # ワークフロー実行
        WorkflowService.execute_workflow_rules(task, "task_create")

        return task

    @staticmethod
    def get_popular_templates(limit: int = 10) -> List[Dict[str, Any]]:
        """人気のテンプレートを取得（使用回数順）"""
        # SQLクエリで使用回数をカウント
        query = text(
            """
            SELECT t.id, t.name, t.title, COUNT(task.id) as usage_count
            FROM task_template t
            LEFT JOIN task ON task.title = t.title
            WHERE t.is_public = 1
            GROUP BY t.id, t.name, t.title
            ORDER BY usage_count DESC, t.created_at DESC
            LIMIT :limit
        """
        )

        result = db.session.execute(query, {"limit": limit})
        return [dict(row._mapping) for row in result]
