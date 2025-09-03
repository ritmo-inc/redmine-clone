---
marp: true
theme: default
class:
  - lead
  - invert

style: |
  .report-hero {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    padding: 30px;
    border-radius: 15px;
    margin: 20px 0;
    text-align: center;
    box-shadow: 0 10px 30px rgba(102, 126, 234, 0.3);
  }
  .highlight {
    background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
    color: white;
    padding: 20px;
    border-radius: 12px;
    margin: 20px 0;
    box-shadow: 0 8px 25px rgba(240, 147, 251, 0.25);
  }
  .code-elegant {
    background: linear-gradient(135deg, #2d3748 0%, #1a1a1a 100%);
    color: #f7fafc;
    padding: 20px;
    border-radius: 10px;
    margin: 15px 0;
    border-left: 4px solid #667eea;
  }
  .insight-box {
    background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
    color: white;
    padding: 15px;
    border-radius: 8px;
    margin: 15px 0;
    box-shadow: 0 6px 20px rgba(79, 172, 254, 0.2);
  }
---

# Day 17: 📊 作業レポート機能

<div class="report-hero">

## 今日学ぶこと 🎯

**作業レポート機能を作って、自分の作業状況を数字で確認できるようにする**

データの力で自分の成長を可視化！進捗をグラフィカルに追跡しよう！

---

### 📊 実装ステップ一覧

| パート | 内容 | ステップ数 | 所要時間 |
|--------|------|-----------|----------|
| **Part 1** | レポート機能作成 | 3ステップ | 25分 |
| **Part 2** | 統計表示テンプレート | 2ステップ | 20分 |
| **Part 3** | データ計算処理 | 2ステップ | 15分 |
| **合計** | - | **7ステップ** | **約60分** |

---

### 📊 作業レポート機能概要

| 機能名 | 用途 | 表示内容 | 実装方法 |
|--------|------|----------|----------|
| **基本統計** | 個人の作業状況把握 | 総タスク数・完了数・完了率 | Pythonリスト処理 |
| **カード表示** | 視覚的な数値表示 | BootstrapカードUI | HTML/CSS |
| **進捗バー** | 完了率の直感表示 | パーセンテージバー | Bootstrapプログレスバー |
| **日付表示** | レポート日時表示 | 日本語形式 | Python datetime |

---

### 🔢 データ処理技術

| 技術要素 | 実装方法 | 用途 |
|---------|----------|------|
| **リスト内包表記** | `[t for t in tasks if condition]` | 条件付きカウント |
| **ゼロ除算対策** | `if total > 0` チェック | エラー回避 |
| **数値丸め** | `round(value, 1)` | 小数点表示制御 |
| **日付フォーマット** | `strftime('%Y年%m月%d日')` | 日本語表示 |

</div>

---

## なぜこれを学ぶのか？ 🤔

<div class="highlight">

**🎮 ゲーム感覚のモチベーション**

ゲームの経験値バーと同じで、**進捗が数字で見える**とやる気が出ます！

- 「10 個中 7 個完了した」→ **あと 3 個頑張れば終わり！**
- 「完了率 70%」→ **もうちょっとで 8 割達成！**

このように**進捗の見える化**は、モチベーション維持の基本テクニックです。

</div>

---

## 実装内容 🛠️

### ステップ 1: レポート機能を作る

<div class="code-elegant">

シンプルなレポート機能を`app/routes/report.py`に実装：

```python
from datetime import datetime, timedelta
from flask import Blueprint, render_template
from flask_login import current_user, login_required
from app.models.task import Task, TaskStatus

# Blueprint（機能のまとまり）を作成
report_bp = Blueprint("report", __name__, url_prefix="/report")

@report_bp.route("/")
@login_required
def index():
    """基本的な統計を計算して表示"""

    # 自分が担当しているタスクを取得
    my_tasks = Task.query.filter_by(assignee_id=current_user.id).all()

    # 基本統計を計算
    total_tasks = len(my_tasks)
    completed_tasks = len([t for t in my_tasks if t.status == TaskStatus.DONE])

    # 完了率を計算（0で割らないように注意）
    completion_rate = 0
    if total_tasks > 0:
        completion_rate = round((completed_tasks / total_tasks) * 100, 1)

    return render_template(
        "report/simple_dashboard.html",
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
        completion_rate=completion_rate,
        today=datetime.now().strftime('%Y年%m月%d日')
    )
```

</div>

### ステップ 2: 表示用のテンプレートを作る

統計を Bootstrap カードできれいに表示：

<div class="code-block">

```html
<!-- app/templates/report/dashboard.html -->
{% extends "base.html" %} {% block content %}
<div class="container mt-4">
  <h1><i class="bi bi-graph-up"></i> 作業レポート</h1>
  <p class="text-muted mb-4">{{ today }} の作業状況</p>

  <!-- 基本統計カード -->
  <div class="row mb-4">
    <div class="col-md-3">
      <div class="card text-center">
        <div class="card-body">
          <h5 class="card-title">総タスク数</h5>
          <h2 class="text-primary">{{ total_tasks }}</h2>
          <p class="card-text">件</p>
        </div>
      </div>
    </div>

    <div class="col-md-3">
      <div class="card text-center">
        <div class="card-body">
          <h5 class="card-title">完了タスク</h5>
          <h2 class="text-success">{{ completed_tasks }}</h2>
          <p class="card-text">件</p>
        </div>
      </div>
    </div>

    <div class="col-md-3">
      <div class="card text-center">
        <div class="card-body">
          <h5 class="card-title">完了率</h5>
          <h2 class="text-info">{{ completion_rate }}%</h2>
        </div>
      </div>
    </div>
  </div>
</div>
{% endblock %}
```

</div>

## <!-- 完了タスク数 -->

## ポイント解説 💡

<div class="highlight">

**今日学んだ重要な概念**

</div>

### 1. **リスト内包表記を使った条件付きカウント**

```python
# 条件に合うアイテムだけを数える
completed_tasks = len([t for t in my_tasks if t.status == TaskStatus.DONE])

# これは以下と同じ意味：
completed_tasks = 0
for t in my_tasks:
    if t.status == TaskStatus.DONE:
        completed_tasks += 1
```

### 2. **ゼロ除算エラー対策**

```python
# 0で割るとエラーになるので、事前に確認
completion_rate = 0
if total_tasks > 0:
    completion_rate = round((completed_tasks / total_tasks) * 100, 1)
```

### 3. **日付の表示形式**

```python
# datetime.now().strftime() で日付を好きな形式に変換
today = datetime.now().strftime('%Y年%m月%d日')
# 結果: "2024年01月15日" のような形式
```

---

## 動作確認 ✅

### 1. レポートページにアクセス

ブラウザで `http://localhost:5000/report` にアクセスして：

- 総タスク数が表示される
- 完了タスク数が表示される
- 完了率（パーセンテージ）が表示される
- プログレスバーが表示される

### 2. 週次レポート機能

`http://localhost:5000/report/weekly` で：

- 今週作成したタスク数
- 今週完了したタスク数
- 振り返りメッセージが条件によって変化

---

## 今日の振り返り 🎉

<div class="success">

**🎯 今日達成したこと**

- 統計計算を理解
- Bootstrap カードでのデータ表示
- 条件分岐を使った動的メッセージ
- 日付計算の基礎
- テンプレートでの条件分岐

</div>

**今日のキーワード:**

- `len()` - リストの長さを取得
- `list comprehension` - リスト内包表記
- `strftime()` - 日付フォーマット
- `round()` - 小数点の四捨五入

---

## 次回予告 📅

**Day 18: 🔐 権限システム**

ユーザーが「管理者」か「一般ユーザー」かを区別して、管理者だけができる機能を作ります！

---

## サポート情報 🆘

**困ったときは:**

1. 統計が表示されない → データベースにタスクが登録されているか確認
2. ページが見つからない → report_bp がアプリに登録されているか確認
3. エラーが出る → ログイン状態でアクセスしているか確認

**ログの確認:**

```bash
# アプリケーション実行中のログを確認
tail -f instance/logs/app.log
```

```python
# ❌ 危険：total_tasksが0だとエラーになる
completion_rate = completed_tasks / total_tasks * 100

# ✅ 安全：0の場合は0%として扱う
completion_rate = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0
```

### 3. **視覚的なフィードバック**

- 数字だけでなく、**色とアイコン**で直感的に理解できるように
- Bootstrap の`bg-primary`、`bg-success`などで色分け

統計はテストの成績表と同じです。**数字で現状を把握することで、次に何を勉強すべきかが見えてきます**。

---

## 今日の成果確認

このステップで学んだ機能の動作確認：

| 確認項目 | URL | 期待する動作 |
|---------|-----|-------------|
| **レポートページ** | http://localhost:5000/report | 統計カードが表示される |
| **基本統計** | ダッシュボード | 総タスク数・完了数・完了率が表示 |
| **進捗バー** | 統計カード | 完了率がパーセンテージで表示 |
| **日付表示** | レポートヘッダー | 日本語形式で日付が表示 |
