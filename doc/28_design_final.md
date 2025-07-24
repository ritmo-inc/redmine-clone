# Day 28: 🎨 「最高の見た目！」最終デザイン調整

---

## 今日のゴール

アプリケーション全体のデザインを統一し、プロ品質の美しい UI に仕上げる。「自分が作ったとは思えない」完成度を目指す

---

## なぜこれを学ぶのか？

どれだけ機能が優秀でも、見た目が美しくなければユーザーは使い続けてくれません。最後の仕上げとして、細部までこだわったデザインに調整することで、本当に「商品レベル」のアプリケーションが完成します。

**例え話**: 料理で言えば「盛り付け」の段階。味は完璧でも、美しく盛り付けられていなければ、お客さんは感動しません。UI デザインも同じで、最後の仕上げが全体の印象を決定します。

---

## 実装内容

### 1. カスタム CSS・デザインシステムの構築

```css
/* app/static/css/modern-ui.css */
/**
 * Day 28: 最終デザインシステム
 *
 * 【初心者向け解説】
 * アプリケーション全体で統一されたデザインを実現するための
 * カスタムCSSファイルです。
 */

/* ===== デザインシステム基盤 ===== */
:root {
  /* カラーパレット */
  --primary-color: #0d6efd;
  --primary-dark: #0b5ed7;
  --primary-light: #6ea8fe;
  --secondary-color: #6c757d;
  --success-color: #198754;
  --warning-color: #ffc107;
  --danger-color: #dc3545;
  --info-color: #0dcaf0;
  --light-color: #f8f9fa;
  --dark-color: #212529;

  /* グレースケール */
  --gray-50: #fafafa;
  --gray-100: #f5f5f5;
  --gray-200: #eeeeee;
  --gray-300: #e0e0e0;
  --gray-400: #bdbdbd;
  --gray-500: #9e9e9e;
  --gray-600: #757575;
  --gray-700: #616161;
  --gray-800: #424242;
  --gray-900: #212121;

  /* レイアウト */
  --border-radius-sm: 0.375rem;
  --border-radius: 0.5rem;
  --border-radius-lg: 0.75rem;
  --border-radius-xl: 1rem;

  /* 影効果 */
  --shadow-sm: 0 1px 2px 0 rgba(0, 0, 0, 0.05);
  --shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.1), 0 1px 2px 0 rgba(0, 0, 0, 0.06);
  --shadow-md: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
  --shadow-lg: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);

  /* トランジション */
  --transition-fast: 150ms ease-in-out;
  --transition-normal: 250ms ease-in-out;
  --transition-slow: 350ms ease-in-out;
}

/* ===== ベーススタイル ===== */
body {
  font-family: "Hiragino Kaku Gothic ProN", "Hiragino Sans", "Meiryo",
    sans-serif;
  line-height: 1.6;
  color: var(--gray-800);
  background-color: var(--gray-50);
}

/* ===== ナビゲーション強化 ===== */
.navbar-modern {
  background: linear-gradient(
    135deg,
    var(--primary-color) 0%,
    var(--primary-dark) 100%
  );
  box-shadow: var(--shadow-md);
  padding: 1rem 0;
}

.navbar-modern .navbar-brand {
  font-weight: 700;
  font-size: 1.5rem;
  color: white !important;
}

.navbar-modern .nav-link {
  color: rgba(255, 255, 255, 0.9) !important;
  font-weight: 500;
  padding: 0.5rem 1rem !important;
  border-radius: var(--border-radius);
  transition: all var(--transition-fast);
  margin: 0 0.25rem;
}

.navbar-modern .nav-link:hover {
  background-color: rgba(255, 255, 255, 0.15);
  color: white !important;
  transform: translateY(-2px);
}

.navbar-modern .nav-link.active {
  background-color: rgba(255, 255, 255, 0.2);
  color: white !important;
}

/* ===== カード強化 ===== */
.card-modern {
  border: none;
  border-radius: var(--border-radius-lg);
  box-shadow: var(--shadow);
  transition: all var(--transition-normal);
  background-color: white;
}

.card-modern:hover {
  box-shadow: var(--shadow-lg);
  transform: translateY(-5px);
}

.card-modern .card-header {
  background: linear-gradient(135deg, var(--gray-50) 0%, white 100%);
  border-bottom: 1px solid var(--gray-200);
  border-radius: var(--border-radius-lg) var(--border-radius-lg) 0 0;
  padding: 1.25rem;
}

.card-modern .card-body {
  padding: 1.5rem;
}

.card-modern .card-footer {
  background-color: var(--gray-50);
  border-top: 1px solid var(--gray-200);
  border-radius: 0 0 var(--border-radius-lg) var(--border-radius-lg);
}

/* ===== タスクカード特別デザイン ===== */
.task-card {
  position: relative;
  overflow: hidden;
}

.task-card::before {
  content: "";
  position: absolute;
  top: 0;
  left: 0;
  width: 4px;
  height: 100%;
  background: var(--primary-color);
  transition: width var(--transition-fast);
}

.task-card:hover::before {
  width: 8px;
}

.task-card.priority-high::before {
  background: var(--danger-color);
}

.task-card.priority-medium::before {
  background: var(--warning-color);
}

.task-card.priority-low::before {
  background: var(--success-color);
}

/* ===== ボタン強化 ===== */
.btn-modern {
  border-radius: var(--border-radius);
  font-weight: 500;
  padding: 0.75rem 1.5rem;
  transition: all var(--transition-fast);
  box-shadow: var(--shadow-sm);
  border: none;
  position: relative;
  overflow: hidden;
}

.btn-modern::before {
  content: "";
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(
    90deg,
    transparent,
    rgba(255, 255, 255, 0.2),
    transparent
  );
  transition: left var(--transition-normal);
}

.btn-modern:hover::before {
  left: 100%;
}

.btn-modern:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow-md);
}

.btn-modern:active {
  transform: translateY(0);
}

/* ===== フォーム強化 ===== */
.form-control-modern {
  border: 2px solid var(--gray-200);
  border-radius: var(--border-radius);
  padding: 0.75rem 1rem;
  transition: all var(--transition-fast);
  background-color: white;
}

.form-control-modern:focus {
  border-color: var(--primary-color);
  box-shadow: 0 0 0 0.2rem rgba(13, 110, 253, 0.25);
  outline: none;
}

.form-label-modern {
  font-weight: 600;
  color: var(--gray-700);
  margin-bottom: 0.5rem;
}

/* ===== バッジ・ステータス表示強化 ===== */
.badge-modern {
  font-size: 0.8rem;
  font-weight: 500;
  padding: 0.5rem 0.75rem;
  border-radius: var(--border-radius-xl);
  text-transform: none;
  letter-spacing: 0.025em;
}

.status-pending {
  background: linear-gradient(135deg, #64748b, #94a3b8);
  color: white;
}

.status-in-progress {
  background: linear-gradient(135deg, #0ea5e9, #38bdf8);
  color: white;
}

.status-completed {
  background: linear-gradient(135deg, #059669, #10b981);
  color: white;
}

.priority-high {
  background: linear-gradient(135deg, #dc2626, #ef4444);
  color: white;
}

.priority-medium {
  background: linear-gradient(135deg, #d97706, #f59e0b);
  color: white;
}

.priority-low {
  background: linear-gradient(135deg, #059669, #10b981);
  color: white;
}

/* ===== アニメーション効果 ===== */
@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@keyframes pulse {
  0%,
  100% {
    transform: scale(1);
  }
  50% {
    transform: scale(1.05);
  }
}

.fade-in-up {
  animation: fadeInUp var(--transition-normal) ease-out;
}

.pulse-hover:hover {
  animation: pulse 1s infinite;
}

/* ===== 通知・アラート強化 ===== */
.alert-modern {
  border: none;
  border-radius: var(--border-radius-lg);
  padding: 1rem 1.5rem;
  box-shadow: var(--shadow-sm);
  position: relative;
  overflow: hidden;
}

.alert-modern::before {
  content: "";
  position: absolute;
  top: 0;
  left: 0;
  width: 4px;
  height: 100%;
}

.alert-modern.alert-success::before {
  background: var(--success-color);
}

.alert-modern.alert-warning::before {
  background: var(--warning-color);
}

.alert-modern.alert-danger::before {
  background: var(--danger-color);
}

.alert-modern.alert-info::before {
  background: var(--info-color);
}

/* ===== 進捗バー強化 ===== */
.progress-modern {
  height: 10px;
  border-radius: var(--border-radius-xl);
  background-color: var(--gray-200);
  overflow: hidden;
  box-shadow: inset 0 1px 2px rgba(0, 0, 0, 0.1);
}

.progress-modern .progress-bar {
  border-radius: var(--border-radius-xl);
  transition: width var(--transition-slow);
  background: linear-gradient(
    135deg,
    var(--primary-color),
    var(--primary-light)
  );
  position: relative;
  overflow: hidden;
}

.progress-modern .progress-bar::before {
  content: "";
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(
    90deg,
    transparent,
    rgba(255, 255, 255, 0.3),
    transparent
  );
  animation: shimmer 2s infinite;
}

@keyframes shimmer {
  0% {
    left: -100%;
  }
  100% {
    left: 100%;
  }
}

/* ===== テーブル強化 ===== */
.table-modern {
  background-color: white;
  border-radius: var(--border-radius-lg);
  overflow: hidden;
  box-shadow: var(--shadow);
}

.table-modern thead th {
  background: linear-gradient(135deg, var(--gray-100), var(--gray-50));
  border-bottom: 2px solid var(--gray-200);
  font-weight: 600;
  color: var(--gray-700);
  padding: 1rem;
}

.table-modern tbody tr {
  transition: background-color var(--transition-fast);
}

.table-modern tbody tr:hover {
  background-color: var(--gray-50);
}

.table-modern tbody td {
  padding: 1rem;
  border-bottom: 1px solid var(--gray-100);
}

/* ===== ローディング効果 ===== */
.loading-spinner {
  display: inline-block;
  width: 2rem;
  height: 2rem;
  border: 0.25rem solid var(--gray-200);
  border-radius: 50%;
  border-top-color: var(--primary-color);
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

/* ===== モバイル最適化 ===== */
@media (max-width: 768px) {
  .card-modern {
    margin-bottom: 1rem;
  }

  .btn-modern {
    width: 100%;
    margin-bottom: 0.5rem;
  }

  .table-responsive-modern {
    border-radius: var(--border-radius-lg);
    box-shadow: var(--shadow);
  }
}

/* ===== スクロールバー強化 ===== */
::-webkit-scrollbar {
  width: 8px;
}

::-webkit-scrollbar-track {
  background: var(--gray-100);
  border-radius: var(--border-radius);
}

::-webkit-scrollbar-thumb {
  background: var(--gray-400);
  border-radius: var(--border-radius);
  transition: background var(--transition-fast);
}

::-webkit-scrollbar-thumb:hover {
  background: var(--gray-500);
}

/* ===== ダークモード対応 ===== */
@media (prefers-color-scheme: dark) {
  :root {
    --gray-50: #1f2937;
    --gray-100: #111827;
    --light-color: #374151;
    --dark-color: #f9fafb;
  }

  body {
    background-color: var(--gray-100);
    color: var(--gray-200);
  }

  .card-modern {
    background-color: var(--gray-800);
    color: var(--gray-200);
  }
}
```

### 2. 改良されたベーステンプレート

```html
<!-- app/templates/base_modern.html -->
<!DOCTYPE html>
<html lang="ja">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>{% block title %}タスク管理システム{% endblock %}</title>

    <!-- Bootstrap 5 CSS -->
    <link
      href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css"
      rel="stylesheet"
    />

    <!-- Font Awesome -->
    <link
      rel="stylesheet"
      href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css"
    />

    <!-- Google Fonts -->
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link
      href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap"
      rel="stylesheet"
    />

    <!-- カスタムCSS -->
    <link
      rel="stylesheet"
      href="{{ url_for('static', filename='css/modern-ui.css') }}"
    />

    <!-- ファビコン -->
    <link
      rel="icon"
      type="image/x-icon"
      href="{{ url_for('static', filename='favicon.ico') }}"
    />

    {% block head %}{% endblock %}
  </head>
  <body>
    <!-- ローディングスクリーン -->
    <div
      id="loadingScreen"
      class="position-fixed top-0 start-0 w-100 h-100 d-flex align-items-center justify-content-center"
      style="background: rgba(255, 255, 255, 0.9); z-index: 9999;"
    >
      <div class="text-center">
        <div class="loading-spinner mb-3"></div>
        <h5 class="text-muted">読み込み中...</h5>
      </div>
    </div>

    <!-- ナビゲーション -->
    <nav class="navbar navbar-expand-lg navbar-modern">
      <div class="container">
        <a
          class="navbar-brand d-flex align-items-center"
          href="{{ url_for('main.index') }}"
        >
          <i class="fas fa-tasks me-2"></i>
          <span>TaskMaster Pro</span>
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
            <li class="nav-item">
              <a
                class="nav-link {{ 'active' if request.endpoint == 'main.dashboard' }}"
                href="{{ url_for('main.dashboard') }}"
              >
                <i class="fas fa-tachometer-alt me-1"></i>ダッシュボード
              </a>
            </li>
            <li class="nav-item">
              <a
                class="nav-link {{ 'active' if request.endpoint.startswith('task.') }}"
                href="{{ url_for('task.advanced_list') }}"
              >
                <i class="fas fa-list-check me-1"></i>タスク
              </a>
            </li>
            <li class="nav-item">
              <a
                class="nav-link {{ 'active' if request.endpoint.startswith('project.') }}"
                href="{{ url_for('project.index') }}"
              >
                <i class="fas fa-folder-open me-1"></i>プロジェクト
              </a>
            </li>
            {% if current_user.is_authenticated %}
            <li class="nav-item">
              <a
                class="nav-link {{ 'active' if request.endpoint == 'user.my_page' }}"
                href="{{ url_for('user.my_page') }}"
              >
                <i class="fas fa-user me-1"></i>マイページ
              </a>
            </li>
            {% endif %}
          </ul>

          <ul class="navbar-nav">
            {% if current_user.is_authenticated %}
            <!-- 通知アイコン -->
            <li class="nav-item dropdown">
              <a
                class="nav-link dropdown-toggle position-relative"
                href="#"
                role="button"
                data-bs-toggle="dropdown"
              >
                <i class="fas fa-bell"></i>
                <span
                  class="position-absolute top-0 start-100 translate-middle badge rounded-pill bg-danger"
                  id="notificationCount"
                  style="font-size: 0.6rem;"
                >
                  3
                </span>
              </a>
              <ul class="dropdown-menu dropdown-menu-end">
                <li><h6 class="dropdown-header">最新の通知</h6></li>
                <li>
                  <a class="dropdown-item" href="#">
                    <small class="text-muted">2分前</small><br />
                    新しいタスクが割り当てられました
                  </a>
                </li>
                <li>
                  <a class="dropdown-item" href="#">
                    <small class="text-muted">1時間前</small><br />
                    プロジェクトの期限が近づいています
                  </a>
                </li>
                <li><hr class="dropdown-divider" /></li>
                <li>
                  <a class="dropdown-item text-center" href="#">すべて表示</a>
                </li>
              </ul>
            </li>

            <!-- ユーザーメニュー -->
            <li class="nav-item dropdown">
              <a
                class="nav-link dropdown-toggle d-flex align-items-center"
                href="#"
                role="button"
                data-bs-toggle="dropdown"
              >
                <img
                  src="https://via.placeholder.com/32x32?text={{ current_user.name[0] }}"
                  class="rounded-circle me-2"
                  width="32"
                  height="32"
                  alt="プロフィール"
                />
                <span>{{ current_user.name }}</span>
              </a>
              <ul class="dropdown-menu dropdown-menu-end">
                <li>
                  <a class="dropdown-item" href="{{ url_for('user.my_page') }}">
                    <i class="fas fa-user me-2"></i>プロフィール
                  </a>
                </li>
                <li>
                  <a
                    class="dropdown-item"
                    href="{{ url_for('user.settings') }}"
                  >
                    <i class="fas fa-cog me-2"></i>設定
                  </a>
                </li>
                <li><hr class="dropdown-divider" /></li>
                <li>
                  <a class="dropdown-item" href="{{ url_for('user.logout') }}">
                    <i class="fas fa-sign-out-alt me-2"></i>ログアウト
                  </a>
                </li>
              </ul>
            </li>
            {% else %}
            <li class="nav-item">
              <a class="nav-link" href="{{ url_for('user.login') }}">
                <i class="fas fa-sign-in-alt me-1"></i>ログイン
              </a>
            </li>
            <li class="nav-item">
              <a class="nav-link" href="{{ url_for('user.register') }}">
                <i class="fas fa-user-plus me-1"></i>新規登録
              </a>
            </li>
            {% endif %}
          </ul>
        </div>
      </div>
    </nav>

    <!-- フラッシュメッセージ -->
    {% with messages = get_flashed_messages(with_categories=true) %} {% if
    messages %}
    <div class="container mt-3">
      {% for category, message in messages %}
      <div
        class="alert alert-modern alert-{{ 'danger' if category == 'error' else category }} alert-dismissible fade show"
        role="alert"
      >
        <i
          class="fas fa-{{ 'exclamation-triangle' if category == 'error' else 'info-circle' if category == 'info' else 'check-circle' }} me-2"
        ></i>
        {{ message }}
        <button
          type="button"
          class="btn-close"
          data-bs-dismiss="alert"
        ></button>
      </div>
      {% endfor %}
    </div>
    {% endif %} {% endwith %}

    <!-- メインコンテンツ -->
    <main class="flex-grow-1">{% block content %}{% endblock %}</main>

    <!-- フッター -->
    <footer class="bg-dark text-light py-4 mt-5">
      <div class="container">
        <div class="row">
          <div class="col-md-6">
            <h6><i class="fas fa-tasks me-2"></i>TaskMaster Pro</h6>
            <p class="small text-muted mb-0">
              効率的なタスク管理で、生産性を最大化
            </p>
          </div>
          <div class="col-md-6 text-md-end">
            <p class="small mb-0">
              © 2024 TaskMaster Pro. All rights reserved.
            </p>
            <div class="mt-2">
              <a href="#" class="text-light me-3"
                ><i class="fab fa-twitter"></i
              ></a>
              <a href="#" class="text-light me-3"
                ><i class="fab fa-facebook"></i
              ></a>
              <a href="#" class="text-light"><i class="fab fa-linkedin"></i></a>
            </div>
          </div>
        </div>
      </div>
    </footer>

    <!-- Bootstrap 5 JavaScript -->
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>

    <!-- カスタムJavaScript -->
    <script>
      document.addEventListener("DOMContentLoaded", function () {
        // ローディングスクリーンを隠す
        setTimeout(function () {
          document.getElementById("loadingScreen").style.display = "none";
        }, 500);

        // フェードインアニメーション
        const elements = document.querySelectorAll(
          ".card-modern, .alert-modern"
        );
        elements.forEach((el, index) => {
          setTimeout(() => {
            el.classList.add("fade-in-up");
          }, index * 100);
        });

        // ツールチップの初期化
        var tooltipTriggerList = [].slice.call(
          document.querySelectorAll('[data-bs-toggle="tooltip"]')
        );
        var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
          return new bootstrap.Tooltip(tooltipTriggerEl);
        });

        // 自動で消えるアラート
        const alerts = document.querySelectorAll(
          ".alert:not(.alert-permanent)"
        );
        alerts.forEach((alert) => {
          setTimeout(() => {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
          }, 5000);
        });
      });

      // 共通ユーティリティ関数
      window.TaskMaster = {
        // 成功メッセージを表示
        showSuccess: function (message) {
          this.showAlert("success", message);
        },

        // エラーメッセージを表示
        showError: function (message) {
          this.showAlert("danger", message);
        },

        // 情報メッセージを表示
        showInfo: function (message) {
          this.showAlert("info", message);
        },

        // アラート表示の共通関数
        showAlert: function (type, message) {
          const alertHtml = `
                <div class="alert alert-modern alert-${type} alert-dismissible fade show" role="alert">
                    <i class="fas fa-${
                      type === "success"
                        ? "check-circle"
                        : type === "danger"
                        ? "exclamation-triangle"
                        : "info-circle"
                    } me-2"></i>
                    ${message}
                    <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
                </div>
            `;

          const container = document.querySelector(".container");
          if (container) {
            container.insertAdjacentHTML("afterbegin", alertHtml);

            // 5秒後に自動で消す
            setTimeout(() => {
              const alert = container.querySelector(".alert");
              if (alert) {
                const bsAlert = new bootstrap.Alert(alert);
                bsAlert.close();
              }
            }, 5000);
          }
        },
      };
    </script>

    {% block scripts %}{% endblock %}
  </body>
</html>
```

### 3. モダンなダッシュボードデザイン

```html
<!-- app/templates/dashboard/modern_index.html -->
{% extends "base_modern.html" %} {% block title %}📊 ダッシュボード - TaskMaster
Pro{% endblock %} {% block content %}
<div class="container py-4">
  <!-- ヘルオー -->
  <div class="row mb-4">
    <div class="col-12">
      <div class="d-flex justify-content-between align-items-center">
        <div>
          <h1 class="mb-2">
            {% set hour = moment().hour %} {% if hour < 12 %}
            おはようございます、{{ current_user.name }}さん！ 🌅 {% elif hour <
            18 %} こんにちは、{{ current_user.name }}さん！ ☀️ {% else %}
            お疲れ様です、{{ current_user.name }}さん！ 🌙 {% endif %}
          </h1>
          <p class="text-muted mb-0">今日も効率的な一日にしましょう</p>
        </div>
        <div class="text-end">
          <div class="h4 mb-1">{{ moment().strftime('%Y年%m月%d日') }}</div>
          <div class="text-muted">{{ moment().strftime('%A') }}</div>
        </div>
      </div>
    </div>
  </div>

  <!-- 重要な統計カード -->
  <div class="row mb-4">
    <!-- 今日のタスク -->
    <div class="col-lg-3 col-md-6 mb-4">
      <div class="card card-modern text-center h-100">
        <div class="card-body">
          <div class="text-primary mb-3">
            <i class="fas fa-calendar-day fa-3x"></i>
          </div>
          <h3 class="mb-2">{{ stats.today_tasks }}</h3>
          <p class="text-muted mb-0">今日のタスク</p>
          {% if stats.today_completed > 0 %}
          <small class="text-success">
            <i class="fas fa-check me-1"></i>{{ stats.today_completed }}件完了
          </small>
          {% endif %}
        </div>
      </div>
    </div>

    <!-- 期限切れタスク -->
    <div class="col-lg-3 col-md-6 mb-4">
      <div class="card card-modern text-center h-100">
        <div class="card-body">
          <div class="text-danger mb-3">
            <i class="fas fa-exclamation-triangle fa-3x"></i>
          </div>
          <h3 class="mb-2">{{ stats.overdue_tasks }}</h3>
          <p class="text-muted mb-0">期限切れ</p>
          {% if stats.overdue_tasks > 0 %}
          <small class="text-danger">要注意！</small>
          {% else %}
          <small class="text-success">素晴らしい！</small>
          {% endif %}
        </div>
      </div>
    </div>

    <!-- 進行中タスク -->
    <div class="col-lg-3 col-md-6 mb-4">
      <div class="card card-modern text-center h-100">
        <div class="card-body">
          <div class="text-info mb-3">
            <i class="fas fa-play-circle fa-3x"></i>
          </div>
          <h3 class="mb-2">{{ stats.in_progress_tasks }}</h3>
          <p class="text-muted mb-0">進行中</p>
          <small class="text-info">集中して取り組みましょう</small>
        </div>
      </div>
    </div>

    <!-- 完了率 -->
    <div class="col-lg-3 col-md-6 mb-4">
      <div class="card card-modern text-center h-100">
        <div class="card-body">
          <div class="text-success mb-3">
            <i class="fas fa-chart-line fa-3x"></i>
          </div>
          <h3 class="mb-2">{{ "%.1f"|format(stats.completion_rate) }}%</h3>
          <p class="text-muted mb-0">今月の完了率</p>
          <div class="progress progress-modern mt-2">
            <div
              class="progress-bar"
              style="width: {{ stats.completion_rate }}%"
            ></div>
          </div>
        </div>
      </div>
    </div>
  </div>

  <!-- メインコンテンツエリア -->
  <div class="row">
    <!-- 左カラム：優先タスクとアクション -->
    <div class="col-lg-8">
      <!-- 優先タスク -->
      <div class="card card-modern mb-4">
        <div
          class="card-header d-flex justify-content-between align-items-center"
        >
          <h5 class="mb-0">
            <i class="fas fa-fire text-danger me-2"></i>
            優先度の高いタスク
          </h5>
          <a
            href="{{ url_for('task.advanced_list', priority='high') }}"
            class="btn btn-sm btn-outline-primary"
          >
            すべて表示 <i class="fas fa-arrow-right ms-1"></i>
          </a>
        </div>
        <div class="card-body">
          {% if priority_tasks %} {% for task in priority_tasks %}
          <div
            class="d-flex align-items-center mb-3 p-3 bg-light rounded task-item"
            data-task-id="{{ task.id }}"
          >
            <div class="me-3">
              <i
                class="fas fa-{{ task.priority.icon }} text-{{ task.priority.color }}"
              ></i>
            </div>
            <div class="flex-grow-1">
              <h6 class="mb-1">
                <a
                  href="{{ url_for('task.detail', task_id=task.id) }}"
                  class="text-decoration-none"
                >
                  {{ task.title }}
                </a>
              </h6>
              <small class="text-muted">
                📁 {{ task.project.name }} {% if task.due_at %} • 📅 {{
                task.due_at.strftime('%m/%d') }} {% endif %}
              </small>
            </div>
            <div class="text-end">
              <span class="badge badge-modern status-{{ task.status.value }}">
                {{ task.status.label }}
              </span>
            </div>
          </div>
          {% endfor %} {% else %}
          <div class="text-center py-4">
            <i class="fas fa-check-circle fa-3x text-success mb-3"></i>
            <h6 class="text-muted">優先度の高いタスクはありません</h6>
            <p class="small text-muted">
              素晴らしい！すべての重要なタスクが完了しています。
            </p>
          </div>
          {% endif %}
        </div>
      </div>

      <!-- 最近のアクティビティ -->
      <div class="card card-modern">
        <div class="card-header">
          <h5 class="mb-0">
            <i class="fas fa-history me-2"></i>
            最近のアクティビティ
          </h5>
        </div>
        <div class="card-body">
          {% if recent_activities %}
          <div class="timeline">
            {% for activity in recent_activities %}
            <div class="timeline-item mb-3">
              <div class="timeline-marker bg-{{ activity.type_color }}">
                <i class="fas fa-{{ activity.icon }} text-white"></i>
              </div>
              <div class="timeline-content">
                <h6 class="mb-1">{{ activity.title }}</h6>
                <p class="small text-muted mb-1">{{ activity.description }}</p>
                <small class="text-muted">
                  <i class="fas fa-clock me-1"></i>
                  {{ moment(activity.created_at).fromNow() }}
                </small>
              </div>
            </div>
            {% endfor %}
          </div>
          {% else %}
          <div class="text-center py-4">
            <i class="fas fa-calendar-alt fa-3x text-muted mb-3"></i>
            <h6 class="text-muted">最近のアクティビティはありません</h6>
          </div>
          {% endif %}
        </div>
      </div>
    </div>

    <!-- 右カラム：カレンダーと便利機能 -->
    <div class="col-lg-4">
      <!-- 今日の予定 -->
      <div class="card card-modern mb-4">
        <div class="card-header">
          <h6 class="mb-0">
            <i class="fas fa-calendar-day me-2"></i>
            今日の予定
          </h6>
        </div>
        <div class="card-body">
          {% if today_schedule %} {% for item in today_schedule %}
          <div class="d-flex align-items-center mb-2">
            <div class="me-2">
              <div
                class="bg-primary rounded-circle d-flex align-items-center justify-content-center"
                style="width: 8px; height: 8px;"
              ></div>
            </div>
            <div class="flex-grow-1">
              <small class="fw-medium">{{ item.time }}</small>
              <div class="small text-muted">{{ item.title }}</div>
            </div>
          </div>
          {% endfor %} {% else %}
          <div class="text-center py-3">
            <i class="fas fa-coffee fa-2x text-muted mb-2"></i>
            <div class="small text-muted">今日はゆとりのある一日ですね</div>
          </div>
          {% endif %}
        </div>
      </div>

      <!-- 進捗チャート -->
      <div class="card card-modern mb-4">
        <div class="card-header">
          <h6 class="mb-0">
            <i class="fas fa-chart-pie me-2"></i>
            プロジェクト進捗
          </h6>
        </div>
        <div class="card-body">
          <canvas id="progressChart" width="100" height="100"></canvas>
          <div class="mt-3">
            {% for project in project_progress %}
            <div class="d-flex justify-content-between align-items-center mb-2">
              <small class="text-muted">{{ project.name }}</small>
              <span class="badge bg-primary">{{ project.progress }}%</span>
            </div>
            <div class="progress progress-modern mb-2">
              <div
                class="progress-bar"
                style="width: {{ project.progress }}%"
              ></div>
            </div>
            {% endfor %}
          </div>
        </div>
      </div>

      <!-- クイックアクション -->
      <div class="card card-modern">
        <div class="card-header">
          <h6 class="mb-0">
            <i class="fas fa-lightning-bolt me-2"></i>
            クイックアクション
          </h6>
        </div>
        <div class="card-body">
          <div class="d-grid gap-2">
            <a
              href="{{ url_for('task.create') }}"
              class="btn btn-modern btn-primary"
            >
              <i class="fas fa-plus me-2"></i>新しいタスク
            </a>
            <a
              href="{{ url_for('project.create') }}"
              class="btn btn-modern btn-outline-primary"
            >
              <i class="fas fa-folder-plus me-2"></i>新しいプロジェクト
            </a>
            <a
              href="{{ url_for('task.advanced_list', is_overdue=1) }}"
              class="btn btn-modern btn-outline-warning"
            >
              <i class="fas fa-clock me-2"></i>期限切れを確認
            </a>
            <a
              href="{{ url_for('report.weekly') }}"
              class="btn btn-modern btn-outline-info"
            >
              <i class="fas fa-chart-bar me-2"></i>レポート確認
            </a>
          </div>
        </div>
      </div>
    </div>
  </div>
</div>

<!-- カスタムスタイル -->
<style>
  .task-item {
    transition: all var(--transition-fast);
    cursor: pointer;
  }

  .task-item:hover {
    background-color: var(--primary-light) !important;
    transform: translateX(5px);
  }

  .timeline {
    position: relative;
    padding-left: 2rem;
  }

  .timeline::before {
    content: "";
    position: absolute;
    left: 1rem;
    top: 0;
    bottom: 0;
    width: 2px;
    background: var(--gray-200);
  }

  .timeline-item {
    position: relative;
  }

  .timeline-marker {
    position: absolute;
    left: -2rem;
    top: 0;
    width: 2rem;
    height: 2rem;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    border: 3px solid white;
    box-shadow: var(--shadow);
  }

  .timeline-content {
    background: var(--gray-50);
    padding: 1rem;
    border-radius: var(--border-radius);
    margin-left: 1rem;
  }
</style>
{% endblock %} {% block scripts %}
<script>
  // 進捗チャートの描画
  document.addEventListener('DOMContentLoaded', function() {
      const ctx = document.getElementById('progressChart').getContext('2d');

      // 簡単な円グラフの実装
      const data = [
          { label: '完了', value: {{ stats.completed_tasks }}, color: '#28a745' },
          { label: '進行中', value: {{ stats.in_progress_tasks }}, color: '#17a2b8' },
          { label: '未着手', value: {{ stats.pending_tasks }}, color: '#6c757d' }
      ];

      const total = data.reduce((sum, item) => sum + item.value, 0);
      let currentAngle = -Math.PI / 2;

      ctx.clearRect(0, 0, ctx.canvas.width, ctx.canvas.height);

      data.forEach(item => {
          const sliceAngle = (item.value / total) * 2 * Math.PI;

          ctx.beginPath();
          ctx.arc(50, 50, 40, currentAngle, currentAngle + sliceAngle);
          ctx.lineTo(50, 50);
          ctx.fillStyle = item.color;
          ctx.fill();

          currentAngle += sliceAngle;
      });
  });
</script>
{% endblock %}
```

---

## ポイント解説

### 1. 一貫したデザインシステム

**CSS 変数**: カスタムプロパティを使って色、サイズ、アニメーションを統一管理

**モジュラー設計**: コンポーネント単位でスタイルを定義し、再利用性を高める

### 2. UX の細部への配慮

**マイクロアニメーション**: ホバー効果、トランジション、ローディングで心地よい操作感

**視覚的フィードバック**: アクションに対する即座の反応で、ユーザーに安心感を提供

### 3. モバイルファースト設計

**レスポンシブ**: すべてのデバイスで美しく機能する設計

**タッチフレンドリー**: モバイルでの操作性を重視したボタンサイズとレイアウト

---

## 動作確認

### 1. デザインの一貫性確認

1. 全ページが新しいデザインシステムに準拠していることを確認
2. カラーパレット、フォント、アニメーションが統一されていることを確認

### 2. レスポンシブデザインの確認

1. PC、タブレット、スマートフォンでの表示を確認
2. 各デバイスで操作性に問題がないことを確認

---

## 今日の成果

🎨 **プロ級のデザインシステムが完成！**

**完成した要素**:

- 統一されたカラーパレットとデザインルール
- マイクロアニメーションによる心地よい UX
- モバイルファーストのレスポンシブデザイン
- アクセシビリティに配慮した UI

**品質レベル**: ★★★★★ - 商用アプリケーションレベルの完成度

**明日への期待**: Day 29 では本番環境へのデプロイ準備を行い、世界中の人がアクセスできるアプリケーションにします！

---

## まとめ

- 統一されたデザインシステムで、プロフェッショナルな見た目を実現した
- マイクロアニメーションとトランジションで、心地よいユーザー体験を提供した
- モバイルファーストの設計で、あらゆるデバイスに対応した
- 細部までこだわった UI で、「自分が作ったとは思えない」完成度を達成した

**デザインの力**: 美しい UI は機能性を高め、ユーザーの満足度を大幅に向上させます。今日で本当に「商品レベル」のアプリケーションが完成しました！
