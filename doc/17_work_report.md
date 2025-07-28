# Day 17: 📊 シンプル統計機能

---

marp: true
theme: default
class:

- lead
- invert

style: |
.highlight {
background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
color: white;
padding: 20px;
border-radius: 10px;
margin: 20px 0;
}
.code-block {
background: #2d3748;
padding: 20px;
border-radius: 8px;
margin: 15px 0;
}
.success {
color: #48bb78;
}
.info {
color: #4299e1;
}

---

## 今日のゴール 🎯

ダッシュボードに**数字の統計**を追加して、**「いくつ完了した？」**が一目で分かるようにします。

---

## なぜこれを学ぶのか？ 🤔

ゲームの経験値バーと同じで、**進捗が数字で見える**とやる気が出ます！

- 「10 個中 7 個完了した」→ **あと 3 個頑張れば終わり！**
- 「完了率 70%」→ **もうちょっとで 8 割達成！**

このように**進捗の見える化**は、モチベーション維持の基本テクニックです。

---

## 実装内容 🛠️

### ステップ 1: 統計を計算する関数を確認

既に`DashboardService`で統計計算が実装されています：

<div class="code-block">

```python
# app/core/dashboard_service.py（既存のコード確認）
class DashboardService:
    @staticmethod
    def get_user_dashboard_data(user_id):
        # 基本的な統計を計算
        total_tasks = Task.query.count()
        completed_tasks = Task.query.filter_by(status=TaskStatus.DONE).count()

        # 完了率を計算（割り算の結果をパーセントに）
        completion_rate = round((completed_tasks / total_tasks * 100) if total_tasks > 0 else 0, 1)

        return {
            'total_tasks': total_tasks,
            'completed_tasks': completed_tasks,
            'completion_rate': completion_rate
        }
```

</div>

### ステップ 2: ダッシュボードのテンプレートを確認

統計カードがきれいに表示されるよう、ダッシュボードのテンプレートを確認します：

<div class="code-block">

```html
<!-- app/templates/dashboard/index.html の統計カード部分 -->
<div class="row mb-4">
  <!-- 総タスク数 -->
  <div class="col-md-3 mb-3">
    <div class="card bg-primary text-white">
      <div class="card-body text-center">
        <i class="fas fa-tasks fa-2x mb-2"></i>
        <h4>{{ total_tasks or 0 }}</h4>
        <small>総タスク数</small>
      </div>
    </div>
  </div>

  <!-- 完了タスク数 -->
  <div class="col-md-3 mb-3">
    <div class="card bg-success text-white">
      <div class="card-body text-center">
        <i class="fas fa-check-circle fa-2x mb-2"></i>
        <h4>{{ completed_tasks or 0 }}</h4>
        <small>完了タスク</small>
      </div>
    </div>
  </div>

  <!-- 完了率 -->
  <div class="col-md-3 mb-3">
    <div class="card bg-info text-white">
      <div class="card-body text-center">
        <i class="fas fa-chart-line fa-2x mb-2"></i>
        <h4>{{ completion_rate or 0 }}%</h4>
        <small>完了率</small>
      </div>
    </div>
  </div>

  <!-- 今日の作業時間 -->
  <div class="col-md-3 mb-3">
    <div class="card bg-warning text-white">
      <div class="card-body text-center">
        <i class="fas fa-clock fa-2x mb-2"></i>
        <h4>{{ today_work_hours or 0 }}h</h4>
        <small>今日の作業時間</small>
      </div>
    </div>
  </div>
</div>
```

</div>

---

## ポイント解説 💡

<div class="highlight">

**今日学んだ重要な概念**

</div>

### 1. **データ集計の基本**

```python
# カウント: 条件に合うデータの個数を数える
total_tasks = Task.query.count()
completed_tasks = Task.query.filter_by(status=TaskStatus.DONE).count()

# 割り算: パーセンテージを計算
completion_rate = round((completed_tasks / total_tasks * 100) if total_tasks > 0 else 0, 1)
```

### 2. **ゼロ除算エラー対策**

```python
# ❌ 危険：total_tasksが0だとエラーになる
completion_rate = completed_tasks / total_tasks * 100

# ✅ 安全：0の場合は0%として扱う
completion_rate = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0
```

### 3. **視覚的なフィードバック**

- 数字だけでなく、**色とアイコン**で直感的に理解できるように
- Bootstrap の`bg-primary`、`bg-success`などで色分け

往々にして、統計は競馬の成績表と同じですな。**数字で現状を把握することで、次に何をすべきかが見えてくる**というわけです。

---

## 今日の成果 🎉

動作確認してみましょう：

1. **http://localhost:5000/dashboard** でダッシュボードを表示
2. **統計カード**で数字が正しく表示されているか確認
3. タスクを作成・完了して**数字が変わる**ことを確認
4. **完了率**が正しく計算されているか確認

<div class="success">

**完成！**
これで進捗が一目で分かるダッシュボードが完成しました！

</div>

---

## まとめ ✨

- **基本統計**: カウントとパーセンテージ計算
- **エラー防止**: ゼロ除算対策の重要性
- **視覚化**: 数字＋色＋アイコンで分かりやすく
- **モチベーション**: 進捗の見える化効果

**明日は権限システムで、ユーザーの役割に応じたアクセス制御を学びます！**

<div class="info">
お疲れさまでした！数字で進捗が見えると、やる気が出ますね 🚀
</div>
