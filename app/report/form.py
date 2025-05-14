"""
レポート機能のフォーム定義
"""
from datetime import date, datetime
from typing import List, Optional, Tuple, cast

from flask_wtf import FlaskForm
from wtforms import DateField, IntegerField, SelectField, StringField
from wtforms.validators import DataRequired, Optional as OptionalValidator

from app.report.model import ReportPeriod
from app.user.model import User


class ReportFilterForm(FlaskForm):
    """レポートフィルタフォーム"""

    period = SelectField(
        "レポート種別",
        choices=[
            (ReportPeriod.DAY.value, ReportPeriod.DAY.label),
            (ReportPeriod.MONTH.value, ReportPeriod.MONTH.label),
            (ReportPeriod.YEAR.value, ReportPeriod.YEAR.label),
        ],
        default=ReportPeriod.DAY.value,
        validators=[DataRequired()],
    )

    target_date = DateField(
        "日付", format="%Y-%m-%d", default=date.today, validators=[OptionalValidator()]
    )

    target_year = IntegerField(
        "年", default=datetime.now().year, validators=[OptionalValidator()]
    )

    target_month = IntegerField(
        "月", default=datetime.now().month, validators=[OptionalValidator()]
    )

    user_id = SelectField("ユーザー", coerce=int, validators=[OptionalValidator()])

    def __init__(self, *args, **kwargs):
        """
        フォームの初期化

        ユーザー選択肢を動的に設定する
        """
        super(ReportFilterForm, self).__init__(*args, **kwargs)

        # ユーザーリストを取得
        users = User.query.order_by(User.name).all()
        self.user_id.choices = [(0, "すべてのユーザー")] + [
            (user.id, user.name) for user in users
        ]


class ExportForm(FlaskForm):
    """レポートエクスポートフォーム"""

    format = SelectField(
        "エクスポート形式",
        choices=[
            ("csv", "CSV"),
        ],
        default="csv",
        validators=[DataRequired()],
    )
