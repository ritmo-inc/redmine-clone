"""
レポート機能のモデル定義
"""

from datetime import date, datetime, timedelta
from enum import Enum
from typing import Dict, List, Optional, TypedDict, Union, cast

from sqlalchemy import extract, func

from app import db
from app.timelog.model import ActivityType, TimeLog
from app.user.model import User


class ReportPeriod(str, Enum):
    """レポート期間の種類"""

    DAY = "day"
    MONTH = "month"
    YEAR = "year"

    @property
    def label(self) -> str:
        """レポート期間のラベル"""
        return {
            self.DAY: "日次",
            self.MONTH: "月次",
            self.YEAR: "年次",
        }[self]


class DailyReportItem(TypedDict):
    """日次レポートの項目"""

    date: str
    user_id: int
    user_name: str
    hours: float
    activity_type: str
    activity_label: str


class MonthlyReportItem(TypedDict):
    """月次レポートの項目"""

    date: str
    day: int
    user_id: int
    user_name: str
    hours: float


class YearlyReportItem(TypedDict):
    """年次レポートの項目"""

    month: int
    month_name: str
    user_id: int
    user_name: str
    hours: float


class ReportData:
    """レポートデータを取得するクラス"""

    @staticmethod
    def get_daily_report(
        target_date: date, user_id: Optional[int] = None
    ) -> List[DailyReportItem]:
        """
        指定された日の日次レポートを取得する

        Args:
            target_date: レポート対象日
            user_id: フィルタするユーザーID（省略可）

        Returns:
            日次レポートデータのリスト
        """
        start_date = datetime.combine(target_date, datetime.min.time())
        end_date = datetime.combine(target_date, datetime.max.time())

        query = (
            db.session.query(
                TimeLog.started_at,
                TimeLog.user_id,
                User.name.label("user_name"),
                TimeLog.hours,
                TimeLog.activity_type,
            )
            .join(User, TimeLog.user_id == User.id)
            .filter(TimeLog.started_at.between(start_date, end_date))
        )

        if user_id:
            query = query.filter(TimeLog.user_id == user_id)

        results = query.all()

        report_data = []
        for row in results:
            # 文字列として扱う
            activity_type_str = str(row.activity_type)
            # 可能であればEnumに変換してラベルを取得
            try:
                activity_label = ActivityType(activity_type_str).label
            except (ValueError, AttributeError):
                # 変換できない場合はそのまま表示
                activity_label = activity_type_str.capitalize()

            report_data.append(
                cast(
                    DailyReportItem,
                    {
                        "date": row.started_at.strftime("%Y-%m-%d"),
                        "user_id": row.user_id,
                        "user_name": row.user_name,
                        "hours": float(row.hours),
                        "activity_type": activity_type_str,
                        "activity_label": activity_label,
                    },
                )
            )

        return report_data

    @staticmethod
    def get_monthly_report(
        year: int, month: int, user_id: Optional[int] = None
    ) -> List[MonthlyReportItem]:
        """
        指定された月の月次レポートを取得する

        Args:
            year: 年
            month: 月
            user_id: フィルタするユーザーID（省略可）

        Returns:
            月次レポートデータのリスト
        """
        start_date = datetime(year, month, 1)
        # 翌月の1日を計算し、1マイクロ秒引いて当月の最終日の最終時刻にする
        if month == 12:
            end_date = datetime(year + 1, 1, 1) - timedelta(microseconds=1)
        else:
            end_date = datetime(year, month + 1, 1) - timedelta(microseconds=1)

        query = (
            db.session.query(
                extract("day", TimeLog.started_at).label("day"),
                TimeLog.user_id,
                User.name.label("user_name"),
                func.sum(TimeLog.hours).label("hours"),
            )
            .join(User, TimeLog.user_id == User.id)
            .filter(TimeLog.started_at.between(start_date, end_date))
            .group_by(
                extract("day", TimeLog.started_at),
                TimeLog.user_id,
                User.name,
            )
            .order_by(extract("day", TimeLog.started_at))
        )

        if user_id:
            query = query.filter(TimeLog.user_id == user_id)

        results = query.all()

        report_data = []
        for row in results:
            date_str = f"{year}-{month:02d}-{int(row.day):02d}"
            report_data.append(
                cast(
                    MonthlyReportItem,
                    {
                        "date": date_str,
                        "day": int(row.day),
                        "user_id": row.user_id,
                        "user_name": row.user_name,
                        "hours": float(row.hours),
                    },
                )
            )

        return report_data

    @staticmethod
    def get_yearly_report(
        year: int, user_id: Optional[int] = None
    ) -> List[YearlyReportItem]:
        """
        指定された年の年次レポートを取得する

        Args:
            year: 年
            user_id: フィルタするユーザーID（省略可）

        Returns:
            年次レポートデータのリスト
        """
        start_date = datetime(year, 1, 1)
        end_date = datetime(year, 12, 31, 23, 59, 59)

        query = (
            db.session.query(
                extract("month", TimeLog.started_at).label("month"),
                TimeLog.user_id,
                User.name.label("user_name"),
                func.sum(TimeLog.hours).label("hours"),
            )
            .join(User, TimeLog.user_id == User.id)
            .filter(TimeLog.started_at.between(start_date, end_date))
            .group_by(
                extract("month", TimeLog.started_at),
                TimeLog.user_id,
                User.name,
            )
            .order_by(extract("month", TimeLog.started_at))
        )

        if user_id:
            query = query.filter(TimeLog.user_id == user_id)

        results = query.all()

        month_names = [
            "1月",
            "2月",
            "3月",
            "4月",
            "5月",
            "6月",
            "7月",
            "8月",
            "9月",
            "10月",
            "11月",
            "12月",
        ]

        report_data = []
        for row in results:
            month = int(row.month)
            report_data.append(
                cast(
                    YearlyReportItem,
                    {
                        "month": month,
                        "month_name": month_names[month - 1],
                        "user_id": row.user_id,
                        "user_name": row.user_name,
                        "hours": float(row.hours),
                    },
                )
            )

        return report_data

    @staticmethod
    def get_activity_summary(
        start_date: datetime, end_date: datetime, user_id: Optional[int] = None
    ) -> Dict[str, float]:
        """
        アクティビティタイプ別の作業時間集計を取得する

        Args:
            start_date: 開始日時
            end_date: 終了日時
            user_id: フィルタするユーザーID（省略可）

        Returns:
            アクティビティタイプ別の作業時間集計
        """
        query = (
            db.session.query(
                TimeLog.activity_type,
                func.sum(TimeLog.hours).label("total_hours"),
            )
            .filter(TimeLog.started_at.between(start_date, end_date))
            .group_by(TimeLog.activity_type)
        )

        if user_id:
            query = query.filter(TimeLog.user_id == user_id)

        results = query.all()

        # 文字列キーの辞書を初期化
        activity_summary = {activity.value: 0.0 for activity in ActivityType}
        for row in results:
            # 文字列として扱う
            activity_type_str = str(row.activity_type)
            activity_summary[activity_type_str] = float(row.total_hours)

        return activity_summary

    @staticmethod
    def get_user_summary(
        start_date: datetime, end_date: datetime
    ) -> List[Dict[str, Union[int, str, float]]]:
        """
        ユーザー別の作業時間集計を取得する

        Args:
            start_date: 開始日時
            end_date: 終了日時

        Returns:
            ユーザー別の作業時間集計
        """
        query = (
            db.session.query(
                TimeLog.user_id,
                User.name.label("user_name"),
                func.sum(TimeLog.hours).label("total_hours"),
            )
            .join(User, TimeLog.user_id == User.id)
            .filter(TimeLog.started_at.between(start_date, end_date))
            .group_by(TimeLog.user_id, User.name)
            .order_by(func.sum(TimeLog.hours).desc())
        )

        results = query.all()

        user_summary = []
        for row in results:
            user_summary.append(
                {
                    "user_id": row.user_id,
                    "user_name": row.user_name,
                    "total_hours": float(row.total_hours),
                }
            )

        return user_summary
