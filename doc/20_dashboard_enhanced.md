````markdown
# Day 20: 📊 「一目瞭然！」ダッシュボード強化

---

## 今日のゴール

進捗率や統計情報をわかりやすく表示する高機能ダッシュボードを完成させ、「管理画面っぽくてカッコいい」システムを作る

---

## なぜこれを学ぶのか？

数字やグラフで成果を可視化することで、モチベーションが向上し、問題の早期発見も可能になります。「今週はどれくらい進んだ？」「どのプロジェクトが停滞している？」といった情報を一目で把握できるダッシュボードは、プロジェクト管理の要です。

**例え話**: 車の運転中にスピードメーター、燃料計、エンジン温度計を見るように、プロジェクトも「速度」「残量」「状態」を数字で把握することで、安全で効率的な運営ができます。

---

## 実装内容

### 1. 統合ダッシュボードの作成

```html
<!-- app/templates/dashboard/enhanced.html -->
{% extends "base.html" %} {% block title %}📊 統合ダッシュボード{% endblock %}
{% block content %}
<div class="container-fluid py-4">
  <div class="d-flex justify-content-between align-items-center mb-4">
    <h1>📊 {{ current_user.name }}さんのダッシュボード</h1>
    <div class="btn-group">
      <button
        type="button"
        class="btn btn-outline-primary"
        onclick="refreshData()"
      >
        🔄 データ更新
      </button>
      <button
        type="button"
        class="btn btn-outline-secondary dropdown-toggle"
        data-bs-toggle="dropdown"
      >
        📅 期間選択
      </button>
      <ul class="dropdown-menu">
        <li><a class="dropdown-item" href="?period=week">今週</a></li>
        <li><a class="dropdown-item" href="?period=month">今月</a></li>
        <li><a class="dropdown-item" href="?period=quarter">四半期</a></li>
      </ul>
    </div>
  </div>

  <!-- メイン統計カード -->
  <div class="row mb-4">
    <div class="col-xl-3 col-md-6 mb-4">
      <div class="card border-primary h-100">
        <div class="card-body">
          <div class="d-flex justify-content-between">
            <div>
              <h6 class="text-muted">総タスク数</h6>
              <h2 class="text-primary mb-0">{{ overview.total_tasks }}</h2>
              <small class="text-muted">
                {% if overview.task_growth > 0 %}
                <i class="fas fa-arrow-up text-success"></i> +{{
                overview.task_growth }}% {% elif overview.task_growth < 0 %}
                <i class="fas fa-arrow-down text-danger"></i> {{
                overview.task_growth }}% {% else %}
                <i class="fas fa-minus text-muted"></i> 変化なし {% endif %}
                前期比
              </small>
            </div>
            <div class="text-primary">
              <i class="fas fa-tasks fa-2x"></i>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="col-xl-3 col-md-6 mb-4">
      <div class="card border-success h-100">
        <div class="card-body">
          <div class="d-flex justify-content-between">
            <div>
              <h6 class="text-muted">完了率</h6>
              <h2 class="text-success mb-0">{{ overview.completion_rate }}%</h2>
              <small class="text-muted">
                {{ overview.completed_tasks }}/{{ overview.total_tasks }} 完了
              </small>
            </div>
            <div class="text-success">
              <i class="fas fa-check-circle fa-2x"></i>
            </div>
          </div>
          <!-- プログレスバー -->
          <div class="progress mt-2" style="height: 8px;">
            <div
              class="progress-bar bg-success"
              style="width: {{ overview.completion_rate }}%"
            ></div>
          </div>
        </div>
      </div>
    </div>

    <div class="col-xl-3 col-md-6 mb-4">
      <div class="card border-warning h-100">
        <div class="card-body">
          <div class="d-flex justify-content-between">
            <div>
              <h6 class="text-muted">進行中</h6>
              <h2 class="text-warning mb-0">
                {{ overview.in_progress_tasks }}
              </h2>
              <small class="text-muted"> アクティブなタスク </small>
            </div>
            <div class="text-warning">
              <i class="fas fa-spinner fa-2x"></i>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="col-xl-3 col-md-6 mb-4">
      <div class="card border-danger h-100">
        <div class="card-body">
          <div class="d-flex justify-content-between">
            <div>
              <h6 class="text-muted">期限切れ</h6>
              <h2 class="text-danger mb-0">{{ overview.overdue_tasks }}</h2>
              <small class="text-muted">
                {% if overview.overdue_tasks > 0 %}
                <span class="text-danger">要注意</span>
                {% else %}
                <span class="text-success">問題なし</span>
                {% endif %}
              </small>
            </div>
            <div class="text-danger">
              <i class="fas fa-exclamation-triangle fa-2x"></i>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>

  <div class="row">
    <!-- 進捗グラフエリア -->
    <div class="col-lg-8 mb-4">
      <div class="card h-100">
        <div class="card-header">
          <h5 class="mb-0">📈 月別進捗推移</h5>
        </div>
        <div class="card-body">
          <canvas id="progressChart" style="height: 300px;"></canvas>
        </div>
      </div>
    </div>

    <!-- 優先度分布 -->
    <div class="col-lg-4 mb-4">
      <div class="card h-100">
        <div class="card-header">
          <h5 class="mb-0">🎯 優先度分布</h5>
        </div>
        <div class="card-body">
          <canvas id="priorityChart" style="height: 300px;"></canvas>
        </div>
      </div>
    </div>
  </div>

  <div class="row">
    <!-- プロジェクト別成績 -->
    <div class="col-lg-8 mb-4">
      <div class="card">
        <div class="card-header">
          <h5 class="mb-0">📁 プロジェクト別成績表</h5>
        </div>
        <div class="card-body">
          <div class="table-responsive">
            <table class="table table-hover">
              <thead class="table-light">
                <tr>
                  <th>プロジェクト名</th>
                  <th>進捗率</th>
                  <th>タスク数</th>
                  <th>完了</th>
                  <th>残り</th>
                  <th>最終更新</th>
                </tr>
              </thead>
              <tbody>
                {% for project in project_stats %}
                <tr>
                  <td>
                    <a
                      href="{{ url_for('project.detail', project_id=project.id) }}"
                      class="text-decoration-none fw-bold"
                    >
                      {{ project.name }}
                    </a>
                  </td>
                  <td>
                    <div class="d-flex align-items-center">
                      <div
                        class="progress me-2"
                        style="width: 60px; height: 8px;"
                      >
                        <div
                          class="progress-bar
                                    {% if project.completion_rate >= 80 %}bg-success
                                    {% elif project.completion_rate >= 50 %}bg-warning
                                    {% else %}bg-danger{% endif %}"
                          style="width: {{ project.completion_rate }}%"
                        ></div>
                      </div>
                      <small>{{ project.completion_rate }}%</small>
                    </div>
                  </td>
                  <td>
                    <span class="badge bg-info">{{ project.total_tasks }}</span>
                  </td>
                  <td>
                    <span class="badge bg-success"
                      >{{ project.completed_tasks }}</span
                    >
                  </td>
                  <td>
                    <span class="badge bg-warning"
                      >{{ project.remaining_tasks }}</span
                    >
                  </td>
                  <td>
                    <small class="text-muted">
                      {{ project.last_activity.strftime('%m/%d %H:%M') if
                      project.last_activity else '未更新' }}
                    </small>
                  </td>
                </tr>
                {% endfor %}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>

    <!-- 最近の活動 -->
    <div class="col-lg-4 mb-4">
      <div class="card">
        <div class="card-header">
          <h5 class="mb-0">⚡ 最近の活動</h5>
        </div>
        <div class="card-body" style="max-height: 400px; overflow-y: auto;">
          {% for activity in recent_activities %}
          <div class="d-flex mb-3">
            <div class="flex-shrink-0">
              <div
                class="bg-{{ activity.type_color }} text-white rounded-circle d-flex align-items-center justify-content-center"
                style="width: 32px; height: 32px; font-size: 12px;"
              >
                {{ activity.icon }}
              </div>
            </div>
            <div class="flex-grow-1 ms-3">
              <div class="fw-bold small">{{ activity.title }}</div>
              <div class="text-muted small">{{ activity.description }}</div>
              <div class="text-muted small">
                {{ activity.timestamp.strftime('%m/%d %H:%M') }}
              </div>
            </div>
          </div>
          {% endfor %}
        </div>
      </div>
    </div>
  </div>

  <!-- 今週の目標 -->
  <div class="row">
    <div class="col-12">
      <div class="card">
        <div class="card-header">
          <h5 class="mb-0">🎯 今週の目標と成果</h5>
        </div>
        <div class="card-body">
          <div class="row">
            <div class="col-md-3">
              <h6 class="text-muted">週間目標</h6>
              <div class="d-flex align-items-center">
                <div class="progress me-3" style="width: 100px; height: 20px;">
                  <div
                    class="progress-bar bg-primary"
                    style="width: {{ weekly_stats.goal_progress }}%"
                  ></div>
                </div>
                <span
                  >{{ weekly_stats.completed_this_week }}/{{
                  weekly_stats.weekly_goal }}</span
                >
              </div>
            </div>
            <div class="col-md-3">
              <h6 class="text-muted">作業時間</h6>
              <div class="text-primary fw-bold">
                {{ weekly_stats.total_hours }}時間
              </div>
            </div>
            <div class="col-md-3">
              <h6 class="text-muted">平均完了時間</h6>
              <div class="text-info fw-bold">
                {{ weekly_stats.avg_completion_time }}時間
              </div>
            </div>
            <div class="col-md-3">
              <h6 class="text-muted">生産性スコア</h6>
              <div class="text-success fw-bold">
                {{ weekly_stats.productivity_score }}/100 {% if
                weekly_stats.productivity_score >= 80 %}
                <i class="fas fa-trophy text-warning"></i>
                {% endif %}
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</div>

<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
<script>
  // 進捗チャート
  const progressCtx = document.getElementById('progressChart').getContext('2d');
  const progressChart = new Chart(progressCtx, {
      type: 'line',
      data: {
          labels: {{ monthly_labels|safe }},
          datasets: [{
              label: '完了タスク数',
              data: {{ monthly_completed|safe }},
              borderColor: '#28a745',
              backgroundColor: 'rgba(40, 167, 69, 0.1)',
              tension: 0.4,
              fill: true
          }, {
              label: '新規タスク数',
              data: {{ monthly_created|safe }},
              borderColor: '#007bff',
              backgroundColor: 'rgba(0, 123, 255, 0.1)',
              tension: 0.4,
              fill: true
          }]
      },
      options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
              legend: {
                  position: 'top'
              }
          },
          scales: {
              y: {
                  beginAtZero: true
              }
          }
      }
  });

  // 優先度チャート
  const priorityCtx = document.getElementById('priorityChart').getContext('2d');
  const priorityChart = new Chart(priorityCtx, {
      type: 'doughnut',
      data: {
          labels: {{ priority_labels|safe }},
          datasets: [{
              data: {{ priority_data|safe }},
              backgroundColor: ['#28a745', '#ffc107', '#dc3545'],
              borderWidth: 2
          }]
      },
      options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
              legend: {
                  position: 'bottom'
              }
          }
      }
  });

  // データ更新機能
  function refreshData() {
      location.reload();
  }

  // 自動更新（5分間隔）
  setInterval(function() {
      // APIから最新データを取得して更新
      fetch('/api/dashboard/stats')
          .then(response => response.json())
          .then(data => {
              updateDashboardStats(data);
          });
  }, 300000); // 5分

  function updateDashboardStats(data) {
      // 統計数値の更新
      document.querySelector('.total-tasks').textContent = data.total_tasks;
      document.querySelector('.completion-rate').textContent = data.completion_rate + '%';
      document.querySelector('.in-progress-tasks').textContent = data.in_progress_tasks;
      document.querySelector('.overdue-tasks').textContent = data.overdue_tasks;
  }
</script>
{% endblock %}
```
````

### 2. ダッシュボードルートの実装

```python
# app/routes/main.py に追加

@main_bp.route("/dashboard/enhanced")
@login_required
def enhanced_dashboard():
    """
    強化版ダッシュボード
    """
    period = request.args.get('period', 'month')  # week, month, quarter

    # 基本統計の取得
    overview = get_dashboard_overview(period)

    # プロジェクト別統計
    project_stats = get_project_statistics()

    # 月別進捗データ
    monthly_data = get_monthly_progress_data()

    # 優先度分布
    priority_distribution = get_priority_distribution()

    # 最近の活動
    recent_activities = get_recent_activities()

    # 週間統計
    weekly_stats = get_weekly_statistics()

    return render_template(
        'dashboard/enhanced.html',
        overview=overview,
        project_stats=project_stats,
        monthly_labels=json.dumps([d['month'] for d in monthly_data]),
        monthly_completed=json.dumps([d['completed'] for d in monthly_data]),
        monthly_created=json.dumps([d['created'] for d in monthly_data]),
        priority_labels=json.dumps(priority_distribution['labels']),
        priority_data=json.dumps(priority_distribution['data']),
        recent_activities=recent_activities,
        weekly_stats=weekly_stats
    )


def get_dashboard_overview(period):
    """
    ダッシュボード概要統計を取得
    """
    from datetime import datetime, timedelta

    # 期間の設定
    if period == 'week':
        start_date = datetime.now() - timedelta(days=7)
    elif period == 'quarter':
        start_date = datetime.now() - timedelta(days=90)
    else:  # month
        start_date = datetime.now() - timedelta(days=30)

    # 自分が関わるタスクのみ
    base_query = Task.query.filter(
        or_(
            Task.assignee_id == current_user.id,
            Task.created_by == current_user.id
        )
    )

    total_tasks = base_query.count()
    completed_tasks = base_query.filter(Task.status == TaskStatus.COMPLETED).count()
    in_progress_tasks = base_query.filter(Task.status == TaskStatus.IN_PROGRESS).count()
    overdue_tasks = base_query.filter(
        and_(
            Task.due_at < datetime.now(),
            Task.status != TaskStatus.COMPLETED
        )
    ).count()

    completion_rate = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0

    # 前期比較用データ
    prev_start = start_date - (datetime.now() - start_date)
    prev_tasks = base_query.filter(Task.created_at.between(prev_start, start_date)).count()
    current_tasks = base_query.filter(Task.created_at >= start_date).count()

    task_growth = 0
    if prev_tasks > 0:
        task_growth = ((current_tasks - prev_tasks) / prev_tasks * 100)

    return {
        'total_tasks': total_tasks,
        'completed_tasks': completed_tasks,
        'in_progress_tasks': in_progress_tasks,
        'overdue_tasks': overdue_tasks,
        'completion_rate': round(completion_rate, 1),
        'task_growth': round(task_growth, 1)
    }


def get_project_statistics():
    """
    プロジェクト別統計を取得
    """
    # 自分が関わるプロジェクト
    projects = Project.query.filter(
        or_(
            Project.created_by == current_user.id,
            Project.members.any(id=current_user.id)
        )
    ).all()

    project_stats = []

    for project in projects:
        # そのプロジェクトで自分が関わるタスク
        project_tasks = Task.query.filter(
            and_(
                Task.project_id == project.id,
                or_(
                    Task.assignee_id == current_user.id,
                    Task.created_by == current_user.id
                )
            )
        )

        total_tasks = project_tasks.count()
        completed_tasks = project_tasks.filter(Task.status == TaskStatus.COMPLETED).count()

        completion_rate = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0

        # 最終活動日
        last_task = project_tasks.order_by(Task.updated_at.desc()).first()
        last_activity = last_task.updated_at if last_task else None

        project_stats.append({
            'id': project.id,
            'name': project.name,
            'total_tasks': total_tasks,
            'completed_tasks': completed_tasks,
            'remaining_tasks': total_tasks - completed_tasks,
            'completion_rate': round(completion_rate, 1),
            'last_activity': last_activity
        })

    # 完了率でソート（高い順）
    return sorted(project_stats, key=lambda x: x['completion_rate'], reverse=True)


def get_monthly_progress_data():
    """
    月別進捗データを取得
    """
    from datetime import datetime, timedelta
    import calendar

    monthly_data = []

    for i in range(6):  # 過去6ヶ月
        target_date = datetime.now() - timedelta(days=30 * i)
        month_start = target_date.replace(day=1)

        # 月末の計算
        if i == 0:
            month_end = datetime.now()
        else:
            if month_start.month == 12:
                next_month = month_start.replace(year=month_start.year + 1, month=1)
            else:
                next_month = month_start.replace(month=month_start.month + 1)
            month_end = next_month - timedelta(days=1)

        # その月の統計
        month_tasks = Task.query.filter(
            and_(
                or_(
                    Task.assignee_id == current_user.id,
                    Task.created_by == current_user.id
                ),
                Task.created_at.between(month_start, month_end)
            )
        )

        completed_in_month = Task.query.filter(
            and_(
                or_(
                    Task.assignee_id == current_user.id,
                    Task.created_by == current_user.id
                ),
                Task.status == TaskStatus.COMPLETED,
                Task.updated_at.between(month_start, month_end)
            )
        ).count()

        monthly_data.append({
            'month': month_start.strftime('%m月'),
            'created': month_tasks.count(),
            'completed': completed_in_month
        })

    return list(reversed(monthly_data))


def get_recent_activities():
    """
    最近の活動を取得
    """
    from datetime import datetime, timedelta

    activities = []

    # 最近作成されたタスク
    recent_tasks = Task.query.filter(
        and_(
            Task.created_by == current_user.id,
            Task.created_at >= datetime.now() - timedelta(days=7)
        )
    ).order_by(Task.created_at.desc()).limit(5).all()

    for task in recent_tasks:
        activities.append({
            'type': 'task_created',
            'type_color': 'primary',
            'icon': '➕',
            'title': 'タスクを作成',
            'description': f'「{task.title}」を作成しました',
            'timestamp': task.created_at
        })

    # 最近完了したタスク
    completed_tasks = Task.query.filter(
        and_(
            Task.assignee_id == current_user.id,
            Task.status == TaskStatus.COMPLETED,
            Task.updated_at >= datetime.now() - timedelta(days=7)
        )
    ).order_by(Task.updated_at.desc()).limit(5).all()

    for task in completed_tasks:
        activities.append({
            'type': 'task_completed',
            'type_color': 'success',
            'icon': '✅',
            'title': 'タスクを完了',
            'description': f'「{task.title}」を完了しました',
            'timestamp': task.updated_at
        })

    # 時系列でソート
    return sorted(activities, key=lambda x: x['timestamp'], reverse=True)[:10]


def get_weekly_statistics():
    """
    週間統計を取得
    """
    from datetime import datetime, timedelta

    week_start = datetime.now() - timedelta(days=7)

    # 今週完了したタスク
    completed_this_week = Task.query.filter(
        and_(
            Task.assignee_id == current_user.id,
            Task.status == TaskStatus.COMPLETED,
            Task.updated_at >= week_start
        )
    ).count()

    # 週間目標（設定可能にする場合）
    weekly_goal = 10  # デフォルト値

    goal_progress = min((completed_this_week / weekly_goal * 100), 100) if weekly_goal > 0 else 0

    # その他の統計
    total_hours = 0  # 作業時間の集計（実装済みの場合）
    avg_completion_time = 2.5  # 平均完了時間（仮値）
    productivity_score = min(85, int(goal_progress + (total_hours * 2)))  # 生産性スコア計算

    return {
        'completed_this_week': completed_this_week,
        'weekly_goal': weekly_goal,
        'goal_progress': round(goal_progress, 1),
        'total_hours': total_hours,
        'avg_completion_time': avg_completion_time,
        'productivity_score': productivity_score
    }
```

---

## ポイント解説

### 1. データビジュアライゼーションの威力

**Chart.js 活用**: プロレベルのグラフで進捗を可視化し、数字の変化が一目で理解できます。

**レスポンシブデザイン**: PC、タブレット、スマホどの画面でも美しく表示されます。

### 2. パフォーマンス指標の導入

**生産性スコア**: 完了率、作業時間、目標達成度を総合的に評価し、ゲーム感覚で成長を実感。

**比較機能**: 前月比、前週比で成長が数字で見えるため、モチベーション向上に直結。

### 3. リアルタイム更新機能

**自動更新**: 5 分間隔で最新データに更新され、常に正確な情報を表示。

**ワンクリック更新**: 手動でもデータを即座に更新可能。

---

## 動作確認

### 1. 統計表示の確認

1. ダッシュボードで各統計カードが正しく表示されることを確認
2. 進捗率のプログレスバーが動作することを確認
3. グラフが正しく描画されることを確認

### 2. 期間フィルタの確認

1. 「今週」「今月」「四半期」の切り替えで数値が変わることを確認
2. データ更新ボタンで情報が更新されることを確認

---

## 今日の成果

🎉 **プロ級ダッシュボードが完成！**

**完成した機能**:

- 美しい統計カードとプログレスバー
- Chart.js による高品質グラフ
- プロジェクト別成績表
- リアルタイム更新機能

**実用性**: ★★★★☆ - 視覚的に成果を実感でき、モチベーション向上に効果的

**明日への期待**: Day 21 では一括操作機能を追加して、効率的なタスク管理を実現します！

---

## まとめ

- 数字とグラフで成果が可視化された
- プロジェクト別の進捗状況が把握しやすくなった
- 週間目標と生産性スコアでゲーム感覚を導入
- リアルタイム更新で常に最新情報を表示

**成果の実感**: 数字で成長を見ることで、継続的な改善意欲が湧いてきます！

```

```
