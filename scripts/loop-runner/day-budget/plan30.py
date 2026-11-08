"""30日の日割り（Day1〜29 で機能、Day30 は祝賀）。行数は gen30.py が実ファイルから数える。

files の要素: (path, mode, anchor の説明, pieces, Step の題, 追加の欄)
pieces: "all"（ファイル全体）/ "rest"（他の Day が書かない残り）/ [("u", 名前) か ("r", 開始, 終了)] の並び
"""

W, A = "whole", "anchor"
I = "app/__init__.py"
BASE = "app/templates/base.html"
UM = "app/models/user.py"
PM = "app/models/project.py"
TM = "app/models/task.py"
UR = "app/routes/user.py"
PR = "app/routes/project.py"
TR = "app/routes/task.py"
UF = "app/forms/user.py"
TF = "app/forms/task.py"
TD = "app/templates/task/detail.html"
NAV = "ナビ"


def u(*names):
    return [("u", n) for n in names]


def r(*spans):
    return [("r", *s) if isinstance(s, tuple) else ("r", s) for s in spans]


# 読者が打つ render.yaml（本体の行番号: 読者の行）。本体は作者の Render（develop・/health のある完成品）に向くので、
# 読者の版は main・無料の plan（https://render.com/docs/blueprint-spec、2026-10-31 に確認。plan を書かないと web は
# 有料の 0.5c-512mb、DB は 0.1c-256mb になる）にし、healthCheckPath は外す（/health は Day28 まで無く、初回デプロイの
# ヘルスチェックが 404 で落ちる。Day28 に足すと Day28 のファイルが上限の5を超えるので、読者の版には書かない）
LEARNER_RENDER = {
    "4": "    runtime: python\n    plan: free",
    "14": "    branch: main",
    "35": {"drop": "    healthCheckPath: /health"},
    "39": "    plan: free",
}


DAYS = [
    dict(day=1, title="ターミナルを開き、Python を入れて値と変数を試す",
         concepts=["env.terminal", "env.python_install", "py.values"], prework=["env.editor"], files=[],
         pre_steps=[("エディタとターミナルを開く", 25), ("Python 3.14 を入れて版を確かめる", 40), ("対話モードで値・変数・f 文字列を試す", 40)]),
    dict(day=2, title="if・for・関数・import を対話モードで試す",
         concepts=["py.control", "py.functions", "py.modules"], files=[],
         pre_steps=[("if と for", 35), ("関数を定義して呼ぶ", 35), ("import でモジュールを読む", 30)]),
    dict(day=3, title="Poetry で部品を入れ、HTTP と HTML を見る", features=["foundation（配布物の展開と poetry install）"],
         concepts=["env.poetry", "web.http", "web.html"], use=["web.bootstrap"], prework=["env.poetry_install"], files=[],
         pre_steps=[("Poetry を入れて配布物を poetry install する", 45), ("ブラウザの開発者ツールで GET と応答を見る", 30), ("配布の base.html を読んで HTML のタグと Bootstrap の class を知る", 30)]),
    dict(day=4, title="Git で記録を始め、create_app でアプリを起動する", features=["foundation"],
         concepts=["env.git_basics", "flask.app_route", "flask.factory"], use=["py.decorators"], prework=["env.git_install"],
         pre_steps=[("Git を入れて git --version で版を確かめる（prework の確認）", 15), ("git init -b main（枝の名前を main にする）・配布の .gitignore を読む・最初の commit", 30, "commit")],
         files=[(I, W, "create_app の骨組み", r(5, 72, 76, 172), "create_app を書いて flask run で起動し、flask routes で / のルートがまだ無いこと（だから 404 になること）を確かめる")]),
    dict(day=5, title="設定を config.py と .env に分ける", features=["foundation（設定）"],
         concepts=["py.classes", "flask.config", "env.dotenv"],
         pre_steps=[("配布の .env.example を .env に写して SECRET_KEY を入れる", 8)],
         files=[("config.py", W, None, "all", "Config クラスを書く"),
                (I, A, "load_dotenv・from_object・SECRET_KEY・config_object", r(1, 4, (73, 74), (78, 83), (87, 91)), "create_app に設定を読み込ませる")]),
    dict(day=6, title="Blueprint とテンプレートでトップページを出す", features=["foundation（トップ）"],
         concepts=["flask.blueprint", "flask.templates", "jinja.inheritance"],
         files=[("app/routes/main.py", W, "main_bp と index", r(1, 3, (7, 8)) + u("index"), "main_bp とトップのルートを書く"),
                ("app/templates/main/index.html", W, None, "all", "トップのテンプレートを書く"),
                (I, A, "main_bp の登録", r(148, 155), "main_bp を登録する")]),
    dict(day=7, title="エラーページ（403・404・500）", features=["errors"],
         concepts=["py.collections", "jinja.control", "flask.errors"], use=["app.logging"],
         files=[("app/core/error_handler.py", W, None, "all", "403・404・500 のハンドラを書く"),
                (I, A, "エラーハンドラとログの登録", r(13, 14, (114, 115), (120, 122)), "ハンドラとログの設定を登録する")]),
    dict(day=8, title="データベースと User モデル", features=["foundation（DB）", "users_auth（User モデル）"],
         concepts=["db.concepts", "db.model", "py.exceptions"], use=["py.type_hints", "py.datetime"],
         note="normalize_database_url の最後の行が呼ぶ _postgres_url は Day12 に書く。それまで SQLite の URL しか使わないので、呼ばれることは無い",
         files=[(I, A, "Base・db・DB の URL（SQLite）・db.init_app", r(8, 11, (17, 20), (23, 24), (93, 106), (108, 109)) + u("normalize_database_url"), "create_app に DB をつなぐ"),
                (UM, W, "User（列）", r((1, 2), (4, 5), 8, (11, 35)) + u("User.__repr__"), "User モデルを書く")]),
    dict(day=9, title="flask db upgrade で表を作り、ユーザーを入れて取り出す", features=["migrations"],
         concepts=["db.migrate", "db.session_crud", "db.select"], use=["flask.cli"],
         files=[(I, A, "Migrate・モデルの import", r(7, (29, 30), 111, (117, 118)), "Migrate を create_app に足す"),
                ("app/models/__init__.py", W, "コメントと User の import", r((1, 2), 6), "models パッケージを作る")],
         post_steps=[("flask db init・migrate・upgrade を実行する（migrations/ はコマンドが作る）", 25, "migrate"),
                     ("flask shell でユーザーを add・commit し、db.select で取り出す", 15)]),
    dict(day=10, title="パスワードのハッシュと LoginManager", features=["users_auth（土台）"],
         concepts=["web.cookie_session", "sec.password_hash", "auth.flask_login"],
         files=[(UM, A, "User.set_password・check_password", r(6) + u("User.set_password", "User.check_password"), "パスワードのメソッドを足す", {"schema": False}),
                (I, A, "LoginManager・load_user", r(6, (25, 28), 110, 175) + u("load_user"), "LoginManager を設定する"),
                (BASE, A, NAV + ": ログイン状態で切り替える枠", r(36, 39, 42), "ナビにログイン状態の枠を足す")]),
    dict(day=11, title="フォームクラスを作る（ログイン・登録・パスワード変更）", features=["users_auth（フォーム）"],
         concepts=["web.html_form", "flask.request", "form.wtforms"],
         files=[(UF, W, None, "all", "3つのフォームクラスを書く")],
         post_steps=[("flask shell で app.test_request_context(method='POST', data=…) を開き、request.form に入った値でフォームの validate() の結果とエラーを見る", 15)]),
    dict(day=12, title="ログインと、本番の PostgreSQL の URL", features=["users_auth（ログイン）", "deploy（DATABASE_URL）"],
         concepts=["sec.csrf", "flask.url_for_redirect", "deploy.postgres"], use=["flask.flash"],
         files=[(UR, W, "user_bp と login", r(1, (3, 13), (15, 17), (19, 20)) + u("login"), "user_bp と login を書く"),
                ("app/templates/user/login.html", W, None, "all", "ログイン画面を書く"),
                (I, A, "CSRFProtect・user_bp の登録・_postgres_url", r(2, 9, 31, (34, 36), 112, 153, 157) + u("_postgres_url"), "CSRF の保護・user_bp・PostgreSQL の URL の書き換えを足す"),
                (BASE, A, NAV + ": ログイン", r(40), "ナビにログインを足す")]),
    dict(day=13, title="ユーザー登録・ログアウト・プロフィール", features=["users_auth（登録・ログアウト・プロフィールと編集・パスワード変更）"],
         concepts=["auth.login_required"],
         note="ナビの『登録』『ログアウト』『プロフィール』は Day14 に足す。この Day は /register と /profile を URL で開く",
         files=[(UR, A, "register・logout・profile・edit_profile・change_password", u("register", "logout", "profile", "edit_profile", "change_password"), "5つのビューを書く"),
                ("app/templates/user/register.html", W, None, "all", "登録画面を書く"),
                ("app/templates/user/profile.html", W, None, "all", "プロフィール画面を書く"),
                ("app/templates/user/edit_profile.html", W, None, "all", "プロフィール編集画面を書く"),
                ("app/templates/user/password_change.html", W, None, "all", "パスワード変更画面を書く")]),
    dict(day=14, title="ナビの仕上げ（利用者）、Project モデル、gunicorn", features=["users_auth（ナビ）", "projects（モデル）", "deploy（gunicorn）"],
         concepts=["db.fk_one_to_many", "deploy.gunicorn"],
         files=[(BASE, A, NAV + ": プロフィール・ログアウト・登録", r((37, 38), 41), "ナビにプロフィール・ログアウト・登録を足す"),
                (PM, W, "Project（列・creator）", r(1, 3, 5, (27, 51), (66, 67)), "Project モデルを書く"),
                (UM, A, "User.created_projects", r((44, 49)), "User 側の関係を足す", {"schema": True}),
                ("app/models/__init__.py", A, "Project の import", r(4), "models パッケージに Project を足す"),
                ("gunicorn.conf.py", W, None, "all", "gunicorn の設定を書き、手元で gunicorn 'app:create_app()' を起動する")],
         post_steps=[("flask db migrate・upgrade で表を足す", 12, "migrate")]),
    dict(day=15, title="プロジェクトのメンバー（多対多）、状態・優先度の Enum、プロジェクトのフォーム", features=["project_members（モデル）", "tasks（Enum）", "projects（フォーム）"],
         concepts=["db.many_to_many"], use=["py.enum", "py.property"],
         files=[(PM, A, "project_members・Project.members・add_member・remove_member・is_member", r((7, 24), (53, 59)) + u("Project.add_member", "Project.remove_member", "Project.is_member"), "中間テーブルとメンバーのメソッドを足す", {"schema": True}),
                (UM, A, "User.member_projects", r((54, 60)), "User 側の関係を足す", {"schema": True}),
                (TM, W, "TaskStatus・TaskPriority", r(2) + u("TaskStatus", "TaskPriority"), "状態と優先度の Enum を書く"),
                ("app/forms/project.py", W, None, "all", "プロジェクトとメンバー追加のフォームを書く")],
         post_steps=[("flask db migrate・upgrade で表を足す", 12, "migrate")]),
    dict(day=16, title="Task モデル（作成者と担当者）とタスクのフォーム", features=["tasks（モデル・フォーム）"],
         concepts=["db.multiple_fk", "db.enum_column"],
         files=[(TM, A, "Task（列・関係・表示用）", r(1, 3, (5, 6), 8, (62, 104)) + u("Task.__repr__", "Task.status_label", "Task.status_badge_color", "Task.priority_label", "Task.priority_badge_color", "Task.is_overdue"), "Task モデルを書く", {"schema": True}),
                (UM, A, "User.assigned_tasks・created_tasks", r((37, 43)), "User 側の関係を足す", {"schema": True}),
                (PM, A, "Project.tasks・progress", r((61, 64)) + u("Project.progress"), "Project 側の関係を足す", {"schema": True}),
                ("app/models/__init__.py", A, "Task の import", r(5), "models パッケージに Task を足す"),
                (TF, W, None, "all", "タスクのフォームを書く")],
         post_steps=[("flask db migrate・upgrade で表を足す", 12, "migrate")]),
    dict(day=17, title="プロジェクトの一覧と詳細、テンプレートフィルター", features=["projects（一覧・詳細）"],
         concepts=["authz.ownership", "flask.template_filter", "sec.xss"],
         note="作成の画面は Day18。この Day は Day9 の flask shell でプロジェクトを入れて、一覧と詳細に出す。一覧の編集・削除と詳細のボタンは、そのビューを書く Day に足す",
         files=[(PR, W, "project_bp・check_project_access・list_projects・detail", r((1, 4), (6, 10)) + u("check_project_access", "list_projects", "detail"), "一覧と詳細のビューを書く"),
                ("app/templates/project/list.html", W, "新規作成ボタンと編集・削除の欄を除く", r((1, 5), (7, 18), (29, 36)), "一覧画面を書く"),
                ("app/templates/project/detail.html", W, "ボタンとタスクの表を除く", r((1, 14), (24, 39), (46, 47)), "詳細画面を書く"),
                (I, A, "nl2br・format_time・project_bp の登録", r(10, (124, 144), 149, 159), "フィルターを足し、project_bp を登録する")]),
    dict(day=18, title="プロジェクトの作成・編集・削除と、GitHub への push", features=["projects（作成・編集・削除）", "deploy（GitHub）"],
         concepts=["env.github"], prework=["env.accounts"],
         pre_steps=[("GitHub にリポジトリを作り、git push -u origin main で送る", 25, "push")],
         files=[(PR, A, "フォームの import・create・edit・delete", r(5) + u("create", "edit", "delete"), "作成・編集・削除のビューを書く"),
                ("app/templates/project/_form.html", W, None, "all", "共通フォームを書く"),
                ("app/templates/project/new.html", W, None, "all", "作成画面を書く"),
                ("app/templates/project/edit.html", W, None, "all", "編集画面を書く"),
                ("app/templates/project/list.html", A, "新規作成ボタンと編集・削除の欄", r(6, (19, 28)), "一覧に新規作成・編集・削除を足す")]),
    dict(day=19, title="タスクの作成・詳細と、本番で Cookie を HTTPS に限る設定", features=["tasks（作成・詳細）", "deploy（Cookie の設定）"],
         concepts=["deploy.prod_config"],
         note="タスク詳細の編集・完了の切り替え・削除のボタンは Day20、作成画面の『キャンセル』（タスク一覧へ）は Day22 に足す",
         files=[(I, A, "task_bp の登録・SESSION_COOKIE_SECURE", r((84, 85), 152, 160), "task_bp を登録し、本番の Cookie 設定を足す"),
                (TR, W, "task_bp・_accessible_projects・_can_access_project・_can_access_task・_can_edit_task・_can_delete_task・_task_form・create・detail", [("rest",)] + u("_accessible_projects", "_can_access_project", "_can_access_task", "_can_edit_task", "_can_delete_task", "_task_form", "create", "detail"), "作成と詳細のビューを書く"),
                ("app/templates/task/_form.html", W, None, "all", "共通フォームを書く"),
                ("app/templates/task/new.html", W, "キャンセルを除く", r((1, 7), (9, 11)), "作成画面を書く"),
                (TD, W, "ボタン・作業時間欄・コメント欄を除く", r((1, 15), (36, 51), (107, 108)), "詳細画面を書く")]),
    dict(day=20, title="タスクの編集・削除・完了の切り替えと、モデルでの入力チェック", features=["tasks（編集・削除・完了の切り替え・入力チェック）"],
         concepts=["db.validates"],
         files=[(TR, A, "edit・delete・toggle_task_complete", u("edit", "delete", "toggle_task_complete"), "編集・削除・完了の切り替えのビューを書く"),
                ("app/templates/task/edit.html", W, None, "all", "編集画面を書く"),
                (TD, A, "編集・完了の切り替え・削除のボタン", r((16, 35)), "タスク詳細にボタンを足す"),
                ("app/core/exceptions.py", W, None, "all", "ValidationError を作る"),
                (TM, A, "validate_title・validate_description・validate_estimated_hours", r(9) + u("Task.validate_title", "Task.validate_description", "Task.validate_estimated_hours"), "@validates を足す", {"schema": False})]),
    dict(day=21, title="タスク一覧・絞り込み・一括完了", features=["tasks（一覧）", "task_filters", "bulk"],
         concepts=["db.search_query"],
         files=[(TR, A, "_render_task_list・list_tasks・my_tasks・bulk_complete", u("_render_task_list", "list_tasks", "my_tasks", "bulk_complete"), "一覧・マイタスク・一括完了のビューを書く"),
                ("app/templates/task/list.html", W, None, "all", "一覧画面を書く"),
                ("app/templates/task/_table.html", W, None, "all", "タスクの表を部品にする"),
                (TM, A, "is_doing", u("Task.is_doing"), "作業中かどうかを返すプロパティを足す", {"schema": False}),
                (BASE, A, NAV + ": プロジェクト・タスク", r(20, (22, 23), 28), "ナビにプロジェクトとタスクを足す")]),
    dict(day=22, title="プロジェクトのメンバー画面と、プロジェクト詳細の仕上げ", features=["project_members（ビュー・画面）", "projects（詳細の仕上げ）"],
         concepts=[],
         files=[(PR, A, "members・add_member・remove_member", u("members", "add_member", "remove_member"), "メンバーのビューを書く"),
                ("app/templates/project/members.html", W, None, "all", "メンバー画面を書く"),
                ("app/templates/project/detail.html", A, "メンバー・編集・削除のボタンとタスクの表", r((15, 23), (41, 45)), "プロジェクト詳細にボタンとタスクの表を足す"),
                ("app/templates/task/new.html", A, "キャンセル", r(8), "タスクの作成画面にキャンセル（タスク一覧へ）を足す")]),
    dict(day=23, title="Comment モデルとコメントのフォーム", features=["comments（モデル・フォーム）"],
         concepts=[],
         files=[("app/models/comment.py", W, None, "all", "Comment モデルを書く"),
                (TM, A, "Task.comments", r((106, 109)), "Task 側の関係を足す", {"schema": True}),
                (UM, A, "User.comments", r((51, 52)), "User 側の関係を足す", {"schema": True}),
                ("app/models/__init__.py", A, "Comment の import", r(3), "models パッケージに Comment を足す"),
                ("app/forms/comment.py", W, None, "all", "コメントのフォームを書く")],
         post_steps=[("flask db migrate・upgrade で表を足す", 12, "migrate")]),
    dict(day=24, title="コメントの投稿・編集・削除と、Render への公開", features=["comments", "deploy"],
         concepts=["deploy.render"],
         push=("commit・push し、Render の Blueprint で初回デプロイして本番の URL を開く", 20),
         files=[("app/routes/comment.py", W, None, "all", "コメントのビューを書く"),
                ("app/templates/comment/edit.html", W, None, "all", "コメント編集画面を書く"),
                (TD, A, "コメント欄", r((80, 106)), "タスク詳細にコメント欄を足す"),
                (I, A, "comment_bp の登録", r(146, 158), "comment_bp を登録する"),
                ("render.yaml", W, None, "all", "render.yaml を書く（branch は main）", {"learner_lines": LEARNER_RENDER})]),
    dict(day=25, title="ユーザー管理（管理者）", features=["user_admin"],
         concepts=["authz.admin"],
         push=("commit・push して Render の自動デプロイを待つ", 5),
         files=[(UR, A, "list_users・view_user・edit_user", u("list_users", "view_user", "edit_user"), "ユーザー管理のビューを書く"),
                ("app/templates/user/list.html", W, None, "all", "ユーザー一覧を書く"),
                ("app/templates/user/detail.html", W, None, "all", "ユーザー詳細を書く"),
                ("app/templates/user/edit_user.html", W, None, "all", "ユーザー編集を書く"),
                (BASE, A, NAV + ": ユーザー（管理者）", r((25, 27)), "管理者のナビを足す")]),
    dict(day=26, title="作業時間の記録", features=["time_tracking"],
         concepts=[],
         push=("commit・push して Render の自動デプロイを待つ", 5),
         files=[(TM, A, "start_timer・stop_timer", u("Task.start_timer", "Task.stop_timer"), "タイマーのメソッドを足す", {"schema": False}),
                ("app/forms/time_tracking.py", W, None, "all", "作業時間のフォームを書く"),
                (TR, A, "作業時間のフォームの import・time_tracking・quick_time_add・start_task・stop_task", r(16) + u("time_tracking", "quick_time_add", "start_task", "stop_task"), "作業時間のビューを書く"),
                ("app/templates/task/time_tracking.html", W, None, "all", "作業時間の画面を書く"),
                (TD, A, "作業時間欄", r((53, 78)), "タスク詳細に作業時間欄を足す")]),
    dict(day=27, title="横断検索", features=["search"],
         concepts=[],
         note="ナビの検索窓は Day29 に足す。この Day は /search/ を URL で開く",
         push=("commit・push して Render の自動デプロイを待つ", 5),
         files=[("app/forms/search.py", W, None, "all", "検索フォームを書く"),
                ("app/routes/search.py", W, None, "all", "検索のビューを書く"),
                ("app/templates/search/index.html", W, None, "all", "検索画面を書く"),
                (I, A, "search_bp の登録", r(151, 162), "search_bp を登録する")]),
    dict(day=28, title="ダッシュボードと /health", features=["dashboard", "deploy（ヘルスチェック）", "seed（配布を使う）"],
         concepts=["db.aggregate"], use=["app.service", "deploy.health"],
         push=("commit・push して Render の自動デプロイを待ち、/health を開く", 5),
         files=[(I, A, "dashboard_bp の登録・flask seed コマンド", r(147, 156, (164, 170)), "dashboard_bp と seed コマンドを登録する"),
                ("app/core/dashboard_service.py", W, None, "all", "集計の関数を書く"),
                ("app/routes/dashboard.py", W, None, "all", "ダッシュボードのビューを書く"),
                ("app/templates/dashboard/index.html", W, None, "all", "ダッシュボード画面を書く"),
                ("app/routes/main.py", A, "health", r(5) + u("health"), "/health を書く")]),
    dict(day=29, title="作業レポートとナビの仕上げ", features=["reports"],
         concepts=[],
         push=("commit・push して Render の自動デプロイを待ち、本番でレポートを開く", 5),
         files=[("app/routes/report.py", W, None, "all", "レポートのビューを書く"),
                ("app/templates/report/dashboard.html", W, None, "all", "統計画面を書く"),
                ("app/templates/report/weekly.html", W, None, "all", "週次レポート画面を書く"),
                (I, A, "report_bp の登録", r(150, 161), "report_bp を登録する"),
                (BASE, A, NAV + ": ダッシュボード・レポート・検索", r(21, 24, (30, 34)), "ナビにダッシュボード・レポート・検索を足す")]),
    dict(day=30, title="祝賀と総まとめ（新機能なし。CSS の変数で着せ替える）", files=[], concepts=["web.css_variables"],
         pre_steps=[("30日で作ったものを画面とコードで振り返る", 40), ("本番の URL で通しの操作を確かめる", 30), ("CSS の変数で自分の色に着せ替える", 24), ("次に学ぶことを選ぶ", 20)]),
]


# テストの Day。conftest の app fixture が db を使うので、どのテストも DB の Day（8）より前には回せない。
# scenario fixture は Task を作るので、scenario を使うテストは Task モデルの Day（16）以降になる。
# test_database_config.py は先頭で POSTGRES_DRIVER（Day12 に書く）を import するので、ファイルごと Day12 に置く。
_T = {
 8: ['test_basic_auth.py::TestBasicAuth::test_app_loads', 'test_errors.py::test_unhandled_exception_shows_500_page', 'test_errors.py::test_unknown_url_shows_404_page', 'test_main.py::test_error_page_links_to_top_page'],
 10: ['test_basic_auth.py::TestBasicAuth::test_basic_user_creation', 'test_models.py::TestUserModel::test_user_admin_property', 'test_models.py::TestUserModel::test_user_creation', 'test_models.py::TestUserModel::test_user_password_hashing'],
 12: ['test_basic_auth.py::TestBasicAuth::test_login_page_loads', 'test_boundaries.py::test_login_keeps_inside_next_with_japanese', 'test_boundaries.py::test_login_refuses_more_outside_next', 'test_database_config.py::test_default_sqlite_creates_instance_and_db_file', 'test_database_config.py::test_postgres_url_is_normalized_and_engine_builds', 'test_database_config.py::test_sqlite_absolute_path_is_kept', 'test_database_config.py::test_sqlite_memory_is_kept', 'test_database_config.py::test_sqlite_relative_path_starts_from_project_root', 'test_database_config.py::test_unsupported_url_error_hides_password', 'test_database_config.py::test_unsupported_url_fails_loudly', 'test_routes.py::TestAuthRoutes::test_invalid_login', 'test_routes.py::TestAuthRoutes::test_login_form_posts_next_back', 'test_routes.py::TestAuthRoutes::test_login_ignores_external_next', 'test_routes.py::TestAuthRoutes::test_login_page_accessible', 'test_routes.py::TestAuthRoutes::test_login_redirects_to_next', 'test_routes.py::TestAuthRoutes::test_valid_login'],
 13: ['test_basic_auth.py::TestBasicAuth::test_register_page_loads', 'test_basic_auth.py::test_register_redirects_authenticated_user', 'test_boundaries.py::test_edit_profile_length_boundary', 'test_boundaries.py::test_register_counts_email_length_after_lower', 'test_boundaries.py::test_register_email_boundary', 'test_boundaries.py::test_register_refuses_name_that_matches_after_strip', 'test_boundaries.py::test_register_rejects_control_chars', 'test_routes.py::TestAuthRoutes::test_logout', 'test_routes.py::TestAuthRoutes::test_register_page_accessible', 'test_users.py::test_edit_profile_rejects_duplicate_name', 'test_users.py::test_edit_profile_rejects_too_long_email', 'test_users.py::test_edit_profile_rejects_too_long_name', 'test_users.py::test_register_rejects_mismatched_password_confirm', 'test_users.py::test_register_rejects_too_long_email', 'test_users.py::test_register_stores_name_without_html_escape'],
 14: ['test_main.py::test_top_page_is_guide_for_guest'],
 15: ['test_models.py::TestProjectModel::test_project_creation'],
 16: ['test_main.py::test_login_redirects_to_top_page', 'test_main.py::test_top_page_for_logged_in_user', 'test_models.py::TestProjectModel::test_project_tasks_relationship', 'test_models.py::TestTaskModel::test_task_creation', 'test_models.py::TestTaskModel::test_task_is_overdue_property', 'test_models.py::TestTaskModel::test_task_priority_enum', 'test_models.py::TestTaskModel::test_task_status_enum', 'test_models.py::test_user_and_task_tables_do_not_reference_each_other', 'test_users.py::test_edit_profile_rejects_duplicate_email', 'test_users.py::test_login_with_malformed_email_does_not_log_in', 'test_users.py::test_profile_and_edit_profile', 'test_users.py::test_register_rejects_invalid_input'],
 17: ['test_routes.py::test_admin_sees_all_projects_in_list', 'test_routes.py::test_member_list_still_excludes_other_projects'],
 18: ['test_boundaries.py::test_create_project_allows_newlines_in_description', 'test_boundaries.py::test_create_project_rejects_control_chars', 'test_boundaries.py::test_project_list_delete_confirm_says_tasks_go_too', 'test_routes.py::TestProjectRoutes::test_create_project_get', 'test_routes.py::TestProjectRoutes::test_create_project_post', 'test_routes.py::TestProjectRoutes::test_projects_list_authenticated', 'test_routes.py::TestProjectRoutes::test_projects_list_requires_login', 'test_routes.py::test_delete_project_with_tasks_deletes_its_tasks', 'test_security.py::test_unauthorized_access'],
 19: ['test_routes.py::TestTaskRoutes::test_create_task_get', 'test_routes.py::TestTaskRoutes::test_create_task_post', 'test_routes.py::TestTaskRoutes::test_task_detail', 'test_routes.py::test_create_task_accepts_member_or_admin_assignee', 'test_routes.py::test_create_task_rejects_non_member_assignee', 'test_routes.py::test_create_task_rejects_project_outside_membership', 'test_routes.py::test_create_task_without_project_goes_to_project_list', 'test_routes.py::test_task_detail_of_other_project_goes_to_project_list'],
 20: ['test_issue93_additions.py::test_task_detail_has_complete_and_reopen_button', 'test_issue93_additions.py::test_task_title_length_boundary', 'test_issue93_additions.py::test_toggle_task_complete', 'test_routes.py::TestTaskRoutes::test_edit_task', 'test_routes.py::test_create_and_edit_task_with_due_date', 'test_routes.py::test_create_task_with_too_long_description_shows_error', 'test_routes.py::test_delete_task_returns_to_its_project', 'test_routes.py::test_edit_task_rejects_non_member_assignee', 'test_routes.py::test_edit_task_sets_updated_at_in_utc', 'test_routes.py::test_toggle_task_complete_hides_exception_text'],
 21: ['test_bulk.py::test_bulk_complete_by_creator_of_unassigned_task', 'test_bulk.py::test_bulk_complete_ignores_task_after_creator_left_project', 'test_bulk.py::test_bulk_complete_ignores_task_of_other_member_in_same_project', 'test_bulk.py::test_bulk_complete_ignores_tasks_of_other_people', 'test_bulk.py::test_bulk_complete_marks_selected_tasks_done', 'test_bulk.py::test_bulk_complete_without_selection', 'test_bulk.py::test_my_tasks_shows_only_assigned', 'test_bulk.py::test_task_list_filters_by_status_and_keyword', 'test_bulk.py::test_task_list_has_bulk_complete_form', 'test_issue93_additions.py::test_project_stats_enum', 'test_routes.py::TestProjectRoutes::test_project_detail', 'test_routes.py::TestTaskRoutes::test_tasks_list_authenticated', 'test_routes.py::TestTaskRoutes::test_tasks_list_requires_login', 'test_security.py::test_project_access_control', 'test_users.py::test_project_name_is_escaped_once'],
 22: ['test_boundaries.py::test_project_detail_delete_confirm_says_tasks_go_too', 'test_routes.py::test_non_creator_member_sees_no_edit_delete_buttons', 'test_routes.py::test_project_delete_is_post_form_with_confirm', 'test_security.py::test_member_name_is_not_put_into_confirm_script'],
 23: ['test_boundaries.py::test_comment_edit_form_has_no_cancel_field', 'test_boundaries.py::test_migrations_chain_matches_models', 'test_comments.py::test_delete_project_with_commented_task_deletes_comments', 'test_comments.py::test_delete_task_with_comments_deletes_comments'],
 24: ['test_boundaries.py::test_add_comment_rejects_control_chars', 'test_comments.py::test_admin_who_is_not_member_can_post_comment', 'test_comments.py::test_author_can_edit_and_delete_comment', 'test_comments.py::test_comment_html_is_escaped_and_newlines_become_br', 'test_comments.py::test_comment_without_task_id_goes_to_task_list', 'test_comments.py::test_empty_comment_returns_to_task_without_saving', 'test_comments.py::test_member_can_post_comment', 'test_comments.py::test_other_user_cannot_edit_or_delete_comment', 'test_comments.py::test_outsider_cannot_post_comment', 'test_comments.py::test_task_creator_sees_delete_button_on_others_comment'],
 25: ['test_boundaries.py::test_admin_edit_user_length_boundary', 'test_errors.py::test_editing_other_user_shows_403_page', 'test_users.py::test_admin_edit_user_rejects_duplicate_name', 'test_users.py::test_admin_edit_user_rejects_too_long_values', 'test_users.py::test_admin_sees_user_list_with_links', 'test_users.py::test_non_admin_is_redirected_from_user_list', 'test_users.py::test_user_detail_page', 'test_users.py::test_user_list_filters'],
 26: ['test_time_tracking.py::test_outsider_cannot_start_timer', 'test_time_tracking.py::test_owner_sees_timer_on_task_detail', 'test_time_tracking.py::test_quick_time_adds_minutes', 'test_time_tracking.py::test_quick_time_rejects_invalid_minutes', 'test_time_tracking.py::test_start_and_stop_timer_adds_elapsed_minutes', 'test_time_tracking.py::test_starting_timer_stops_my_other_running_timer', 'test_time_tracking.py::test_time_tracking_form_converts_hours_to_minutes'],
 27: ['test_boundaries.py::test_search_rejects_control_chars', 'test_boundaries.py::test_valid_search_does_query_tasks', 'test_boundaries.py::test_value_outside_the_choices_does_not_query_tasks', 'test_search.py::test_date_from_alone_runs_search_and_filters_by_due_date', 'test_search.py::test_date_to_at_the_last_day_of_the_calendar_does_not_fail', 'test_search.py::test_date_to_includes_the_whole_end_date', 'test_search.py::test_keyword_finds_task_and_project', 'test_search.py::test_keyword_ignores_case_with_ilike', 'test_search.py::test_outsider_does_not_see_other_peoples_tasks', 'test_search.py::test_quick_search_page_is_removed', 'test_search.py::test_search_page_without_condition_shows_form', 'test_search.py::test_status_filter_excludes_other_status', 'test_search.py::test_value_outside_the_choices_shows_form_without_search'],
 28: ['test_health.py::test_health_returns_503_when_database_is_unreachable', 'test_health.py::test_health_returns_ok_without_login', 'test_routes.py::TestDashboardRoutes::test_dashboard_authenticated', 'test_routes.py::TestDashboardRoutes::test_dashboard_requires_login'],
 29: ['test_pages.py::test_every_get_page_renders', 'test_routes.py::TestReportRoutes::test_reports_authenticated', 'test_routes.py::TestReportRoutes::test_reports_requires_login', 'test_routes.py::TestReportRoutes::test_task_report', 'test_routes.py::TestReportRoutes::test_weekly_report_counts_task_done_on_monday_morning', 'test_search.py::test_nav_search_box_sends_keyword_to_search_page'],
}
TEST_DAY = {"tests/" + t: d for d, ts in _T.items() for t in ts}
DIST = {BASE: {"typed": 21}}

COMMITS = {"S1": "3f27f47", "S2": "8bbce5c", "S3": "c39ca62", "S4": "7db973e", "S5": "68f220f", "S6": "99bc600",
           "S7": "c549a94", "S8": "99bc600", "S9": "cb3138c", "S10": "cb3138c", "S11": "5da70fa", "S12": "ed971b2",
           "S13": "99bc600", "S14": "3c44e06", "S15": "a03d69c", "S16": "efc2640", "S18": "efc2640", "S19": "a2b7a4f",
           "S20": "e0aff86", "S21": "2408337"}


def _simplify(old):
    out = []
    for e in old:
        e = dict(e)
        e["applied_to_days"] = True
        if e["id"] == "S17":
            e["result"] = "入れる物が無かった（task.create の route は c49c494 の時点で1行だけ。見積もり F12 の誤り）"
        else:
            e["result"] = f"app/ に入れた（{COMMITS[e['id']]}）。行数は days の lines が実ファイルから数え直している"
        if e["id"] == "S20":
            e["result"] += "。normalize_database_url は Day8、_postgres_url は Day12 に、どちらも1日で書き切る"
        out.append(e)
    return out


def _options(old):
    out = []
    for e in old:
        e = dict(e)
        if e["kind"] == "scope_cut":
            e["decision"] = "落とさない（2026-10-30 のユーザー決定: 30日にして機能は全部残す）"
        else:
            e["decision"] = "採らない（2026-10-30 のユーザー決定: 30日にし、1日の上限は変えない）"
        out.append(e)
    return out


def _distributed(old):
    out = []
    for e in old:
        e = dict(e)
        p = e.get("path")
        if p == BASE:
            e.update(lines_now=54, distributed_lines=35, typed_lines=21,
                     reason="Bootstrap・Bootstrap Icons・配布の tokens.css の読み込み、レイアウト、flash の表示（35行）は、教える概念が無い。ナビの項目（21行）だけを、"
                            "そのエンドポイントができる Day ごとに足す（Day10・12・14・21・25・29）。scaffold には、ナビの項目が空の版を入れる（Phase 3.7 で build-scaffold.sh が作る）")
        elif p == "app/seed.py":
            e["reason"] = "中身はデモ用のデータの並びで、新しい概念が無い。読者は Day28 で flask seed を実行するだけにする。seed コマンドの登録（create_app の7行）は写経"
        elif p == "app/templates/errors/error.html":
            e.update(lines_now=8, used_from_day=7,
                     reason="表示だけの画面。Day7 で読者が書くのはハンドラ（core/error_handler.py）の側。画面に出るのはハンドラを登録する Day7 から（used_from_day）")
        elif p == ".env.example":
            e["reason"] = "Day5（設定を config.py と .env に分ける日）で .env に写して値を入れる。ファイル自体は打たない。load_dotenv と環境変数の説明も Day5"
        elif p == ".gitignore":
            e["reason"] = "Day4 の最初の commit で .venv・instance/・.env を Git に入れないために、最初から手元に要る。Day4 で中身を読んで理由を説明する（打たない）"
        elif p == "pyproject.toml・poetry.lock・poetry.toml":
            e["reason"] = e["reason"].replace("Day3", "Day3")
        elif p == "migrations/versions/*.py":
            e["reason"] = ("flask db migrate が作る。読者の手元では Day9・14・15・16・23 の5本になる。app/ も reader-tree の day-30-end と同じ5本（revision day09〜day23）に置き換えた（2026-11-01）")
        elif p == "tests/":
            e["reason"] = ("test.pytest は backstage（AGENTS.md「テストコードは教材に載せない」）。各 Day の最後の確認は flask run と画面で行い、"
                           "test_markers は Phase 3.8 の verify_day が Day の時点のツリーで回す。conftest の app fixture が db を使うので、"
                           "どのテストも Day8 より前には回せない。scenario fixture は Task を作るので、scenario を使うテストは Day16 以降に置いた")
        out.append(e)
    return out


def _concepts(old):
    c = {k: dict(v) for k, v in old.items()}
    c["app.service"]["name"] = "処理をまとめる関数（dashboard_service.py に集計を切り出す）"
    return c


NOTES = {
    "meta": {
        "status": ("30日の日割り（Phase 3.6b）。2026-10-30 のユーザー決定（30日・機能は全部残す・1日の上限は変えない・S1〜S21 を app/ に入れる）を反映した。"
                   "行数は scratchpad の gen30.py が作業ツリーの実ファイルから数えている。ゲート（引数なし）で app/・tests/ と突き合わせる"),
        "measured_on": "2026-10-30",
        "decisions": [
            "日数は30日。Day1〜29 で機能を作り、Day30 は祝賀（新機能・概念・ファイルなし）",
            "機能は全部残す（options の O1〜O6 は落とさない。M1〜M4 は採らない）",
            "1日の上限は 写経 200 行・新しい概念 3つ・新規と変更のファイル 5つ・Step 合計 120 分のまま",
            "簡素化 S1〜S21 は app/ に入れた（S3・S9・S18 の振る舞いの変化も了承済み）",
            "学習者向けの render.yaml（scaffold で配るもの）は branch: main。redmine-clone 本体の render.yaml は develop のまま（Phase 3.7）",
        ],
        "known_gaps": [
            "見積もり分（minutes）だけは over が残る（over の accepted、approved: false＝ユーザー未了承）。合計が枠を超えるので、並べ替えでは消せない。行・概念・ファイルは全 Day が上限内",
            "前の Day の行が後の Day のものを指す所は、ビュー・テンプレート・import の名前まで 0 件（check_day_budget の forward）。テンプレートの中の属性やモデルの relationship の文字列は静的には見ず、check_day_trees.py が Day ごとのツリーで起動・GET の全画面・その Day までのテストを回して確かめる（Day4〜29 で 0 件）",
            "User の親クラス UserMixin（Day8）は、LoginManager を教える Day10 より前に書く（import は通る）。Day10 で何のための親クラスかを説明する",
            "画面の部品を後の Day に足す所がある（ナビの項目、プロジェクト一覧の新規作成・編集・削除は Day18、プロジェクト詳細のボタンとタスクの表は Day22、タスク詳細のボタンは Day20、作成画面のキャンセルは Day22）。どれも行の単位で range に書いてあり、書いた行は後で書き換えない",
        ],
        "sources": ["scratchpad/p36b/replan/gen30.py（日割りの組み立て。行数は作業ツリーから数える）",
                    "scratchpad/p36b/replan/plan30.py（各 Day のファイルと unit・range、テストの Day）",
                    "scratchpad/p36/concepts.json（概念の一覧の元）"],
    },
    "policy": {
        "celebration_day": 30,
        "learner_branch": "main",
        "why": "§4 の『最終日は祝賀で新機能なし』『Python 入門・Git・デプロイは祝賀の前まで』と、初心者が詰まる抜け（migrate の Step、commit・push の Step）を、下書きを動かすたびに機械で見るため",
        "one_day_per_function": {
            "rule": "関数は1日で書き切り、書いた行を後の Day で書き換えない（後戻り禁止）",
            "exceptions": {
                "create_app": "拡張・Blueprint・フィルター・CLI の登録を足していく組み立ての関数。Day4〜29 に分けて書き足すが、足すのは新しい行だけで、前の Day に書いた行は変えない（files の range が Day ごとの行を指す）",
            },
            "pending": {},
            "resolved": {
                "models の import": "app/models/__init__.py をモデルごとに1行の import にした（ed8b674）。Day9 にコメントと User、Day14 に Project、Day16 に Task、Day23 に Comment の行を足す。create_app は from app import models の1行（Day9）",
                "前向きの参照": "前の Day の行が後の Day のビュー・テンプレート・名前を指す所は 0 件（check_day_budget の forward）。Day ごとのツリーで起動・GET の全画面・その Day までのテストを check_day_trees.py で確かめた",
                "normalize_database_url": "S20 で PostgreSQL 側を _postgres_url に分けた。normalize_database_url は Day8 に1日で書き切り、_postgres_url は Day12 に関数ごと足す（最後の行の呼び出しは Day8 に書くが、Day12 まで SQLite の URL しか通らない）",
            },
        },
    },
    "distributed": _distributed,
    "simplify": _simplify,
    "options": _options,
    "concepts": _concepts,
}
