"""Report service for generating time reports"""

from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Union
from collections import defaultdict

from app import db
from app.timelog.model import TimeLog
from app.user.model import User
from app.project.model import Project
from app.task.model import Task


class ReportService:
    """レポート生成サービス"""

    @staticmethod
    def get_date_request(date_str: Optional[str] = None) -> datetime:
        """日付リクエストを処理して日付オブジェクトを返す
        
        Args:
            date_str: YYYY-MM-DD形式の日付文字列
            
        Returns:
            datetime: 日付オブジェクト
        """
        if not date_str:
            return datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        
        try:
            return datetime.strptime(date_str, "%Y-%m-%d")
        except ValueError:
            return datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    
    @staticmethod
    def get_month_request(month_str: Optional[str] = None) -> datetime:
        """月リクエストを処理して月の最初の日の日付オブジェクトを返す
        
        Args:
            month_str: YYYY-MM形式の月文字列
            
        Returns:
            datetime: 月の最初の日の日付オブジェクト
        """
        if not month_str:
            now = datetime.now()
            return datetime(now.year, now.month, 1)
        
        try:
            return datetime.strptime(month_str, "%Y-%m")
        except ValueError:
            now = datetime.now()
            return datetime(now.year, now.month, 1)
    
    @staticmethod
    def get_year_request(year_str: Optional[str] = None) -> int:
        """年リクエストを処理して年を返す
        
        Args:
            year_str: YYYY形式の年文字列
            
        Returns:
            int: 年
        """
        if not year_str:
            return datetime.now().year
        
        try:
            return int(year_str)
        except ValueError:
            return datetime.now().year
    
    @staticmethod
    def get_day_logs(user_id: int, date: datetime) -> List[TimeLog]:
        """指定された日のタイムログを取得
        
        Args:
            user_id: ユーザーID
            date: 日付
            
        Returns:
            List[TimeLog]: タイムログのリスト
        """
        next_day = date + timedelta(days=1)
        
        return TimeLog.query.filter(
            TimeLog.user_id == user_id,
            TimeLog.started_at >= date,
            TimeLog.started_at < next_day
        ).order_by(TimeLog.started_at).all()
    
    @staticmethod
    def get_month_logs(user_id: int, month: datetime) -> Dict[datetime, List[TimeLog]]:
        """指定された月のタイムログを日ごとにグループ化して取得
        
        Args:
            user_id: ユーザーID
            month: 月の最初の日
            
        Returns:
            Dict[datetime, List[TimeLog]]: 日付ごとのタイムログのリスト
        """
        first_day = datetime(month.year, month.month, 1)
        if month.month == 12:
            next_month = datetime(month.year + 1, 1, 1)
        else:
            next_month = datetime(month.year, month.month + 1, 1)
        
        timelogs = TimeLog.query.filter(
            TimeLog.user_id == user_id,
            TimeLog.started_at >= first_day,
            TimeLog.started_at < next_month
        ).order_by(TimeLog.started_at).all()
        
        daily_logs = defaultdict(list)
        for log in timelogs:
            day = log.started_at.replace(hour=0, minute=0, second=0, microsecond=0)
            daily_logs[day].append(log)
        
        return daily_logs
    
    @staticmethod
    def get_year_logs(user_id: int, year: int) -> Dict[int, List[TimeLog]]:
        """指定された年のタイムログを月ごとにグループ化して取得
        
        Args:
            user_id: ユーザーID
            year: 年
            
        Returns:
            Dict[int, List[TimeLog]]: 月ごとのタイムログのリスト
        """
        first_day = datetime(year, 1, 1)
        next_year = datetime(year + 1, 1, 1)
        
        timelogs = TimeLog.query.filter(
            TimeLog.user_id == user_id,
            TimeLog.started_at >= first_day,
            TimeLog.started_at < next_year
        ).order_by(TimeLog.started_at).all()
        
        monthly_logs = defaultdict(list)
        for log in timelogs:
            month = log.started_at.month
            monthly_logs[month].append(log)
        
        return monthly_logs
    
    @staticmethod
    def get_term_sum(logs: Union[List[TimeLog], Dict[datetime, List[TimeLog]], Dict[int, List[TimeLog]]]) -> Tuple[int, int]:
        """期間の合計作業時間を計算
        
        Args:
            logs: タイムログのリストまたは日付/月ごとのタイムログのリスト
            
        Returns:
            Tuple[int, int]: 合計時間と分
        """
        total_hours = 0.0
        
        if isinstance(logs, list):
            total_hours = sum(log.hours for log in logs if log.hours is not None)
        elif isinstance(logs, dict):
            for log_list in logs.values():
                total_hours += sum(log.hours for log in log_list if log.hours is not None)
        
        hours = int(total_hours)
        minutes = int((total_hours - hours) * 60)
        
        return hours, minutes
