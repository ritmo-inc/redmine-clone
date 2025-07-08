# Day 6: 時間管理機能の実装

## 今日のゴール

タスクの作業時間を記録・管理する機能を実装し、時間トラッキング（時間計測）、作業ログの管理、レポート機能を完成させます。

## なぜこれを学ぶのか？

時間管理機能は、プロジェクト管理において重要な機能です。この機能を実装することで、以下の実践的な技術要素を習得できます：

- **時間データの扱い**: 日時の計算、時間の集計処理
- **リアルタイム機能**: タイマー機能の実装
- **集計・分析**: データの統計処理とレポート生成
- **JavaScript連携**: フロントエンドとの連携処理

## 実装内容

### 1. 時間ログモデルの設計

作業時間を記録するためのモデルを作成します。

```python
# app/models/timelog.py
class TimeLog(db.Model):
    """作業時間記録モデル"""
    
    __tablename__ = "time_log"
    
    id: Mapped[int] = mapped_column(db.Integer, primary_key=True)
    title: Mapped[str] = mapped_column(db.String(200), nullable=False)
    duration: Mapped[float] = mapped_column(db.Float, nullable=False)  # 分単位
    start_at: Mapped[datetime] = mapped_column(db.DateTime, nullable=False)
    end_at: Mapped[Optional[datetime]] = mapped_column(db.DateTime, nullable=True)
    
    # 外部キー
    user_id: Mapped[int] = mapped_column(
        db.Integer, db.ForeignKey("user.id", ondelete="CASCADE"), nullable=False
    )
    task_id: Mapped[Optional[int]] = mapped_column(
        db.Integer, db.ForeignKey("task.id", ondelete="CASCADE"), nullable=True
    )
    project_id: Mapped[Optional[int]] = mapped_column(
        db.Integer, db.ForeignKey("project.id", ondelete="CASCADE"), nullable=True
    )
    
    # タイムスタンプ
    created_at: Mapped[datetime] = mapped_column(
        db.DateTime, nullable=False, default=datetime.utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )
```

**設計のポイント:**
- `duration`は分単位で記録（小数点も可能）
- `start_at`と`end_at`で実際の作業時間を記録
- `task_id`と`project_id`は任意（直接プロジェクトの作業も記録可能）
- `title`で作業内容を記録

### 2. タイマー機能の実装

作業時間を計測するためのタイマー機能を実装します。

```python
# app/models/timelog.py
@hybrid_property
def duration_hours(self) -> float:
    """作業時間を時間単位で取得"""
    return self.duration / 60.0

@hybrid_property
def formatted_duration(self) -> str:
    """作業時間を「X時間Y分」形式で取得"""
    hours = int(self.duration // 60)
    minutes = int(self.duration % 60)
    
    if hours > 0:
        return f"{hours}時間{minutes}分"
    else:
        return f"{minutes}分"

@hybrid_property
def is_running(self) -> bool:
    """タイマーが動作中かどうか"""
    return self.end_at is None

def start_timer(self) -> None:
    """タイマーを開始"""
    if self.is_running:
        raise ValidationError("タイマーは既に開始されています")
    
    self.start_at = datetime.utcnow()
    self.end_at = None

def stop_timer(self) -> None:
    """タイマーを停止"""
    if not self.is_running:
        raise ValidationError("タイマーは開始されていません")
    
    self.end_at = datetime.utcnow()
    # 経過時間を分単位で計算
    elapsed = (self.end_at - self.start_at).total_seconds() / 60.0
    self.duration = elapsed
```

**タイマー機能の特徴:**
- `hybrid_property`でSQLクエリでも使用可能
- 時間の表示形式を統一
- タイマーの開始・停止状態を管理

### 3. 時間ログフォームの実装

時間記録の入力・編集フォームを作成します。

```python
# app/forms/timelog.py
class TimeLogForm(FlaskForm):
    title = StringField(
        "作業内容",
        validators=[
            DataRequired(message="作業内容は必須です"),
            Length(max=200, message="作業内容は200文字以内で入力してください"),
        ],
    )
    duration = FloatField(
        "作業時間（分）",
        validators=[
            DataRequired(message="作業時間は必須です"),
            NumberRange(min=0.1, max=1440, message="作業時間は0.1分から1440分（24時間）の範囲で入力してください"),
        ],
    )
    start_at = DateTimeLocalField(
        "開始日時",
        validators=[DataRequired(message="開始日時は必須です")],
        format="%Y-%m-%dT%H:%M",
    )
    task_id = SelectField(
        "関連タスク",
        coerce=int,
        validators=[Optional()],
    )
    project_id = SelectField(
        "関連プロジェクト",
        coerce=int,
        validators=[Optional()],
    )
    submit = SubmitField("保存")
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # 選択肢の動的設定
        self.task_id.choices = [
            (t.id, f"[{t.project.title}] {t.title}")
            for t in Task.query.join(Project).filter(Task.status != TaskStatus.DONE).all()
        ]
        self.project_id.choices = [
            (p.id, p.title) for p in Project.query.filter_by(status="active").all()
        ]
```

**フォームの高度な機能:**
- `DateTimeLocalField`でHTML5の日時入力を使用
- `__init__`での動的選択肢設定
- タスクの選択肢にプロジェクト名も表示

### 4. タイマー機能付きルートの実装

タイマーの開始・停止を管理するルートを実装します。

```python
# app/routes/timer.py
@timer_bp.route("/start/<int:task_id>", methods=["POST"])
@login_required
def start_timer(task_id: int):
    """タスクのタイマーを開始"""
    task = Task.query.get_or_404(task_id)
    
    # 既に動作中のタイマーがあるかチェック
    existing_timer = TimeLog.query.filter_by(
        user_id=current_user.id,
        end_at=None
    ).first()
    
    if existing_timer:
        return jsonify({
            "error": "既に動作中のタイマーがあります",
            "running_task": existing_timer.title
        }), 400
    
    # 新しいタイマーを開始
    time_log = TimeLog(
        title=f"[{task.project.title}] {task.title}",
        user_id=current_user.id,
        task_id=task.id,
        project_id=task.project_id,
        start_at=datetime.utcnow()
    )
    
    db.session.add(time_log)
    db.session.commit()
    
    return jsonify({
        "message": "タイマーを開始しました",
        "timer_id": time_log.id,
        "start_time": time_log.start_at.isoformat()
    })

@timer_bp.route("/stop/<int:timer_id>", methods=["POST"])
@login_required
def stop_timer(timer_id: int):
    """タイマーを停止"""
    time_log = TimeLog.query.get_or_404(timer_id)
    
    # 権限チェック
    if time_log.user_id != current_user.id:
        abort(403)
    
    if time_log.end_at is not None:
        return jsonify({"error": "タイマーは既に停止されています"}), 400
    
    # タイマーを停止
    time_log.end_at = datetime.utcnow()
    elapsed = (time_log.end_at - time_log.start_at).total_seconds() / 60.0
    time_log.duration = elapsed
    
    db.session.commit()
    
    return jsonify({
        "message": "タイマーを停止しました",
        "duration": time_log.duration,
        "formatted_duration": time_log.formatted_duration
    })
```

**タイマー機能の特徴:**
- JSON APIでJavaScriptから呼び出し可能
- 複数タイマーの同時実行を防止
- 権限チェックによるセキュリティ確保
- リアルタイムの時間計算

### 5. 時間ログ一覧の実装

作業時間の記録を一覧表示する機能を実装します。

```python
# app/routes/timelog.py
@timelog_bp.route("/")
def index():
    # フィルタリングパラメータの取得
    date_from = request.args.get("date_from", "")
    date_to = request.args.get("date_to", "")
    project_filter = request.args.get("project", "", type=int)
    user_filter = request.args.get("user", "", type=int)
    
    # ベースクエリの作成
    query = TimeLog.query
    
    # 日付フィルタリング
    if date_from:
        start_date = datetime.strptime(date_from, "%Y-%m-%d")
        query = query.filter(TimeLog.start_at >= start_date)
    
    if date_to:
        end_date = datetime.strptime(date_to, "%Y-%m-%d")
        end_date = end_date.replace(hour=23, minute=59, second=59)
        query = query.filter(TimeLog.start_at <= end_date)
    
    # プロジェクトフィルタリング
    if project_filter:
        query = query.filter(TimeLog.project_id == project_filter)
    
    # ユーザーフィルタリング（管理者のみ）
    if current_user.is_admin and user_filter:
        query = query.filter(TimeLog.user_id == user_filter)
    elif not current_user.is_admin:
        query = query.filter(TimeLog.user_id == current_user.id)
    
    # 結果の取得
    time_logs = query.order_by(TimeLog.start_at.desc()).all()
    
    # 集計データの計算
    total_duration = sum(log.duration for log in time_logs)
    total_hours = total_duration / 60.0
    
    return render_template("timelog/index.html",
                         time_logs=time_logs,
                         total_duration=total_duration,
                         total_hours=total_hours,
                         date_from=date_from,
                         date_to=date_to,
                         project_filter=project_filter,
                         user_filter=user_filter)
```

### 6. レポート機能の実装

時間データを集計・分析するレポート機能を実装します。

```python
# app/routes/timelog.py
@timelog_bp.route("/report")
def report():
    """時間レポートの表示"""
    # 期間の設定（デフォルトは今月）
    today = datetime.now()
    start_of_month = today.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    end_of_month = (start_of_month + timedelta(days=32)).replace(day=1) - timedelta(seconds=1)
    
    # プロジェクト別集計
    project_stats = db.session.query(
        Project.title,
        db.func.sum(TimeLog.duration).label("total_duration"),
        db.func.count(TimeLog.id).label("log_count")
    ).join(
        TimeLog, Project.id == TimeLog.project_id
    ).filter(
        TimeLog.start_at >= start_of_month,
        TimeLog.start_at <= end_of_month
    ).group_by(Project.id).all()
    
    # ユーザー別集計
    user_stats = db.session.query(
        User.display_name,
        db.func.sum(TimeLog.duration).label("total_duration"),
        db.func.count(TimeLog.id).label("log_count")
    ).join(
        TimeLog, User.id == TimeLog.user_id
    ).filter(
        TimeLog.start_at >= start_of_month,
        TimeLog.start_at <= end_of_month
    ).group_by(User.id).all()
    
    # 日別集計
    daily_stats = db.session.query(
        db.func.date(TimeLog.start_at).label("date"),
        db.func.sum(TimeLog.duration).label("total_duration")
    ).filter(
        TimeLog.start_at >= start_of_month,
        TimeLog.start_at <= end_of_month
    ).group_by(db.func.date(TimeLog.start_at)).all()
    
    return render_template("timelog/report.html",
                         project_stats=project_stats,
                         user_stats=user_stats,
                         daily_stats=daily_stats,
                         start_date=start_of_month,
                         end_date=end_of_month)
```

## ポイント解説

### 1. 時間データの扱い

時間データを扱う際の重要なポイント：

```python
# 時間の計算
duration_seconds = (end_time - start_time).total_seconds()
duration_minutes = duration_seconds / 60.0

# 時間の表示
def format_duration(minutes):
    hours = int(minutes // 60)
    mins = int(minutes % 60)
    return f"{hours}時間{mins}分"
```

これを時計に例えると、**「秒針」（秒）から「分針」（分）、「時針」（時間）への変換**のようなものです。

### 2. リアルタイム機能の実装

タイマー機能により、リアルタイムで作業時間を計測できます：

```javascript
// フロントエンドのタイマー表示更新
function updateTimer(startTime) {
    const now = new Date();
    const elapsed = Math.floor((now - startTime) / 1000 / 60); // 分単位
    document.getElementById('timer-display').textContent = `${elapsed}分`;
}
```

### 3. データの集計・分析

SQLを使用した効率的なデータ集計：

```python
# プロジェクト別の作業時間集計
project_totals = db.session.query(
    Project.title,
    db.func.sum(TimeLog.duration).label("total")
).join(TimeLog).group_by(Project.id).all()
```

これにより、大量のデータからも瞬時に集計結果を得られます。

## 今日の成果

完成した機能の動作確認を行います：

1. **時間ログの記録**
   - http://127.0.0.1:5000/timelog にアクセス
   - 新しい作業時間を記録
   - 自動的に合計時間が計算される

2. **タイマー機能**
   - タスク一覧からタイマーを開始
   - リアルタイムで経過時間を表示
   - タイマーを停止して作業時間を記録

3. **レポート機能**
   - 月別・プロジェクト別の作業時間集計
   - ユーザー別の作業時間統計
   - 日別の作業時間グラフ

## まとめ

- 時間管理の完全な機能を実装しました
- リアルタイムタイマー機能を学びました
- 時間データの集計・分析手法を習得しました
- JavaScriptとの連携によるユーザビリティ向上を実現しました
- レポート機能による業務効率化を体験しました

## 更新履歴

- Day 6: 初版作成
