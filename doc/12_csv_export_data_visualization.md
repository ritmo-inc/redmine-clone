# Day 12: CSV エクスポート機能とデータ可視化

## 今日のゴール

タスク一覧の CSV エクスポート機能と作業時間の統計・可視化機能を実装し、ビジネス利用に必要なデータ分析とレポート機能を提供します。

## なぜこれを学ぶのか？

プロジェクト管理において、データの分析と可視化は意思決定に欠かせない要素です。タスクデータを Excel で分析したり、進捗状況をグラフで把握したりすることで、プロジェクトの健全性を客観的に評価できます。これは、**プロジェクトの健康診断書**のように、数値とグラフで現状を把握し、改善点を発見する仕組みです。

## 実装内容

### 1. CSV エクスポート機能の実装

タスク一覧を CSV 形式でダウンロードできる機能を追加します。

```python
# app/routes/task.py（追加部分）
import csv
import io
from flask import make_response

@task_bp.route('/export/csv')
@login_required
def export_csv() -> ResponseType:
    """タスク一覧をCSV形式でエクスポート"""
    try:
        # フィルタリング条件を取得
        filters = {
            'keyword': request.args.get('keyword', '').strip(),
            'project_id': int(request.args.get('project_id', 0)) or None,
            'status_id': int(request.args.get('status_id', 0)) or None,
            'user_id': int(request.args.get('user_id', 0)) or None,
            'priority_id': int(request.args.get('priority_id', 0)) or None,
        }

        # 権限に応じたクエリ作成
        if current_user.role.name == 'member':
            query = Task.query.filter_by(user_id=current_user.id)
        else:
            query = Task.query

        # フィルタリングとソートを適用
        query = apply_task_filters(query, filters)
        query = apply_task_sorting(query, sort_by, sort_order)

        # CSV出力用の文字列バッファを作成
        output = io.StringIO()
        writer = csv.writer(output)

        # CSVヘッダーを書き込み
        writer.writerow([
            'ID', 'タイトル', 'プロジェクト', '担当者', 'ステータス',
            '優先度', '期限日', '作業時間（分）', '作業時間（時:分）',
            '作成日', '更新日', '説明'
        ])

        # タスクデータを書き込み
        for task in tasks:
            writer.writerow([
                task.id,
                task.title,
                task.project.title if task.project else '',
                task.assignee.name if task.assignee else '未割当',
                task.status.label,
                task.priority.label,
                task.due_at.strftime('%Y-%m-%d') if task.due_at else '',
                int((task.time_spent or 0) * 60),  # 時間を分に変換
                format_time_minutes(int((task.time_spent or 0) * 60)),
                task.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                task.updated_at.strftime('%Y-%m-%d %H:%M:%S'),
                task.description or ''
            ])

        # レスポンスを作成
        output.seek(0)
        response = make_response(output.getvalue())
        response.headers['Content-Type'] = 'text/csv; charset=utf-8'
        response.headers['Content-Disposition'] = (
            f'attachment; filename=tasks_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
        )

        return response

    except Exception as e:
        current_app.logger.error(f"CSV export error: {e}")
        flash("CSVエクスポートでエラーが発生しました", "error")
        return redirect(url_for('task.list_tasks'))
```

### 2. 統計ページの実装

プロジェクトの進捗状況を視覚的に表示する統計ページを作成します。

```python
@task_bp.route('/statistics')
@login_required
def statistics() -> ResponseType:
    """タスク統計・可視化ページ"""
    try:
        # 基本統計を取得
        total_tasks = Task.query.count()
        completed_tasks = Task.query.filter_by(status=TaskStatus.DONE).count()
        in_progress_tasks = Task.query.filter_by(status=TaskStatus.IN_PROGRESS).count()
        pending_tasks = Task.query.filter_by(status=TaskStatus.TODO).count()

        # 期限超過タスク数
        overdue_tasks = Task.query.filter(
            Task.due_at < datetime.now()
        ).filter(
            Task.status != TaskStatus.DONE
        ).count()

        # プロジェクト別統計
        project_stats = (
            db.session.query(
                Project.title,
                db.func.count(Task.id).label('task_count'),
                db.func.sum(Task.time_spent).label('total_time')
            )
            .join(Task, Project.id == Task.project_id)
            .group_by(Project.id, Project.title)
            .order_by(db.func.count(Task.id).desc())
            .limit(10)
            .all()
        )

        return render_template(
            'task/statistics.html',
            total_tasks=total_tasks,
            completed_tasks=completed_tasks,
            in_progress_tasks=in_progress_tasks,
            pending_tasks=pending_tasks,
            overdue_tasks=overdue_tasks,
            project_stats=project_stats,
            user_stats=user_stats,
            monthly_stats=monthly_stats
        )

    except Exception as e:
        current_app.logger.error(f"Statistics error: {e}")
        flash("統計データの取得でエラーが発生しました", "error")
        return redirect(url_for('task.list_tasks'))
```

### 3. 統計ページのテンプレート作成

Chart.js を使用してインタラクティブなグラフを表示します。

```html
<!-- app/templates/task/statistics.html -->
{% extends "base.html" %} {% block title %}タスク統計{% endblock %} {% block
styles %}
<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
{% endblock %} {% block content %}
<div class="container mt-4">
  <!-- 概要統計カード -->
  <div class="row mb-4">
    <div class="col-md-3 mb-3">
      <div class="card text-white bg-primary">
        <div class="card-body">
          <h5 class="card-title">総タスク数</h5>
          <h2 class="mb-0">{{ total_tasks }}</h2>
        </div>
      </div>
    </div>
    <!-- 他の統計カード -->
  </div>

  <!-- チャートセクション -->
  <div class="row mb-4">
    <!-- ステータス別円グラフ -->
    <div class="col-md-6 mb-4">
      <div class="card">
        <div class="card-header">
          <h5 class="card-title mb-0">ステータス別タスク分布</h5>
        </div>
        <div class="card-body">
          <canvas id="statusChart" width="400" height="300"></canvas>
        </div>
      </div>
    </div>

    <!-- 月別推移グラフ -->
    <div class="col-md-6 mb-4">
      <div class="card">
        <div class="card-header">
          <h5 class="card-title mb-0">月別タスク数推移</h5>
        </div>
        <div class="card-body">
          <canvas id="monthlyChart" width="400" height="300"></canvas>
        </div>
      </div>
    </div>
  </div>
</div>

<script>
  document.addEventListener('DOMContentLoaded', function() {
    // ステータス別円グラフ
    const statusCtx = document.getElementById('statusChart').getContext('2d');
    new Chart(statusCtx, {
      type: 'doughnut',
      data: {
        labels: ['完了済み', '進行中', '未着手', '期限超過'],
        datasets: [{
          data: [
            {{ completed_tasks }},
            {{ in_progress_tasks }},
            {{ pending_tasks }},
            {{ overdue_tasks }}
          ],
          backgroundColor: ['#28a745', '#ffc107', '#6c757d', '#dc3545']
        }]
      },
      options: {
        responsive: true,
        plugins: {
          legend: { position: 'bottom' }
        }
      }
    });
  });
</script>
{% endblock %}
```

### 4. タスク一覧へのボタン追加

CSV 出力と統計ページへのアクセスボタンを追加します。

```html
<!-- app/templates/task/list.html（ヘッダー部分） -->
<div class="d-flex justify-content-between align-items-center mb-4">
  <h1 class="h2">
    <i class="fas fa-tasks"></i>
    {% if is_my_tasks %}マイタスク{% else %}タスク一覧{% endif %}
  </h1>
  <div class="btn-group">
    <a href="{{ url_for('task.statistics') }}" class="btn btn-outline-info">
      <i class="fas fa-chart-bar"></i> 統計
    </a>
    <a
      href="{{ url_for('task.export_csv', **request.args) }}"
      class="btn btn-outline-success"
    >
      <i class="fas fa-download"></i> CSV出力
    </a>
    <a href="{{ url_for('task.new') }}" class="btn btn-primary">
      <i class="fas fa-plus-circle"></i> 新規タスク
    </a>
  </div>
</div>
```

## ポイント解説

### 1. CSV エクスポートの実装

Python の標準ライブラリ`csv`と`io.StringIO`を使用してメモリ上で CSV ファイルを生成します。これにより、一時ファイルを作成することなく効率的に CSV データを出力できます。

### 2. SQLAlchemy の集約関数

`db.func.count()`、`db.func.sum()`などの集約関数を使用して、データベースレベルで統計計算を行います。これにより、大量のデータでも効率的に統計を取得できます。

### 3. Chart.js によるデータ可視化

Chart.js はレスポンシブでインタラクティブなグラフを簡単に作成できる JavaScript ライブラリです。円グラフ（doughnut）、線グラフ（line）、棒グラフ（bar）など様々なチャートタイプが利用できます。

### 4. フィルタ条件の継承

CSV エクスポート時に`**request.args`を使用することで、現在適用されているフィルタ条件をそのまま維持してエクスポートできます。

## 今日の成果

CSV エクスポート機能とデータ可視化により、以下が実現できました：

1. **データ分析支援**: Excel などでのさらなるデータ分析が可能
2. **進捗の可視化**: グラフで直感的にプロジェクト状況を把握
3. **レポート機能**: 管理者向けの統計情報提供
4. **意思決定支援**: 客観的なデータに基づく判断材料の提供

### 動作確認手順

1. `task run`でサーバーを起動
2. タスク一覧画面（/tasks）にアクセス
3. 「CSV 出力」ボタンをクリックして CSV ファイルをダウンロード
4. 「統計」ボタンをクリックして統計ページを確認
5. グラフが正しく表示されることを確認
6. プロジェクト別・ユーザー別統計テーブルを確認

## まとめ

- CSV エクスポート機能でタスクデータの外部分析を可能に
- Chart.js を活用した直感的なデータ可視化を実現
- SQLAlchemy の集約関数で効率的な統計計算を実装
- ビジネス利用に必要なレポート機能を提供

## 更新履歴

- Day 12: 初版作成
