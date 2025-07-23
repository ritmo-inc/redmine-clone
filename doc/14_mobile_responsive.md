# Day 14: 📱 どこでも使える！モバイル対応機能

---

## 今日のゴール

スマートフォンやタブレットでも快適に使えるレスポンシブデザインを実装し、「どこでも使える」タスク管理アプリにする

---

## なぜこれを学ぶのか？

現代の Web アプリは、スマホからのアクセスが全体の 6 割以上を占めています。電車の中、カフェ、外出先でも快適にタスク管理ができれば、生産性が大幅に向上します。

**例え話**: 手帳が「家でしか使えない」だと不便ですよね。スマホ対応により、ポケットサイズの手帳のようにいつでも使えるアプリになります。

---

## 実装内容

### 1. レスポンシブデザインの基礎設定

まず、全体のベースとなるレスポンシブ設定を追加しましょう：

```html
<!-- app/templates/base.html の更新 -->
<!DOCTYPE html>
<html lang="ja">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <meta name="description" content="どこでも使えるタスク管理アプリ" />
    <meta name="theme-color" content="#0d6efd" />

    <title>{% block title %}タスク管理アプリ{% endblock %}</title>

    <!-- Bootstrap CSS -->
    <link
      href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css"
      rel="stylesheet"
    />

    <!-- Font Awesome -->
    <link
      rel="stylesheet"
      href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css"
    />

    <!-- カスタムCSS -->
    <link
      rel="stylesheet"
      href="{{ url_for('static', filename='css/mobile.css') }}"
    />

    <!-- PWA用設定 -->
    <link
      rel="manifest"
      href="{{ url_for('static', filename='manifest.json') }}"
    />
    <link
      rel="apple-touch-icon"
      href="{{ url_for('static', filename='icons/icon-192x192.png') }}"
    />
  </head>
  <body>
    <!-- モバイル用ナビゲーション -->
    {% include 'includes/navbar_mobile.html' %}

    <!-- メインコンテンツ -->
    <main class="main-content">
      <!-- フラッシュメッセージ -->
      {% include 'includes/flash_messages.html' %}

      <!-- ページコンテンツ -->
      {% block content %}{% endblock %}
    </main>

    <!-- モバイル用フッター -->
    {% include 'includes/footer_mobile.html' %}

    <!-- Bootstrap JavaScript -->
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>

    <!-- モバイル用JavaScript -->
    <script src="{{ url_for('static', filename='js/mobile.js') }}"></script>

    {% block scripts %}{% endblock %}
  </body>
</html>
```

### 2. モバイル専用ナビゲーション

```html
<!-- app/templates/includes/navbar_mobile.html -->
<nav class="navbar navbar-expand-lg navbar-dark bg-primary fixed-top">
  <div class="container-fluid">
    <!-- ブランドロゴ -->
    <a class="navbar-brand" href="{{ url_for('main.home') }}">
      <i class="fas fa-tasks me-2"></i>
      <span class="d-none d-sm-inline">タスク管理</span>
      <span class="d-sm-none">Task</span>
    </a>

    <!-- モバイル用ハンバーガーメニュー -->
    <button
      class="navbar-toggler"
      type="button"
      data-bs-toggle="collapse"
      data-bs-target="#navbarNav"
    >
      <span class="navbar-toggler-icon"></span>
    </button>

    <!-- ナビゲーションメニュー -->
    <div class="collapse navbar-collapse" id="navbarNav">
      {% if current_user.is_authenticated %}
      <ul class="navbar-nav me-auto">
        <li class="nav-item">
          <a class="nav-link" href="{{ url_for('main.home') }}">
            <i class="fas fa-home me-1"></i>
            <span class="nav-text">ホーム</span>
          </a>
        </li>
        <li class="nav-item">
          <a class="nav-link" href="{{ url_for('task.index') }}">
            <i class="fas fa-list me-1"></i>
            <span class="nav-text">タスク</span>
          </a>
        </li>
        <li class="nav-item">
          <a class="nav-link" href="{{ url_for('project.index') }}">
            <i class="fas fa-folder me-1"></i>
            <span class="nav-text">プロジェクト</span>
          </a>
        </li>
        <li class="nav-item">
          <a class="nav-link" href="{{ url_for('statistics.dashboard') }}">
            <i class="fas fa-chart-bar me-1"></i>
            <span class="nav-text">統計</span>
          </a>
        </li>
      </ul>

      <!-- ユーザー情報 -->
      <div class="navbar-nav ms-auto">
        <div class="nav-item dropdown">
          <a
            class="nav-link dropdown-toggle"
            href="#"
            role="button"
            data-bs-toggle="dropdown"
          >
            <i class="fas fa-user-circle me-1"></i>
            <span class="d-none d-md-inline"
              >{{ current_user.display_name }}さん</span
            >
            <span class="d-md-none">メニュー</span>
          </a>
          <ul class="dropdown-menu dropdown-menu-end">
            <li>
              <h6 class="dropdown-header">
                {{ current_user.display_name }}さん
              </h6>
            </li>
            <li><hr class="dropdown-divider" /></li>
            <li>
              <a class="dropdown-item" href="{{ url_for('user.profile') }}">
                <i class="fas fa-user me-2"></i>プロフィール
              </a>
            </li>
            <li>
              <a class="dropdown-item" href="{{ url_for('user.settings') }}">
                <i class="fas fa-cog me-2"></i>設定
              </a>
            </li>
            <li><hr class="dropdown-divider" /></li>
            <li>
              <a class="dropdown-item" href="{{ url_for('auth.logout') }}">
                <i class="fas fa-sign-out-alt me-2"></i>ログアウト
              </a>
            </li>
          </ul>
        </div>
      </div>
      {% else %}
      <div class="navbar-nav ms-auto">
        <a class="nav-link" href="{{ url_for('auth.login') }}">
          <i class="fas fa-sign-in-alt me-1"></i>ログイン
        </a>
        <a class="nav-link" href="{{ url_for('auth.register') }}">
          <i class="fas fa-user-plus me-1"></i>新規登録
        </a>
      </div>
      {% endif %}
    </div>
  </div>
</nav>
```

### 3. モバイル用フラッシュメッセージ

```html
<!-- app/templates/includes/flash_messages.html -->
<div class="flash-messages">
  {% with messages = get_flashed_messages(with_categories=true) %} {% if
  messages %} {% for category, message in messages %}
  <div
    class="alert alert-{{ 'danger' if category == 'error' else category }} alert-dismissible fade show mobile-alert"
    role="alert"
  >
    {% if category == 'success' %}
    <i class="fas fa-check-circle me-2"></i>
    {% elif category == 'error' %}
    <i class="fas fa-exclamation-circle me-2"></i>
    {% elif category == 'warning' %}
    <i class="fas fa-exclamation-triangle me-2"></i>
    {% else %}
    <i class="fas fa-info-circle me-2"></i>
    {% endif %}

    <span class="alert-message">{{ message }}</span>

    <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
  </div>
  {% endfor %} {% endif %} {% endwith %}
</div>
```

### 4. モバイル用フッター（ボトムナビゲーション）

```html
<!-- app/templates/includes/footer_mobile.html -->
{% if current_user.is_authenticated %}
<nav class="bottom-nav d-lg-none">
  <div class="container-fluid">
    <div class="row">
      <div class="col">
        <a
          href="{{ url_for('main.home') }}"
          class="bottom-nav-item {{ 'active' if request.endpoint == 'main.home' }}"
        >
          <i class="fas fa-home"></i>
          <span>ホーム</span>
        </a>
      </div>
      <div class="col">
        <a
          href="{{ url_for('task.index') }}"
          class="bottom-nav-item {{ 'active' if request.endpoint and 'task' in request.endpoint }}"
        >
          <i class="fas fa-list"></i>
          <span>タスク</span>
        </a>
      </div>
      <div class="col">
        <a
          href="{{ url_for('task.create') }}"
          class="bottom-nav-item add-button"
        >
          <i class="fas fa-plus"></i>
          <span>追加</span>
        </a>
      </div>
      <div class="col">
        <a
          href="{{ url_for('project.index') }}"
          class="bottom-nav-item {{ 'active' if request.endpoint and 'project' in request.endpoint }}"
        >
          <i class="fas fa-folder"></i>
          <span>プロジェクト</span>
        </a>
      </div>
      <div class="col">
        <a
          href="{{ url_for('statistics.dashboard') }}"
          class="bottom-nav-item {{ 'active' if request.endpoint and 'statistics' in request.endpoint }}"
        >
          <i class="fas fa-chart-bar"></i>
          <span>統計</span>
        </a>
      </div>
    </div>
  </div>
</nav>
{% endif %}
```

### 5. モバイル専用 CSS

```css
/* app/static/css/mobile.css */

/* ベース設定 */
:root {
  --primary-color: #0d6efd;
  --secondary-color: #6c757d;
  --success-color: #198754;
  --warning-color: #ffc107;
  --danger-color: #dc3545;
  --navbar-height: 56px;
  --bottom-nav-height: 70px;
}

/* モバイル用全体レイアウト */
body {
  padding-top: var(--navbar-height);
  padding-bottom: var(--bottom-nav-height);
  font-size: 14px;
}

.main-content {
  min-height: calc(100vh - var(--navbar-height) - var(--bottom-nav-height));
  padding: 1rem 0;
}

/* ナビゲーション調整 */
.navbar-brand {
  font-size: 1.1rem;
  font-weight: 600;
}

.nav-text {
  font-size: 0.9rem;
}

/* ボトムナビゲーション */
.bottom-nav {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  background: white;
  border-top: 1px solid #dee2e6;
  z-index: 1000;
  height: var(--bottom-nav-height);
  box-shadow: 0 -2px 10px rgba(0, 0, 0, 0.1);
}

.bottom-nav-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  text-decoration: none;
  color: #6c757d;
  transition: all 0.2s ease;
}

.bottom-nav-item i {
  font-size: 1.2rem;
  margin-bottom: 2px;
}

.bottom-nav-item span {
  font-size: 0.7rem;
  font-weight: 500;
}

.bottom-nav-item.active {
  color: var(--primary-color);
  font-weight: 600;
}

.bottom-nav-item.add-button {
  color: white;
  background: var(--primary-color);
  border-radius: 50%;
  margin: 8px;
  transform: scale(1.1);
}

.bottom-nav-item.add-button:hover {
  color: white;
  background: var(--primary-color);
  transform: scale(1.15);
}

/* フラッシュメッセージ */
.flash-messages {
  position: fixed;
  top: var(--navbar-height);
  left: 0;
  right: 0;
  z-index: 1050;
}

.mobile-alert {
  margin-bottom: 0;
  border-radius: 0;
  font-size: 0.9rem;
  padding: 0.75rem 1rem;
}

.alert-message {
  flex: 1;
}

/* カード系コンポーネント */
.card {
  border-radius: 12px;
  border: none;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  margin-bottom: 1rem;
}

.card-header {
  background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
  border-radius: 12px 12px 0 0 !important;
  border-bottom: 1px solid #dee2e6;
  padding: 1rem;
}

.card-body {
  padding: 1rem;
}

/* ボタン調整 */
.btn {
  border-radius: 8px;
  font-weight: 500;
  padding: 0.5rem 1rem;
}

.btn-sm {
  padding: 0.375rem 0.75rem;
  font-size: 0.8rem;
}

/* フォーム調整 */
.form-control {
  border-radius: 8px;
  border: 1px solid #ced4da;
  padding: 0.75rem;
  font-size: 1rem;
}

.form-control:focus {
  border-color: var(--primary-color);
  box-shadow: 0 0 0 0.2rem rgba(13, 110, 253, 0.25);
}

.form-label {
  font-weight: 600;
  margin-bottom: 0.5rem;
  color: #495057;
}

/* タスクカード */
.task-card {
  transition: transform 0.2s ease, box-shadow 0.2s ease;
  cursor: pointer;
}

.task-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.task-priority {
  width: 4px;
  height: 100%;
  position: absolute;
  left: 0;
  top: 0;
  border-radius: 12px 0 0 12px;
}

.task-priority.urgent {
  background: var(--danger-color);
}
.task-priority.high {
  background: var(--warning-color);
}
.task-priority.medium {
  background: var(--primary-color);
}
.task-priority.low {
  background: var(--success-color);
}

/* 統計カード */
.stats-card {
  text-align: center;
  color: white;
  border-radius: 12px;
  padding: 1.5rem 1rem;
}

.stats-card h4 {
  font-size: 2rem;
  font-weight: 700;
  margin-bottom: 0.5rem;
}

.stats-card p {
  font-size: 0.9rem;
  margin-bottom: 0;
  opacity: 0.9;
}

/* レスポンシブ調整 */
@media (max-width: 576px) {
  .container-fluid {
    padding-left: 0.75rem;
    padding-right: 0.75rem;
  }

  .card-body {
    padding: 0.75rem;
  }

  .btn {
    font-size: 0.9rem;
    padding: 0.5rem 0.75rem;
  }

  h1,
  .h1 {
    font-size: 1.5rem;
  }
  h2,
  .h2 {
    font-size: 1.3rem;
  }
  h3,
  .h3 {
    font-size: 1.1rem;
  }

  .table-responsive {
    font-size: 0.85rem;
  }
}

/* タッチ操作最適化 */
@media (pointer: coarse) {
  .btn,
  .form-control,
  .nav-link {
    min-height: 44px;
  }

  .bottom-nav-item {
    min-height: 44px;
  }
}

/* ダークモード対応 */
@media (prefers-color-scheme: dark) {
  .bottom-nav {
    background: #212529;
    border-top-color: #495057;
  }

  .bottom-nav-item {
    color: #adb5bd;
  }

  .bottom-nav-item.active {
    color: #0d6efd;
  }
}

/* プログレスバー */
.progress {
  height: 8px;
  border-radius: 4px;
  background: #e9ecef;
}

.progress-bar {
  border-radius: 4px;
}

/* バッジ調整 */
.badge {
  font-size: 0.75rem;
  padding: 0.35em 0.65em;
  border-radius: 6px;
}

/* スピナー */
.spinner-border-sm {
  width: 1rem;
  height: 1rem;
}

/* ツールチップ */
.tooltip {
  font-size: 0.8rem;
}

/* モーダル調整 */
.modal-dialog {
  margin: 1rem;
}

.modal-content {
  border-radius: 12px;
  border: none;
}

.modal-header {
  border-radius: 12px 12px 0 0;
  background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
}

/* 検索フォーム */
.search-form {
  position: relative;
}

.search-form .form-control {
  padding-right: 3rem;
}

.search-form .btn {
  position: absolute;
  right: 0;
  top: 0;
  height: 100%;
  border-radius: 0 8px 8px 0;
}

/* エラーページ */
.error-page {
  text-align: center;
  padding: 3rem 1rem;
}

.error-code {
  font-size: 6rem;
  font-weight: 700;
  color: var(--primary-color);
  line-height: 1;
}

.error-message {
  font-size: 1.5rem;
  color: #6c757d;
  margin: 1rem 0;
}

/* アニメーション */
@keyframes slideInUp {
  from {
    transform: translateY(100%);
    opacity: 0;
  }
  to {
    transform: translateY(0);
    opacity: 1;
  }
}

.slide-in-up {
  animation: slideInUp 0.3s ease-out;
}

@keyframes fadeIn {
  from {
    opacity: 0;
  }
  to {
    opacity: 1;
  }
}

.fade-in {
  animation: fadeIn 0.3s ease-out;
}

/* スクロール調整 */
.scrollable-content {
  max-height: calc(
    100vh - var(--navbar-height) - var(--bottom-nav-height) - 2rem
  );
  overflow-y: auto;
}

/* 無限スクロール用 */
.loading-more {
  text-align: center;
  padding: 2rem;
  color: #6c757d;
}
```

### 6. モバイル用 JavaScript

```javascript
// app/static/js/mobile.js

// モバイル用JavaScript機能
class MobileApp {
  constructor() {
    this.init();
  }

  init() {
    this.setupTouchEvents();
    this.setupAutoHideAlerts();
    this.setupPullToRefresh();
    this.setupInfiniteScroll();
    this.setupOfflineSupport();
  }

  // タッチイベントの設定
  setupTouchEvents() {
    // カードのタップ効果
    document.querySelectorAll(".task-card").forEach((card) => {
      card.addEventListener("touchstart", function () {
        this.style.transform = "scale(0.98)";
      });

      card.addEventListener("touchend", function () {
        this.style.transform = "scale(1)";
      });
    });

    // ボタンのタップ効果
    document.querySelectorAll(".btn").forEach((btn) => {
      btn.addEventListener("touchstart", function () {
        this.classList.add("active");
      });

      btn.addEventListener("touchend", function () {
        setTimeout(() => {
          this.classList.remove("active");
        }, 150);
      });
    });
  }

  // フラッシュメッセージの自動非表示
  setupAutoHideAlerts() {
    const alerts = document.querySelectorAll(".mobile-alert");
    alerts.forEach((alert) => {
      // 5秒後に自動で消す
      setTimeout(() => {
        const bsAlert = new bootstrap.Alert(alert);
        bsAlert.close();
      }, 5000);
    });
  }

  // プルトゥリフレッシュの実装
  setupPullToRefresh() {
    let startY = 0;
    let currentY = 0;
    let pullDistance = 0;
    const threshold = 80;

    const refreshIndicator = this.createRefreshIndicator();

    document.addEventListener("touchstart", (e) => {
      if (window.scrollY === 0) {
        startY = e.touches[0].clientY;
      }
    });

    document.addEventListener("touchmove", (e) => {
      if (window.scrollY === 0 && startY > 0) {
        currentY = e.touches[0].clientY;
        pullDistance = currentY - startY;

        if (pullDistance > 0) {
          e.preventDefault();
          this.updateRefreshIndicator(
            refreshIndicator,
            pullDistance,
            threshold
          );
        }
      }
    });

    document.addEventListener("touchend", () => {
      if (pullDistance > threshold) {
        this.performRefresh();
      }
      this.resetRefreshIndicator(refreshIndicator);
      startY = 0;
      pullDistance = 0;
    });
  }

  createRefreshIndicator() {
    const indicator = document.createElement("div");
    indicator.className = "refresh-indicator";
    indicator.innerHTML = '<i class="fas fa-sync-alt"></i>';
    indicator.style.cssText = `
            position: fixed;
            top: ${getComputedStyle(document.documentElement).getPropertyValue(
              "--navbar-height"
            )};
            left: 50%;
            transform: translateX(-50%) translateY(-100%);
            background: white;
            border-radius: 50%;
            width: 40px;
            height: 40px;
            display: flex;
            align-items: center;
            justify-content: center;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            z-index: 1040;
            transition: transform 0.2s ease;
        `;
    document.body.appendChild(indicator);
    return indicator;
  }

  updateRefreshIndicator(indicator, distance, threshold) {
    const progress = Math.min(distance / threshold, 1);
    const translateY = -100 + progress * 100;
    const rotation = progress * 360;

    indicator.style.transform = `translateX(-50%) translateY(${translateY}%)`;
    indicator.querySelector("i").style.transform = `rotate(${rotation}deg)`;

    if (progress >= 1) {
      indicator.querySelector("i").style.animation = "spin 1s linear infinite";
    } else {
      indicator.querySelector("i").style.animation = "";
    }
  }

  resetRefreshIndicator(indicator) {
    indicator.style.transform = "translateX(-50%) translateY(-100%)";
    indicator.querySelector("i").style.transform = "rotate(0deg)";
    indicator.querySelector("i").style.animation = "";
  }

  performRefresh() {
    // ページをリロード
    setTimeout(() => {
      window.location.reload();
    }, 500);
  }

  // 無限スクロールの実装
  setupInfiniteScroll() {
    const loadingElement = document.querySelector(".loading-more");
    if (!loadingElement) return;

    const observer = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          this.loadMoreContent();
        }
      });
    });

    observer.observe(loadingElement);
  }

  loadMoreContent() {
    // 追加コンテンツの読み込み
    console.log("Loading more content...");
    // ここで API 呼び出しなどを実装
  }

  // オフライン対応
  setupOfflineSupport() {
    // Service Worker の登録
    if ("serviceWorker" in navigator) {
      navigator.serviceWorker
        .register("/static/sw.js")
        .then((registration) => {
          console.log("SW registered:", registration);
        })
        .catch((error) => {
          console.log("SW registration failed:", error);
        });
    }

    // オンライン/オフライン状態の監視
    window.addEventListener("online", () => {
      this.showNetworkStatus("オンラインに復帰しました", "success");
    });

    window.addEventListener("offline", () => {
      this.showNetworkStatus("オフラインです", "warning");
    });
  }

  showNetworkStatus(message, type) {
    const alert = document.createElement("div");
    alert.className = `alert alert-${type} mobile-alert`;
    alert.innerHTML = `
            <i class="fas fa-wifi me-2"></i>
            ${message}
        `;

    const flashContainer = document.querySelector(".flash-messages");
    flashContainer.appendChild(alert);

    setTimeout(() => {
      alert.remove();
    }, 3000);
  }
}

// ユーティリティ関数
const utils = {
  // デバイス判定
  isMobile: () => {
    return (
      window.innerWidth <= 768 ||
      /Android|iPhone|iPad|iPod|BlackBerry|IEMobile|Opera Mini/i.test(
        navigator.userAgent
      )
    );
  },

  // タッチデバイス判定
  isTouchDevice: () => {
    return "ontouchstart" in window || navigator.maxTouchPoints > 0;
  },

  // バイブレーション
  vibrate: (pattern = 50) => {
    if ("vibrate" in navigator) {
      navigator.vibrate(pattern);
    }
  },

  // ローカルストレージ
  storage: {
    set: (key, value) => {
      try {
        localStorage.setItem(key, JSON.stringify(value));
      } catch (e) {
        console.error("Storage set error:", e);
      }
    },

    get: (key) => {
      try {
        const item = localStorage.getItem(key);
        return item ? JSON.parse(item) : null;
      } catch (e) {
        console.error("Storage get error:", e);
        return null;
      }
    },

    remove: (key) => {
      try {
        localStorage.removeItem(key);
      } catch (e) {
        console.error("Storage remove error:", e);
      }
    },
  },
};

// アプリ初期化
document.addEventListener("DOMContentLoaded", () => {
  new MobileApp();

  // CSS アニメーション用のクラス追加
  document.body.classList.add("fade-in");
});

// エクスポート
window.MobileApp = MobileApp;
window.utils = utils;
```

### 7. PWA 用マニフェストファイル

```json
// app/static/manifest.json
{
  "name": "タスク管理アプリ",
  "short_name": "TaskApp",
  "description": "どこでも使えるタスク管理アプリ",
  "start_url": "/",
  "display": "standalone",
  "background_color": "#ffffff",
  "theme_color": "#0d6efd",
  "orientation": "portrait",
  "icons": [
    {
      "src": "/static/icons/icon-72x72.png",
      "sizes": "72x72",
      "type": "image/png"
    },
    {
      "src": "/static/icons/icon-96x96.png",
      "sizes": "96x96",
      "type": "image/png"
    },
    {
      "src": "/static/icons/icon-128x128.png",
      "sizes": "128x128",
      "type": "image/png"
    },
    {
      "src": "/static/icons/icon-144x144.png",
      "sizes": "144x144",
      "type": "image/png"
    },
    {
      "src": "/static/icons/icon-152x152.png",
      "sizes": "152x152",
      "type": "image/png"
    },
    {
      "src": "/static/icons/icon-192x192.png",
      "sizes": "192x192",
      "type": "image/png"
    },
    {
      "src": "/static/icons/icon-384x384.png",
      "sizes": "384x384",
      "type": "image/png"
    },
    {
      "src": "/static/icons/icon-512x512.png",
      "sizes": "512x512",
      "type": "image/png"
    }
  ]
}
```

### 8. Service Worker（基本版）

```javascript
// app/static/sw.js
const CACHE_NAME = "task-app-v1";
const urlsToCache = [
  "/",
  "/static/css/mobile.css",
  "/static/js/mobile.js",
  "/static/icons/icon-192x192.png",
  "https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css",
  "https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css",
];

// インストール時
self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => {
      return cache.addAll(urlsToCache);
    })
  );
});

// フェッチ時
self.addEventListener("fetch", (event) => {
  event.respondWith(
    caches.match(event.request).then((response) => {
      // キャッシュがあれば返す、なければネットワークから取得
      return response || fetch(event.request);
    })
  );
});

// アクティベート時
self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys().then((cacheNames) => {
      return Promise.all(
        cacheNames.map((cacheName) => {
          if (cacheName !== CACHE_NAME) {
            return caches.delete(cacheName);
          }
        })
      );
    })
  );
});
```

---

## ポイント解説

### 1. レスポンシブデザインの原則

**モバイルファースト**: スマホから設計して、大画面に拡張する考え方

```css
/* スマホ基準のスタイル */
.card {
  padding: 0.75rem;
}

/* タブレット以上 */
@media (min-width: 768px) {
  .card {
    padding: 1rem;
  }
}
```

**例え話**: 小さな引き出しに収まるように整理してから、大きな棚に展開するようなイメージです。

### 2. タッチ操作の最適化

最小タップエリアを 44px 以上に設定：

```css
@media (pointer: coarse) {
  .btn,
  .form-control,
  .nav-link {
    min-height: 44px;
  }
}
```

**例え話**: 指でタップしやすいように、ボタンを「指のサイズ」に合わせて設計します。

### 3. PWA（Progressive Web App）

ウェブアプリをネイティブアプリのように使える技術：

```json
{
    "display": "standalone",
    "start_url": "/",
    "icons": [...]
}
```

**例え話**: ウェブサイトが「アプリ」として携帯のホーム画面に追加できるようになります。

---

## 今日の成果

以下の手順で動作確認をしてください：

### 動作確認手順

1. **モバイル表示の確認**

   ```bash
   task run
   ```

   - ブラウザの開発者ツールでモバイル表示に切り替え
   - iPhone、Android 等の画面サイズで確認

2. **レスポンシブ機能をテスト**

   - 画面サイズを変更して各要素の表示確認
   - ナビゲーションメニューの動作確認
   - ボトムナビゲーションの表示確認

3. **タッチ操作をテスト**

   - ボタンのタップ感度確認
   - カードのタップエフェクト確認
   - フォームの入力しやすさ確認

4. **PWA 機能をテスト**
   - ブラウザで「ホーム画面に追加」を試す
   - オフライン時の動作確認（一部）

### 期待される結果

- ✅ スマートフォンで快適に操作できる
- ✅ ボトムナビゲーションが正常に表示される
- ✅ タッチ操作が自然に行える
- ✅ 画面サイズに応じてレイアウトが適応する
- ✅ フラッシュメッセージが見やすく表示される
- ✅ PWA としてインストール可能

---

## 発展アイデア

### 今後実装できる機能

1. **プッシュ通知**: タスクの期限が近づいたら通知
2. **ダークモード**: 目に優しい暗いテーマ
3. **ジェスチャー操作**: スワイプでタスク完了
4. **音声入力**: 声でタスクを追加

---

## まとめ

- レスポンシブデザインでマルチデバイス対応を実現した
- タッチ操作に最適化された UI/UX を実装した
- PWA 化により、ネイティブアプリライクな体験を提供した
- モバイルファーストの設計思想を学んだ

**明日予告**: 作業時間記録機能を実装して、どのタスクにどれだけ時間をかけているかを可視化します！
