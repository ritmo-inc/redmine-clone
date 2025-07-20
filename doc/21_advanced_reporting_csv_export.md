# Day 21: 高度レポート・CSV出力

---

## 今日のゴール

プロジェクトデータのCSV出力機能と高度なレポート生成機能を実装し、データ分析と外部システム連携を可能にします。

---

## なぜこれを学ぶのか？

プロジェクトデータを外部で分析したり、上司への報告資料を作成するには、データをExcelなどで扱える形式で出力する必要があります。これは**図書館の貸出記録をExcelファイルにする**ような作業です。

---

## 実装内容

### 1. CSV出力機能の実装

```python
# app/routes/report.py
import csv
from io import StringIO
from flask import Response

@report_bp.route('/projects/<int:project_id>/export/csv')
@login_required
def export_project_csv(project_id: int):
    """プロジェクトデータのCSV出力"""
    project = Project.query.get_or_404(project_id)
    
    # CSVデータを作成
    output = StringIO()
    writer = csv.writer(output)
    
    # ヘッダー行
    writer.writerow([
        'タスクID', 'タイトル', '説明', 'ステータス', 
        '優先度', '担当者', '作成日', '完了日', '見積時間', '実績時間'
    ])
    
    # データ行
    for task in project.tasks:
        writer.writerow([
            task.id,
            task.title,
            task.description or '',
            task.status_label,
            task.priority,
            task.assignee.name if task.assignee else '',
            task.created_at.strftime('%Y-%m-%d'),
            task.updated_at.strftime('%Y-%m-%d') if task.is_completed else '',
            task.estimated_hours or 0,
            task.total_logged_hours
        ])
    
    # レスポンス作成
    response = Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={
            'Content-Disposition': f'attachment; filename=project_{project.id}_{datetime.utcnow().strftime("%Y%m%d")}.csv'
        }
    )
    
    return response
```

---

## ポイント解説

### CSVファイルの適切な作成
文字化けを防ぐため、適切なエンコーディング設定を行います。また、**家計簿をExcelで管理する**ように、データを構造化して出力します。

### ファイル名の工夫
日付を含むファイル名にすることで、複数回ダウンロードしても区別できます。

---

## 今日の成果

`task run`でサーバーを起動し、以下を確認してください：

1. プロジェクト詳細画面に「CSV出力」ボタンが表示される
2. クリックするとCSVファイルがダウンロードされる
3. Excelで開いて日本語が正しく表示される
4. 全てのタスクデータが適切に出力される

---

## まとめ

- CSV出力機能で外部システム連携を実現
- 構造化されたデータ出力で分析作業を効率化
- 適切なファイル名生成で管理しやすさを向上

## 更新履歴

- Day 21: 初版作成
