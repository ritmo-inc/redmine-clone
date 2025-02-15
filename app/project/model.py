from datetime import datetime, timedelta

from app import db
from app.timelog.model import TimeLog


class Milestone(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    due_date = db.Column(db.DateTime, nullable=False)
    completed = db.Column(db.Boolean, default=False)
    project_id = db.Column(db.Integer, db.ForeignKey('project.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"Milestone('{self.title}', due_date='{self.due_date}')"


class Project(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    time = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )
    start_date = db.Column(db.DateTime, nullable=True)
    end_date = db.Column(db.DateTime, nullable=True)
    status = db.Column(db.String(20), default='active')  # active, completed, archived
    
    # リレーションシップ
    tasks = db.relationship("Task", backref="project", lazy=True)
    time_logs = db.relationship("TimeLog", backref="project", lazy=True)
    milestones = db.relationship("Milestone", backref="project", lazy=True, order_by="Milestone.due_date")

    def __repr__(self):
        return f"Project('{self.title}')"
        
    def get_progress(self):
        """プロジェクトの進捗率を計算"""
        tasks = self.tasks
        if not tasks:
            return 0
            
        completed_tasks = sum(1 for task in tasks if task.status_id == 4)  # STATUS_COMPLETED
        return (completed_tasks / len(tasks)) * 100
        
    def get_upcoming_milestone(self):
        """次のマイルストーンを取得"""
        return Milestone.query.filter_by(
            project_id=self.id,
            completed=False
        ).order_by(Milestone.due_date).first()
        
    def get_critical_path_tasks(self):
        """クリティカルパス上のタスクを取得"""
        critical_tasks = []
        tasks = self.tasks
        
        for task in tasks:
            if task.depends_on_id is None and task.dependent_tasks:
                critical_tasks.append(task)
                current_task = task
                
                while current_task.dependent_tasks:
                    next_task = current_task.dependent_tasks[0]  # 最初の依存タスク
                    critical_tasks.append(next_task)
                    current_task = next_task
                    
        return critical_tasks
        
    def calculate_estimated_completion(self):
        """予測完了日を計算"""
        if not self.tasks:
            return None
            
        total_progress = self.get_progress()
        if total_progress == 0:
            return None
            
        days_from_start = (datetime.utcnow() - self.start_date).days
        if days_from_start == 0:
            return None
            
        progress_per_day = total_progress / days_from_start
        remaining_progress = 100 - total_progress
        
        if progress_per_day > 0:
            remaining_days = remaining_progress / progress_per_day
            return datetime.utcnow() + timedelta(days=remaining_days)
            
        return None
