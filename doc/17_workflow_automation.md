# Day 17: ワークフロー自動化とタスクテンプレート

## 今日のゴール

タスクテンプレート機能とワークフローの自動化を実装し、繰り返し作業を効率化します。

## なぜこれを学ぶのか？

実際のプロジェクト管理では、同じようなタスクを何度も作成することがあります。テンプレート機能により、作業効率を大幅に向上させることができます。

## 実装内容

### 1. タスクテンプレートモデルの作成

既存の `app/models/task_template.py` を活用し、テンプレート機能を強化します。

```python
# app/models/task_template.py にて実装済み
class TaskTemplate(db.Model):
    """タスクテンプレートモデル"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    title_template = db.Column(db.String(200), nullable=False)
    description_template = db.Column(db.Text)
    priority_id = db.Column(db.Integer, default=2)
    estimated_hours = db.Column(db.Float)
    project_id = db.Column(db.Integer, db.ForeignKey('project.id'), nullable=False)
    created_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
```

### 2. テンプレートからタスクを作成する機能

タスク作成画面にテンプレート選択機能を追加します。

```python
# app/routes/task.py にて
@task_bp.route('/from_template/<int:template_id>')
@login_required
def create_from_template(template_id):
    """テンプレートからタスクを作成"""
    template = TaskTemplate.query.get_or_404(template_id)

    # テンプレートの内容でフォームを初期化
    form = TaskForm()
    form.title.data = template.title_template
    form.description.data = template.description_template
    form.priority_id.data = template.priority_id
    form.estimated_hours.data = template.estimated_hours

    return render_template('task/new.html', form=form, template=template)
```

### 3. ワークフロー自動化

タスクのステータス変更時に自動で関連アクションを実行する仕組みを実装します。

```python
# app/core/workflow_service.py にて実装済み
class WorkflowService:
    @staticmethod
    def handle_status_change(task, old_status, new_status):
        """ステータス変更時の自動処理"""
        if new_status == 3:  # 完了
            # 完了時刻を記録
            task.completed_at = datetime.utcnow()

            # 関連する依存タスクを自動開始
            WorkflowService.auto_start_dependent_tasks(task)

            # 完了通知を送信
            NotificationService.send_task_completion_notification(task)
```

## ポイント解説

### テンプレート活用による効率化

テンプレート機能は、毎回同じようなタスクを作成する手間を省きます。例えば、「毎週のミーティング議事録作成」や「月次レポート作成」などの定型作業に威力を発揮します。

### ワークフローの自動化

複雑なプロジェクトでは、あるタスクが完了したら次のタスクを自動的に開始したり、特定の条件で通知を送ったりする自動化が重要です。

### 実装のポイント

1. **テンプレート管理**: プロジェクトごとにテンプレートを管理
2. **柔軟性**: テンプレートをベースに、必要に応じて修正可能
3. **自動化ルール**: シンプルで理解しやすいルール設計

## 今日の成果

`task run` でサーバーを起動し、以下を確認してください：

1. タスク作成画面でテンプレート機能が使用できること
2. タスクのステータス変更時に自動処理が動作すること
3. ワークフロー設定画面でルールを管理できること

## まとめ

- テンプレート機能により繰り返し作業を効率化
- ワークフロー自動化でプロジェクト管理を省力化
- 実用的な自動化ルールの実装

## 更新履歴

- Day 17: 初版作成
