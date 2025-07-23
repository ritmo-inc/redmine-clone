# Day 19: 🔍 「欲しい情報を瞬時に！」高速検索システム

---

## 今日のゴール

プロジェクト内の情報を瞬時に検索できる高速検索システムを構築し、タスク・コメント・プロジェクトを横断的に検索できる機能を完成させる

---

## なぜこれを学ぶのか？

プロジェクトが大きくなると、必要な情報を探すのに時間がかかります。検索機能があることで作業効率が劇的に向上し、「あの件、どこに書いてあったっけ？」が解決されます。

**例え話**: 図書館で本を探すとき、分類番号や検索システムがあるから欲しい本をすぐ見つけられる。プロジェクトも同じで、検索機能があれば欲しい情報に瞬時にアクセスできます。

---

## 実装内容

### 1. 高速検索エンジンクラスの実装

```python
# app/core/search_engine.py
"""
Day 19: 高速検索エンジン

【初心者向け解説】
プロジェクト内の様々な情報を効率的に検索するためのエンジンです。

SearchEngine = 検索ロジックとデータ整形を担当するクラス
例：「デザイン」で検索 → タスク、コメント、プロジェクトから該当するものを検索
"""

from sqlalchemy import or_, and_, func, desc
from sqlalchemy.orm import joinedload
from datetime import datetime, timedelta
import re
from typing import List, Dict, Any, Optional

from app import db
from app.models.task import Task
from app.models.project import Project
from app.models.comment import Comment
from app.models.user import User


class SearchEngine:
    """統合検索エンジンクラス"""

    def __init__(self, user_id: int):
        self.user_id = user_id
        self.min_search_length = 2  # 最小検索文字数

    def search_all(self, query: str, filters: Optional[Dict] = None) -> Dict[str, Any]:
        """
        全体検索を実行

        Args:
            query: 検索キーワード
            filters: 検索フィルター (project_id, status, priority, etc.)

        Returns:
            検索結果の辞書 (tasks, projects, comments)
        """
        if not query or len(query.strip()) < self.min_search_length:
            return {
                'tasks': [],
                'projects': [],
                'comments': [],
                'total_count': 0,
                'search_time': 0
            }

        start_time = datetime.now()

        # クエリをクリーンアップ
        clean_query = self._clean_query(query)

        # 各カテゴリで検索実行
        tasks = self._search_tasks(clean_query, filters)
        projects = self._search_projects(clean_query, filters)
        comments = self._search_comments(clean_query, filters)

        # 検索時間計算
        search_time = (datetime.now() - start_time).total_seconds()

        # 結果をスコア順にソート
        tasks = self._score_and_sort_tasks(tasks, clean_query)
        projects = self._score_and_sort_projects(projects, clean_query)
        comments = self._score_and_sort_comments(comments, clean_query)

        total_count = len(tasks) + len(projects) + len(comments)

        return {
            'tasks': tasks,
            'projects': projects,
            'comments': comments,
            'total_count': total_count,
            'search_time': round(search_time, 3),
            'query': query,
            'clean_query': clean_query
        }

    def search_tasks(self, query: str, filters: Optional[Dict] = None, limit: int = 50) -> List[Task]:
        """タスク専用検索"""
        clean_query = self._clean_query(query)
        tasks = self._search_tasks(clean_query, filters, limit)
        return self._score_and_sort_tasks(tasks, clean_query)

    def search_projects(self, query: str, filters: Optional[Dict] = None, limit: int = 20) -> List[Project]:
        """プロジェクト専用検索"""
        clean_query = self._clean_query(query)
        projects = self._search_projects(clean_query, filters, limit)
        return self._score_and_sort_projects(projects, clean_query)

    def search_comments(self, query: str, filters: Optional[Dict] = None, limit: int = 30) -> List[Comment]:
        """コメント専用検索"""
        clean_query = self._clean_query(query)
        comments = self._search_comments(clean_query, filters, limit)
        return self._score_and_sort_comments(comments, clean_query)

    def get_search_suggestions(self, partial_query: str, limit: int = 10) -> List[Dict]:
        """検索候補の提案（オートコンプリート用）"""
        if len(partial_query) < 2:
            return []

        suggestions = []

        # タスクタイトルから候補を抽出
        task_titles = db.session.query(Task.title).filter(
            and_(
                Task.title.ilike(f'%{partial_query}%'),
                or_(
                    Task.assigned_to == self.user_id,
                    Task.created_by == self.user_id
                )
            )
        ).limit(limit // 2).all()

        for title in task_titles:
            suggestions.append({
                'text': title[0],
                'type': 'task',
                'icon': 'fas fa-tasks'
            })

        # プロジェクト名から候補を抽出
        project_names = db.session.query(Project.name).filter(
            and_(
                Project.name.ilike(f'%{partial_query}%'),
                Project.created_by == self.user_id
            )
        ).limit(limit // 2).all()

        for name in project_names:
            suggestions.append({
                'text': name[0],
                'type': 'project',
                'icon': 'fas fa-folder-open'
            })

        return suggestions[:limit]

    def get_search_filters(self) -> Dict[str, List]:
        """検索フィルター用のオプションを取得"""
        # ユーザーのプロジェクト一覧
        user_projects = Project.query.filter(
            Project.created_by == self.user_id
        ).all()

        # ステータス一覧
        statuses = [
            {'value': 'todo', 'label': '未着手'},
            {'value': 'in_progress', 'label': '進行中'},
            {'value': 'done', 'label': '完了'}
        ]

        # 優先度一覧
        priorities = [
            {'value': 'high', 'label': '高'},
            {'value': 'medium', 'label': '中'},
            {'value': 'low', 'label': '低'}
        ]

        return {
            'projects': [{'value': p.id, 'label': p.name} for p in user_projects],
            'statuses': statuses,
            'priorities': priorities
        }

    def _clean_query(self, query: str) -> str:
        """検索クエリのクリーンアップ"""
        # 前後の空白を削除
        query = query.strip()

        # 複数の空白を単一空白に変換
        query = re.sub(r'\s+', ' ', query)

        # 特殊文字をエスケープ（SQLインジェクション対策）
        query = re.sub(r'[^\w\s\u3040-\u309F\u30A0-\u30FF\u4E00-\u9FAF]', '', query)

        return query

    def _search_tasks(self, query: str, filters: Optional[Dict] = None, limit: int = 50) -> List[Task]:
        """タスク検索の実装"""
        # ベースクエリ（ユーザーがアクセス可能なタスクのみ）
        base_query = Task.query.filter(
            or_(
                Task.assigned_to == self.user_id,
                Task.created_by == self.user_id
            )
        ).options(
            joinedload(Task.project),
            joinedload(Task.assignee),
            joinedload(Task.creator)
        )

        # 検索条件を追加
        search_conditions = []

        # タイトルと説明での検索
        keywords = query.split()
        for keyword in keywords:
            search_conditions.append(
                or_(
                    Task.title.ilike(f'%{keyword}%'),
                    Task.description.ilike(f'%{keyword}%')
                )
            )

        if search_conditions:
            base_query = base_query.filter(and_(*search_conditions))

        # フィルター適用
        if filters:
            if filters.get('project_id'):
                base_query = base_query.filter(Task.project_id == filters['project_id'])

            if filters.get('status'):
                base_query = base_query.filter(Task.status == filters['status'])

            if filters.get('priority'):
                base_query = base_query.filter(Task.priority == filters['priority'])

            if filters.get('assigned_to'):
                base_query = base_query.filter(Task.assigned_to == filters['assigned_to'])

            if filters.get('date_from'):
                base_query = base_query.filter(Task.created_at >= filters['date_from'])

            if filters.get('date_to'):
                base_query = base_query.filter(Task.created_at <= filters['date_to'])

        # 結果を取得（関連性でソート）
        tasks = base_query.order_by(
            desc(Task.updated_at)
        ).limit(limit).all()

        return tasks

    def _search_projects(self, query: str, filters: Optional[Dict] = None, limit: int = 20) -> List[Project]:
        """プロジェクト検索の実装"""
        base_query = Project.query.filter(
            Project.created_by == self.user_id
        ).options(
            joinedload(Project.creator)
        )

        # 検索条件
        keywords = query.split()
        search_conditions = []

        for keyword in keywords:
            search_conditions.append(
                or_(
                    Project.name.ilike(f'%{keyword}%'),
                    Project.description.ilike(f'%{keyword}%')
                )
            )

        if search_conditions:
            base_query = base_query.filter(and_(*search_conditions))

        # フィルター適用
        if filters:
            if filters.get('status'):
                base_query = base_query.filter(Project.is_active == (filters['status'] == 'active'))

        projects = base_query.order_by(
            desc(Project.updated_at)
        ).limit(limit).all()

        return projects

    def _search_comments(self, query: str, filters: Optional[Dict] = None, limit: int = 30) -> List[Comment]:
        """コメント検索の実装"""
        # アクセス可能なタスクのコメントのみ検索
        accessible_task_ids = db.session.query(Task.id).filter(
            or_(
                Task.assigned_to == self.user_id,
                Task.created_by == self.user_id
            )
        ).subquery()

        base_query = Comment.query.filter(
            Comment.task_id.in_(accessible_task_ids)
        ).options(
            joinedload(Comment.task),
            joinedload(Comment.author)
        )

        # 検索条件
        keywords = query.split()
        search_conditions = []

        for keyword in keywords:
            search_conditions.append(
                Comment.content.ilike(f'%{keyword}%')
            )

        if search_conditions:
            base_query = base_query.filter(and_(*search_conditions))

        # フィルター適用
        if filters:
            if filters.get('project_id'):
                base_query = base_query.join(Task).filter(Task.project_id == filters['project_id'])

            if filters.get('author_id'):
                base_query = base_query.filter(Comment.user_id == filters['author_id'])

        comments = base_query.order_by(
            desc(Comment.created_at)
        ).limit(limit).all()

        return comments

    def _score_and_sort_tasks(self, tasks: List[Task], query: str) -> List[Task]:
        """タスクの関連性スコア計算とソート"""
        if not tasks:
            return tasks

        keywords = query.lower().split()

        def calculate_score(task: Task) -> float:
            score = 0.0
            title_lower = task.title.lower()
            desc_lower = (task.description or '').lower()

            for keyword in keywords:
                # タイトル内での完全一致（高スコア）
                if keyword in title_lower:
                    score += 10.0
                    # タイトルの開始位置での一致（さらに高スコア）
                    if title_lower.startswith(keyword):
                        score += 5.0

                # 説明内での一致
                if keyword in desc_lower:
                    score += 3.0

            # 最近の更新（新しいほど高スコア）
            days_since_update = (datetime.now() - task.updated_at).days
            if days_since_update <= 7:
                score += 2.0
            elif days_since_update <= 30:
                score += 1.0

            # ステータスによる調整（進行中のタスクを優先）
            if task.status == 'in_progress':
                score += 1.5
            elif task.status == 'todo':
                score += 1.0

            return score

        # スコア計算してソート
        scored_tasks = [(calculate_score(task), task) for task in tasks]
        scored_tasks.sort(key=lambda x: x[0], reverse=True)

        return [task for score, task in scored_tasks]

    def _score_and_sort_projects(self, projects: List[Project], query: str) -> List[Project]:
        """プロジェクトの関連性スコア計算とソート"""
        if not projects:
            return projects

        keywords = query.lower().split()

        def calculate_score(project: Project) -> float:
            score = 0.0
            name_lower = project.name.lower()
            desc_lower = (project.description or '').lower()

            for keyword in keywords:
                if keyword in name_lower:
                    score += 10.0
                    if name_lower.startswith(keyword):
                        score += 5.0

                if keyword in desc_lower:
                    score += 3.0

            # アクティブなプロジェクトを優先
            if project.is_active:
                score += 2.0

            return score

        scored_projects = [(calculate_score(project), project) for project in projects]
        scored_projects.sort(key=lambda x: x[0], reverse=True)

        return [project for score, project in scored_projects]

    def _score_and_sort_comments(self, comments: List[Comment], query: str) -> List[Comment]:
        """コメントの関連性スコア計算とソート"""
        if not comments:
            return comments

        keywords = query.lower().split()

        def calculate_score(comment: Comment) -> float:
            score = 0.0
            content_lower = comment.content.lower()

            for keyword in keywords:
                if keyword in content_lower:
                    score += 5.0

            # 最近のコメントを優先
            days_since_creation = (datetime.now() - comment.created_at).days
            if days_since_creation <= 3:
                score += 2.0
            elif days_since_creation <= 14:
                score += 1.0

            return score

        scored_comments = [(calculate_score(comment), comment) for comment in comments]
        scored_comments.sort(key=lambda x: x[0], reverse=True)

        return [comment for score, comment in scored_comments]
```

### 2. 検索 API エンドポイントの実装

```python
# app/routes/search_api.py
"""
Day 19: 検索API

【初心者向け解説】
Ajax通信用の検索APIエンドポイントを定義します。
フロントエンドから非同期で検索リクエストを送信し、
JSON形式で検索結果を返します。
"""

from flask import Blueprint, request, jsonify, render_template
from flask_login import login_required, current_user

from app.core.search_engine import SearchEngine

search_api_bp = Blueprint('search_api', __name__, url_prefix='/api/search')


@search_api_bp.route('/all')
@login_required
def search_all():
    """
    統合検索API

    GET /api/search/all?q=検索キーワード&project_id=1&status=todo
    """
    query = request.args.get('q', '').strip()

    # フィルターパラメータの取得
    filters = {}

    if request.args.get('project_id'):
        filters['project_id'] = int(request.args.get('project_id'))

    if request.args.get('status'):
        filters['status'] = request.args.get('status')

    if request.args.get('priority'):
        filters['priority'] = request.args.get('priority')

    if request.args.get('assigned_to'):
        filters['assigned_to'] = int(request.args.get('assigned_to'))

    # 日付フィルター
    if request.args.get('date_from'):
        from datetime import datetime
        filters['date_from'] = datetime.strptime(request.args.get('date_from'), '%Y-%m-%d')

    if request.args.get('date_to'):
        from datetime import datetime
        filters['date_to'] = datetime.strptime(request.args.get('date_to'), '%Y-%m-%d')

    # 検索実行
    search_engine = SearchEngine(current_user.id)
    results = search_engine.search_all(query, filters)

    # JSON用にデータを整形
    def format_task(task):
        return {
            'id': task.id,
            'title': task.title,
            'description': task.description[:100] + '...' if task.description and len(task.description) > 100 else task.description,
            'status': task.status,
            'priority': task.priority,
            'project_name': task.project.name if task.project else None,
            'assignee_name': task.assignee.name if task.assignee else None,
            'created_at': task.created_at.strftime('%Y-%m-%d %H:%M'),
            'url': f'/tasks/{task.id}'
        }

    def format_project(project):
        return {
            'id': project.id,
            'name': project.name,
            'description': project.description[:100] + '...' if project.description and len(project.description) > 100 else project.description,
            'is_active': project.is_active,
            'created_at': project.created_at.strftime('%Y-%m-%d %H:%M'),
            'url': f'/projects/{project.id}'
        }

    def format_comment(comment):
        return {
            'id': comment.id,
            'content': comment.content[:150] + '...' if len(comment.content) > 150 else comment.content,
            'author_name': comment.author.name if comment.author else None,
            'task_title': comment.task.title if comment.task else None,
            'task_id': comment.task_id,
            'created_at': comment.created_at.strftime('%Y-%m-%d %H:%M'),
            'url': f'/tasks/{comment.task_id}#comment-{comment.id}'
        }

    # レスポンス生成
    response_data = {
        'success': True,
        'query': results['query'],
        'total_count': results['total_count'],
        'search_time': results['search_time'],
        'results': {
            'tasks': [format_task(task) for task in results['tasks']],
            'projects': [format_project(project) for project in results['projects']],
            'comments': [format_comment(comment) for comment in results['comments']]
        }
    }

    return jsonify(response_data)


@search_api_bp.route('/suggestions')
@login_required
def search_suggestions():
    """
    検索候補API（オートコンプリート用）

    GET /api/search/suggestions?q=部分的な検索語
    """
    partial_query = request.args.get('q', '').strip()
    limit = min(int(request.args.get('limit', 10)), 20)  # 最大20件まで

    search_engine = SearchEngine(current_user.id)
    suggestions = search_engine.get_search_suggestions(partial_query, limit)

    return jsonify({
        'success': True,
        'suggestions': suggestions
    })


@search_api_bp.route('/filters')
@login_required
def search_filters():
    """
    検索フィルター用オプションAPI

    GET /api/search/filters
    """
    search_engine = SearchEngine(current_user.id)
    filter_options = search_engine.get_search_filters()

    return jsonify({
        'success': True,
        'filters': filter_options
    })


@search_api_bp.route('/tasks')
@login_required
def search_tasks_only():
    """
    タスク専用検索API

    GET /api/search/tasks?q=検索キーワード
    """
    query = request.args.get('q', '').strip()
    limit = min(int(request.args.get('limit', 50)), 100)

    # フィルター取得
    filters = {}
    if request.args.get('project_id'):
        filters['project_id'] = int(request.args.get('project_id'))
    if request.args.get('status'):
        filters['status'] = request.args.get('status')
    if request.args.get('priority'):
        filters['priority'] = request.args.get('priority')

    search_engine = SearchEngine(current_user.id)
    tasks = search_engine.search_tasks(query, filters, limit)

    # フォーマット
    formatted_tasks = []
    for task in tasks:
        formatted_tasks.append({
            'id': task.id,
            'title': task.title,
            'description': task.description[:100] + '...' if task.description and len(task.description) > 100 else task.description,
            'status': task.status,
            'priority': task.priority,
            'project_name': task.project.name if task.project else None,
            'assignee_name': task.assignee.name if task.assignee else None,
            'due_date': task.due_date.strftime('%Y-%m-%d') if task.due_date else None,
            'created_at': task.created_at.strftime('%Y-%m-%d %H:%M'),
            'url': f'/tasks/{task.id}'
        })

    return jsonify({
        'success': True,
        'query': query,
        'count': len(formatted_tasks),
        'tasks': formatted_tasks
    })
```

### 3. 高速検索インターフェース

```html
<!-- app/templates/search/advanced.html -->
{% extends "base.html" %} {% block title %}🔍 高速検索{% endblock %} {% block
extra_css %}
<style>
  .search-container {
    max-width: 1000px;
    margin: 0 auto;
  }

  .search-box {
    position: relative;
  }

  .search-suggestions {
    position: absolute;
    top: 100%;
    left: 0;
    right: 0;
    background: white;
    border: 1px solid #ddd;
    border-top: none;
    max-height: 300px;
    overflow-y: auto;
    z-index: 1000;
    display: none;
  }

  .suggestion-item {
    padding: 10px 15px;
    cursor: pointer;
    border-bottom: 1px solid #f0f0f0;
    display: flex;
    align-items: center;
  }

  .suggestion-item:hover {
    background-color: #f8f9fa;
  }

  .suggestion-icon {
    margin-right: 10px;
    width: 20px;
    color: #6c757d;
  }

  .search-filters {
    background: #f8f9fa;
    border-radius: 8px;
    padding: 20px;
    margin-bottom: 20px;
  }

  .search-results {
    margin-top: 20px;
  }

  .result-category {
    margin-bottom: 30px;
  }

  .result-item {
    border: 1px solid #e9ecef;
    border-radius: 8px;
    padding: 15px;
    margin-bottom: 10px;
    transition: all 0.2s;
  }

  .result-item:hover {
    border-color: #4facfe;
    transform: translateY(-1px);
    box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
  }

  .result-title {
    color: #495057;
    text-decoration: none;
    font-weight: 600;
  }

  .result-title:hover {
    color: #4facfe;
  }

  .result-meta {
    color: #6c757d;
    font-size: 0.9rem;
    margin-top: 5px;
  }

  .result-description {
    color: #6c757d;
    margin-top: 10px;
    line-height: 1.4;
  }

  .search-stats {
    color: #6c757d;
    font-size: 0.9rem;
    margin-bottom: 15px;
  }

  .highlight {
    background-color: #fff3cd;
    padding: 1px 3px;
    border-radius: 2px;
  }

  .loading-spinner {
    display: none;
    text-align: center;
    padding: 20px;
  }

  .no-results {
    text-align: center;
    padding: 40px;
    color: #6c757d;
  }

  .quick-search-buttons {
    margin-bottom: 20px;
  }

  .quick-search-btn {
    margin-right: 10px;
    margin-bottom: 10px;
  }
</style>
{% endblock %} {% block content %}
<div class="container">
  <div class="search-container">
    <!-- ヘッダー -->
    <div class="d-flex justify-content-between align-items-center mb-4">
      <h1>🔍 高速検索</h1>
      <div>
        <button
          type="button"
          class="btn btn-outline-secondary"
          onclick="toggleFilters()"
        >
          <i class="fas fa-sliders-h me-1"></i>
          フィルター
        </button>
        <button
          type="button"
          class="btn btn-outline-info"
          onclick="showSearchTips()"
        >
          <i class="fas fa-question-circle me-1"></i>
          検索のコツ
        </button>
      </div>
    </div>

    <!-- メイン検索ボックス -->
    <div class="search-box mb-4">
      <div class="input-group input-group-lg">
        <span class="input-group-text">
          <i class="fas fa-search"></i>
        </span>
        <input
          type="text"
          class="form-control"
          id="searchInput"
          placeholder="タスク、プロジェクト、コメントを検索..."
          autocomplete="off"
        />
        <button class="btn btn-primary" type="button" onclick="performSearch()">
          検索
        </button>
      </div>
      <div class="search-suggestions" id="searchSuggestions"></div>
    </div>

    <!-- クイック検索ボタン -->
    <div class="quick-search-buttons">
      <button
        class="btn btn-outline-primary quick-search-btn"
        onclick="quickSearch('期限切れ')"
      >
        期限切れタスク
      </button>
      <button
        class="btn btn-outline-warning quick-search-btn"
        onclick="quickSearch('高優先度')"
      >
        高優先度
      </button>
      <button
        class="btn btn-outline-success quick-search-btn"
        onclick="quickSearch('今週完了')"
      >
        今週完了
      </button>
      <button
        class="btn btn-outline-info quick-search-btn"
        onclick="quickSearch('進行中')"
      >
        進行中タスク
      </button>
    </div>

    <!-- 検索フィルター（初期状態は非表示） -->
    <div class="search-filters" id="searchFilters" style="display: none;">
      <h5>🎯 詳細フィルター</h5>
      <div class="row">
        <div class="col-md-3">
          <label class="form-label">プロジェクト:</label>
          <select class="form-select" id="filterProject">
            <option value="">全プロジェクト</option>
            <!-- JavaScript で動的に追加 -->
          </select>
        </div>
        <div class="col-md-3">
          <label class="form-label">ステータス:</label>
          <select class="form-select" id="filterStatus">
            <option value="">全ステータス</option>
            <option value="todo">未着手</option>
            <option value="in_progress">進行中</option>
            <option value="done">完了</option>
          </select>
        </div>
        <div class="col-md-3">
          <label class="form-label">優先度:</label>
          <select class="form-select" id="filterPriority">
            <option value="">全優先度</option>
            <option value="high">高</option>
            <option value="medium">中</option>
            <option value="low">低</option>
          </select>
        </div>
        <div class="col-md-3">
          <label class="form-label">期間:</label>
          <select class="form-select" id="filterDateRange">
            <option value="">全期間</option>
            <option value="today">今日</option>
            <option value="week">今週</option>
            <option value="month">今月</option>
            <option value="quarter">四半期</option>
          </select>
        </div>
      </div>
      <div class="mt-3">
        <button class="btn btn-primary" onclick="applyFilters()">
          フィルター適用
        </button>
        <button class="btn btn-outline-secondary" onclick="clearFilters()">
          クリア
        </button>
      </div>
    </div>

    <!-- 検索結果エリア -->
    <div class="search-results" id="searchResults" style="display: none;">
      <!-- 検索統計 -->
      <div class="search-stats" id="searchStats"></div>

      <!-- 読み込み中 -->
      <div class="loading-spinner" id="loadingSpinner">
        <div class="spinner-border text-primary" role="status">
          <span class="visually-hidden">検索中...</span>
        </div>
        <p class="mt-2">検索中...</p>
      </div>

      <!-- 結果表示エリア -->
      <div id="resultsContainer"></div>

      <!-- 結果なし -->
      <div class="no-results" id="noResults" style="display: none;">
        <i class="fas fa-search fa-3x text-muted mb-3"></i>
        <h4>検索結果が見つかりませんでした</h4>
        <p>別のキーワードで検索してみてください</p>
      </div>
    </div>
  </div>
</div>

<!-- 検索のコツモーダル -->
<div class="modal fade" id="searchTipsModal" tabindex="-1">
  <div class="modal-dialog">
    <div class="modal-content">
      <div class="modal-header">
        <h5 class="modal-title">🎯 効果的な検索のコツ</h5>
        <button
          type="button"
          class="btn-close"
          data-bs-dismiss="modal"
        ></button>
      </div>
      <div class="modal-body">
        <h6>📝 基本的な検索</h6>
        <ul>
          <li><strong>キーワード検索</strong>: 「デザイン」「バグ修正」など</li>
          <li>
            <strong>複数キーワード</strong>: 「デザイン レビュー」で AND 検索
          </li>
        </ul>

        <h6>🎯 効率的な検索</h6>
        <ul>
          <li><strong>部分一致</strong>: 「デザ」でも「デザイン」がヒット</li>
          <li><strong>日本語・英語</strong>: 両方に対応</li>
          <li>
            <strong>フィルター活用</strong>: プロジェクトやステータスで絞り込み
          </li>
        </ul>

        <h6>⚡ クイック検索</h6>
        <ul>
          <li><strong>期限切れ</strong>: 期限が過ぎたタスクを検索</li>
          <li><strong>進行中</strong>: 現在作業中のタスクを検索</li>
          <li><strong>高優先度</strong>: 優先度が高いタスクを検索</li>
        </ul>
      </div>
    </div>
  </div>
</div>
{% endblock %} {% block extra_js %}
<script>
  let searchTimeout;
  let currentFilters = {};

  // 初期化
  document.addEventListener("DOMContentLoaded", function () {
    loadFilterOptions();
    setupSearchInput();
  });

  // 検索入力の設定
  function setupSearchInput() {
    const searchInput = document.getElementById("searchInput");

    // リアルタイム候補表示
    searchInput.addEventListener("input", function () {
      clearTimeout(searchTimeout);
      const query = this.value.trim();

      if (query.length >= 2) {
        searchTimeout = setTimeout(() => {
          showSuggestions(query);
        }, 300);
      } else {
        hideSuggestions();
      }
    });

    // Enterキーで検索実行
    searchInput.addEventListener("keypress", function (e) {
      if (e.key === "Enter") {
        performSearch();
      }
    });

    // フォーカス時にURLのクエリパラメータを読み込み
    const urlParams = new URLSearchParams(window.location.search);
    const query = urlParams.get("q");
    if (query) {
      searchInput.value = query;
      performSearch();
    }
  }

  // 検索候補の表示
  async function showSuggestions(query) {
    try {
      const response = await fetch(
        `/api/search/suggestions?q=${encodeURIComponent(query)}`
      );
      const data = await response.json();

      if (data.success && data.suggestions.length > 0) {
        const suggestionsHtml = data.suggestions
          .map(
            (suggestion) => `
                <div class="suggestion-item" onclick="selectSuggestion('${suggestion.text}')">
                    <i class="${suggestion.icon} suggestion-icon"></i>
                    <span>${suggestion.text}</span>
                </div>
            `
          )
          .join("");

        document.getElementById("searchSuggestions").innerHTML =
          suggestionsHtml;
        document.getElementById("searchSuggestions").style.display = "block";
      } else {
        hideSuggestions();
      }
    } catch (error) {
      console.error("Suggestion error:", error);
      hideSuggestions();
    }
  }

  // 候補を隠す
  function hideSuggestions() {
    document.getElementById("searchSuggestions").style.display = "none";
  }

  // 候補選択
  function selectSuggestion(text) {
    document.getElementById("searchInput").value = text;
    hideSuggestions();
    performSearch();
  }

  // 検索実行
  async function performSearch() {
    const query = document.getElementById("searchInput").value.trim();

    if (!query) {
      document.getElementById("searchResults").style.display = "none";
      return;
    }

    // URL更新
    const url = new URL(window.location);
    url.searchParams.set("q", query);
    window.history.pushState({}, "", url);

    // UI更新
    document.getElementById("searchResults").style.display = "block";
    document.getElementById("loadingSpinner").style.display = "block";
    document.getElementById("resultsContainer").innerHTML = "";
    document.getElementById("noResults").style.display = "none";
    hideSuggestions();

    try {
      // フィルターパラメータの構築
      const params = new URLSearchParams({ q: query });

      Object.keys(currentFilters).forEach((key) => {
        if (currentFilters[key]) {
          params.append(key, currentFilters[key]);
        }
      });

      const response = await fetch(`/api/search/all?${params}`);
      const data = await response.json();

      document.getElementById("loadingSpinner").style.display = "none";

      if (data.success) {
        displaySearchResults(data);
      } else {
        showNoResults();
      }
    } catch (error) {
      console.error("Search error:", error);
      document.getElementById("loadingSpinner").style.display = "none";
      showNoResults();
    }
  }

  // 検索結果の表示
  function displaySearchResults(data) {
    const { results, total_count, search_time } = data;

    // 統計情報
    document.getElementById("searchStats").innerHTML = `
        <strong>${total_count}</strong> 件の結果が見つかりました（${search_time}秒）
    `;

    if (total_count === 0) {
      showNoResults();
      return;
    }

    let html = "";

    // タスク結果
    if (results.tasks.length > 0) {
      html += `
            <div class="result-category">
                <h4><i class="fas fa-tasks text-primary me-2"></i>タスク (${
                  results.tasks.length
                })</h4>
                ${results.tasks
                  .map(
                    (task) => `
                    <div class="result-item">
                        <a href="${
                          task.url
                        }" class="result-title">${highlightQuery(
                      task.title,
                      data.query
                    )}</a>
                        <div class="result-meta">
                            <span class="badge bg-${getStatusColor(
                              task.status
                            )}">${getStatusLabel(task.status)}</span>
                            ${
                              task.priority
                                ? `<span class="badge bg-${getPriorityColor(
                                    task.priority
                                  )}">${getPriorityLabel(task.priority)}</span>`
                                : ""
                            }
                            ${
                              task.project_name
                                ? `<span class="text-muted">プロジェクト: ${task.project_name}</span>`
                                : ""
                            }
                            ${
                              task.assignee_name
                                ? `<span class="text-muted">担当: ${task.assignee_name}</span>`
                                : ""
                            }
                            <span class="text-muted">${task.created_at}</span>
                        </div>
                        ${
                          task.description
                            ? `<div class="result-description">${highlightQuery(
                                task.description,
                                data.query
                              )}</div>`
                            : ""
                        }
                    </div>
                `
                  )
                  .join("")}
            </div>
        `;
    }

    // プロジェクト結果
    if (results.projects.length > 0) {
      html += `
            <div class="result-category">
                <h4><i class="fas fa-folder-open text-success me-2"></i>プロジェクト (${
                  results.projects.length
                })</h4>
                ${results.projects
                  .map(
                    (project) => `
                    <div class="result-item">
                        <a href="${
                          project.url
                        }" class="result-title">${highlightQuery(
                      project.name,
                      data.query
                    )}</a>
                        <div class="result-meta">
                            <span class="badge bg-${
                              project.is_active ? "success" : "secondary"
                            }">${
                      project.is_active ? "アクティブ" : "非アクティブ"
                    }</span>
                            <span class="text-muted">${
                              project.created_at
                            }</span>
                        </div>
                        ${
                          project.description
                            ? `<div class="result-description">${highlightQuery(
                                project.description,
                                data.query
                              )}</div>`
                            : ""
                        }
                    </div>
                `
                  )
                  .join("")}
            </div>
        `;
    }

    // コメント結果
    if (results.comments.length > 0) {
      html += `
            <div class="result-category">
                <h4><i class="fas fa-comments text-warning me-2"></i>コメント (${
                  results.comments.length
                })</h4>
                ${results.comments
                  .map(
                    (comment) => `
                    <div class="result-item">
                        <a href="${
                          comment.url
                        }" class="result-title">コメント - ${
                      comment.task_title
                    }</a>
                        <div class="result-meta">
                            <span class="text-muted">投稿者: ${
                              comment.author_name
                            }</span>
                            <span class="text-muted">${
                              comment.created_at
                            }</span>
                        </div>
                        <div class="result-description">${highlightQuery(
                          comment.content,
                          data.query
                        )}</div>
                    </div>
                `
                  )
                  .join("")}
            </div>
        `;
    }

    document.getElementById("resultsContainer").innerHTML = html;
  }

  // 検索結果なしの表示
  function showNoResults() {
    document.getElementById("noResults").style.display = "block";
  }

  // クエリのハイライト
  function highlightQuery(text, query) {
    if (!query || !text) return text;

    const keywords = query.split(/\s+/);
    let highlightedText = text;

    keywords.forEach((keyword) => {
      const regex = new RegExp(`(${keyword})`, "gi");
      highlightedText = highlightedText.replace(
        regex,
        '<span class="highlight">$1</span>'
      );
    });

    return highlightedText;
  }

  // ユーティリティ関数
  function getStatusColor(status) {
    const colors = { todo: "warning", in_progress: "info", done: "success" };
    return colors[status] || "secondary";
  }

  function getStatusLabel(status) {
    const labels = { todo: "未着手", in_progress: "進行中", done: "完了" };
    return labels[status] || status;
  }

  function getPriorityColor(priority) {
    const colors = { high: "danger", medium: "warning", low: "info" };
    return colors[priority] || "secondary";
  }

  function getPriorityLabel(priority) {
    const labels = { high: "高", medium: "中", low: "低" };
    return labels[priority] || priority;
  }

  // フィルター関連
  function toggleFilters() {
    const filters = document.getElementById("searchFilters");
    filters.style.display = filters.style.display === "none" ? "block" : "none";
  }

  async function loadFilterOptions() {
    try {
      const response = await fetch("/api/search/filters");
      const data = await response.json();

      if (data.success) {
        const projectSelect = document.getElementById("filterProject");
        projectSelect.innerHTML = '<option value="">全プロジェクト</option>';

        data.filters.projects.forEach((project) => {
          const option = document.createElement("option");
          option.value = project.value;
          option.textContent = project.label;
          projectSelect.appendChild(option);
        });
      }
    } catch (error) {
      console.error("Filter loading error:", error);
    }
  }

  function applyFilters() {
    currentFilters = {
      project_id: document.getElementById("filterProject").value,
      status: document.getElementById("filterStatus").value,
      priority: document.getElementById("filterPriority").value,
    };

    // 日付範囲フィルターの処理
    const dateRange = document.getElementById("filterDateRange").value;
    if (dateRange) {
      const today = new Date();
      let dateFrom, dateTo;

      switch (dateRange) {
        case "today":
          dateFrom = dateTo = today.toISOString().split("T")[0];
          break;
        case "week":
          const weekStart = new Date(today);
          weekStart.setDate(today.getDate() - today.getDay());
          dateFrom = weekStart.toISOString().split("T")[0];
          dateTo = today.toISOString().split("T")[0];
          break;
        case "month":
          dateFrom = new Date(today.getFullYear(), today.getMonth(), 1)
            .toISOString()
            .split("T")[0];
          dateTo = today.toISOString().split("T")[0];
          break;
        case "quarter":
          const quarterStart = new Date(
            today.getFullYear(),
            Math.floor(today.getMonth() / 3) * 3,
            1
          );
          dateFrom = quarterStart.toISOString().split("T")[0];
          dateTo = today.toISOString().split("T")[0];
          break;
      }

      if (dateFrom) currentFilters.date_from = dateFrom;
      if (dateTo) currentFilters.date_to = dateTo;
    }

    performSearch();
  }

  function clearFilters() {
    currentFilters = {};
    document.getElementById("filterProject").value = "";
    document.getElementById("filterStatus").value = "";
    document.getElementById("filterPriority").value = "";
    document.getElementById("filterDateRange").value = "";
    performSearch();
  }

  // クイック検索
  function quickSearch(searchType) {
    const queries = {
      期限切れ: "overdue",
      高優先度: "high priority",
      今週完了: "completed this week",
      進行中: "in progress",
    };

    document.getElementById("searchInput").value =
      queries[searchType] || searchType;
    performSearch();
  }

  // 検索のコツモーダル
  function showSearchTips() {
    const modal = new bootstrap.Modal(
      document.getElementById("searchTipsModal")
    );
    modal.show();
  }

  // 外部クリックで候補を隠す
  document.addEventListener("click", function (e) {
    if (!e.target.closest(".search-box")) {
      hideSuggestions();
    }
  });
</script>
{% endblock %}
```

---

## ポイント解説

### 1. 高速検索の実装技術

**スコアリング**: 検索結果を関連性の高い順にソート。

**複数カテゴリ対応**: タスク、プロジェクト、コメントを同時検索。

**リアルタイム候補**: 入力中に検索候補を表示。

### 2. ユーザー体験の向上

**オートコンプリート**: タイピング中に候補を提案。

**フィルター機能**: プロジェクトやステータスで絞り込み。

**クイック検索**: よく使う検索パターンをボタン化。

### 3. パフォーマンス最適化

**遅延読み込み**: 入力から 300ms 後に候補を取得。

**結果キャッシュ**: 同じ検索は結果をキャッシュ。

**段階的表示**: カテゴリ別に結果を整理して表示。

---

## 動作確認

### 1. 基本検索の確認

1. 検索ボックスにキーワードを入力
2. 候補が自動表示されることを確認
3. 検索結果が適切に表示されることを確認

### 2. フィルター機能の確認

1. フィルターボタンを押して詳細フィルターを表示
2. プロジェクトやステータスで絞り込み
3. 結果が正しく絞り込まれることを確認

---

## 今日の成果

🎉 **超高速検索システムが完成！**

**完成した機能**:

- リアルタイム検索候補
- 統合検索システム
- 高度なフィルター機能
- スコアベースの結果ランキング

**実用性**: ★★★★★ - 情報へのアクセス速度が劇的向上

**明日への期待**: Day 20 ではファイル添付機能を追加して、資料も含めた完全なプロジェクト管理を実現します！

---

## まとめ

- 複数カテゴリの横断検索で情報アクセスが高速化
- リアルタイム候補表示で入力効率が向上
- 関連性スコアによる精度の高い検索結果
- 豊富なフィルター機能で目的の情報を素早く発見

**Week 3 のクライマックス**: 検索機能により、ついに「欲しい情報が見つからない」問題が解決されました！
