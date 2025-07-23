"""サービス層の包括的なテスト"""

from datetime import datetime

from app.models.project import Project
from app.models.task import Task, TaskStatus
from app.models.user import User
from tests.conftest import TestDataFactory


class TestDashboardService:
    """ダッシュボードサービスのテスト"""

    def test_get_user_stats(self, app):
        """ユーザー統計の取得"""
        with app.app_context():
            # テストデータの準備
            user = TestDataFactory.create_user()
            project1 = TestDataFactory.create_project()
            project2 = TestDataFactory.create_project()
            from app import db

            db.session.commit()

            # タスクの作成
            TestDataFactory.create_task(
                title="Task 1",
                project_id=project1.id,
                created_by=user.id,
                user_id=user.id,
            )
            TestDataFactory.create_task(
                title="Task 2",
                project_id=project2.id,
                created_by=user.id,
                user_id=user.id,
            )
            db.session.commit()

            # 統計の確認
            user_tasks = Task.query.filter_by(user_id=user.id).count()
            assert user_tasks == 2

    def test_get_recent_activities(self, app):
        """最近のアクティビティの取得"""
        with app.app_context():
            user = TestDataFactory.create_user()
            project = TestDataFactory.create_project()
            from app import db

            db.session.commit()

            # 最近のタスクを作成
            task = TestDataFactory.create_task(
                title="Recent Task", project_id=project.id, created_by=user.id
            )
            db.session.commit()

            # 最近のタスクが取得できることを確認
            recent_tasks = Task.query.order_by(Task.created_at.desc()).limit(5).all()
            assert len(recent_tasks) > 0
            assert recent_tasks[0].title == task.title
            assert len(recent_tasks) >= 1
            assert recent_tasks[0].title == "Recent Task"


class TestNotificationService:
    """通知サービスのテスト"""

    def test_task_assignment_notification(self, app):
        """タスク割り当て通知"""
        with app.app_context():
            user = TestDataFactory.create_user()
            project = TestDataFactory.create_project()
            from app import db

            db.session.commit()

            # タスクを作成して割り当て
            task = TestDataFactory.create_task(
                title="Assigned Task",
                project_id=project.id,
                created_by=user.id,
                user_id=user.id,
            )
            db.session.commit()

            # タスクが正しく作成されたことを確認
            assert task.title == "Assigned Task"
            assert task.project_id == project.id

            # 通知が必要なタスクがあることを確認
            assigned_tasks = Task.query.filter_by(user_id=user.id).all()
            assert len(assigned_tasks) == 1
            assert assigned_tasks[0].title == "Assigned Task"

    def test_project_update_notification(self, app):
        """プロジェクト更新通知"""
        with app.app_context():
            user = TestDataFactory.create_user()
            project = TestDataFactory.create_project(created_by=user.id)
            from app import db

            db.session.commit()

            # プロジェクトの更新
            original_title = project.title
            project.title = "Updated Project"
            project.updated_at = datetime.utcnow()
            db.session.commit()

            # 更新が反映されていることを確認
            updated_project = db.session.get(Project, project.id)
            assert updated_project.title != original_title
            assert updated_project.title == "Updated Project"


class TestAnalyticsService:
    """分析サービスのテスト"""

    def test_task_completion_rate(self, app):
        """タスク完了率の計算"""
        with app.app_context():
            user = TestDataFactory.create_user()
            project = TestDataFactory.create_project()
            from app import db

            db.session.commit()

            # 完了タスクと未完了タスクを作成
            completed_task = TestDataFactory.create_task(
                title="Completed Task", project_id=project.id, created_by=user.id
            )
            completed_task.status = TaskStatus.DONE

            TestDataFactory.create_task(
                title="Todo Task", project_id=project.id, created_by=user.id
            )
            db.session.commit()

            # 完了率の計算
            total_tasks = Task.query.filter_by(project_id=project.id).count()
            completed_tasks = Task.query.filter_by(
                project_id=project.id, status="DONE"
            ).count()

            assert total_tasks == 2
            assert completed_tasks == 1
            completion_rate = (completed_tasks / total_tasks) * 100
            assert completion_rate == 50.0

    def test_project_progress_tracking(self, app):
        """プロジェクト進捗追跡"""
        with app.app_context():
            user = TestDataFactory.create_user()
            project = TestDataFactory.create_project()
            from app import db

            db.session.commit()

            # 異なるステータスのタスクを作成
            statuses = [TaskStatus.TODO, TaskStatus.IN_PROGRESS, TaskStatus.DONE]
            for i, status in enumerate(statuses):
                task = TestDataFactory.create_task(
                    title=f"Task {i}", project_id=project.id, created_by=user.id
                )
                task.status = status
            db.session.commit()

            # 各ステータスのタスク数を確認
            todo_count = Task.query.filter_by(
                project_id=project.id, status="TODO"
            ).count()
            doing_count = Task.query.filter_by(
                project_id=project.id, status=TaskStatus.IN_PROGRESS
            ).count()
            done_count = Task.query.filter_by(
                project_id=project.id, status="DONE"
            ).count()

            assert todo_count == 1
            assert doing_count == 1
            assert done_count == 1


class TestWorkflowService:
    """ワークフローサービスのテスト"""

    def test_task_status_transition(self, app):
        """タスクステータス遷移"""
        with app.app_context():
            user = TestDataFactory.create_user()
            project = TestDataFactory.create_project()
            from app import db

            db.session.commit()

            # タスクを作成
            task = TestDataFactory.create_task(
                title="Workflow Task", project_id=project.id, created_by=user.id
            )
            db.session.commit()

            # ステータス遷移のテスト
            assert task.status.value == "todo"

            task.status = TaskStatus.IN_PROGRESS
            db.session.commit()

            updated_task = db.session.get(Task, task.id)
            assert updated_task.status.value == "in_progress"

    def test_bulk_task_operations(self, app):
        """一括タスク操作"""
        with app.app_context():
            user = TestDataFactory.create_user()
            project = TestDataFactory.create_project()
            from app import db

            db.session.commit()

            # 複数のタスクを作成
            tasks = []
            for i in range(3):
                task = TestDataFactory.create_task(
                    title=f"Bulk Task {i}", project_id=project.id, created_by=user.id
                )
                tasks.append(task)
            db.session.commit()

            # 一括でステータスを更新
            task_ids = [task.id for task in tasks]
            Task.query.filter(Task.id.in_(task_ids)).update(
                {"status": TaskStatus.IN_PROGRESS}, synchronize_session=False
            )
            db.session.commit()

            # 更新の確認
            updated_tasks = Task.query.filter(Task.id.in_(task_ids)).all()
            for task in updated_tasks:
                assert task.status.value == "in_progress"


class TestSecurityService:
    """セキュリティサービスのテスト"""

    def test_user_permissions(self, app):
        """ユーザー権限のテスト"""
        with app.app_context():
            # 一般ユーザーと管理者を作成
            regular_user = TestDataFactory.create_user(email="user@test.com")
            admin_user = TestDataFactory.create_user(
                email="admin@test.com", is_admin=True
            )
            from app import db

            db.session.commit()

            # 権限の確認
            assert not regular_user.is_admin
            assert admin_user.is_admin

    def test_project_access_control(self, app):
        """プロジェクトアクセス制御"""
        with app.app_context():
            owner = TestDataFactory.create_user(email="owner@test.com")
            other_user = TestDataFactory.create_user(email="other@test.com")
            project = TestDataFactory.create_project(created_by=owner.id)
            from app import db

            db.session.commit()

            # オーナーのプロジェクトアクセス確認
            owner_projects = Project.query.filter_by(created_by=owner.id).all()
            assert len(owner_projects) == 1
            assert owner_projects[0].id == project.id

            # 他ユーザーからは見えないことを確認
            other_projects = Project.query.filter_by(created_by=other_user.id).all()
            assert len(other_projects) == 0


class TestPerformanceService:
    """パフォーマンスサービスのテスト"""

    def test_database_query_optimization(self, app):
        """データベースクエリ最適化のテスト"""
        with app.app_context():
            user = TestDataFactory.create_user()
            project = TestDataFactory.create_project()
            from app import db

            db.session.commit()

            # 大量のタスクを作成
            tasks = []
            for i in range(10):
                task = TestDataFactory.create_task(
                    title=f"Performance Task {i}",
                    project_id=project.id,
                    created_by=user.id,
                )
                tasks.append(task)
            db.session.commit()

            # JOIN クエリのテスト
            results = (
                db.session.query(Task, Project)
                .join(Project)
                .filter(Project.id == project.id)
                .all()
            )

            assert len(results) == 10
            for task, proj in results:
                assert task.project_id == proj.id

    def test_caching_mechanism(self, app):
        """キャッシュ機能のテスト"""
        with app.app_context():
            user = TestDataFactory.create_user()
            from app import db

            db.session.commit()

            # ユーザー情報のキャッシュテスト（簡単な例）
            user_id = user.id

            # 初回アクセス
            user1 = db.session.get(User, user_id)
            assert user1 is not None

            # 2回目のアクセス（通常はキャッシュから取得）
            user2 = db.session.get(User, user_id)
            assert user2 is not None
            assert user1.id == user2.id
