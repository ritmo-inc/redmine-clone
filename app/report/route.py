"""
レポート機能のルーティング設定
"""

import csv
from datetime import date, datetime
from io import StringIO
from typing import List, Optional, Union

from flask import (
    Blueprint,
    Response,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)
from flask_login import login_required

from app.core.types import ResponseType
from app.report.form import ExportForm, ReportFilterForm
from app.report.model import (
    DailyReportItem,
    MonthlyReportItem,
    ReportData,
    ReportPeriod,
    YearlyReportItem,
)
from app.user.model import User

bp = Blueprint("report", __name__, url_prefix="/report")


@bp.route("/", methods=["GET"])
@login_required
def index() -> ResponseType:
    """レポート選択画面"""
    form = ReportFilterForm()

    period = ReportPeriod.DAY
    user_id = None

    # クエリパラメータがある場合は設定
    if request.args:
        period_str = request.args.get("period")
        if period_str in [p.value for p in ReportPeriod]:
            period = ReportPeriod(period_str)
            form.period.data = period.value

        # ユーザーID指定
        user_id_str = request.args.get("user_id")
        if user_id_str and user_id_str.isdigit():
            user_id = int(user_id_str)
            if user_id > 0:  # 0はすべてのユーザー
                form.user_id.data = user_id

        if period == ReportPeriod.DAY:
            date_str = request.args.get("date")
            if date_str:
                try:
                    target_date = datetime.strptime(date_str, "%Y-%m-%d").date()
                    form.target_date.data = target_date
                except ValueError:
                    flash(
                        "日付の形式が正しくありません。YYYY-MM-DD形式で入力してください。",
                        "danger",
                    )
        elif period == ReportPeriod.MONTH:
            year_str = request.args.get("year")
            month_str = request.args.get("month")
            if year_str and year_str.isdigit():
                form.target_year.data = int(year_str)
            if month_str and month_str.isdigit():
                form.target_month.data = int(month_str)
        elif period == ReportPeriod.YEAR:
            year_str = request.args.get("year")
            if year_str and year_str.isdigit():
                form.target_year.data = int(year_str)

    return render_template("report/index.html", form=form)


@bp.route("/show", methods=["GET"])
@login_required
def show_report() -> ResponseType:
    """レポート表示"""
    form = ReportFilterForm(request.args)
    export_form = ExportForm()

    period_str = request.args.get("period", ReportPeriod.DAY.value)
    period = (
        ReportPeriod(period_str)
        if period_str in [p.value for p in ReportPeriod]
        else ReportPeriod.DAY
    )

    user_id_str = request.args.get("user_id", "0")
    user_id = int(user_id_str) if user_id_str.isdigit() else 0

    # ユーザーフィルタ設定
    filter_user_id = user_id if user_id > 0 else None
    filtered_user = User.query.get(user_id) if user_id > 0 else None

    report_data: Optional[
        Union[List[DailyReportItem], List[MonthlyReportItem], List[YearlyReportItem]]
    ] = None
    activity_summary = None
    user_summary = None
    template_name = "report/show-day.html"

    # レポート種別ごとの処理
    if period == ReportPeriod.DAY:
        date_str = request.args.get("target_date")
        target_date = None

        try:
            if date_str:
                target_date = datetime.strptime(date_str, "%Y-%m-%d").date()
            else:
                target_date = date.today()

            form.target_date.data = target_date

            report_data = ReportData.get_daily_report(target_date, filter_user_id)

            # アクティビティ別集計
            start_date = datetime.combine(target_date, datetime.min.time())
            end_date = datetime.combine(target_date, datetime.max.time())
            activity_summary = ReportData.get_activity_summary(
                start_date, end_date, filter_user_id
            )

            # ユーザー別集計（全ユーザーの場合のみ）
            if filter_user_id is None:
                user_summary = ReportData.get_user_summary(start_date, end_date)

            template_name = "report/show-day.html"
        except ValueError:
            flash("日付の形式が正しくありません。", "danger")
            return redirect(url_for("report.index"))

    elif period == ReportPeriod.MONTH:
        year_str = request.args.get("target_year")
        month_str = request.args.get("target_month")

        try:
            year = (
                int(year_str)
                if year_str and year_str.isdigit()
                else datetime.now().year
            )
            month = (
                int(month_str)
                if month_str and month_str.isdigit()
                else datetime.now().month
            )

            if month < 1 or month > 12:
                raise ValueError("月は1から12の間で指定してください")

            form.target_year.data = year
            form.target_month.data = month

            report_data = ReportData.get_monthly_report(year, month, filter_user_id)

            # アクティビティ別集計
            start_date = datetime(year, month, 1)
            if month == 12:
                end_date = datetime(year + 1, 1, 1, 0, 0, 0, 0) - datetime.resolution
            else:
                end_date = (
                    datetime(year, month + 1, 1, 0, 0, 0, 0) - datetime.resolution
                )

            activity_summary = ReportData.get_activity_summary(
                start_date, end_date, filter_user_id
            )

            # ユーザー別集計（全ユーザーの場合のみ）
            if filter_user_id is None:
                user_summary = ReportData.get_user_summary(start_date, end_date)

            template_name = "report/show-month.html"
        except ValueError as e:
            flash(f"入力エラー: {str(e)}", "danger")
            return redirect(url_for("report.index"))

    elif period == ReportPeriod.YEAR:
        year_str = request.args.get("target_year")

        try:
            year = (
                int(year_str)
                if year_str and year_str.isdigit()
                else datetime.now().year
            )
            form.target_year.data = year

            report_data = ReportData.get_yearly_report(year, filter_user_id)

            # アクティビティ別集計
            start_date = datetime(year, 1, 1)
            end_date = datetime(year, 12, 31, 23, 59, 59)

            activity_summary = ReportData.get_activity_summary(
                start_date, end_date, filter_user_id
            )

            # ユーザー別集計（全ユーザーの場合のみ）
            if filter_user_id is None:
                user_summary = ReportData.get_user_summary(start_date, end_date)

            template_name = "report/show-year.html"
        except ValueError as e:
            flash(f"入力エラー: {str(e)}", "danger")
            return redirect(url_for("report.index"))

    # レポートデータが空の場合の処理
    if not report_data:
        flash("指定された期間にデータがありません", "info")

    return render_template(
        template_name,
        form=form,
        export_form=export_form,
        report_data=report_data,
        activity_summary=activity_summary,
        user_summary=user_summary,
        period=period,
        filtered_user=filtered_user,
    )


@bp.route("/export", methods=["POST"])
@login_required
def export_report() -> ResponseType:
    """レポートのエクスポート"""
    form = ExportForm()

    if not form.validate_on_submit():
        flash("エクスポート形式を指定してください", "danger")
        return redirect(url_for("report.index"))

    export_format = form.format.data

    # リクエストパラメータの取得
    period_str = request.form.get("period", ReportPeriod.DAY.value)
    period = (
        ReportPeriod(period_str)
        if period_str in [p.value for p in ReportPeriod]
        else ReportPeriod.DAY
    )

    user_id_str = request.form.get("user_id", "0")
    user_id = int(user_id_str) if user_id_str.isdigit() else 0
    filter_user_id = user_id if user_id > 0 else None

    daily_report_data: List[DailyReportItem] = []
    monthly_report_data: List[MonthlyReportItem] = []
    yearly_report_data: List[YearlyReportItem] = []
    file_name = "report"

    # レポート種別ごとの処理

    if period == ReportPeriod.DAY:
        date_str = request.form.get("target_date")
        try:
            target_date = (
                datetime.strptime(date_str, "%Y-%m-%d").date()
                if date_str
                else date.today()
            )
            daily_report_data = ReportData.get_daily_report(target_date, filter_user_id)
            file_name = f"daily-report-{target_date.isoformat()}"
        except ValueError:
            flash("日付の形式が正しくありません。", "danger")
            return redirect(url_for("report.index"))

    elif period == ReportPeriod.MONTH:
        year_str = request.form.get("target_year")
        month_str = request.form.get("target_month")
        try:
            year = (
                int(year_str)
                if year_str and year_str.isdigit()
                else datetime.now().year
            )
            month = (
                int(month_str)
                if month_str and month_str.isdigit()
                else datetime.now().month
            )
            monthly_report_data = ReportData.get_monthly_report(
                year, month, filter_user_id
            )
            file_name = f"monthly-report-{year}-{month:02d}"
        except ValueError:
            flash("年月の形式が正しくありません。", "danger")
            return redirect(url_for("report.index"))

    elif period == ReportPeriod.YEAR:
        year_str = request.form.get("target_year")
        try:
            year = (
                int(year_str)
                if year_str and year_str.isdigit()
                else datetime.now().year
            )
            yearly_report_data = ReportData.get_yearly_report(year, filter_user_id)
            file_name = f"yearly-report-{year}"
        except ValueError:
            flash("年の形式が正しくありません。", "danger")
            return redirect(url_for("report.index"))

    # レポートデータのエクスポート
    if not (daily_report_data or monthly_report_data or yearly_report_data):
        flash("エクスポートするデータがありません", "warning")
        return redirect(url_for("report.index"))

    if export_format == "csv":
        output = StringIO()
        writer = csv.writer(output)

        # ヘッダー行の作成
        if period == ReportPeriod.DAY and daily_report_data:
            writer.writerow(["日付", "ユーザー", "作業時間", "作業種別", "作業内容"])
            for daily_item in daily_report_data:  # type: DailyReportItem
                # DailyReportItem型のアクセス
                item_date = daily_item["date"] if "date" in daily_item else ""
                user_name = daily_item["user_name"] if "user_name" in daily_item else ""
                hours = daily_item["hours"] if "hours" in daily_item else 0.0
                activity_label = (
                    daily_item["activity_label"]
                    if "activity_label" in daily_item
                    else ""
                )
                writer.writerow(
                    [
                        item_date,
                        user_name,
                        hours,
                        activity_label,
                        "",  # コメントは含まれていないため空欄
                    ]
                )
        elif period == ReportPeriod.MONTH and monthly_report_data:
            writer.writerow(["日付", "ユーザー", "作業時間"])
            for monthly_item in monthly_report_data:  # type: MonthlyReportItem
                # MonthlyReportItem型のアクセス
                date_str = monthly_item["date"] if "date" in monthly_item else ""
                user_name = (
                    monthly_item["user_name"] if "user_name" in monthly_item else ""
                )
                hours = monthly_item["hours"] if "hours" in monthly_item else 0.0
                writer.writerow([date_str, user_name, hours])
        elif period == ReportPeriod.YEAR and yearly_report_data:
            writer.writerow(["月", "ユーザー", "作業時間"])
            for yearly_item in yearly_report_data:  # type: YearlyReportItem
                # YearlyReportItem型のアクセス
                month_name = (
                    yearly_item["month_name"] if "month_name" in yearly_item else ""
                )
                user_name = (
                    yearly_item["user_name"] if "user_name" in yearly_item else ""
                )
                hours = yearly_item["hours"] if "hours" in yearly_item else 0.0
                writer.writerow([month_name, user_name, hours])

        output.seek(0)

        return Response(
            output.getvalue(),
            mimetype="text/csv",
            headers={"Content-Disposition": f"attachment;filename={file_name}.csv"},
        )

    flash("サポートされていないエクスポート形式です", "danger")
    return redirect(url_for("report.index"))
