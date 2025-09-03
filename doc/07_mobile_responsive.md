---
marp: true
theme: default
class:
  - lead
  - invert

style: |
  .mobile-hero {
    background: linear-gradient(135deg, #8b5cf6 0%, #a855f7 100%);
    color: white;
    padding: 30px;
    border-radius: 15px;
    margin: 20px 0;
    text-align: center;
    box-shadow: 0 8px 32px rgba(139, 92, 246, 0.3);
  }
  .feature-card {
    background: linear-gradient(135deg, #1e293b 0%, #334155 100%);
    border: 2px solid #8b5cf6;
    border-radius: 12px;
    padding: 20px;
    margin: 15px 0;
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.2);
  }
  .columns {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 1rem;
  }
  .code-block {
    background: #0f172a;
    border: 1px solid #334155;
    border-radius: 8px;
    padding: 20px;
    margin: 15px 0;
    font-family: 'JetBrains Mono', monospace;
  }
  .device-demo {
    background: linear-gradient(135deg, #06b6d4 0%, #3b82f6 100%);
    color: white;
    padding: 20px;
    border-radius: 10px;
    margin: 15px 0;
  }
---

# Day 7: 📱 レスポンシブデザイン

<div class="mobile-hero">
  <h2>📱 あらゆるデバイスに対応</h2>
  <p>スマートフォンからデスクトップまで美しく表示しよう</p>
</div>

---

### 🎯 今日の学習目標

この1日の学習を完了すると、以下のスキルが身につきます：

| 学習目標 | 実務での活用場面 | 習得レベル |
|---------|---------------|----------|
| **Bootstrapグリッド活用** | レスポンシブレイアウト設計 | ✅ 柔軟なカラムレイアウトが作れる |
| **メディアクエリ実装** | デバイス別CSS調整 | ✅ 画面サイズに応じたスタイル制御 |
| **モバイルファーストUI** | スマホ優先設計手法 | ✅ タッチインターフェース最適化 |
| **フレックスボックス活用** | 柔軟なレイアウト制御 | ✅ 動的な要素配置ができる |
| **ブレークポイント設計** | デバイス対応戦略 | ✅ 適切な画面幅切り替えポイント設定 |
| **タッチUI最適化** | モバイル操作性向上 | ✅ 指での操作に適したボタン・リンク配置 |

### 💼 実務での価値

**なぜレスポンシブデザインを学ぶのか？**
- **モバイルトラフィック**が過半数を占める現代において必須スキル
- **ユーザビリティ向上**により離脱率を大幅に改善
- **SEO対策**（Googleのモバイルファースト インデックス対応）
- **開発コスト削減**（ワンソースマルチデバイス対応）

---

display: grid;
grid-template-columns: repeat(2, minmax(0, 1fr));
gap: 1rem;
}
.highlight {
background: linear-gradient(45deg, #f38ba8, #fab387);
color: #1e1e2e;
padding: 0.5rem 1rem;
border-radius: 0.5rem;
font-weight: bold;
}
.code-block {
background: #313244;
border: 1px solid #45475a;
border-radius: 0.5rem;
padding: 1rem;
}
.step-box {
background: #45475a;
border-left: 4px solid #a6e3a1;
padding: 1rem;
margin: 1rem 0;
}
section {
background: linear-gradient(135deg, #1e1e2e 0%, #313244 100%);
}
h1, h2, h3 {
color: #cba6f7;
}
.concept-box {
background: #45475a;
border-left: 4px solid #89b4fa;
padding: 1rem;
margin: 1rem 0;
}
.real-world {
background: #313244;
border: 2px solid #a6e3a1;
border-radius: 0.5rem;
padding: 1rem;
margin: 1rem 0;
}
.success {
color: #a6e3a1;
}
.warning {
color: #f9e2af;
}
.info {
color: #89b4fa;
}
.mobile-demo {
background: #45475a;
border: 2px solid #fab387;
border-radius: 0.5rem;
padding: 1rem;
margin: 1rem 0;
}

### 📊 Day 7 実装ステップ一覧

| カテゴリ | 内容 | 所要時間 |
|---------|------|----------|
| **ブレークポイント設計** | レスポンシブの基本設定 | 25分 |
| **ナビゲーション改善** | モバイル用ハンバーガーメニュー | 40分 |
| **カードレイアウト** | タスクカードの最適化 | 35分 |
| **フォーム調整** | モバイル入力の改善 | 30分 |
| **タッチ操作対応** | ボタンサイズとタッチターゲット | 20分 |
| **テスト・調整** | 各デバイスでの動作確認 | 30分 |
| **合計** | - | **約180分** |

### 📱 対応デバイスとブレークポイント

| デバイス | 画面幅 | Bootstrap設定 | レイアウト変更 |
|---------|-------|--------------|-------------|
| **スマートフォン** | ～576px | `xs` | 1列表示、ハンバーガーメニュー |
| **タブレット縦** | 576px～768px | `sm` | 2列表示、コンパクト表示 |
| **タブレット横** | 768px～992px | `md` | 2-3列表示、サイドバー |
| **デスクトップ** | 992px～ | `lg`, `xl` | 3列以上、フル機能表示 |

---

## 今日のゴール 🎯

**レスポンシブデザインを完全マスターして、PC・タブレット・スマホのすべてで快適に使えるタスク管理アプリを完成させる**

<div class="highlight">
2024年、モバイル対応は「あったらいいな」ではなく「必須機能」です！
</div>

---

## なぜモバイル対応が重要なのか？ 📊

<div class="columns">

**現実のユーザー行動**

- 📱 スマホからの Web 利用：**70%以上**
- 🚃 通勤中にタスクをチェック
- 🛋️ ソファでリラックスしながら計画立て
- 🏃‍♀️ 外出先で急なタスク追加

**モバイル対応していないと...**

- 😵 画面からはみ出して操作不可
- 😩 拡大縮小の繰り返しでストレス
- 😤 結果的にアプリを使わなくなる

</div>

<div class="real-world">
<strong>🌟 実際の開発現場では</strong><br>
「モバイルファースト」が常識です。まずスマホ画面で設計し、その後デスクトップに拡張するアプローチが主流。Google検索ランキングでも「モバイル対応」は重要な評価指標です！
</div>

---

## 学習の進め方 📚

<div class="concept-box">
<strong>🎓 今日学ぶ CSS 技術</strong><br>
「Bootstrap グリッドシステム」「メディアクエリ」「フレックスボックス」「タッチ操作最適化」など、現代Web開発の核心技術を実践で身につけます。一度覚えれば、どんなWebサイトでも応用できる一生モノのスキルです！
</div>

### 今日のロードマップ：

1. **ブレイクポイント設計**：画面サイズごとの最適表示
2. **ナビゲーション改良**：タッチしやすいモバイルメニュー
3. **カード表示最適化**：小画面でも見やすいレイアウト
4. **フォーム改良**：スマホでの入力体験向上
5. **タッチ操作最適化**：指でも操作しやすいボタンサイズ

---

## ステップ 1: 基本レスポンシブ構造を理解しよう 📐

Bootstrap のグリッドシステムを活用して、画面サイズに応じた表示を実現：

<div class="step-box">
<strong>💡 グリッドシステムって何？</strong><br>
画面を12列に分割して、「スマホでは1列、タブレットでは2列、PCでは3列」のように、デバイスに応じて自動調整する仕組みです。まるで新聞の段組みが画面サイズで変わるイメージ！
</div>

<div class="code-block">

```html
<!-- app/templates/task/index.html のタスクカード表示を改良 -->

<!-- ✨ レスポンシブ対応のタスクカード -->
<div class="row g-3">
  {% for task in tasks.items %}
  <div class="col-12 col-sm-6 col-lg-4 col-xl-3">
    <!--
        col-12: スマホ（576px未満）では1列表示
        col-sm-6: タブレット（576px以上）では2列表示
        col-lg-4: デスクトップ（992px以上）では3列表示
        col-xl-3: 大画面（1200px以上）では4列表示
        -->
    <div class="card h-100 shadow-sm task-card position-relative">
      <!-- タスクカードの内容は既存のまま -->
      <div
        class="card-header bg-{{ 'success' if task.status.value == 'completed' else 'primary' }} text-white d-flex justify-content-between align-items-center"
      >
        <span class="badge bg-light text-dark">{{ task.priority.value }}</span>
        <small>{{ task.created_at.strftime('%m/%d') }}</small>
      </div>

      <div class="card-body">
        <h6 class="card-title">{{ task.title }}</h6>

        <!-- モバイル用：説明文は短縮表示 -->
        {% if task.description %}
        <p class="card-text text-muted small d-none d-sm-block">
          <!-- タブレット以上で表示 -->
          {{ task.description[:60] }}{% if task.description|length > 60 %}...{%
          endif %}
        </p>
        <p class="card-text text-muted small d-sm-none">
          <!-- スマホのみ表示（さらに短縮） -->
          {{ task.description[:30] }}{% if task.description|length > 30 %}...{%
          endif %}
        </p>
        {% endif %}

        <!-- レスポンシブ対応ボタングループ -->
        <div class="d-flex flex-column flex-sm-row gap-2 mt-3">
          <a
            href="{{ url_for('task.detail', task_id=task.id) }}"
            class="btn btn-outline-primary btn-sm flex-grow-1"
          >
            <i class="fas fa-eye me-1"></i>
            <span class="d-none d-sm-inline">詳細</span>
          </a>
          <a
            href="{{ url_for('task.edit', task_id=task.id) }}"
            class="btn btn-outline-secondary btn-sm flex-grow-1"
          >
            <i class="fas fa-edit me-1"></i>
            <span class="d-none d-sm-inline">編集</span>
          </a>
        </div>
      </div>

      <!-- ステータス表示（モバイル最適化） -->
      <div class="card-footer p-2">
        <div class="d-flex justify-content-between align-items-center">
          <span
            class="badge bg-{{ 'success' if task.status.value == 'completed' else ('warning' if task.status.value == 'in_progress' else 'secondary') }}"
          >
            {{ task.status.value | replace('_', ' ') | title }}
          </span>
          {% if task.deadline %}
          <small class="text-muted">
            <i class="fas fa-calendar-alt me-1"></i>
            <span class="d-none d-sm-inline"
              >{{ task.deadline.strftime('%Y/%m/%d') }}</span
            >
            <span class="d-sm-none">{{ task.deadline.strftime('%m/%d') }}</span>
          </small>
          {% endif %}
        </div>
      </div>
    </div>
  </div>
  {% endfor %}
</div>
```

</div>

<div class="concept-box">
<strong>🎓 レスポンシブクラスの読み方</strong><br>
<code>d-none d-sm-block</code>は「スマホでは非表示、タブレット以上で表示」という意味です。逆に<code>d-sm-none</code>は「タブレット以上では非表示」。この組み合わせで、デバイスごとに最適な表示内容を切り替えられます！
</div>

---

## ステップ 2: モバイル専用ナビゲーションを作ろう 🧭

<div class="mobile-demo">
<strong>📱 モバイルナビゲーションの要件</strong><br>
・指で押しやすい大きなボタン<br>
・ハンバーガーメニューで省スペース<br>
・よく使う機能へのクイックアクセス<br>
・スワイプ操作への対応
</div>

<div class="code-block">

```html
<!-- app/templates/base.html のナビゲーション部分を改良 -->

<nav class="navbar navbar-expand-lg navbar-dark bg-primary fixed-top shadow">
  <div class="container-fluid">
    <!-- ブランドロゴ（モバイル最適化） -->
    <a class="navbar-brand fw-bold" href="{{ url_for('main.index') }}">
      <i class="fas fa-tasks me-2"></i>
      <span class="d-none d-sm-inline">タスク管理</span>
      <span class="d-sm-none">Tasks</span>
    </a>

    <!-- モバイル用：ハンバーガーメニューボタン -->
    <button
      class="navbar-toggler"
      type="button"
      data-bs-toggle="collapse"
      data-bs-target="#navbarNav"
      aria-controls="navbarNav"
      aria-expanded="false"
    >
      <span class="navbar-toggler-icon"></span>
    </button>

    <!-- ナビゲーションメニュー -->
    <div class="collapse navbar-collapse" id="navbarNav">
      <!-- メインメニュー -->
      <ul class="navbar-nav me-auto">
        <li class="nav-item">
          <a class="nav-link" href="{{ url_for('dashboard.index') }}">
            <i class="fas fa-chart-pie me-2"></i>
            <span>ダッシュボード</span>
          </a>
        </li>
        <li class="nav-item">
          <a class="nav-link" href="{{ url_for('task.index') }}">
            <i class="fas fa-list me-2"></i>
            <span>タスク一覧</span>
          </a>
        </li>
        <li class="nav-item">
          <a class="nav-link" href="{{ url_for('project.index') }}">
            <i class="fas fa-folder me-2"></i>
            <span>プロジェクト</span>
          </a>
        </li>
      </ul>

      <!-- ユーザーメニュー（モバイル対応） -->
      <ul class="navbar-nav">
        <!-- クイックアクション（モバイル専用） -->
        <li class="nav-item d-lg-none">
          <a class="nav-link" href="{{ url_for('task.create') }}">
            <i class="fas fa-plus me-2"></i>
            新しいタスク
          </a>
        </li>

        <!-- ユーザードロップダウン -->
        <li class="nav-item dropdown">
          <a
            class="nav-link dropdown-toggle"
            href="#"
            role="button"
            data-bs-toggle="dropdown"
          >
            <i class="fas fa-user me-2"></i>
            {{ current_user.name }}
          </a>
          <ul class="dropdown-menu dropdown-menu-end">
            <li>
              <a class="dropdown-item" href="{{ url_for('user.profile') }}">
                <i class="fas fa-user-edit me-2"></i>プロフィール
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
      </ul>
    </div>
  </div>
</nav>

<!-- ✨ モバイル専用：フローティングアクションボタン -->
<div class="d-lg-none">
  <!-- 新規タスク作成ボタン -->
  <div class="position-fixed bottom-0 end-0 p-3" style="z-index: 1000;">
    <a
      href="{{ url_for('task.create') }}"
      class="btn btn-primary btn-lg rounded-circle shadow-lg"
      style="width: 60px; height: 60px; display: flex; align-items: center; justify-content: center;"
    >
      <i class="fas fa-plus fa-lg"></i>
    </a>
  </div>
</div>
```

</div>

---

## ステップ 3: フォームをモバイル最適化しよう ✍️

スマホでの入力体験を向上させる改良を加えます：

<div class="code-block">

```html
<!-- app/templates/task/create.html のフォーム部分を改良 -->

<div class="container-fluid">
  <div class="row justify-content-center">
    <div class="col-12 col-md-8 col-lg-6">
      <div class="card shadow">
        <div class="card-header">
          <h4 class="mb-0">
            <i class="fas fa-plus me-2"></i>
            新しいタスクを作成
          </h4>
        </div>

        <div class="card-body">
          <form method="POST" class="needs-validation" novalidate>
            {{ form.hidden_tag() }}

            <!-- タイトル入力（モバイル最適化） -->
            <div class="mb-4">
              {{ form.title.label(class="form-label fw-bold") }} {{
              form.title(class="form-control form-control-lg", style="font-size:
              16px;", autocomplete="off", autocapitalize="sentences") }}
              <!-- フォントサイズ16px以上でズーム防止 -->

              {% if form.title.errors %} {% for error in form.title.errors %}
              <div class="invalid-feedback d-block">{{ error }}</div>
              {% endfor %} {% endif %}
            </div>

            <!-- 説明文入力（モバイル最適化） -->
            <div class="mb-4">
              {{ form.description.label(class="form-label fw-bold") }} {{
              form.description(class="form-control", rows="4", style="font-size:
              16px; resize: vertical;", autocomplete="off",
              autocapitalize="sentences") }}

              <!-- 文字数カウンター（モバイル向け） -->
              <div class="form-text d-flex justify-content-between">
                <span>作業内容を詳しく書くと、後で振り返りやすくなります</span>
                <span id="description-count" class="text-muted">0 / 500</span>
              </div>
            </div>

            <!-- セレクトボックス（スマホ最適化） -->
            <div class="row mb-4">
              <div class="col-12 col-sm-6 mb-3 mb-sm-0">
                {{ form.priority.label(class="form-label fw-bold") }} {{
                form.priority(class="form-select form-select-lg",
                style="font-size: 16px;") }}
              </div>

              <div class="col-12 col-sm-6">
                {{ form.status.label(class="form-label fw-bold") }} {{
                form.status(class="form-select form-select-lg",
                style="font-size: 16px;") }}
              </div>
            </div>

            <!-- 期限設定（モバイル最適化） -->
            <div class="mb-4">
              {{ form.deadline.label(class="form-label fw-bold") }}
              <div class="input-group">
                {{ form.deadline(class="form-control form-control-lg",
                style="font-size: 16px;") }}
                <button
                  type="button"
                  class="btn btn-outline-secondary"
                  onclick="setToday()"
                >
                  <i class="fas fa-calendar-day"></i>
                  <span class="d-none d-sm-inline ms-1">今日</span>
                </button>
                <button
                  type="button"
                  class="btn btn-outline-secondary"
                  onclick="setTomorrow()"
                >
                  <i class="fas fa-calendar-plus"></i>
                  <span class="d-none d-sm-inline ms-1">明日</span>
                </button>
              </div>
            </div>

            <!-- 送信ボタン（モバイル最適化） -->
            <div class="d-grid gap-2 d-md-flex justify-content-md-end">
              <a
                href="{{ url_for('task.index') }}"
                class="btn btn-secondary btn-lg"
              >
                <i class="fas fa-times me-2"></i>キャンセル
              </a>
              {{ form.submit(class="btn btn-primary btn-lg") }}
            </div>
          </form>
        </div>
      </div>
    </div>
  </div>
</div>

<!-- モバイル向けJavaScript -->
<script>
  document.addEventListener("DOMContentLoaded", function () {
    // 文字数カウンター
    const descriptionField = document.getElementById("description");
    const countDisplay = document.getElementById("description-count");

    descriptionField.addEventListener("input", function () {
      const length = this.value.length;
      countDisplay.textContent = `${length} / 500`;

      if (length > 400) {
        countDisplay.className = "text-warning";
      } else if (length > 500) {
        countDisplay.className = "text-danger";
      } else {
        countDisplay.className = "text-muted";
      }
    });

    // 日付設定ボタン
    window.setToday = function () {
      const today = new Date().toISOString().split("T")[0];
      document.getElementById("deadline").value = today;
    };

    window.setTomorrow = function () {
      const tomorrow = new Date();
      tomorrow.setDate(tomorrow.getDate() + 1);
      document.getElementById("deadline").value = tomorrow
        .toISOString()
        .split("T")[0];
    };
  });
</script>
```

</div>

<div class="concept-box">
<strong>🎓 モバイル入力のコツ</strong><br>
<code>font-size: 16px</code>以上にするとiPhoneでズーム発生を防げます。<code>autocapitalize="sentences"</code>で文頭自動大文字化、<code>autocomplete="off"</code>で不要な予測変換を抑制できます。
</div>

---

## ステップ 4: タッチ操作を最適化しよう 👆

指での操作に適したボタンサイズとタッチ体験を実現：

<div class="code-block">

```css
/* app/static/css/mobile.css（新規作成） */

/* ===== モバイル最適化CSS ===== */

/* タッチターゲットサイズ（最小44px） */
.btn-mobile {
  min-height: 44px;
  min-width: 44px;
  padding: 0.75rem 1rem;
}

/* タッチ用の大きなボタン */
.btn-touch {
  min-height: 48px;
  font-size: 1.1rem;
  padding: 0.75rem 1.5rem;
}

/* スワイプ可能なカード */
.swipeable-card {
  touch-action: pan-x;
  transition: transform 0.2s ease;
}

.swipeable-card:active {
  transform: scale(0.98);
}

/* モバイル専用のクイックアクション */
.mobile-quick-actions {
  position: fixed;
  bottom: 80px;
  right: 20px;
  z-index: 999;
}

.mobile-quick-actions .btn {
  margin-bottom: 10px;
  border-radius: 50%;
  width: 50px;
  height: 50px;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

/* タッチフィードバック */
.touch-feedback {
  position: relative;
  overflow: hidden;
}

.touch-feedback::after {
  content: "";
  position: absolute;
  top: 50%;
  left: 50%;
  width: 0;
  height: 0;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.4);
  transform: translate(-50%, -50%);
  transition: width 0.3s, height 0.3s;
}

.touch-feedback:active::after {
  width: 200px;
  height: 200px;
}

/* モバイル用フォント調整 */
@media (max-width: 576px) {
  .card-title {
    font-size: 1rem;
    line-height: 1.3;
  }

  .card-text {
    font-size: 0.875rem;
    line-height: 1.4;
  }

  /* スクロール体験の改善 */
  .task-list {
    -webkit-overflow-scrolling: touch;
    scroll-behavior: smooth;
  }

  /* 検索ボックスの改善 */
  .search-input-mobile {
    font-size: 16px !important; /* ズーム防止 */
    border-radius: 25px;
    padding: 12px 20px;
  }
}

/* ダークモード対応（モバイル） */
@media (prefers-color-scheme: dark) {
  .card {
    background-color: #2d3748;
    border-color: #4a5568;
    color: #e2e8f0;
  }

  .card-header {
    background-color: #4a5568;
    border-color: #718096;
  }
}

/* ランドスケープ対応 */
@media (max-width: 896px) and (orientation: landscape) {
  .navbar {
    padding: 0.25rem 1rem;
  }

  .card {
    margin-bottom: 1rem;
  }

  /* フローティングボタンの位置調整 */
  .floating-btn {
    bottom: 20px;
    right: 20px;
  }
}

/* プルトゥリフレッシュのスタイル */
.pull-to-refresh {
  position: relative;
  padding-top: 60px;
  margin-top: -60px;
  transition: margin-top 0.3s ease;
}

.pull-to-refresh.pulling {
  margin-top: 0;
}

.refresh-indicator {
  position: absolute;
  top: 20px;
  left: 50%;
  transform: translateX(-50%);
  color: #6c757d;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  from {
    transform: translateX(-50%) rotate(0deg);
  }
  to {
    transform: translateX(-50%) rotate(360deg);
  }
}
```

</div>

---

## ステップ 5: プル・トゥ・リフレッシュ機能を追加 🔄

スマートフォンアプリのような「引っ張って更新」機能を実装：

<div class="code-block">

```javascript
// app/static/js/mobile-gestures.js（新規作成）

class MobileGestures {
  constructor() {
    this.startY = 0;
    this.currentY = 0;
    this.pulling = false;
    this.threshold = 80; // プルトゥリフレッシュの閾値

    this.init();
  }

  init() {
    // タッチイベントの設定
    document.addEventListener("touchstart", this.handleTouchStart.bind(this), {
      passive: false,
    });
    document.addEventListener("touchmove", this.handleTouchMove.bind(this), {
      passive: false,
    });
    document.addEventListener("touchend", this.handleTouchEnd.bind(this), {
      passive: false,
    });

    // スワイプジェスチャーの設定
    this.initSwipeGestures();

    // タッチフィードバックの設定
    this.initTouchFeedback();
  }

  handleTouchStart(e) {
    this.startY = e.touches[0].clientY;

    // ページトップでのプルトゥリフレッシュ判定
    if (window.scrollY === 0) {
      this.pulling = true;
    }
  }

  handleTouchMove(e) {
    if (!this.pulling) return;

    this.currentY = e.touches[0].clientY;
    const diffY = this.currentY - this.startY;

    if (diffY > 0 && window.scrollY === 0) {
      e.preventDefault(); // デフォルトのスクロールを防ぐ

      const pullDistance = Math.min(diffY, this.threshold);
      const opacity = pullDistance / this.threshold;

      // プル距離に応じてインジケータを表示
      this.showPullIndicator(pullDistance, opacity);
    }
  }

  handleTouchEnd(e) {
    if (!this.pulling) return;

    const diffY = this.currentY - this.startY;

    if (diffY > this.threshold) {
      // 閾値を超えた場合はリフレッシュ実行
      this.performRefresh();
    } else {
      // 閾値未満の場合は元に戻す
      this.hidePullIndicator();
    }

    this.pulling = false;
    this.startY = 0;
    this.currentY = 0;
  }

  showPullIndicator(distance, opacity) {
    let indicator = document.getElementById("pull-indicator");
    if (!indicator) {
      indicator = document.createElement("div");
      indicator.id = "pull-indicator";
      indicator.className = "refresh-indicator";
      indicator.innerHTML = '<i class="fas fa-arrow-down"></i>';
      document.body.appendChild(indicator);
    }

    indicator.style.opacity = opacity;
    indicator.style.transform = `translateX(-50%) translateY(${
      distance / 2
    }px)`;

    if (distance >= this.threshold) {
      indicator.innerHTML = '<i class="fas fa-sync-alt"></i>';
    } else {
      indicator.innerHTML = '<i class="fas fa-arrow-down"></i>';
    }
  }

  hidePullIndicator() {
    const indicator = document.getElementById("pull-indicator");
    if (indicator) {
      indicator.style.opacity = "0";
      setTimeout(() => {
        if (indicator.parentNode) {
          indicator.parentNode.removeChild(indicator);
        }
      }, 300);
    }
  }

  performRefresh() {
    const indicator = document.getElementById("pull-indicator");
    if (indicator) {
      indicator.innerHTML = '<i class="fas fa-sync-alt fa-spin"></i>';
    }

    // ページリロード（実際のアプリではAjaxでデータ更新）
    setTimeout(() => {
      window.location.reload();
    }, 500);
  }

  initSwipeGestures() {
    // タスクカードのスワイプジェスチャー
    document.querySelectorAll(".task-card").forEach((card) => {
      this.addSwipeToCard(card);
    });
  }

  addSwipeToCard(card) {
    let startX = 0;
    let currentX = 0;
    let swiping = false;

    card.addEventListener("touchstart", (e) => {
      startX = e.touches[0].clientX;
      swiping = true;
    });

    card.addEventListener("touchmove", (e) => {
      if (!swiping) return;

      currentX = e.touches[0].clientX;
      const diffX = currentX - startX;

      if (Math.abs(diffX) > 50) {
        card.style.transform = `translateX(${diffX}px)`;
        card.style.opacity = 1 - Math.abs(diffX) / 200;
      }
    });

    card.addEventListener("touchend", (e) => {
      if (!swiping) return;

      const diffX = currentX - startX;

      if (Math.abs(diffX) > 100) {
        // スワイプ完了：クイックアクション表示
        this.showQuickActions(card, diffX > 0 ? "right" : "left");
      } else {
        // スワイプ未完了：元に戻す
        card.style.transform = "translateX(0)";
        card.style.opacity = "1";
      }

      swiping = false;
    });
  }

  showQuickActions(card, direction) {
    // スワイプ方向に応じたクイックアクション
    const actions = direction === "right" ? ["完了", "編集"] : ["削除", "複製"];

    // アクションボタンを一時表示
    const actionDiv = document.createElement("div");
    actionDiv.className = "quick-actions position-absolute";
    actionDiv.style.cssText = `
            top: 50%; right: 10px; transform: translateY(-50%);
            display: flex; gap: 10px; z-index: 10;
        `;

    actions.forEach((action) => {
      const btn = document.createElement("button");
      btn.className = "btn btn-sm btn-primary";
      btn.textContent = action;
      btn.onclick = () => this.handleQuickAction(card, action);
      actionDiv.appendChild(btn);
    });

    card.appendChild(actionDiv);

    // 3秒後に自動で元に戻す
    setTimeout(() => {
      card.style.transform = "translateX(0)";
      card.style.opacity = "1";
      if (actionDiv.parentNode) {
        actionDiv.parentNode.removeChild(actionDiv);
      }
    }, 3000);
  }

  handleQuickAction(card, action) {
    // クイックアクションの実行
    const taskId = card.dataset.taskId;

    switch (action) {
      case "完了":
        // タスク完了処理
        this.markTaskComplete(taskId);
        break;
      case "編集":
        // 編集ページへ遷移
        window.location.href = `/tasks/${taskId}/edit`;
        break;
      // 他のアクションも実装可能
    }
  }

  markTaskComplete(taskId) {
    // Ajax でタスク完了処理
    fetch(`/tasks/${taskId}/complete`, { method: "POST" })
      .then((response) => response.json())
      .then((data) => {
        if (data.success) {
          location.reload();
        }
      });
  }

  initTouchFeedback() {
    // ボタンタッチ時のフィードバック
    document.querySelectorAll(".btn").forEach((btn) => {
      btn.classList.add("touch-feedback");
    });
  }
}

// モバイルデバイスでのみ初期化
if ("ontouchstart" in window) {
  document.addEventListener("DOMContentLoaded", () => {
    new MobileGestures();
  });
}
```

</div>

---

## 動作確認をしてみよう！ ✅

<div class="success">

モバイル対応をテストしてみましょう：

1. **レスポンシブテスト**

   - ブラウザの開発者ツールでデバイスシミュレーション
   - iPhone、iPad、Android の各サイズで確認
   - 横向き・縦向きでの表示確認

2. **タッチ操作テスト**

   - ボタンのタッチしやすさ確認
   - フローティングボタンの操作性
   - スワイプジェスチャーの動作

3. **フォーム入力テスト**
   - スマホでの文字入力体験
   - ズームの発生確認
   - 日付ピッカーの使いやすさ

</div>

---

## 今日学んだポイント 💡

<div class="columns">

### 1. **レスポンシブ設計**

Bootstrap グリッドシステムとメディアクエリでマルチデバイス対応

### 2. **タッチ UX 設計**

指操作に最適化したボタンサイズとタッチフィードバック

</div>

<div class="columns">

### 3. **モバイルジェスチャー**

プルトゥリフレッシュ、スワイプ操作などのネイティブ体験

### 4. **パフォーマンス最適化**

モバイル環境での快適な操作感を実現する技術

</div>

---

## まとめ ✨

<div class="highlight">

**今日実装した機能**

- 📱 完全レスポンシブデザイン
- 🧭 モバイル最適化ナビゲーション
- ✍️ タッチ操作対応フォーム
- 🔄 プルトゥリフレッシュ機能
- 👆 スワイプジェスチャー

</div>

**明日は通知機能を追加して、重要なタスクやデッドラインをユーザーに適切にお知らせするシステムを構築します！**

---

### 🧠 理解度チェック（5分）

以下の質問に答えて、今日の学習内容を確認しましょう：

| 質問 | 回答欄 | 解答例 |
|------|--------|--------|
| レスポンシブデザインの設計手法は？ | _____________ | モバイルファースト |
| 画面サイズに応じてスタイルを変更する技術は？ | _____________ | メディアクエリ |
| Bootstrapの12カラムグリッドで半分幅を指定するクラスは？ | _____________ | col-md-6 |
| タッチ操作に適したボタンサイズの最小値は？ | _____________ | 44px x 44px |
| スマートフォンでハンバーガーメニューを実装するBootstrapコンポーネントは？ | _____________ | navbar-collapse |

### ✅ セルフチェックリスト

今日の学習で以下ができるようになったかチェック：
- [ ] Bootstrapグリッドシステムを使いこなせる
- [ ] メディアクエリでデバイス別にスタイル調整できる
- [ ] モバイルファーストの設計ができる
- [ ] ハンバーガーメニューを実装できる
- [ ] タッチ操作に適したUI設計ができる
- [ ] ブレークポイントを適切に設定できる
- [ ] レスポンシブなフォームが作れる
- [ ] 各デバイスでの動作確認方法が分かる
- [ ] ユーザビリティを意識した設計ができる
- [ ] 明日のプロジェクト管理機能が楽しみになった

**実務レベル到達度**: 今日の内容で、現代的なWebアプリのフロントエンド設計ができるレベルに到達しました！

<div class="info">
お疲れさまでした！これでどこでも快適にタスク管理ができますね 🚀
</div>
