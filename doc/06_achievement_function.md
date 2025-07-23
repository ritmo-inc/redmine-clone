# Day 6: ✅ 「やった！」達成感機能

---

## 今日のゴール

タスクに「完了」チェックをつける機能を完成させ、達成感を可視化する仕組みを作る

---

## なぜこれを学ぶのか？

「完了」機能は To-Do アプリの核心です。チェックをつける瞬間の達成感は、アプリを使う楽しさの源泉。今日は状態管理とデータベース更新の基本を学びます。

**例え話**: 宿題にチェックマークをつけるような、「やったぞ！」という満足感をデジタルで実現します。

---

## 実装内容

### 1. タスクの状態管理機能の拡張

既存の SimpleTodo モデルを確認・拡張します：

```python
# app/models/simple_models.py (確認・拡張)
from datetime import datetime
from sqlalchemy import Boolean, DateTime, Integer, String, Text
from sqlalchemy.orm import mapped_column

from app import db

class SimpleTodo(db.Model):
    """シンプルなTo-Doモデル"""
    __tablename__ = 'simple_todo'

    id = mapped_column(Integer, primary_key=True)
    text = mapped_column(String(200), nullable=False)
    is_completed = mapped_column(Boolean, default=False, nullable=False)
    created_at = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    completed_at = mapped_column(DateTime, nullable=True)  # 完了日時を追加

    def mark_complete(self):
        """タスクを完了にマーク"""
        self.is_completed = True
        self.completed_at = datetime.utcnow()

    def mark_incomplete(self):
        """タスクを未完了に戻す"""
        self.is_completed = False
        self.completed_at = None

    @property
    def status_text(self):
        """状態を日本語で表示"""
        return "✅ 完了" if self.is_completed else "⏳ 進行中"

    @property
    def status_class(self):
        """CSS用のクラス名"""
        return "text-success" if self.is_completed else "text-warning"
```

### 2. 完了状態切り替えルートの実装

```python
# app/routes/simple.py (追加・確認)
@simple_bp.route("/todos/<int:todo_id>/toggle", methods=["POST"])
def todos_toggle(todo_id):
    """
    Day 6: To-Doの完了状態を切り替え
    
    これが達成感を生む魔法の機能！
    """
    todo = db.get_or_404(SimpleTodo, todo_id)
    
    if todo.is_completed:
        todo.mark_incomplete()
        flash(f"⭕ 「{todo.text}」を未完了に戻しました", "info")
    else:
        todo.mark_complete()
        flash(f"🎉 「{todo.text}」完了です！お疲れさまでした！", "success")
    
    db.session.commit()
    return redirect(url_for("simple.todos_list"))

@simple_bp.route("/todos/<int:todo_id>/quick-toggle", methods=["POST"])
def todos_quick_toggle(todo_id):
    """
    Day 6: Ajax用の高速切り替え（上級者向け）
    
    ページを更新せずに状態を切り替える
    """
    todo = db.get_or_404(SimpleTodo, todo_id)
    
    if todo.is_completed:
        todo.mark_incomplete()
        message = f"「{todo.text}」を未完了に戻しました"
        status = "incomplete"
    else:
        todo.mark_complete()
        message = f"「{todo.text}」を完了しました！"
        status = "complete"
    
    db.session.commit()
    
    # JSON形式で結果を返す（Ajax用）
    return {
        "success": True,
        "message": message,
        "status": status,
        "status_text": todo.status_text,
        "status_class": todo.status_class
    }
```

### 3. To-Do一覧テンプレートの更新

```html
<!-- app/templates/simple/todos_list.html -->
{% extends "base.html" %}

{% block title %}📋 To-Do リスト{% endblock %}

{% block content %}
<div class="container">
    <div class="row">
        <div class="col-md-8">
            <div class="d-flex justify-content-between align-items-center mb-4">
                <h1>📋 To-Do リスト</h1>
                <a href="{{ url_for('simple.todos_new') }}" class="btn btn-primary">
                    ➕ 新しいTo-Do
                </a>
            </div>

            <!-- 進捗統計 -->
            <div class="card mb-4">
                <div class="card-body">
                    <h5 class="card-title">📊 進捗状況</h5>
                    <div class="progress mb-2">
                        <div class="progress-bar" role="progressbar" 
                             style="width: {{ stats.completion_rate }}%"
                             aria-valuenow="{{ stats.completion_rate }}" 
                             aria-valuemin="0" aria-valuemax="100">
                            {{ "%.1f"|format(stats.completion_rate) }}%
                        </div>
                    </div>
                    <div class="row text-center">
                        <div class="col">
                            <h6>📋 全体</h6>
                            <span class="badge bg-secondary fs-6">{{ stats.total }}</span>
                        </div>
                        <div class="col">
                            <h6>✅ 完了</h6>
                            <span class="badge bg-success fs-6">{{ stats.completed }}</span>
                        </div>
                        <div class="col">
                            <h6>⏳ 残り</h6>
                            <span class="badge bg-warning fs-6">{{ stats.remaining }}</span>
                        </div>
                    </div>
                </div>
            </div>

            <!-- To-Do一覧 -->
            {% if todos %}
                <div class="list-group">
                    {% for todo in todos %}
                    <div class="list-group-item d-flex justify-content-between align-items-center
                                {% if todo.is_completed %}list-group-item-success{% endif %}">
                        <div class="flex-grow-1">
                            <div class="d-flex align-items-center">
                                <!-- 状態表示 -->
                                <span class="badge me-2 {{ todo.status_class }}">
                                    {{ todo.status_text }}
                                </span>
                                
                                <!-- タスクテキスト -->
                                <span class="{% if todo.is_completed %}text-decoration-line-through text-muted{% endif %}">
                                    {{ todo.text }}
                                </span>
                            </div>
                            
                            <small class="text-muted">
                                作成: {{ todo.created_at.strftime('%Y/%m/%d %H:%M') }}
                                {% if todo.completed_at %}
                                    | 完了: {{ todo.completed_at.strftime('%Y/%m/%d %H:%M') }}
                                {% endif %}
                            </small>
                        </div>

                        <!-- アクションボタン -->
                        <div class="btn-group">
                            <!-- 完了切り替えボタン -->
                            <form method="POST" action="{{ url_for('simple.todos_toggle', todo_id=todo.id) }}" 
                                  class="d-inline">
                                {% if todo.is_completed %}
                                    <button type="submit" class="btn btn-outline-warning btn-sm">
                                        ⭕ 未完了に戻す
                                    </button>
                                {% else %}
                                    <button type="submit" class="btn btn-outline-success btn-sm">
                                        ✅ 完了
                                    </button>
                                {% endif %}
                            </form>

                            <!-- 削除ボタン -->
                            <form method="POST" action="{{ url_for('simple.todos_delete', todo_id=todo.id) }}" 
                                  class="d-inline"
                                  onsubmit="return confirm('「{{ todo.text }}」を削除してよろしいですか？')">
                                <button type="submit" class="btn btn-outline-danger btn-sm">
                                    🗑️ 削除
                                </button>
                            </form>
                        </div>
                    </div>
                    {% endfor %}
                </div>
            {% else %}
                <div class="text-center py-5">
                    <h3 class="text-muted">📋 To-Do がありません</h3>
                    <p class="text-muted">最初のTo-Doを作成してみましょう！</p>
                    <a href="{{ url_for('simple.todos_new') }}" class="btn btn-primary btn-lg">
                        ➕ 最初のTo-Doを作成
                    </a>
                </div>
            {% endif %}
        </div>

        <!-- サイドバー：使い方説明 -->
        <div class="col-md-4">
            <div class="card">
                <div class="card-header">
                    <h5>💡 使い方のコツ</h5>
                </div>
                <div class="card-body">
                    <ul class="list-unstyled">
                        <li class="mb-2">
                            <strong>✅ 完了ボタン</strong><br>
                            <small class="text-muted">タスクが終わったらクリック！達成感を味わおう</small>
                        </li>
                        <li class="mb-2">
                            <strong>⭕ 未完了に戻す</strong><br>
                            <small class="text-muted">間違えて完了にした時や、やり直しの時に</small>
                        </li>
                        <li class="mb-2">
                            <strong>📊 進捗バー</strong><br>
                            <small class="text-muted">あなたの頑張りが視覚的に分かります</small>
                        </li>
                    </ul>
                </div>
            </div>

            <!-- 今日の達成ポイント -->
            {% if stats.completed > 0 %}
            <div class="card mt-3">
                <div class="card-header bg-success text-white">
                    <h5>🎉 今日の成果</h5>
                </div>
                <div class="card-body">
                    <p>
                        <strong>{{ stats.completed }}</strong> 個のタスクを完了しました！
                    </p>
                    {% if stats.completion_rate >= 100 %}
                        <p class="text-success fw-bold">
                            🏆 全タスク完了です！<br>素晴らしい成果ですね！
                        </p>
                    {% elif stats.completion_rate >= 80 %}
                        <p class="text-success">
                            🌟 もう少しで全部完了！頑張って！
                        </p>
                    {% elif stats.completion_rate >= 50 %}
                        <p class="text-info">
                            💪 順調に進んでいます！
                        </p>
                    {% endif %}
                </div>
            </div>
            {% endif %}
        </div>
    </div>
</div>

<!-- 完了時のお祝いアニメーション（上級者向け） -->
<script>
// フォーム送信時に一時的にボタンを無効化（連続クリック防止）
document.querySelectorAll('form').forEach(form => {
    form.addEventListener('submit', function() {
        const button = this.querySelector('button[type="submit"]');
        if (button) {
            button.disabled = true;
            setTimeout(() => button.disabled = false, 2000);
        }
    });
});
</script>
{% endblock %}
```

---

## ポイント解説

### 1. 状態管理の重要性

**例え話**: 電気のスイッチのように、「ON（完了）」と「OFF（未完了）」の2つの状態を管理します。

```python
# 状態の変更
todo.is_completed = True    # スイッチON
todo.is_completed = False   # スイッチOFF
```

### 2. 達成感の演出

心理学的に、「完了」の瞬間は大きな満足感を生みます：

- **視覚的フィードバック**: 色の変化、取り消し線
- **音声的フィードバック**: 成功メッセージ
- **数値的フィードバック**: 進捗率の上昇

### 3. ユーザビリティの配慮

- **誤操作の防止**: 削除時の確認ダイアログ
- **元に戻す機能**: 完了を未完了に戻せる
- **分かりやすい表示**: アイコンと色での状態表現

---

## 確認とテスト

### 1. 基本動作の確認

1. To-Doを作成
2. 「完了」ボタンをクリック
3. 取り消し線がつき、緑色になることを確認
4. 「未完了に戻す」ボタンで元に戻ることを確認
5. 進捗率が正しく計算されることを確認

### 2. エラーケースの確認

- 存在しないTo-DoのIDでアクセス → 404エラー
- 削除の確認ダイアログ → キャンセルで削除されない

---

## 今日の達成感

🎉 **素晴らしい進歩です！**

今日あなたが身につけたスキル：
- データベースの状態更新
- 条件分岐による表示制御
- ユーザーフィードバックの実装
- 達成感を生むUI設計

**明日への期待**: 明日はダッシュボード機能を作って、全体の進捗が一目で分かる「コックピット」のような画面を作ります！

---

## 次のステップ

**Day 7**: 🏠 「自分だけのダッシュボード」
- 統計情報の表示
- グラフィカルな進捗表示
- 今日のタスク数表示
- モチベーション向上の仕組み
