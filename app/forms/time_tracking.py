from wtforms import FloatField, SelectField, SubmitField
from wtforms.validators import DataRequired, NumberRange

from app.forms.validators import AppForm


class TimeTrackingForm(AppForm):

    hours = FloatField(
        "作業時間（時間）",
        validators=[
            DataRequired(message="作業時間は必須です"),
            NumberRange(
                min=0.1, max=24, message="作業時間は0.1〜24時間の範囲で入力してください"
            ),
        ],
        render_kw={"placeholder": "例: 2.5", "step": "0.1", "min": "0.1", "max": "24"},
    )
    submit = SubmitField("作業時間を記録")


class QuickTimeForm(AppForm):

    quick_time = SelectField(
        "時間を選択",
        choices=[
            ("0.5", "30分"),
            ("1.0", "1時間"),
            ("1.5", "1時間30分"),
            ("2.0", "2時間"),
            ("3.0", "3時間"),
            ("4.0", "4時間"),
            ("8.0", "8時間"),
        ],
        validators=[DataRequired(message="時間を選択してください")],
    )
    submit = SubmitField("記録")
