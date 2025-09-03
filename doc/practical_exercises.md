# 🏋️ 実践的演習システム

## 📚 問題39: 動作確認の具体化

### 各章の詳細動作確認手順

#### Day 3: タスク作成機能の動作確認

**確認手順書**:

1. **ブラウザで動作確認**
   ```
   手順1: http://localhost:5000/tasks/create にアクセス
   期待結果: タスク作成フォームが表示される
   確認画像: [screenshot_day3_step1.png]
   
   手順2: タイトルを空白でフォーム送信
   期待結果: 「タイトルは必須です」エラーメッセージ表示
   確認画像: [screenshot_day3_step2.png]
   
   手順3: 正常なデータで送信
   タイトル: "テスト用タスク"
   説明: "これはテストタスクです"
   期待結果: 「タスクを作成しました！」成功メッセージとリダイレクト
   確認画像: [screenshot_day3_step3.png]
   ```

2. **データベース確認**
   ```bash
   # SQLiteデータベースの確認方法
   sqlite3 app.db
   .tables  # テーブル一覧表示
   SELECT * FROM task;  # タスクデータ確認
   .quit
   ```

3. **ログ確認**
   ```python
   # デバッグログの確認方法
   # app/routes/task.py に以下を追加
   import logging
   logging.basicConfig(level=logging.DEBUG)
   
   @task_bp.route('/create', methods=['POST'])
   def create():
       logging.debug(f"Form data: {request.form}")
       # 実装コード
   ```

#### Day 8: プロジェクト管理機能の動作確認

**確認チェックリスト**:

✅ **基本機能確認**
- [ ] プロジェクト一覧ページが表示される
- [ ] 新規プロジェクト作成フォームが機能する
- [ ] プロジェクト詳細ページが表示される
- [ ] プロジェクト編集機能が動作する

✅ **関連機能確認**
- [ ] タスク作成時にプロジェクトを選択できる
- [ ] プロジェクト詳細でタスク一覧が表示される
- [ ] プロジェクト削除時の適切な警告表示
- [ ] プロジェクトメンバーの追加・削除機能

**具体的操作手順**:
```markdown
### 手順1: プロジェクト作成テスト
1. /projects/create にアクセス
2. プロジェクト名: "テストプロジェクト"を入力
3. 説明: "これはテスト用プロジェクトです"を入力
4. 「作成」ボタンをクリック

**期待結果**: 
- プロジェクト一覧に新しいプロジェクトが追加
- 「プロジェクトを作成しました」の成功メッセージ表示
- データベースのprojectテーブルに新レコード追加

### 手順2: タスク-プロジェクト連携テスト
1. /tasks/create にアクセス
2. プロジェクト選択で「テストプロジェクト」を選択
3. その他の必須項目を入力して作成
4. プロジェクト詳細ページでタスクが表示されるか確認

**期待結果**:
- タスクにプロジェクトが正しく関連付けられる
- プロジェクト詳細ページでタスクが表示される
```

## 🎯 問題40: ハンズオン形式演習の実装

### 段階的コーディング演習システム

#### レベル1: 穴埋め演習

```python
# Day 3: タスク作成機能 - 穴埋め問題
@task_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    form = ___________()  # 1. 適切なフォームクラスを記入
    
    if form.validate_on_submit():
        task = Task(
            title=form.title.data,
            description=form._____________.data,  # 2. 説明フィールド名を記入
            user_id=___________.id  # 3. 現在のユーザーIDの取得方法
        )
        
        db.session.___(task)  # 4. データベースに追加するメソッド
        db.session._______()  # 5. 変更をコミットするメソッド
        
        flash('タスクを作成しました！', '________')  # 6. 成功メッセージの種類
        return redirect(url_for('task.index'))
    
    return render_template('task/create.html', form=form)

# 解答
# 1. TaskForm
# 2. description
# 3. current_user
# 4. add
# 5. commit
# 6. success
```

#### レベル2: 模倣演習

```python
# Day 5: タスク編集機能 - 模倣問題
# 以下のタスク作成機能を参考に、タスク編集機能を実装してください

# 参考コード: タスク作成
@task_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    form = TaskForm()
    if form.validate_on_submit():
        task = Task(
            title=form.title.data,
            description=form.description.data,
            user_id=current_user.id
        )
        db.session.add(task)
        db.session.commit()
        flash('タスクを作成しました！', 'success')
        return redirect(url_for('task.index'))
    return render_template('task/create.html', form=form)

# 演習: 以下のタスク編集機能を完成させてください
@task_bp.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit(id):
    task = Task.query.get_or_404(id)
    
    # 権限チェック（自分のタスクのみ編集可能）
    if task.user_id != current_user.id:
        flash('他のユーザーのタスクは編集できません', 'danger')
        return redirect(url_for('task.index'))
    
    # ここから演習：フォーム処理を実装してください
    # ヒント1: フォームに既存のデータを設定する方法は？
    # ヒント2: フォームが送信された場合の処理は？
    # ヒント3: 更新完了後のリダイレクト先は？
```

#### レベル3: 応用演習

```python
# Day 8: プロジェクト管理 - 応用問題
# 要件に基づいて機能を設計・実装してください

"""
要件:
1. プロジェクトメンバー管理機能を実装してください
2. プロジェクト作成者は他のユーザーをメンバーとして追加できます
3. メンバーはプロジェクトのタスクを閲覧・編集できます
4. 作成者のみがメンバーの追加・削除、プロジェクトの削除が可能です

実装すべき機能:
- ProjectMember モデルの作成
- メンバー追加フォームの実装
- 権限チェック機能
- メンバー一覧表示機能
"""

# 実装テンプレート
class ProjectMember(db.Model):
    # TODO: 必要なフィールドを定義してください
    pass

@project_bp.route('/<int:project_id>/members/add', methods=['GET', 'POST'])
@login_required
def add_member(project_id):
    # TODO: メンバー追加機能を実装してください
    pass

def check_project_permission(project, user, required_role='member'):
    # TODO: プロジェクト権限チェック関数を実装してください
    pass
```

#### レベル4: 創造演習

```python
# Day 12: 検索機能 - 創造問題
# 自由な発想で高度な検索機能を実装してください

"""
チャレンジ課題:
以下の高度な検索機能のうち、1つ以上を選択して実装してください

1. 全文検索機能
   - タスクの内容を全文検索できる機能
   - 検索結果のハイライト表示

2. 高度フィルター機能
   - 複数条件での絞り込み検索
   - 日付範囲、ステータス、担当者での複合検索

3. 検索履歴機能
   - ユーザーの検索履歴を保存
   - よく使われる検索条件の提案

4. 関連検索機能
   - 類似タスクの提案
   - タグベースの関連検索

実装方針を自由に設計し、コードを作成してください。
"""

# 実装例の開始点
class SearchHistory(db.Model):
    # 検索履歴を保存するモデル設計
    pass

@search_bp.route('/advanced')
@login_required
def advanced_search():
    # 高度検索画面の実装
    pass
```

### 3段階演習システムの具体例

#### Day 4: タスク一覧機能の3段階演習

**基礎演習（20分）**
```python
# 演習1-1: 基本的なタスク一覧表示
@task_bp.route('/')
@login_required
def index():
    # TODO: 現在のユーザーのタスクを全て取得してください
    # ヒント: Task.query.filter_by(user_id=current_user.id).all()
    pass
```

**応用演習（30分）**
```python
# 演習1-2: ページネーション付きタスク一覧
@task_bp.route('/')
@login_required
def index():
    page = request.args.get('page', 1, type=int)
    # TODO: ページネーション機能を実装してください
    # ヒント: paginate()メソッドを使用
    pass
```

**発展演習（45分）**
```python
# 演習1-3: ソート・フィルター機能付きタスク一覧
@task_bp.route('/')
@login_required
def index():
    # TODO: 以下の機能を実装してください
    # 1. ステータスでのフィルタリング
    # 2. 作成日・期限日でのソート
    # 3. 検索キーワードでの絞り込み
    pass
```

### チャレンジ課題システム

各章に「チャレンジ課題」を追加し、より高度な実装を促す：

#### Day 6: ダッシュボード機能 チャレンジ課題

```python
# 🏆 チャレンジ課題: インタラクティブダッシュボード
"""
基本のダッシュボードを拡張して、以下の機能を追加してください：

1. リアルタイム更新機能
   - AJAX を使ってページリロードなしで統計を更新

2. グラフ表示機能  
   - Chart.js を使って進捗を可視化

3. カスタマイズ機能
   - ユーザーが表示項目を選択可能

4. エクスポート機能
   - 統計データをCSVで出力

実装のヒント:
- Flask-SocketIO でリアルタイム通信
- Chart.js CDN: https://cdn.jsdelivr.net/npm/chart.js
- pandas で CSV 出力
"""

# 実装開始点
from flask_socketio import SocketIO, emit
import pandas as pd

@dashboard_bp.route('/api/stats')
@login_required
def get_stats_api():
    # TODO: AJAX用のAPI実装
    pass

@dashboard_bp.route('/export/csv')
@login_required
def export_csv():
    # TODO: CSV出力機能実装
    pass
```

<function_calls>
<invoke name="TodoWrite">
<parameter name="todos">[{"content": "\u6307\u5b9a\u3055\u308c\u305f\u554f\u984c\u70b91-15\u306e\u6539\u5584\u6848\u3092\u4f5c\u6210\u3059\u308b", "status": "completed", "activeForm": "\u6307\u5b9a\u3055\u308c\u305f\u554f\u984c\u70b91-15\u306e\u6539\u5584\u6848\u3092\u4f5c\u6210\u3057\u3066\u3044\u307e\u3059"}, {"content": "\u6307\u5b9a\u3055\u308c\u305f\u554f\u984c\u70b930-37\u306e\u6539\u5584\u6848\u3092\u4f5c\u6210\u3059\u308b", "status": "completed", "activeForm": "\u6307\u5b9a\u3055\u308c\u305f\u554f\u984c\u70b930-37\u306e\u6539\u5584\u6848\u3092\u4f5c\u6210\u3057\u3066\u3044\u307e\u3059"}, {"content": "\u6307\u5b9a\u3055\u308c\u305f\u554f\u984c\u70b939, 40\u306e\u6539\u5584\u6848\u3092\u4f5c\u6210\u3059\u308b", "status": "completed", "activeForm": "\u6307\u5b9a\u3055\u308c\u305f\u554f\u984c\u70b939, 40\u306e\u6539\u5584\u6848\u3092\u4f5c\u6210\u3057\u3066\u3044\u307e\u3059"}, {"content": "\u6307\u5b9a\u3055\u308c\u305f\u554f\u984c\u70b947-56\u306e\u6539\u5584\u6848\u3092\u4f5c\u6210\u3059\u308b", "status": "in_progress", "activeForm": "\u6307\u5b9a\u3055\u308c\u305f\u554f\u984c\u70b947-56\u306e\u6539\u5584\u6848\u3092\u4f5c\u6210\u3057\u3066\u3044\u307e\u3059"}, {"content": "\u6307\u5b9a\u3055\u308c\u305f\u554f\u984c\u70b962, 63\u306e\u6539\u5584\u6848\u3092\u4f5c\u6210\u3059\u308b", "status": "pending", "activeForm": "\u6307\u5b9a\u3055\u308c\u305f\u554f\u984c\u70b962, 63\u306e\u6539\u5584\u6848\u3092\u4f5c\u6210\u3057\u3066\u3044\u307e\u3059"}]