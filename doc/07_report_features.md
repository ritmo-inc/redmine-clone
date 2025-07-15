# Day 7: レポート機能の実装

## 今日のゴール

タスク管理システムに包括的なレポート機能を追加し、日別・月別・年別の作業時間分析と CSV エクスポート機能を実装します。

## なぜこれを学ぶのか？

レポート機能は、プロジェクト管理において非常に重要な機能です。作業時間の可視化により、プロジェクトの進捗状況を把握し、リソース配分の最適化を行うことができます。今日の実装で学習する内容：

- 複雑な SQL クエリの作成と最適化
- Chart.js を使ったデータ可視化
- CSV エクスポート機能の実装
- 日付処理とデータ集計の技術

## 実装内容

### 1. レポート用の Blueprint 作成

```python
# app/routes/report.py
"""レポート機能のルート定義"""

from datetime import datetime, timedelta, date
from typing import Any, Dict, List, Optional
import csv
import io

from flask import (
    Blueprint,
    Response,
    render_template,
    request,
)
from flask_login import login_required
from sqlalchemy import func
from sqlalchemy.orm import joinedload

from app.models.timelog import TimeLog

# Blueprintを作成
report_bp = Blueprint("report", __name__, url_prefix="/report")


@report_bp.route("/")
@login_required
def index() -> str:
    """レポート機能のトップページ"""
    return render_template("report/index.html")
```

### 2. 日別レポート機能

```python
@report_bp.route("/daily")
@login_required
def daily_report() -> str:
    """日別レポート表示"""

    # 日付パラメータを取得（デフォルトは今日）
    date_str = request.args.get("date", datetime.now().strftime("%Y-%m-%d"))

    try:
        target_date = datetime.strptime(date_str, "%Y-%m-%d").date()
    except ValueError:
        target_date = datetime.now().date()

    # 該当日の作業ログを取得
    time_logs = (
        TimeLog.query.filter(func.date(TimeLog.started_at) == target_date)
        .options(joinedload(TimeLog.task).joinedload("project"), joinedload(TimeLog.user))
        .order_by(TimeLog.started_at)
        .all()
    )

    # 統計情報を計算
    total_hours = sum(log.hours for log in time_logs)
    project_stats = _calculate_project_stats(time_logs)
    user_stats = _calculate_user_stats(time_logs)

    return render_template(
        "report/daily.html",
        date=target_date,
        time_logs=time_logs,
        total_hours=total_hours,
        project_stats=project_stats,
        user_stats=user_stats,
    )
```

### 3. 月別・年別レポート機能

```python
@report_bp.route("/monthly")
@report_bp.route("/monthly/<int:year>/<int:month>")
@login_required
def monthly_report(year: Optional[int] = None, month: Optional[int] = None) -> str:
    """月次レポート表示"""

    # 年月パラメータを取得（デフォルトは今月）
    if year is None or month is None:
        now = datetime.now()
        year = now.year
        month = now.month

    # 月の開始日と終了日を計算
    start_date = date(year, month, 1)
    if month == 12:
        end_date = date(year + 1, 1, 1) - timedelta(days=1)
    else:
        end_date = date(year, month + 1, 1) - timedelta(days=1)

    # 該当月の作業ログを取得と統計計算
    time_logs = (
        TimeLog.query.filter(func.date(TimeLog.started_at) >= start_date)
        .filter(func.date(TimeLog.started_at) <= end_date)
        .options(joinedload(TimeLog.task).joinedload("project"), joinedload(TimeLog.user))
        .order_by(TimeLog.started_at)
        .all()
    )

    total_hours = sum(log.hours for log in time_logs)
    daily_stats = _calculate_daily_stats(time_logs, start_date, end_date)

    return render_template("report/monthly.html", ...)
```

### 4. CSV エクスポート機能

```python
@report_bp.route("/csv")
@login_required
def export_csv() -> Response:
    """CSVエクスポート"""

    # 日付範囲を取得
    start_date_str = request.args.get("start_date", "")
    end_date_str = request.args.get("end_date", "")

    # 作業ログを取得
    time_logs = (
        TimeLog.query.filter(func.date(TimeLog.started_at) >= start_date)
        .filter(func.date(TimeLog.started_at) <= end_date)
        .options(joinedload(TimeLog.task).joinedload("project"), joinedload(TimeLog.user))
        .order_by(TimeLog.started_at)
        .all()
    )

    # CSVデータを作成
    output = io.StringIO()
    writer = csv.writer(output)

    # ヘッダー行
    writer.writerow([
        "日付", "開始時刻", "作業時間", "ユーザー",
        "プロジェクト", "タスク", "活動種別", "コメント"
    ])

    # データ行
    for log in time_logs:
        writer.writerow([
            log.started_at.strftime("%Y-%m-%d"),
            log.started_at.strftime("%H:%M"),
            f"{log.hours:.2f}",
            log.user.username,
            log.task.project.title if log.task and log.task.project else "",
            log.task.title if log.task else "",
            log.activity_label,
            log.comment or ""
        ])

    # レスポンスを作成
    output.seek(0)
    filename = f"timelog_{start_date_str}_{end_date_str}.csv"

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )
```

### 5. 統計計算のヘルパー関数

```python
def _calculate_project_stats(time_logs: List[TimeLog]) -> Dict[str, Any]:
    """プロジェクト別統計を計算"""
    stats: Dict[str, Dict[str, Any]] = {}

    for log in time_logs:
        project_name = log.task.project.title if log.task and log.task.project else "プロジェクト未設定"

        if project_name not in stats:
            stats[project_name] = {
                "total_hours": 0.0,
                "task_count": 0,
                "logs": []
            }

        stats[project_name]["total_hours"] += log.hours
        stats[project_name]["logs"].append(log)

    # タスク数を計算
    for project_name, project_data in stats.items():
        task_ids = set()
        for log in project_data["logs"]:
            if log.task:
                task_ids.add(log.task.id)
        project_data["task_count"] = len(task_ids)

    return stats
```

### 6. HTML テンプレートの作成

レポート用のテンプレートを作成：

- `app/templates/report/index.html` - レポート選択画面
- `app/templates/report/daily.html` - 日別レポート
- `app/templates/report/monthly.html` - 月別レポート（Chart.js 使用）
- `app/templates/report/yearly.html` - 年別レポート（Chart.js 使用）

### 7. Chart.js によるデータ可視化

```html
<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
<script>
  // 日別グラフの描画
  document.addEventListener('DOMContentLoaded', function() {
      const ctx = document.getElementById('dailyChart').getContext('2d');

      const dailyData = [
          {% for day_data in daily_stats %}
          {{ day_data.total_hours }}{% if not loop.last %},{% endif %}
          {% endfor %}
      ];

      new Chart(ctx, {
          type: 'line',
          data: {
              labels: dayLabels,
              datasets: [{
                  label: '作業時間 (時間)',
                  data: dailyData,
                  borderColor: 'rgba(75, 192, 192, 1)',
                  backgroundColor: 'rgba(75, 192, 192, 0.2)',
                  borderWidth: 2,
                  fill: true
              }]
          },
          options: {
              responsive: true,
              scales: {
                  y: {
                      beginAtZero: true,
                      title: {
                          display: true,
                          text: '作業時間 (時間)'
                      }
                  }
              }
          }
      });
  });
</script>
```

## ポイント解説

### 1. SQL クエリの最適化

`joinedload`を使用することで、N+1 問題を回避し、関連データを効率的に取得します。これは、**図書館で一度に複数の本を借りる**ようなもので、何度も往復する手間を省くことができます。

### 2. 日付処理のベストプラクティス

Python の`datetime`モジュールを使って、月の開始日・終了日を正確に計算します。うるう年や月末日の違いも自動的に処理されます。

### 3. CSV エクスポートの実装

`io.StringIO`を使ってメモリ上で CSV を生成し、`Response`オブジェクトでダウンロード可能にします。これにより、一時ファイルを作成せずに済みます。

## 今日の成果

`task run`でサーバーを起動し、ブラウザで以下を確認してください：

1. http://127.0.0.1:5001/report - レポート選択画面
2. 日別レポートで作業時間の表示
3. 月別レポートでのグラフ表示
4. CSV エクスポート機能の動作

## まとめ

- レポート機能により作業時間の可視化を実現
- Chart.js を使ったインタラクティブなグラフ表示を実装
- CSV エクスポートで外部ツールとの連携を可能に
- SQL クエリの最適化でパフォーマンスを向上

## 更新履歴

- Day 7: 初版作成 - レポート機能の完全実装
