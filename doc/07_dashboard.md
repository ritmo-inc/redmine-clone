# Day 7: 🏠 自分だけのダッシュボード

---

## 今日のゴール

今日のタスク数や進捗を表示する個人専用ダッシュボードを完成させ、「プロのアプリみたいな見た目」を実現する

---

## なぜこれを学ぶのか？

ダッシュボードは「情報の司令塔」です。一目で現在の状況が分かる画面があることで、プロが使うアプリケーションのような感覚を体験できます。Week 1 の集大成として、これまで学んだ全ての技術を統合します。

---

## 実装内容

### 1. ダッシュボードのルート実装

```python
# app/routes/main.py の強化
from datetime import datetime, date, timedelta
from flask import Blueprint, render_template
from flask_login import login_required, current_user
from sqlalchemy import func

from app import db
from app.models.simple_models import SimpleNote, SimpleTodo

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    """トップページ"""
    return render_template('index.html')

@main_bp.route('/dashboard')
@login_required
def dashboard():
    """個人ダッシュボード"""
    today = date.today()

    # 今日作成されたタスク
    today_todos = SimpleTodo.query.filter(
        func.date(SimpleTodo.created_at) == today
    ).all()

    # 今日完了したタスク
    today_completed = SimpleTodo.query.filter(
        func.date(SimpleTodo.completed_at) == today
    ).all()

    # 全体統計
    total_todos = SimpleTodo.query.count()
    total_completed = SimpleTodo.query.filter_by(is_completed=True).count()
    total_pending = total_todos - total_completed

    # 今週の統計（月曜日開始）
    week_start = today - timedelta(days=today.weekday())
    week_todos = SimpleTodo.query.filter(
        SimpleTodo.created_at >= week_start
    ).count()

    week_completed = SimpleTodo.query.filter(
        SimpleTodo.completed_at >= week_start
    ).count()

    # 最近のメモ
    recent_notes = SimpleNote.query.order_by(
        SimpleNote.created_at.desc()
    ).limit(5).all()

    # 最近のタスク（未完了）
    recent_todos = SimpleTodo.query.filter_by(
        is_completed=False
    ).order_by(SimpleTodo.created_at.desc()).limit(5).all()

    # 最近完了したタスク
    recent_completed = SimpleTodo.query.filter_by(
        is_completed=True
    ).order_by(SimpleTodo.completed_at.desc()).limit(3).all()

    # 時間帯別の挨拶
    current_hour = datetime.now().hour
    if 5 <= current_hour < 12:
        greeting = "おはようございます"
        greeting_icon = "🌅"
    elif 12 <= current_hour < 18:
        greeting = "こんにちは"
        greeting_icon = "☀️"
    else:
        greeting = "こんばんは"
        greeting_icon = "🌙"

    # 今日の達成度メッセージ
    if len(today_completed) >= 3:
        achievement_message = "🏆 今日は素晴らしい成果ですね！"
    elif len(today_completed) >= 1:
        achievement_message = "👍 今日も順調に進んでいます！"
    elif len(today_todos) > 0:
        achievement_message = "💪 今日も新しいタスクに取り組んでいますね！"
    else:
        achievement_message = "🌟 新しい一日を始めましょう！"

    context = {
        'greeting': greeting,
        'greeting_icon': greeting_icon,
        'achievement_message': achievement_message,
        'today_todos': today_todos,
        'today_completed': today_completed,
        'total_todos': total_todos,
        'total_completed': total_completed,
        'total_pending': total_pending,
        'week_todos': week_todos,
        'week_completed': week_completed,
        'recent_notes': recent_notes,
        'recent_todos': recent_todos,
        'recent_completed': recent_completed,
        'today': today
    }

    return render_template('dashboard.html', **context)

@main_bp.route('/home')
@login_required
def home():
    """ホームページ（ダッシュボードにリダイレクト）"""
    return redirect(url_for('main.dashboard'))
```

### 2. プロフェッショナルなダッシュボードテンプレート

```html
<!-- app/templates/dashboard.html -->
{% extends "base.html" %} {% block title %}🏠 ダッシュボード{% endblock %} {%
block extra_css %}
<style>
  .dashboard-card {
    transition: transform 0.2s ease, box-shadow 0.2s ease;
    border: none;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  }

  .dashboard-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 15px rgba(0, 0, 0, 0.15);
  }

  .stat-card {
    background: linear-gradient(
      135deg,
      var(--bs-primary) 0%,
      var(--bs-info) 100%
    );
    color: white;
    border-radius: 15px;
  }

  .achievement-banner {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    border-radius: 15px;
    padding: 1.5rem;
  }

  .quick-action-btn {
    border-radius: 50px;
    padding: 0.75rem 1.5rem;
    font-weight: 600;
    transition: all 0.3s ease;
  }

  .quick-action-btn:hover {
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  }

  .progress-ring {
    width: 120px;
    height: 120px;
  }

  .recent-item {
    border-left: 4px solid var(--bs-primary);
    background: #f8f9fa;
    transition: background 0.2s ease;
  }

  .recent-item:hover {
    background: #e9ecef;
  }

  .widget-header {
    border-bottom: 2px solid var(--bs-primary);
    padding-bottom: 0.5rem;
    margin-bottom: 1rem;
  }
</style>
{% endblock %} {% block content %}
<div class="container-fluid">
  <!-- ヘッダー -->
  <div class="row mb-4">
    <div class="col-md-12">
      <div class="achievement-banner">
        <div class="row align-items-center">
          <div class="col-md-8">
            <h2 class="mb-0">{{ greeting_icon }} {{ greeting }}！</h2>
            <p class="mb-0 mt-2">{{ achievement_message }}</p>
          </div>
          <div class="col-md-4 text-end">
            <div class="d-flex justify-content-end">
              <a
                href="{{ url_for('simple.todos_new') }}"
                class="btn btn-light quick-action-btn me-2"
              >
                ➕ タスク追加
              </a>
              <a
                href="{{ url_for('simple.notes_new') }}"
                class="btn btn-outline-light quick-action-btn"
              >
                📝 メモ作成
              </a>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>

  <!-- 統計カード -->
  <div class="row mb-4">
    <div class="col-md-3">
      <div class="card dashboard-card stat-card">
        <div class="card-body text-center">
          <h3 class="mb-0">{{ total_todos }}</h3>
          <p class="mb-0">📝 総タスク数</p>
        </div>
      </div>
    </div>
    <div class="col-md-3">
      <div class="card dashboard-card stat-card">
        <div class="card-body text-center">
          <h3 class="mb-0">{{ total_completed }}</h3>
          <p class="mb-0">✅ 完了済み</p>
        </div>
      </div>
    </div>
    <div class="col-md-3">
      <div class="card dashboard-card stat-card">
        <div class="card-body text-center">
          <h3 class="mb-0">{{ total_pending }}</h3>
          <p class="mb-0">⏰ 残りタスク</p>
        </div>
      </div>
    </div>
    <div class="col-md-3">
      <div class="card dashboard-card stat-card">
        <div class="card-body text-center">
          <h3 class="mb-0">{{ len(today_completed) }}</h3>
          <p class="mb-0">🎯 今日の完了</p>
        </div>
      </div>
    </div>
  </div>

  <!-- 今日の進捗 -->
  {% if today_todos or today_completed %}
  <div class="row mb-4">
    <div class="col-md-6">
      <div class="card dashboard-card">
        <div class="card-body">
          <h5 class="widget-header">📊 今日の進捗</h5>
          {% set today_total = len(today_todos) + len(today_completed) %} {% set
          today_rate = (len(today_completed) / today_total * 100) if today_total
          > 0 else 0 %}

          <div class="d-flex align-items-center">
            <div class="me-4">
              <div class="progress-ring position-relative">
                <svg class="progress-ring" width="120" height="120">
                  <circle
                    cx="60"
                    cy="60"
                    r="50"
                    fill="none"
                    stroke="#e9ecef"
                    stroke-width="8"
                  />
                  <circle
                    cx="60"
                    cy="60"
                    r="50"
                    fill="none"
                    stroke="#28a745"
                    stroke-width="8"
                    stroke-dasharray="{{ 314 * today_rate / 100 }} 314"
                    stroke-linecap="round"
                    transform="rotate(-90 60 60)"
                  />
                </svg>
                <div
                  class="position-absolute top-50 start-50 translate-middle text-center"
                >
                  <h6 class="mb-0">{{ "%.0f"|format(today_rate) }}%</h6>
                  <small class="text-muted">完了</small>
                </div>
              </div>
            </div>
            <div class="flex-grow-1">
              <p><strong>今日作成:</strong> {{ len(today_todos) }}件</p>
              <p><strong>今日完了:</strong> {{ len(today_completed) }}件</p>
              {% if today_rate == 100 %}
              <p class="text-success">
                <strong>🎉 今日のタスク全完了！</strong>
              </p>
              {% elif today_rate >= 75 %}
              <p class="text-info"><strong>💪 素晴らしい進捗です！</strong></p>
              {% elif today_rate >= 50 %}
              <p class="text-warning">
                <strong>👍 順調に進んでいます！</strong>
              </p>
              {% endif %}
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="col-md-6">
      <div class="card dashboard-card">
        <div class="card-body">
          <h5 class="widget-header">📈 今週の活動</h5>
          <div class="row text-center">
            <div class="col-6">
              <h4 class="text-primary">{{ week_todos }}</h4>
              <small class="text-muted">新規タスク</small>
            </div>
            <div class="col-6">
              <h4 class="text-success">{{ week_completed }}</h4>
              <small class="text-muted">完了タスク</small>
            </div>
          </div>
          <div class="mt-3">
            {% set week_rate = (week_completed / week_todos * 100) if week_todos
            > 0 else 0 %}
            <div class="progress">
              <div
                class="progress-bar bg-success"
                style="width: {{ week_rate }}%"
              ></div>
            </div>
            <div class="text-center mt-2">
              <small class="text-muted"
                >今週の完了率: {{ "%.1f"|format(week_rate) }}%</small
              >
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
  {% endif %}

  <!-- 最近の活動 -->
  <div class="row">
    <!-- 未完了タスク -->
    <div class="col-md-4">
      <div class="card dashboard-card">
        <div class="card-body">
          <h5 class="widget-header">⏰ 最近のタスク</h5>
          {% if recent_todos %} {% for todo in recent_todos %}
          <div class="recent-item p-2 mb-2 rounded">
            <div class="d-flex justify-content-between align-items-center">
              <div class="flex-grow-1">
                <small class="text-muted"
                  >{{ todo.created_at.strftime('%m/%d %H:%M') }}</small
                >
                <div>
                  {{ todo.text[:30] }}{% if todo.text|length > 30 %}...{% endif
                  %}
                </div>
              </div>
              <a
                href="{{ url_for('simple.todos_list') }}"
                class="btn btn-sm btn-outline-primary"
              >
                →
              </a>
            </div>
          </div>
          {% endfor %}
          <div class="text-center mt-3">
            <a
              href="{{ url_for('simple.todos_list') }}"
              class="btn btn-primary btn-sm"
            >
              すべて見る
            </a>
          </div>
          {% else %}
          <div class="text-center text-muted">
            <p>タスクがありません</p>
            <a
              href="{{ url_for('simple.todos_new') }}"
              class="btn btn-primary btn-sm"
            >
              最初のタスクを作成
            </a>
          </div>
          {% endif %}
        </div>
      </div>
    </div>

    <!-- 完了済みタスク -->
    <div class="col-md-4">
      <div class="card dashboard-card">
        <div class="card-body">
          <h5 class="widget-header">🎉 最近の完了</h5>
          {% if recent_completed %} {% for todo in recent_completed %}
          <div class="recent-item p-2 mb-2 rounded">
            <div class="d-flex align-items-center">
              <span class="text-success me-2">✅</span>
              <div class="flex-grow-1">
                <small class="text-muted"
                  >{{ todo.completed_at.strftime('%m/%d %H:%M') }}</small
                >
                <div class="text-decoration-line-through text-muted">
                  {{ todo.text[:25] }}{% if todo.text|length > 25 %}...{% endif
                  %}
                </div>
              </div>
            </div>
          </div>
          {% endfor %} {% else %}
          <div class="text-center text-muted">
            <p>完了したタスクがありません</p>
          </div>
          {% endif %}
        </div>
      </div>
    </div>

    <!-- 最近のメモ -->
    <div class="col-md-4">
      <div class="card dashboard-card">
        <div class="card-body">
          <h5 class="widget-header">📝 最近のメモ</h5>
          {% if recent_notes %} {% for note in recent_notes %}
          <div class="recent-item p-2 mb-2 rounded">
            <div class="d-flex justify-content-between align-items-center">
              <div class="flex-grow-1">
                <small class="text-muted"
                  >{{ note.created_at.strftime('%m/%d %H:%M') }}</small
                >
                <div>
                  <strong
                    >{{ note.title[:20] }}{% if note.title|length > 20 %}...{%
                    endif %}</strong
                  >
                </div>
                {% if note.content %}
                <small class="text-muted"
                  >{{ note.content[:30] }}{% if note.content|length > 30 %}...{%
                  endif %}</small
                >
                {% endif %}
              </div>
              <a
                href="{{ url_for('simple.notes_list') }}"
                class="btn btn-sm btn-outline-secondary"
              >
                →
              </a>
            </div>
          </div>
          {% endfor %}
          <div class="text-center mt-3">
            <a
              href="{{ url_for('simple.notes_list') }}"
              class="btn btn-secondary btn-sm"
            >
              すべて見る
            </a>
          </div>
          {% else %}
          <div class="text-center text-muted">
            <p>メモがありません</p>
            <a
              href="{{ url_for('simple.notes_new') }}"
              class="btn btn-secondary btn-sm"
            >
              最初のメモを作成
            </a>
          </div>
          {% endif %}
        </div>
      </div>
    </div>
  </div>
</div>
{% endblock %}
```

### 3. ナビゲーションの更新

```html
<!-- app/templates/includes/navbar.html の更新 -->
<nav class="navbar navbar-expand-lg navbar-dark bg-primary">
  <div class="container">
    <a class="navbar-brand" href="{{ url_for('main.index') }}">
      📋 タスク管理アプリ
    </a>

    <button
      class="navbar-toggler"
      type="button"
      data-bs-toggle="collapse"
      data-bs-target="#navbarNav"
    >
      <span class="navbar-toggler-icon"></span>
    </button>

    <div class="collapse navbar-collapse" id="navbarNav">
      <ul class="navbar-nav me-auto">
        {% if current_user.is_authenticated %}
        <li class="nav-item">
          <a class="nav-link" href="{{ url_for('main.dashboard') }}">
            🏠 ダッシュボード
          </a>
        </li>
        <li class="nav-item">
          <a class="nav-link" href="{{ url_for('simple.todos_list') }}">
            ✅ タスク
          </a>
        </li>
        <li class="nav-item">
          <a class="nav-link" href="{{ url_for('simple.notes_list') }}">
            📝 メモ
          </a>
        </li>
        {% endif %}
      </ul>

      <ul class="navbar-nav">
        {% if current_user.is_authenticated %}
        <li class="nav-item dropdown">
          <a
            class="nav-link dropdown-toggle"
            href="#"
            role="button"
            data-bs-toggle="dropdown"
          >
            👤 {{ current_user.display_name if current_user.display_name else
            'ユーザー' }}
          </a>
          <ul class="dropdown-menu">
            <li>
              <a class="dropdown-item" href="{{ url_for('main.dashboard') }}">
                🏠 ダッシュボード
              </a>
            </li>
            <li><hr class="dropdown-divider" /></li>
            <li>
              <a class="dropdown-item" href="{{ url_for('auth.logout') }}">
                🚪 ログアウト
              </a>
            </li>
          </ul>
        </li>
        {% else %}
        <li class="nav-item">
          <a class="nav-link" href="{{ url_for('auth.login') }}">
            🔑 ログイン
          </a>
        </li>
        <li class="nav-item">
          <a class="nav-link" href="{{ url_for('auth.register') }}">
            👤 新規登録
          </a>
        </li>
        {% endif %}
      </ul>
    </div>
  </div>
</nav>
```

### 4. トップページの更新

```html
<!-- app/templates/index.html -->
{% extends "base.html" %} {% block title %}📋 タスク管理アプリ{% endblock %} {%
block content %}
<div class="container">
  <div class="row align-items-center min-vh-100">
    <div class="col-md-6">
      <h1 class="display-4 mb-4">📋 あなた専用の<br />タスク管理アプリ</h1>
      <p class="lead mb-4">
        シンプルで使いやすいタスク管理で、毎日の生産性を向上させましょう。
        メモ機能とTo-Doリストで、あなたの「やりたいこと」を確実に実現します。
      </p>

      {% if current_user.is_authenticated %}
      <div class="d-grid gap-2 d-md-flex">
        <a
          href="{{ url_for('main.dashboard') }}"
          class="btn btn-primary btn-lg me-md-2"
        >
          🏠 ダッシュボードへ
        </a>
        <a
          href="{{ url_for('simple.todos_list') }}"
          class="btn btn-outline-primary btn-lg"
        >
          ✅ タスクを見る
        </a>
      </div>
      {% else %}
      <div class="d-grid gap-2 d-md-flex">
        <a
          href="{{ url_for('auth.register') }}"
          class="btn btn-primary btn-lg me-md-2"
        >
          🚀 無料で始める
        </a>
        <a
          href="{{ url_for('auth.login') }}"
          class="btn btn-outline-primary btn-lg"
        >
          🔑 ログイン
        </a>
      </div>
      {% endif %}
    </div>

    <div class="col-md-6">
      <div class="text-center">
        <!-- 機能紹介カード -->
        <div class="row g-3">
          <div class="col-md-6">
            <div class="card h-100">
              <div class="card-body text-center">
                <h2>📝</h2>
                <h6>メモ機能</h6>
                <small class="text-muted">思いついたアイデアを素早く記録</small>
              </div>
            </div>
          </div>
          <div class="col-md-6">
            <div class="card h-100">
              <div class="card-body text-center">
                <h2>✅</h2>
                <h6>タスク管理</h6>
                <small class="text-muted">やることリストで生産性向上</small>
              </div>
            </div>
          </div>
          <div class="col-md-6">
            <div class="card h-100">
              <div class="card-body text-center">
                <h2>📊</h2>
                <h6>進捗管理</h6>
                <small class="text-muted">達成度を視覚的に確認</small>
              </div>
            </div>
          </div>
          <div class="col-md-6">
            <div class="card h-100">
              <div class="card-body text-center">
                <h2>🏠</h2>
                <h6>ダッシュボード</h6>
                <small class="text-muted">全ての情報を一目で把握</small>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</div>

<style>
  .min-vh-100 {
    min-height: 100vh;
    padding: 2rem 0;
  }

  .card {
    transition: transform 0.2s ease;
    border: none;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  }

  .card:hover {
    transform: translateY(-2px);
  }
</style>
{% endblock %}
```

---

## ポイント解説

### 1. ダッシュボード設計の原則

効果的なダッシュボードには以下の要素が必要です：

- **一覧性**: 重要な情報が一目で分かる
- **アクション**: すぐに次の行動が取れる
- **パーソナライゼーション**: ユーザーに合わせた情報表示

**例え話**: 車の運転席のように、「現在の状況」と「次にできる操作」が一目で分かる設計です。

### 2. データの可視化

```python
{% set today_rate = (len(today_completed) / today_total * 100) if today_total > 0 else 0 %}
```

数字だけでなく、進捗バーや円グラフで視覚的に表現することで直感的に理解できます。

**例え話**: 体重計の数字よりも、グラフの方が変化が分かりやすいのと同じです。

### 3. 時間軸での情報整理

- **今日**: 今日作成・完了したタスク
- **今週**: 今週の活動まとめ
- **最近**: 最新の活動履歴

**例え話**: 新聞の「1 面（重要）」「社会面（全体）」「地域面（身近）」のように、情報を整理して提示しています。

---

## 今日の成果

以下の手順で動作確認をしてください：

### 動作確認手順

1. **サーバーを起動**

   ```bash
   task run
   ```

2. **ダッシュボードの確認**

   - ログインして `/dashboard` にアクセス
   - 時間帯に応じた挨拶の表示確認
   - 統計カードの数値確認

3. **データの反映確認**

   - 新しいタスクを作成 → 統計の変化を確認
   - タスクを完了 →「今日の完了」の変化を確認
   - メモを作成 →「最近のメモ」に表示されるか確認

4. **レスポンシブデザインの確認**

   - スマートフォンサイズでの表示確認
   - カードのホバーエフェクト確認

5. **ナビゲーションの確認**
   - ダッシュボードから各機能へのアクセス
   - クイックアクションボタンの動作

### 期待される結果

- ✅ プロフェッショナルな見た目のダッシュボードが表示される
- ✅ 統計情報が正しく計算・表示される
- ✅ 時間帯に応じた挨拶が表示される
- ✅ 最近の活動が適切に表示される
- ✅ ホバーエフェクトなどの細かな演出が動作する

---

## Week 1 の総まとめ

### 🎉 この 1 週間で作ったもの

1. **Day 1**: Flask 開発環境の構築
2. **Day 2**: メモ機能（データベース操作の基本）
3. **Day 3**: ユーザー登録（認証システムの基本）
4. **Day 4**: ログイン機能（セキュリティの基本）
5. **Day 5**: To-Do リスト（CRUD 操作の完成）
6. **Day 6**: 達成感機能（UX 向上とアニメーション）
7. **Day 7**: ダッシュボード（情報統合とプロ仕様）

### 🚀 習得した技術

- **Flask**: Web アプリケーションフレームワーク
- **SQLAlchemy**: データベース操作
- **Flask-Login**: ユーザー認証
- **WTForms**: フォーム処理
- **Jinja2**: テンプレートエンジン
- **Bootstrap**: レスポンシブデザイン
- **CSS/JavaScript**: アニメーションと UX 向上

### 💪 実現した機能

- ✅ ユーザー登録・ログイン
- ✅ メモの作成・編集・削除
- ✅ タスクの作成・完了・削除
- ✅ 進捗の可視化
- ✅ 統計情報の表示
- ✅ ダッシュボードでの情報統合

---

## まとめ

Week 1 では「個人用のタスク管理アプリ」として基本機能を完成させました。ここまでで既に十分実用的なアプリケーションになっています！

**Week 2 予告**: 来週からは「チーム機能」を追加して、友達や家族と一緒にプロジェクトが組める本格的なタスク管理システムに進化させます！プロジェクト管理、担当者アサイン、期限管理など、さらに実用的な機能を学びましょう。

**今日の成果を振り返って**: 7 日間でここまで成長した自分を褒めてあげてください！🎉
