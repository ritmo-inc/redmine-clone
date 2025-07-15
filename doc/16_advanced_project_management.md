# Day 16: プロジェクト管理機能の拡張

## 今日のゴール

プロジェクトのメンバー管理機能を改良し、プロジェクト専用の統計ダッシュボードを実装して、プロジェクトマネージャーが効率的にチームを管理できる仕組みを完成させます。

## なぜこれを学ぶのか？

優れたプロジェクト管理システムには、単なるタスク追跡だけでなく、チームの状況を可視化し、プロジェクトの健康状態を一目で把握できる機能が必要です。これは、**航空機のコックピット**のように、重要な情報が整理され、意思決定に必要なデータが即座に確認できる管理画面を構築することで、プロジェクトの成功率を大幅に向上させることができます。

## 実装内容

### 1. プロジェクト統計機能の実装

まず、プロジェクトの詳細な統計情報を取得する関数を追加します。

```python
# app/routes/project.py

def get_project_statistics(project_id: int) -> Dict[str, Any]:
    """プロジェクトの統計情報を取得"""
    # タスク統計
    total_tasks = Task.query.filter_by(project_id=project_id).count()
    completed_tasks = Task.query.filter_by(
        project_id=project_id, status_id=3  # DONE
    ).count()
    in_progress_tasks = Task.query.filter_by(
        project_id=project_id, status_id=2  # IN_PROGRESS
    ).count()

    # 完成率計算
    completion_rate = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0

    # 作業時間統計
    total_hours = db.session.query(func.sum(TimeLog.hours)).join(Task).filter(
        Task.project_id == project_id
    ).scalar() or 0

    # 最近7日間のアクティビティ
    week_ago = datetime.utcnow() - timedelta(days=7)
    recent_tasks = Task.query.filter(
        Task.project_id == project_id,
        Task.updated_at >= week_ago
    ).order_by(Task.updated_at.desc()).limit(5).all()

    return {
        'total_tasks': total_tasks,
        'completed_tasks': completed_tasks,
        'in_progress_tasks': in_progress_tasks,
        'completion_rate': round(completion_rate, 1),
        'total_hours': round(total_hours, 1),
        'recent_tasks': recent_tasks,
        'pending_tasks': total_tasks - completed_tasks - in_progress_tasks
    }
```

この関数では、プロジェクトの包括的な統計情報を計算しています。データベースクエリを効率的に使用し、必要な情報を一度に取得することで、パフォーマンスを向上させています。

### 2. プロジェクト分析画面の実装

プロジェクトマネージャーが詳細な分析を行える専用画面を作成します。

```python
# app/routes/project.py

@project_bp.route("/<int:project_id>/analytics")
@login_required
@project_access_required
def analytics(project_id: int) -> ResponseType:
    """プロジェクト分析画面"""
    project = Project.query.get_or_404(project_id)

    # 詳細統計の取得
    statistics = get_project_statistics(project_id)

    # メンバー別統計
    member_stats = []
    for member in project.members:
        member_tasks = Task.query.filter_by(
            project_id=project_id, user_id=member.id
        ).count()
        member_completed = Task.query.filter_by(
            project_id=project_id, user_id=member.id, status_id=3
        ).count()
        member_hours = db.session.query(func.sum(TimeLog.hours)).join(Task).filter(
            Task.project_id == project_id,
            Task.user_id == member.id
        ).scalar() or 0

        completion_rate = (
            (member_completed / member_tasks * 100) if member_tasks > 0 else 0
        )

        member_stats.append({
            'user': member,
            'total_tasks': member_tasks,
            'completed_tasks': member_completed,
            'completion_rate': completion_rate,
            'total_hours': round(member_hours, 1)
        })

    # 週間進捗データ（過去4週間）
    weekly_progress = []
    for week in range(4):
        week_start = datetime.utcnow() - timedelta(weeks=week+1)
        week_end = datetime.utcnow() - timedelta(weeks=week)

        week_completed = Task.query.filter(
            Task.project_id == project_id,
            Task.status_id == 3,  # DONE
            Task.updated_at >= week_start,
            Task.updated_at < week_end
        ).count()

        weekly_progress.append({
            'week': f"{week_start.strftime('%m/%d')} - {week_end.strftime('%m/%d')}",
            'completed_tasks': week_completed
        })

    return render_template(
        "project/analytics.html",
        project=project,
        statistics=statistics,
        member_stats=member_stats,
        weekly_progress=weekly_progress
    )
```

この実装では、プロジェクトの多角的な分析データを提供しています。メンバー別の生産性、時系列での進捗追跡、全体的なプロジェクト健康度を一画面で確認できる設計になっています。

### 3. メンバー削除機能の追加

プロジェクトマネージャーがメンバーを安全に削除できる機能を実装します。

```python
# app/routes/project.py

@project_bp.route("/<int:project_id>/remove_member/<int:user_id>", methods=["POST"])
@login_required
@project_access_required
def remove_member(project_id: int, user_id: int) -> ResponseType:
    """プロジェクトメンバーを削除"""
    project = Project.query.get_or_404(project_id)

    if not (current_user.is_admin or project.created_by == current_user.id):
        flash("メンバーを削除する権限がありません。", "danger")
        return redirect(url_for("project.members", project_id=project_id))

    user = User.query.get_or_404(user_id)

    if user in project.members:
        project.members.remove(user)
        db.session.commit()
        flash(f"{user.name}をプロジェクトから削除しました。", "success")
    else:
        flash("指定されたユーザーはプロジェクトメンバーではありません。", "warning")

    return redirect(url_for("project.members", project_id=project_id))
```

### 4. 視覚的に優れた UI/UX の実装

プロジェクト統計を視覚的に分かりやすく表示するためのテンプレートを作成しました。

```html
<!-- app/templates/project/analytics.html -->

<!-- 全体統計サマリー -->
<div class="card shadow-sm mb-4">
  <div class="card-header bg-primary text-white">
    <h5 class="mb-0"><i class="fas fa-chart-bar"></i> 全体統計</h5>
  </div>
  <div class="card-body">
    <div class="row g-4">
      <div class="col-md-3">
        <div class="text-center">
          <div class="display-6 text-primary">{{ statistics.total_tasks }}</div>
          <small class="text-muted">総タスク数</small>
        </div>
      </div>
      <div class="col-md-3">
        <div class="text-center">
          <div class="display-6 text-success">
            {{ statistics.completed_tasks }}
          </div>
          <small class="text-muted">完了タスク</small>
        </div>
      </div>
      <div class="col-md-3">
        <div class="text-center">
          <div class="display-6 text-warning">
            {{ statistics.in_progress_tasks }}
          </div>
          <small class="text-muted">進行中タスク</small>
        </div>
      </div>
      <div class="col-md-3">
        <div class="text-center">
          <div class="display-6 text-info">{{ statistics.total_hours }}h</div>
          <small class="text-muted">総作業時間</small>
        </div>
      </div>
    </div>

    <!-- 進捗率バー -->
    <div class="mt-4">
      <h6 class="mb-2">プロジェクト進捗率</h6>
      <div class="progress" style="height: 30px;">
        <div
          class="progress-bar bg-success"
          role="progressbar"
          style="width: {{ statistics.completion_rate }}%"
          aria-valuenow="{{ statistics.completion_rate }}"
          aria-valuemin="0"
          aria-valuemax="100"
        >
          {{ statistics.completion_rate }}%
        </div>
      </div>
    </div>
  </div>
</div>
```

この実装では、Bootstrap 5 の機能を最大限活用し、情報を直感的に理解できるカード形式で表示しています。

## ポイント解説

### 1. **統計データの効率的な計算**

データベースクエリを効率化し、必要な統計情報を一度のリクエストで取得することで、アプリケーションのレスポンス性能を向上させています。SQLAlchemy の集約関数（`func.sum`）を活用しているのがポイントです。

### 2. **多次元でのデータ分析**

プロジェクトの健康状態を様々な角度から分析できるように、タスク完了率、メンバー別生産性、時系列での進捗変化など、複数の指標を提供しています。これにより、問題の早期発見と対策立案が可能になります。

### 3. **権限管理の徹底**

メンバーの削除機能では、プロジェクト作成者と管理者のみがアクセス可能にし、適切な権限チェックを実装しています。セキュリティとユーザビリティを両立させた設計です。

## 動作確認

`task run` でサーバーを起動し、以下の手順で新機能を確認してください：

1. プロジェクト詳細画面で「分析」ボタンをクリック
2. プロジェクト統計情報が適切に表示されることを確認
3. メンバー別の統計と週間進捗が表示されることを確認
4. メンバー管理画面でメンバー削除機能を試す

## まとめ

- プロジェクト統計機能による包括的なデータ分析
- メンバー別生産性の可視化機能
- 権限ベースのメンバー管理機能
- 視覚的に優れたダッシュボード UI

## 更新履歴

- Day 16: 初版作成
