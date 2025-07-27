# Day 12: 📊 「頑張りを見える化！」基本統計機能

---

## 今日のゴール

今日の作業完了時には、**タスクの完了状況や作業量を数字とグラフで可視化**できるレポート機能が完成し、自分の頑張りが目に見えるようになります！

---

## なぜこれを学ぶのか？

統計機能は、まるで「成績表」のようなもので、自分の作業の成果や傾向を客観的に把握できる重要な機能です。

### 🎯 今日作るもの

- タスク完了統計（日別・週別・月別）
- プロジェクト別作業時間
- 完了率の推移グラフ
- 個人作業レポート

### 🚀 実用度：★★★★☆

「今月はこんなに頑張った！」「来月はもっと効率的に！」という振り返りができます！

---

## 実装内容

### 1. レポートページのテンプレート

```html
<!-- app/templates/report/index.html -->
{% extends "base.html" %} {% block title %}作業レポート{% endblock %} {% block
extra_css %}
<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
{% endblock %} {% block content %}
<div class="container mt-4">
  <div class="d-flex justify-content-between align-items-center mb-4">
    <h1>
      <i class="fas fa-chart-bar me-2"></i>
      作業レポート
    </h1>
    <div class="btn-group" role="group">
      <input
        type="radio"
        class="btn-check"
        name="period"
        id="period-week"
        checked
      />
      <label class="btn btn-outline-primary" for="period-week">週間</label>

      <input type="radio" class="btn-check" name="period" id="period-month" />
      <label class="btn btn-outline-primary" for="period-month">月間</label>

      <input type="radio" class="btn-check" name="period" id="period-year" />
      <label class="btn btn-outline-primary" for="period-year">年間</label>
    </div>
  </div>

  <!-- 統計サマリー -->
  <div class="row mb-4">
    <div class="col-md-3 mb-3">
      <div class="card text-center">
        <div class="card-body">
          <h2 class="text-primary">{{ summary.total_tasks }}</h2>
          <p class="mb-0">総タスク数</p>
        </div>
      </div>
    </div>
    <div class="col-md-3 mb-3">
      <div class="card text-center">
        <div class="card-body">
          <h2 class="text-success">{{ summary.completed_tasks }}</h2>
          <p class="mb-0">完了済み</p>
        </div>
      </div>
    </div>
    <div class="col-md-3 mb-3">
      <div class="card text-center">
        <div class="card-body">
          <h2 class="text-info">{{ summary.completion_rate }}%</h2>
          <p class="mb-0">完了率</p>
        </div>
      </div>
    </div>
    <div class="col-md-3 mb-3">
      <div class="card text-center">
        <div class="card-body">
          <h2 class="text-warning">{{ summary.active_projects }}</h2>
          <p class="mb-0">進行中プロジェクト</p>
        </div>
      </div>
    </div>
  </div>

  <!-- グラフエリア -->
  <div class="row mb-4">
    <!-- タスク完了推移 -->
    <div class="col-lg-8 mb-4">
      <div class="card">
        <div class="card-header">
          <h5 class="mb-0">
            <i class="fas fa-line-chart me-2"></i>
            タスク完了推移
          </h5>
        </div>
        <div class="card-body">
          <canvas id="completionChart" height="100"></canvas>
        </div>
      </div>
    </div>

    <!-- プロジェクト別統計 -->
    <div class="col-lg-4 mb-4">
      <div class="card">
        <div class="card-header">
          <h5 class="mb-0">
            <i class="fas fa-pie-chart me-2"></i>
            プロジェクト別分布
          </h5>
        </div>
        <div class="card-body">
          <canvas id="projectChart" height="200"></canvas>
        </div>
      </div>
    </div>
  </div>

  <!-- 詳細統計テーブル -->
  <div class="row">
    <div class="col-12">
      <div class="card">
        <div class="card-header">
          <h5 class="mb-0">
            <i class="fas fa-table me-2"></i>
            プロジェクト別詳細
          </h5>
        </div>
        <div class="card-body">
          <div class="table-responsive">
            <table class="table table-striped">
              <thead>
                <tr>
                  <th>プロジェクト</th>
                  <th>総タスク</th>
                  <th>完了</th>
                  <th>進行中</th>
                  <th>完了率</th>
                  <th>進捗</th>
                </tr>
              </thead>
              <tbody>
                {% for project_stat in project_stats %}
                <tr>
                  <td>
                    <a
                      href="{{ url_for('project.detail', project_id=project_stat.id) }}"
                      class="text-decoration-none"
                    >
                      {{ project_stat.title }}
                    </a>
                  </td>
                  <td>{{ project_stat.total_tasks }}</td>
                  <td class="text-success">
                    {{ project_stat.completed_tasks }}
                  </td>
                  <td class="text-warning">
                    {{ project_stat.in_progress_tasks }}
                  </td>
                  <td>{{ project_stat.completion_rate }}%</td>
                  <td>
                    <div class="progress" style="height: 20px;">
                      <div
                        class="progress-bar"
                        style="width: {{ project_stat.completion_rate }}%"
                        aria-valuenow="{{ project_stat.completion_rate }}"
                        aria-valuemin="0"
                        aria-valuemax="100"
                      >
                        {{ project_stat.completion_rate }}%
                      </div>
                    </div>
                  </td>
                </tr>
                {% endfor %}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  </div>
</div>

<script>
  // タスク完了推移グラフ
  const completionCtx = document.getElementById('completionChart').getContext('2d');
  new Chart(completionCtx, {
      type: 'line',
      data: {
          labels: {{ completion_chart_labels | tojsonfilter }},
          datasets: [{
              label: '完了タスク数',
              data: {{ completion_chart_data | tojsonfilter }},
              borderColor: 'rgb(75, 192, 192)',
              backgroundColor: 'rgba(75, 192, 192, 0.1)',
              tension: 0.1
          }]
      },
      options: {
          responsive: true,
          plugins: {
              legend: {
                  display: false
              }
          },
          scales: {
              y: {
                  beginAtZero: true,
                  ticks: {
                      stepSize: 1
                  }
              }
          }
      }
  });

  // プロジェクト別分布グラフ
  const projectCtx = document.getElementById('projectChart').getContext('2d');
  new Chart(projectCtx, {
      type: 'doughnut',
      data: {
          labels: {{ project_chart_labels | tojsonfilter }},
          datasets: [{
              data: {{ project_chart_data | tojsonfilter }},
              backgroundColor: [
                  '#FF6384',
                  '#36A2EB',
                  '#FFCE56',
                  '#4BC0C0',
                  '#9966FF',
                  '#FF9F40'
              ]
          }]
      },
      options: {
          responsive: true,
          plugins: {
              legend: {
                  position: 'bottom'
              }
          }
      }
  });
</script>
{% endblock %}
```

### 2. レポート機能のルート実装

```python
# app/routes/report.py の改良版

@report_bp.route("/")
@login_required
def index():
    """
    Day 12: 改良されたレポート機能
    ユーザーの作業統計を総合的に表示
    """
    # 基本統計の計算
    user_tasks = Task.query.filter_by(user_id=current_user.id)
    user_projects = Project.query.filter_by(created_by=current_user.id)

    summary = {
        'total_tasks': user_tasks.count(),
        'completed_tasks': user_tasks.filter_by(status='done').count(),
        'active_projects': user_projects.filter_by(status='active').count()
    }

    # 完了率の計算
    if summary['total_tasks'] > 0:
        summary['completion_rate'] = round(
            (summary['completed_tasks'] / summary['total_tasks']) * 100
        )
    else:
        summary['completion_rate'] = 0

    # プロジェクト別統計
    project_stats = []
    for project in user_projects.all():
        project_tasks = project.tasks
        total = len(project_tasks)
        completed = len([t for t in project_tasks if t.status == 'done'])
        in_progress = len([t for t in project_tasks if t.status == 'in_progress'])

        completion_rate = round((completed / total * 100)) if total > 0 else 0

        project_stats.append({
            'id': project.id,
            'title': project.title,
            'total_tasks': total,
            'completed_tasks': completed,
            'in_progress_tasks': in_progress,
            'completion_rate': completion_rate
        })

    # 完了推移データ（過去7日間）
    completion_chart_data = []
    completion_chart_labels = []

    for i in range(6, -1, -1):
        date = datetime.now() - timedelta(days=i)
        date_str = date.strftime('%m/%d')

        # その日に完了したタスク数を計算
        completed_on_date = user_tasks.filter(
            and_(
                Task.status == 'done',
                Task.updated_at >= date.replace(hour=0, minute=0, second=0),
                Task.updated_at < date.replace(hour=23, minute=59, second=59)
            )
        ).count()

        completion_chart_labels.append(date_str)
        completion_chart_data.append(completed_on_date)

    # プロジェクト別分布データ
    project_chart_labels = [p['title'] for p in project_stats if p['total_tasks'] > 0]
    project_chart_data = [p['total_tasks'] for p in project_stats if p['total_tasks'] > 0]

    return render_template(
        "report/index.html",
        summary=summary,
        project_stats=project_stats,
        completion_chart_labels=completion_chart_labels,
        completion_chart_data=completion_chart_data,
        project_chart_labels=project_chart_labels,
        project_chart_data=project_chart_data
    )

@report_bp.route("/api/task-completion")
@login_required
def api_task_completion():
    """
    API: タスク完了データをJSON形式で返す
    Ajax通信でグラフを動的更新する際に使用
    """
    period = request.args.get('period', 'week')  # week, month, year

    # 期間に応じてデータを計算
    if period == 'week':
        days = 7
    elif period == 'month':
        days = 30
    else:  # year
        days = 365

    completion_data = []
    labels = []

    for i in range(days - 1, -1, -1):
        date = datetime.now() - timedelta(days=i)

        # その日に完了したタスク数
        completed_count = Task.query.filter(
            and_(
                Task.user_id == current_user.id,
                Task.status == 'done',
                Task.updated_at >= date.replace(hour=0, minute=0, second=0),
                Task.updated_at < date.replace(hour=23, minute=59, second=59)
            )
        ).count()

        if period == 'week':
            label = date.strftime('%m/%d')
        elif period == 'month':
            label = date.strftime('%m/%d')
        else:
            label = date.strftime('%Y/%m')

        completion_data.append(completed_count)
        labels.append(label)

    return jsonify({
        'labels': labels,
        'data': completion_data
    })
```

### 3. テンプレートフィルターの追加

```python
# app/__init__.py にフィルター追加

@app.template_filter("tojsonfilter")
def tojson_filter(value):
    """
    テンプレート内でPythonオブジェクトをJSONに変換するフィルター
    Chart.jsでデータを渡す際に使用
    """
    import json
    return json.dumps(value)
```

---

## ポイント解説

### 1. 📊 Chart.js でデータ可視化

JavaScript ライブラリを使って美しいグラフを作成：

```javascript
// 折れ線グラフの作成
new Chart(ctx, {
    type: 'line',
    data: {
        labels: {{ completion_chart_labels | tojsonfilter }},
        datasets: [...]
    }
});
```

### 2. 📈 SQL での集計処理

効率的にデータベースから統計情報を取得：

```python
# 完了タスク数のカウント
completed_tasks = user_tasks.filter_by(status='done').count()

# 日付範囲での絞り込み
tasks_on_date = user_tasks.filter(
    and_(
        Task.updated_at >= start_date,
        Task.updated_at < end_date
    )
).count()
```

### 3. 🎨 Bootstrap の進捗バーとカード

統計情報を視覚的に美しく表示：

```html
<!-- 進捗バー -->
<div class="progress">
  <div class="progress-bar" style="width: {{ completion_rate }}%">
    {{ completion_rate }}%
  </div>
</div>

<!-- 統計カード -->
<div class="card text-center">
  <div class="card-body">
    <h2 class="text-primary">{{ total_tasks }}</h2>
    <p class="mb-0">総タスク数</p>
  </div>
</div>
```

---

## 今日の成果

開発サーバーを起動して確認してみましょう：

```bash
task run
```

ブラウザで `http://localhost:5000/report/` にアクセス

### ✅ 確認ポイント

1. **統計サマリー**：タスク数や完了率が数字で表示される
2. **完了推移グラフ**：過去 7 日間の完了タスク数がグラフで見える
3. **プロジェクト分布**：円グラフでプロジェクト別作業量が分かる
4. **詳細テーブル**：プロジェクトごとの進捗が一覧で確認できる
5. **レスポンシブ**：スマホでも見やすく表示される

---

## まとめ

- Chart.js でデータを美しく可視化
- SQLAlchemy で効率的な統計データ取得
- レスポンシブな統計ダッシュボード作成
- ユーザーのモチベーション向上に寄与する機能

明日は**コメント機能**で、タスクに詳細な情報やメモを追加できるようにします！
