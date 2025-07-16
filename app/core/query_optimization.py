"""
データベースクエリ最適化のためのヘルパー関数
"""

from typing import List, Optional

from sqlalchemy.orm import joinedload, selectinload

from app import db
from app.models.project import Project
from app.models.task import Task


class QueryOptimizer:
    """
    データベースクエリの最適化を行うヘルパークラス
    """

    @staticmethod
    def get_user_accessible_projects(
        user_id: int,
        admin: bool = False
    ) -> List[Project]:
        """
        ユーザーがアクセス可能なプロジェクトを効率的に取得
        
        Args:
            user_id: ユーザーID
            admin: 管理者かどうか
            
        Returns:
            アクセス可能なプロジェクトのリスト
        """
        if admin:
            # 管理者は全プロジェクトにアクセス可能
            return Project.query.order_by(Project.created_at.desc()).all()
        else:
            # 一般ユーザーは作成したプロジェクトのみ
            return (
                Project.query
                .filter(Project.created_by == user_id)
                .order_by(Project.created_at.desc())
                .all()
            )

    @staticmethod
    def get_tasks_with_relations(project_ids: List[int]) -> List[Task]:
        """
        関連データと一緒にタスクを効率的に取得（N+1問題を回避）
        
        Args:
            project_ids: プロジェクトIDのリスト
            
        Returns:
            関連データ込みのタスクリスト
        """
        return (
            Task.query
            .options(
                joinedload(Task.project),  # プロジェクト情報を一緒に取得
                joinedload(Task.assignee),  # 担当者情報を一緒に取得
                joinedload(Task.creator)    # 作成者情報を一緒に取得
            )
            .filter(Task.project_id.in_(project_ids))
            .order_by(Task.created_at.desc())
            .all()
        )

    @staticmethod
    def get_task_with_full_details(task_id: int) -> Optional[Task]:
        """
        タスクの詳細情報を全て含めて取得
        
        Args:
            task_id: タスクID
            
        Returns:
            詳細情報込みのタスク
        """
        return (
            Task.query
            .options(
                joinedload(Task.project),
                joinedload(Task.assignee),
                joinedload(Task.creator),
                selectinload(Task.comments),  # コメントを一緒に取得
                selectinload(Task.attachments)  # 添付ファイルを一緒に取得
            )
            .filter_by(id=task_id)
            .first()
        )

    @staticmethod
    def get_project_with_members_and_tasks(project_id: int) -> Optional[Project]:
        """
        プロジェクトをタスクと一緒に取得
        
        Args:
            project_id: プロジェクトID
            
        Returns:
            詳細情報込みのプロジェクト
        """
        return Project.query.filter_by(id=project_id).first()

    @staticmethod
    def get_dashboard_data_optimized(user_id: int, is_admin: bool = False) -> dict:
        """
        ダッシュボード用のデータを効率的に取得
        
        Args:
            user_id: ユーザーID
            is_admin: 管理者かどうか
            
        Returns:
            ダッシュボードに必要なデータの辞書
        """
        # プロジェクト取得
        projects = QueryOptimizer.get_user_accessible_projects(user_id, is_admin)
        project_ids = [p.id for p in projects]
        
        if not project_ids:
            return {
                'projects': [],
                'total_tasks': 0,
                'completed_tasks': 0,
                'in_progress_tasks': 0,
                'my_tasks': 0,
                'recent_tasks': [],
                'upcoming_tasks': []
            }
        
        # 1回のクエリで必要な統計を取得
        completed_case = db.case([(Task.status == 'done', 1)], else_=0)
        in_progress_case = db.case([(Task.status == 'in_progress', 1)], else_=0)
        my_tasks_case = db.case([(Task.user_id == user_id, 1)], else_=0)
        
        task_stats = (
            db.session.query(
                db.func.count(Task.id).label('total'),
                db.func.sum(completed_case).label('completed'),
                db.func.sum(in_progress_case).label('in_progress'),
                db.func.sum(my_tasks_case).label('my_tasks')
            )
            .filter(Task.project_id.in_(project_ids))
            .first()
        )
        
        # 最近のタスク（効率的に取得）
        recent_tasks = (
            Task.query
            .options(joinedload(Task.project), joinedload(Task.assignee))
            .filter(Task.project_id.in_(project_ids))
            .order_by(Task.updated_at.desc())
            .limit(5)
            .all()
        )
        
        return {
            'projects': projects[:5],  # 最新5プロジェクトのみ
            'total_tasks': task_stats.total or 0,
            'completed_tasks': task_stats.completed or 0,
            'in_progress_tasks': task_stats.in_progress or 0,
            'my_tasks': task_stats.my_tasks or 0,
            'recent_tasks': recent_tasks,
            'upcoming_tasks': []  # 必要に応じて実装
        }


def optimize_query_for_pagination(query, page: int, per_page: int):
    """
    ページネーション用にクエリを最適化
    
    Args:
        query: 最適化するクエリ
        page: ページ番号
        per_page: ページあたりの件数
        
    Returns:
        最適化されたページネーションオブジェクト
    """
    return query.paginate(
        page=page,
        per_page=per_page,
        error_out=False,
        max_per_page=100  # 1ページの最大件数を制限
    )
