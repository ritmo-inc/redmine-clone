# Day 15: ⏱️ 作業時間機能

## 📅 実装日: Day 15

## 🎯 目標
タスクに対する作業時間の記録・管理機能を実装し、プロジェクトの工数管理を可能にする。

## 📋 実装内容

### 1. 作業時間記録フォーム
- **詳細フォーム**: 時間数と作業内容説明を入力
- **クイックフォーム**: 定型時間（30分、1時間、2時間、4時間）の選択

#### 🔧 実装ファイル
**app/forms/task.py**
```python
# 作業時間記録フォーム
class TimeTrackingForm(FlaskForm):
    hours = FloatField(
        '作業時間（時間）',
        validators=[
            DataRequired(message='作業時間を入力してください'),
            NumberRange(min=0.1, max=24, message='0.1時間から24時間の間で入力してください')
        ]
    )
    description = TextAreaField(
        '作業内容',
        validators=[Optional(), Length(max=500, message='500文字以下で入力してください')]
    )
    submit = SubmitField('記録')

# クイック時間記録フォーム
class QuickTimeForm(FlaskForm):
    quick_time = SelectField(
        'クイック記録',
        choices=[
            ('0.5', '30分'),
            ('1', '1時間'),
            ('2', '2時間'),
            ('4', '4時間'),
            ('8', '8時間')
        ],
        validators=[DataRequired()]
    )
    submit = SubmitField('記録')
```

### 2. 作業時間記録ルート

#### 🔧 実装ファイル
**app/routes/task.py**

**作業時間記録ページ**
```python
@task_bp.route('/task/<int:task_id>/time', methods=['GET', 'POST'])
@login_required
def time_tracking(task_id):
    """作業時間記録ページ"""
    task = Task.query.get_or_404(task_id)
    
    # 権限チェック
    if not can_edit_task(task):
        flash('この操作を実行する権限がありません', 'error')
        return redirect(url_for('task.detail', task_id=task_id))
    
    form = TimeTrackingForm()
    quick_form = QuickTimeForm()
    
    if request.method == 'POST':
        # 詳細フォームまたはクイックフォームの処理
        # 作業時間をtask.time_spentに加算
```

**AJAX クイック記録**
```python
@task_bp.route('/task/<int:task_id>/quick-time', methods=['POST'])
@login_required
def quick_time_add(task_id):
    """クイック作業時間追加（AJAX用）"""
    # JSON形式で時間データを受信
    # 作業時間を即座に記録
    # 成功/失敗をJSONで返却
```

### 3. テンプレート実装

#### 🔧 実装ファイル
**app/templates/task/time_tracking.html**
- 📊 現在の作業時間表示
- 📝 詳細な作業時間記録フォーム
- ⚡ クイック記録ボタン（30分、1時間、2時間、4時間）
- 📈 作業履歴（将来拡張用）

**app/templates/task/detail.html**
- 📊 サイドバーに現在の作業時間表示
- 🔗 「作業時間を記録」ボタン
- ⚡ クイック記録ボタン（+30分、+1時間、+2時間）
- 📡 AJAX による即座の時間記録

### 4. フロントエンド機能

#### JavaScript機能
```javascript
// クイック記録のAJAX処理
document.addEventListener('DOMContentLoaded', function() {
    const quickTimeBtns = document.querySelectorAll('.quick-time');
    
    quickTimeBtns.forEach(btn => {
        btn.addEventListener('click', function() {
            // AJAX通信で作業時間を記録
            // 成功時は時間表示を更新
            // エラー時は適切なメッセージを表示
        });
    });
});
```

## 🎨 UIデザイン特徴

### Bootstrap中心の設計
- 📱 **レスポンシブ**: カード、グリッド、ボタングループを活用
- ⚡ **クイックアクション**: ボタングループによる直感的操作
- 🎯 **視覚的フィードバック**: バッジとアイコンで状態表示
- 📊 **データ表示**: プログレスバーや統計情報の明確な表示

### アクセシビリティ
- 🏷️ **ラベル**: 適切なフォームラベルとaria属性
- ⌨️ **キーボード操作**: Tab順序とアクセスキー
- 🎨 **コントラスト**: 視認性の高い色使い

## 📚 教育的ポイント

### 1. フォーム処理の学習
```python
# 複数フォームの処理パターン
if 'hours' in request.form and form.validate_on_submit():
    # 詳細フォームの処理
elif 'quick_time' in request.form and quick_form.validate_on_submit():
    # クイックフォームの処理
```

### 2. AJAX通信の基礎
```javascript
// フェッチAPIを使った非同期通信
fetch(`/task/${taskId}/quick-time`, {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json',
        'X-CSRFToken': '{{ csrf_token() }}'
    },
    body: JSON.stringify({ hours: hours })
})
```

### 3. データベース更新の安全な処理
```python
# 既存データとの加算処理
current_time = task.time_spent or 0
task.time_spent = current_time + hours_to_add
```

## 🔄 次のステップ
- Day 16: レポート機能で作業時間の集計・分析
- 作業履歴詳細機能の追加
- チーム全体の工数分析機能

## ✅ 学習達成項目
- [x] フロートフィールドによる数値入力
- [x] 複数フォームの同一ページ処理
- [x] AJAX による非同期データ送信
- [x] JSON レスポンスの処理
- [x] リアルタイムUI更新
- [x] 権限チェックの実装
- [x] エラーハンドリングの基礎

## 🚀 実用的価値
この機能により、プロジェクトの **工数管理** と **進捗把握** が可能になり、実際の業務での時間管理スキルが身につきます。
