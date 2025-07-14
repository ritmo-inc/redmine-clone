# Day 25: データ可視化とレポート機能の強化

## 今日のゴール

プロジェクトとタスクの詳細な分析機能を追加し、管理者やプロジェクトマネージャーが効果的な意思決定を行えるよう、グラフィカルな可視化機能を実装します。

## なぜこれを学ぶのか？

現代のプロジェクト管理では、単純な一覧表示だけでなく、データを視覚的に分析できる機能が重要です。チャートやグラフを使った可視化により、プロジェクトの進捗状況、チームの作業負荷、タスクの傾向などを直感的に把握することができます。

## 実装内容

### 1. データ分析サービスの作成

まず、様々な分析データを取得するためのサービスクラスを作成します。

```python
# app/core/analytics_service.py
class AnalyticsService:
    """データ分析機能を提供するサービスクラス"""
    
    @staticmethod
    def get_task_status_distribution(project_id=None, user_id=None, days=30):
        """タスクステータスの分布を取得"""
        # ステータス別のタスク数を集計
    
    @staticmethod
    def get_priority_distribution(project_id=None, user_id=None):
        """優先度別タスク分布を取得"""
        # 優先度別のタスク数を集計
    
    @staticmethod
    def get_project_completion_trend(project_id=None, days=30):
        """プロジェクト完了率の推移を取得"""
        # 日ごとの完了タスク数推移を取得
```

このサービスでは、以下の分析機能を提供します：

- **ステータス分布**: タスクがどのステータスにどれだけ分布しているか
- **優先度分布**: 優先度別のタスク数の分布
- **完了率推移**: 時系列での完了タスク数の変化
- **作業負荷分布**: ユーザー別の作業時間の分布
- **ベロシティ**: 週別の完了タスク数（チームの生産性指標）
- **バーンダウンチャート**: プロジェクトの進捗と理想線の比較
- **タスク年齢分析**: 作成からの経過日数による分析

### 2. 分析データ提供のAPIエンドポイント

レポート機能に分析データを提供するAPIエンドポイントを追加します。

```python
# app/routes/report.py
@bp.route('/analytics')
@login_required
def analytics():
    """分析・可視化ページ"""
    projects = Project.query.all()
    return render_template('report/analytics.html', projects=projects)

@bp.route('/analytics/data')
@login_required
def analytics_data():
    """分析データのAPI"""
    chart_type = request.args.get('type', 'status_distribution')
    project_id = request.args.get('project_id', type=int)
    
    # チャートタイプに応じてデータを取得
    if chart_type == 'status_distribution':
        data = AnalyticsService.get_task_status_distribution(project_id, user_id, days)
    # ... 他のチャートタイプの処理
```

### 3. 可視化テンプレートの作成

Chart.jsを使用したインタラクティブな分析画面を作成します。

```html
<!-- app/templates/report/analytics.html -->
<div class="container mt-4">
  <!-- フィルター -->
  <div class="card mb-4">
    <div class="card-body">
      <form id="filterForm" class="row g-3">
        <div class="col-md-3">
          <select class="form-select" id="projectSelect">
            <option value="">全プロジェクト</option>
            <!-- プロジェクト選択肢 -->
          </select>
        </div>
        <div class="col-md-3">
          <select class="form-select" id="chartSelect">
            <option value="status_distribution">ステータス分布</option>
            <option value="priority_distribution">優先度分布</option>
            <!-- チャート選択肢 -->
          </select>
        </div>
      </form>
    </div>
  </div>

  <!-- チャート表示エリア -->
  <div class="card">
    <div class="card-body">
      <canvas id="mainChart"></canvas>
    </div>
  </div>
</div>
```

### 4. JavaScript による動的チャート生成

Chart.jsを使用して、各種チャートを動的に生成する機能を実装します。

```javascript
// チャート設定マップ
const chartConfigs = {
  'status_distribution': {
    title: 'ステータス分布',
    type: 'doughnut',
    colors: ['#28a745', '#ffc107', '#007bff', '#6c757d']
  },
  'priority_distribution': {
    title: '優先度分布',
    type: 'pie',
    colors: ['#dc3545', '#fd7e14', '#ffc107', '#28a745']
  }
  // ... 他のチャート設定
};

function updateChart() {
  // フィルター条件を取得
  const formData = new FormData(document.getElementById('filterForm'));
  const params = new URLSearchParams(formData);
  
  // APIからデータを取得
  fetch(`/report/analytics/data?${params}`)
    .then(response => response.json())
    .then(result => {
      if (result.success) {
        renderChart(result.data, params.get('chart_type'));
      }
    });
}
```

## ポイント解説

### 1. データ分析の重要性

現代のプロジェクト管理では、**データドリブンな意思決定**が重要です。これは、勘や経験だけでなく、実際のデータに基づいて判断を行うことを意味します。

例えば、レストランの店長が「今日は忙しそうだ」と感じるのと、「今日は昨日より30%多くの注文が入っている」という数値で把握するのでは、対策の精度が大きく異なります。

### 2. Chart.jsの活用

**Chart.js**は、Web上でインタラクティブなチャートを簡単に作成できるJavaScriptライブラリです。特徴は以下の通りです：

- **レスポンシブ対応**: 画面サイズに応じて自動調整
- **豊富なチャートタイプ**: 円グラフ、棒グラフ、線グラフなど
- **アニメーション**: データの変化を滑らかに表現
- **インタラクション**: ホバー時の詳細表示など

### 3. バーンダウンチャート

**バーンダウンチャート**は、アジャイル開発でよく使われる進捗可視化手法です。

- **実際線**: 実際の残タスク数の推移
- **理想線**: 計画通りに進んだ場合の推移
- **比較**: 両者を比較することで、プロジェクトが予定より進んでいるか遅れているかが一目で分かる

これは、マラソンランナーが途中の通過タイムを見て、ゴール予想タイムを調整するのと同じ概念です。

## 今日の成果

分析・可視化機能により、以下のことが可能になります：

1. **ステータス分布の把握**: どのステータスにタスクが集中しているか
2. **作業負荷の可視化**: チームメンバー間の作業量バランス
3. **進捗トレンドの分析**: プロジェクトが順調に進んでいるか
4. **ベロシティの測定**: チームの生産性指標
5. **タスク年齢の分析**: 長期間未完了のタスクの特定

動作確認は `task run` でサーバーを起動し、ブラウザで `/report/analytics` にアクセスして各種チャートが表示されることを確認してください。

## まとめ

- データ分析サービスを通じて、様々な統計情報を効率的に取得できるようになりました
- Chart.jsを活用して、直感的で美しいデータ可視化を実現しました
- プロジェクト管理において重要な各種指標（ベロシティ、バーンダウン等）を実装しました

## 更新履歴

- Day 25: 初版作成
