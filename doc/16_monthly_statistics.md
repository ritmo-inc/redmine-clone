# Day 16: 📈 「今月の成果は？」月次集計機能

---

## 今日のゴール

月ごとのタスク完了数と作業時間を集計・表示する機能を完成させ、「成長が実感できる」レポートシステムを作る

---

## なぜこれを学ぶのか？

「先月より頑張った！」「今月は完了タスクが増えた！」という成長実感は、継続のモチベーションの源です。数値で自分の頑張りを振り返ることで、達成感と自信を得られます。

**例え話**: 家計簿で月の支出を確認するように、自分の作業成果を月単位で振り返り、「今月はこんなに頑張った」「来月はもっと頑張ろう」という計画が立てられます。

---

## 実装内容

### 1. 月次レポートモデルの作成

```python
# app/models/monthly_report.py
"""
Day 16: 月次レポート機能

【初心者向け解説】
月ごとの作業成果をまとめるレポート機能を定義します。

MonthlyReport = ユーザーの1ヶ月間の作業成果サマリー
例：2024年1月に10タスク完了、作業時間合計40時間
"""

from datetime import datetime, date
from sqlalchemy import Integer, String, Float, Date, ForeignKey, func
from sqlalchemy.orm import mapped_column, relationship

from app import db
from app.models.task import Task
from app.models.work_log import WorkLog


class MonthlyReport:
    """
    月次レポートデータ（データベーステーブルではなく、計算結果を格納するクラス）
    """

    def __init__(self, year, month, user_id):
        self.year = year
        self.month = month
        self.user_id = user_id
        self.month_name = self._get_month_name()

        # データを計算・取得
        self._calculate_stats()

    def _get_month_name(self):
        """月名を日本語で取得"""
        month_names = [
            '', '1月', '2月', '3月', '4月', '5月', '6月',
            '7月', '8月', '9月', '10月', '11月', '12月'
        ]
        return month_names[self.month]

    def _calculate_stats(self):
        """月次統計を計算"""
        # 対象月の開始日と終了日
        month_start = date(self.year, self.month, 1)
        if self.month == 12:
            month_end = date(self.year + 1, 1, 1)
        else:
            month_end = date(self.year, self.month + 1, 1)

        # 完了タスク数
        self.completed_tasks = Task.query.filter(
            Task.assigned_to == self.user_id,
            Task.status == 'done',
            Task.completed_at >= month_start,
            Task.completed_at < month_end
        ).count()

        # 作成タスク数
        self.created_tasks = Task.query.filter(
            Task.created_by == self.user_id,
            func.date(Task.created_at) >= month_start,
            func.date(Task.created_at) < month_end
        ).count()

        # 作業時間合計
        work_hours_result = db.session.query(func.sum(WorkLog.hours)).filter(
            WorkLog.user_id == self.user_id,
            func.date(WorkLog.work_date) >= month_start,
            func.date(WorkLog.work_date) < month_end
        ).scalar()
        self.total_work_hours = work_hours_result or 0.0

        # 作業日数
        work_days_result = db.session.query(func.count(func.distinct(func.date(WorkLog.work_date)))).filter(
            WorkLog.user_id == self.user_id,
            func.date(WorkLog.work_date) >= month_start,
            func.date(WorkLog.work_date) < month_end
        ).scalar()
        self.work_days = work_days_result or 0

        # 平均作業時間/日
        self.avg_hours_per_day = self.total_work_hours / self.work_days if self.work_days > 0 else 0.0

        # プロジェクト別統計
        self.project_stats = self._get_project_stats(month_start, month_end)

        # 週別統計
        self.weekly_stats = self._get_weekly_stats(month_start, month_end)

    def _get_project_stats(self, month_start, month_end):
        """プロジェクト別統計を取得"""
        from app.models.project import Project

        stats = db.session.query(
            Project.name,
            func.count(Task.id).label('completed_count'),
            func.sum(WorkLog.hours).label('work_hours')
        ).outerjoin(Task, Task.project_id == Project.id)\
         .outerjoin(WorkLog, WorkLog.task_id == Task.id)\
         .filter(
             Task.assigned_to == self.user_id,
             Task.status == 'done',
             Task.completed_at >= month_start,
             Task.completed_at < month_end
         ).group_by(Project.id, Project.name).all()

        return [
            {
                'project_name': stat.name,
                'completed_count': stat.completed_count,
                'work_hours': stat.work_hours or 0.0
            }
            for stat in stats
        ]

    def _get_weekly_stats(self, month_start, month_end):
        """週別統計を取得"""
        from datetime import timedelta

        weekly_stats = []
        current_date = month_start
        week_num = 1

        while current_date < month_end:
            week_end = min(current_date + timedelta(days=6), month_end - timedelta(days=1))

            # その週の完了タスク数
            week_completed = Task.query.filter(
                Task.assigned_to == self.user_id,
                Task.status == 'done',
                func.date(Task.completed_at) >= current_date,
                func.date(Task.completed_at) <= week_end
            ).count()

            # その週の作業時間
            week_hours = db.session.query(func.sum(WorkLog.hours)).filter(
                WorkLog.user_id == self.user_id,
                func.date(WorkLog.work_date) >= current_date,
                func.date(WorkLog.work_date) <= week_end
            ).scalar() or 0.0

            weekly_stats.append({
                'week_num': week_num,
                'week_range': f"{current_date.strftime('%m/%d')}-{week_end.strftime('%m/%d')}",
                'completed_tasks': week_completed,
                'work_hours': week_hours
            })

            current_date = week_end + timedelta(days=1)
            week_num += 1

        return weekly_stats

    @property
    def formatted_total_hours(self):
        """総作業時間を見やすい形式で表示"""
        if self.total_work_hours >= 1:
            return f"{self.total_work_hours:.1f}時間"
        else:
            return f"{int(self.total_work_hours * 60)}分"

    @property
    def formatted_avg_hours(self):
        """平均作業時間を見やすい形式で表示"""
        if self.avg_hours_per_day >= 1:
            return f"{self.avg_hours_per_day:.1f}時間/日"
        else:
            return f"{int(self.avg_hours_per_day * 60)}分/日"

    @property
    def productivity_score(self):
        """生産性スコア（独自指標）"""
        # 完了タスク数 + 作業時間/10 の単純な指標
        return self.completed_tasks + (self.total_work_hours / 10)

    @property
    def achievement_level(self):
        """達成レベルの判定"""
        if self.completed_tasks >= 20:
            return {'level': 'エクセレント', 'icon': '🏆', 'color': 'text-warning'}
        elif self.completed_tasks >= 15:
            return {'level': 'グレート', 'icon': '🌟', 'color': 'text-success'}
        elif self.completed_tasks >= 10:
            return {'level': 'グッド', 'icon': '👍', 'color': 'text-primary'}
        elif self.completed_tasks >= 5:
            return {'level': 'スタート', 'icon': '🌱', 'color': 'text-info'}
        else:
            return {'level': 'ファイト', 'icon': '💪', 'color': 'text-secondary'}
```

### 2. 月次レポートルートの実装

```python
# app/routes/monthly_report.py
"""
Day 16: 月次レポート機能のルート

【初心者向け解説】
月次成果レポートの表示に関するURL（ルート）を定義します。
"""

from datetime import datetime, date
from flask import Blueprint, render_template, request, redirect, url_for
from flask_login import login_required, current_user

from app.models.monthly_report import MonthlyReport

monthly_report_bp = Blueprint('monthly_report', __name__, url_prefix='/reports/monthly')


@monthly_report_bp.route('/')
@login_required
def index():
    """
    月次レポート一覧ページ

    過去の月次レポートを一覧表示
    """
    # デフォルトは今月
    current_date = datetime.now()
    year = request.args.get('year', current_date.year, type=int)
    month = request.args.get('month', current_date.month, type=int)

    # 指定された月のレポートを生成
    report = MonthlyReport(year, month, current_user.id)

    # 前月・次月の計算
    if month == 1:
        prev_year, prev_month = year - 1, 12
    else:
        prev_year, prev_month = year, month - 1

    if month == 12:
        next_year, next_month = year + 1, 1
    else:
        next_year, next_month = year, month + 1

    # 今月より未来の月は表示しない
    today = datetime.now()
    can_show_next = not (next_year > today.year or
                        (next_year == today.year and next_month > today.month))

    return render_template(
        'monthly_report/index.html',
        report=report,
        current_year=year,
        current_month=month,
        prev_year=prev_year,
        prev_month=prev_month,
        next_year=next_year,
        next_month=next_month,
        can_show_next=can_show_next
    )


@monthly_report_bp.route('/comparison')
@login_required
def comparison():
    """
    月次比較レポートページ

    複数月の成果を比較表示
    """
    current_date = datetime.now()

    # 過去6ヶ月のレポートを生成
    reports = []
    for i in range(6):
        if current_date.month - i <= 0:
            target_year = current_date.year - 1
            target_month = 12 + (current_date.month - i)
        else:
            target_year = current_date.year
            target_month = current_date.month - i

        report = MonthlyReport(target_year, target_month, current_user.id)
        reports.append(report)

    return render_template(
        'monthly_report/comparison.html',
        reports=reports
    )


@monthly_report_bp.route('/annual/<int:year>')
@login_required
def annual(year):
    """
    年次レポートページ

    1年間の月次データをまとめて表示
    """
    annual_reports = []

    for month in range(1, 13):
        # 未来の月は表示しない
        current_date = datetime.now()
        if year > current_date.year or (year == current_date.year and month > current_date.month):
            break

        report = MonthlyReport(year, month, current_user.id)
        annual_reports.append(report)

    # 年間合計の計算
    total_completed = sum(r.completed_tasks for r in annual_reports)
    total_created = sum(r.created_tasks for r in annual_reports)
    total_hours = sum(r.total_work_hours for r in annual_reports)
    total_work_days = sum(r.work_days for r in annual_reports)

    annual_summary = {
        'year': year,
        'total_completed': total_completed,
        'total_created': total_created,
        'total_hours': total_hours,
        'total_work_days': total_work_days,
        'avg_completed_per_month': total_completed / len(annual_reports) if annual_reports else 0,
        'avg_hours_per_month': total_hours / len(annual_reports) if annual_reports else 0
    }

    return render_template(
        'monthly_report/annual.html',
        annual_reports=annual_reports,
        annual_summary=annual_summary,
        year=year
    )
```

### 3. 月次レポートテンプレートの作成

```html
<!-- app/templates/monthly_report/index.html -->
{% extends "base.html" %} {% block title %}📈 {{ report.year }}年{{
report.month_name }}の成果レポート{% endblock %} {% block content %}
<div class="container">
  <!-- ヘッダー部分 -->
  <div class="d-flex justify-content-between align-items-center mb-4">
    <h1>📈 月次成果レポート</h1>
    <div class="btn-group">
      <a
        href="{{ url_for('monthly_report.comparison') }}"
        class="btn btn-outline-info"
      >
        📊 月次比較
      </a>
      <a
        href="{{ url_for('monthly_report.annual', year=current_year) }}"
        class="btn btn-outline-success"
      >
        📅 年次レポート
      </a>
    </div>
  </div>

  <!-- 月選択ナビゲーション -->
  <div class="card mb-4">
    <div class="card-body">
      <div class="d-flex justify-content-between align-items-center">
        <a
          href="{{ url_for('monthly_report.index', year=prev_year, month=prev_month) }}"
          class="btn btn-outline-secondary"
        >
          ← {{ prev_year }}年{{ prev_month }}月
        </a>

        <h3 class="mb-0">{{ report.year }}年 {{ report.month_name }}</h3>

        {% if can_show_next %}
        <a
          href="{{ url_for('monthly_report.index', year=next_year, month=next_month) }}"
          class="btn btn-outline-secondary"
        >
          {{ next_year }}年{{ next_month }}月 →
        </a>
        {% else %}
        <span class="btn btn-outline-secondary disabled">最新月</span>
        {% endif %}
      </div>
    </div>
  </div>

  <!-- 達成レベルとサマリー -->
  <div class="row mb-4">
    <div class="col-12">
      <div class="card bg-light">
        <div class="card-body text-center">
          <div class="{{ report.achievement_level.color }} mb-3">
            <span style="font-size: 3rem;"
              >{{ report.achievement_level.icon }}</span
            >
          </div>
          <h3 class="{{ report.achievement_level.color }}">
            {{ report.achievement_level.level }}
          </h3>
          <p class="text-muted">
            生産性スコア: {{ "%.1f"|format(report.productivity_score) }}ポイント
          </p>
        </div>
      </div>
    </div>
  </div>

  <!-- 主要統計 -->
  <div class="row mb-4">
    <div class="col-lg-3 col-md-6 mb-3">
      <div class="card text-center border-success">
        <div class="card-body">
          <div class="text-success mb-2">
            <i class="fas fa-check-circle fa-2x"></i>
          </div>
          <h5 class="card-title">完了タスク</h5>
          <div class="display-6 text-success">{{ report.completed_tasks }}</div>
          <small class="text-muted">個</small>
        </div>
      </div>
    </div>

    <div class="col-lg-3 col-md-6 mb-3">
      <div class="card text-center border-primary">
        <div class="card-body">
          <div class="text-primary mb-2">
            <i class="fas fa-plus-circle fa-2x"></i>
          </div>
          <h5 class="card-title">作成タスク</h5>
          <div class="display-6 text-primary">{{ report.created_tasks }}</div>
          <small class="text-muted">個</small>
        </div>
      </div>
    </div>

    <div class="col-lg-3 col-md-6 mb-3">
      <div class="card text-center border-warning">
        <div class="card-body">
          <div class="text-warning mb-2">
            <i class="fas fa-clock fa-2x"></i>
          </div>
          <h5 class="card-title">作業時間</h5>
          <div class="display-6 text-warning">
            {{ "%.1f"|format(report.total_work_hours) }}
          </div>
          <small class="text-muted">時間</small>
        </div>
      </div>
    </div>

    <div class="col-lg-3 col-md-6 mb-3">
      <div class="card text-center border-info">
        <div class="card-body">
          <div class="text-info mb-2">
            <i class="fas fa-calendar-day fa-2x"></i>
          </div>
          <h5 class="card-title">作業日数</h5>
          <div class="display-6 text-info">{{ report.work_days }}</div>
          <small class="text-muted">日</small>
        </div>
      </div>
    </div>
  </div>

  <!-- 詳細統計 -->
  <div class="row">
    <!-- 週別統計 -->
    <div class="col-lg-6 mb-4">
      <div class="card">
        <div class="card-header">
          <h5 class="mb-0">📅 週別成果</h5>
        </div>
        <div class="card-body">
          {% if report.weekly_stats %}
          <div class="table-responsive">
            <table class="table table-sm">
              <thead>
                <tr>
                  <th>週</th>
                  <th>期間</th>
                  <th>完了</th>
                  <th>作業時間</th>
                </tr>
              </thead>
              <tbody>
                {% for week in report.weekly_stats %}
                <tr>
                  <td>第{{ week.week_num }}週</td>
                  <td>{{ week.week_range }}</td>
                  <td>{{ week.completed_tasks }}個</td>
                  <td>{{ "%.1f"|format(week.work_hours) }}h</td>
                </tr>
                {% endfor %}
              </tbody>
            </table>
          </div>
          {% else %}
          <div class="text-center text-muted py-3">
            <p>この月はまだ作業記録がありません</p>
          </div>
          {% endif %}
        </div>
      </div>
    </div>

    <!-- プロジェクト別統計 -->
    <div class="col-lg-6 mb-4">
      <div class="card">
        <div class="card-header">
          <h5 class="mb-0">📊 プロジェクト別成果</h5>
        </div>
        <div class="card-body">
          {% if report.project_stats %}
          <div class="table-responsive">
            <table class="table table-sm">
              <thead>
                <tr>
                  <th>プロジェクト</th>
                  <th>完了</th>
                  <th>作業時間</th>
                </tr>
              </thead>
              <tbody>
                {% for project in report.project_stats %}
                <tr>
                  <td>{{ project.project_name }}</td>
                  <td>{{ project.completed_count }}個</td>
                  <td>{{ "%.1f"|format(project.work_hours) }}h</td>
                </tr>
                {% endfor %}
              </tbody>
            </table>
          </div>
          {% else %}
          <div class="text-center text-muted py-3">
            <p>プロジェクト別データがありません</p>
          </div>
          {% endif %}
        </div>
      </div>
    </div>
  </div>

  <!-- 月次コメント -->
  {% if report.completed_tasks > 0 or report.total_work_hours > 0 %}
  <div class="card">
    <div class="card-header">
      <h5 class="mb-0">💬 {{ report.month_name }}の振り返り</h5>
    </div>
    <div class="card-body">
      <div class="row">
        <div class="col-md-6">
          <h6 class="text-success">🎉 よかった点</h6>
          <ul class="list-unstyled">
            {% if report.completed_tasks >= 10 %}
            <li>✅ {{ report.completed_tasks }}個のタスクを完了！</li>
            {% endif %} {% if report.work_days >= 15 %}
            <li>📅 {{ report.work_days }}日間コンスタントに作業</li>
            {% endif %} {% if report.total_work_hours >= 20 %}
            <li>⏰ {{ report.formatted_total_hours }}の集中した作業</li>
            {% endif %} {% if report.avg_hours_per_day >= 2 %}
            <li>💪 平均{{ report.formatted_avg_hours }}の安定したペース</li>
            {% endif %}
          </ul>
        </div>
        <div class="col-md-6">
          <h6 class="text-primary">🎯 来月の目標</h6>
          <ul class="list-unstyled">
            <li>📈 完了タスク数: {{ report.completed_tasks + 2 }}個以上</li>
            <li>
              ⏱️ 作業時間: {{ "%.0f"|format(report.total_work_hours * 1.1)
              }}時間以上
            </li>
            <li>🎨 新しい機能への挑戦</li>
            <li>📝 作業記録の充実</li>
          </ul>
        </div>
      </div>
    </div>
  </div>
  {% endif %}
</div>
{% endblock %}
```

---

## ポイント解説

### 1. 成長の可視化

**達成レベル判定**: 完了タスク数に応じてエクセレント、グレート、グッドなどのレベル表示。

**生産性スコア**: 独自の指標で総合的な頑張りを数値化。

### 2. 多角的な分析

**週別推移**: 月内での作業リズムを把握。

**プロジェクト別集計**: どのプロジェクトに注力しているかを分析。

### 3. モチベーション向上の工夫

**ポジティブなフィードバック**: 「よかった点」として成果を強調。

**具体的な来月目標**: 現在の成果を基にした現実的な目標設定。

---

## 動作確認

### 1. 月次レポートの表示

1. メニューから「月次レポート」をクリック
2. 現在月のレポートが正しく表示されることを確認
3. 前月・次月への移動が正常に動作することを確認

### 2. 統計データの確認

1. 複数のタスクを完了させる
2. 作業時間を記録する
3. レポートに正しく反映されることを確認

---

## 今日の成果

🎉 **成長実感システムが完成！**

**完成した機能**:

- 月次成果レポートの自動生成
- 達成レベル判定機能
- 週別・プロジェクト別分析
- 月次比較・年次レポート

**実用性**: ★★★★☆ - モチベーション維持に大きく貢献

**明日への期待**: Day 17 では見た目をさらに美しく改善して、使っていて楽しいアプリに仕上げます！

---

## まとめ

- 数値による成果の可視化で達成感を向上させた
- 多角的な分析により作業パターンの把握が可能になった
- ポジティブなフィードバック機能でモチベーション向上
- データ集計・分析の実装スキルを習得した

**Week 3 の進展**: 機能面での充実が進み、次は見た目の美しさとユーザー体験の向上に注力していきます！
