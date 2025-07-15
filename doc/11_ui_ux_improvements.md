# Day 11: UI/UX 改善（レスポンシブデザインとアクセシビリティ）

## 今日のゴール

タスク管理アプリケーションの UI/UX を大幅に改善し、レスポンシブデザインとアクセシビリティを強化して、すべてのユーザーが快適に利用できるインターフェースを構築します。

## なぜこれを学ぶのか？

現代の Web アプリケーションは、デスクトップ、タブレット、スマートフォンなど様々なデバイスからアクセスされます。また、視覚や聴覚に障害のある方、高齢者など、様々な方が利用する可能性があります。UI/UX の改善は、アプリケーションの使いやすさと品質を決定する重要な要素です。これは、**建物のバリアフリー設計**のように、誰もが快適に利用できるデジタル環境を整えることが求められています。

## 実装内容

### 1. レスポンシブテーブルの実装

モバイル端末での表示を最適化するため、テーブルを縦並びのカードレイアウトに変換します。

```css
/* app/static/css/task.css（追加部分） */
/* レスポンシブデザイン */
@media (max-width: 768px) {
  /* タスク一覧テーブルのレスポンシブ化 */
  .task-table-responsive {
    border: 0;
  }

  .task-table-responsive thead {
    display: none;
  }

  .task-table-responsive,
  .task-table-responsive tbody,
  .task-table-responsive th,
  .task-table-responsive td,
  .task-table-responsive tr {
    display: block;
  }

  .task-table-responsive tbody tr {
    border: 1px solid #dee2e6;
    margin-bottom: 10px;
    border-radius: 8px;
    padding: 10px;
    background: #fff;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  }

  .task-table-responsive td {
    border: none;
    padding: 5px 0;
    position: relative;
    padding-left: 30%;
    text-align: left;
  }

  .task-table-responsive td:before {
    content: attr(data-label);
    position: absolute;
    left: 6px;
    width: 25%;
    padding-right: 10px;
    white-space: nowrap;
    font-weight: bold;
    color: #495057;
  }
}
```

### 2. アクセシビリティの強化

WAI-ARIA に準拠したアクセシブルな UI コンポーネントを実装します。

```html
<!-- app/templates/task/list.html（抜粋） -->
<table class="table table-hover table-striped mb-0 task-table-responsive">
  <thead class="table-light">
    <tr>
      <th style="width: 40px">
        <span class="sr-only">選択</span>
      </th>
      <th>タイトル</th>
      <!-- 他のヘッダー -->
    </tr>
  </thead>
  <tbody>
    {% for task in tasks %}
    <tr>
      <td class="align-middle" data-label="選択">
        <div class="form-check">
          <input
            type="checkbox"
            class="form-check-input task-select"
            name="selected_tasks[]"
            value="{{ task.id }}"
            aria-label="タスク {{ task.title }} を選択"
          />
        </div>
      </td>
      <td class="align-middle" data-label="タイトル">
        <!-- タスクタイトル -->
      </td>
      <!-- 他のデータセル -->
    </tr>
    {% endfor %}
  </tbody>
</table>
```

### 3. ダークモード対応

ユーザーのシステム設定に応じてダークモードを自動適用します。

```css
/* ダークモード対応 */
@media (prefers-color-scheme: dark) {
  .task-table-responsive tbody tr {
    background: #343a40;
    border-color: #495057;
    color: #f8f9fa;
  }

  .is-overdue {
    background-color: rgba(220, 53, 69, 0.2);
  }

  .is-doing {
    background-color: rgba(0, 123, 255, 0.2);
  }

  .bulk-actions {
    background: #495057;
    border-color: #6c757d;
  }
}
```

### 4. 高コントラストモード対応

視覚に障害のあるユーザー向けに高コントラストモードを提供します。

```css
/* 高コントラストモード対応 */
@media (prefers-contrast: high) {
  .table-hover tbody tr:hover {
    background-color: #e9ecef;
  }

  .is-overdue {
    background-color: rgba(255, 0, 0, 0.1);
    border-left-width: 4px;
  }

  .is-doing {
    background-color: rgba(0, 123, 255, 0.1);
    border-left-width: 4px;
  }
}
```

### 5. 動きを減らすモード対応

動きに敏感なユーザー向けにアニメーションを無効化します。

```css
/* 動きを減らすモード対応 */
@media (prefers-reduced-motion: reduce) {
  .task-timer-btn,
  .bulk-action-btn,
  .bulk-delete-btn {
    transition: none;
  }

  .task-timer-btn:hover {
    transform: none;
  }
}
```

### 6. キーボードナビゲーションの改善

マウスを使わずにキーボードだけでアプリケーションを操作できるようにします。

```javascript
// アクセシビリティ向上: キーボードナビゲーション
document.addEventListener("keydown", function (e) {
  // ESCキーでフォーカスを外す
  if (e.key === "Escape") {
    document.activeElement.blur();
  }

  // Enterキーでチェックボックスをトグル
  if (e.key === "Enter" && e.target.type === "checkbox") {
    e.target.checked = !e.target.checked;
    e.target.dispatchEvent(new Event("change"));
  }
});
```

### 7. フォーカス可視化の強化

キーボードナビゲーション時にフォーカス状態を明確に表示します。

```css
/* フォーカス可視化の強化 */
.form-control:focus,
.form-select:focus,
.btn:focus,
.page-link:focus {
  outline: 2px solid #0d6efd;
  outline-offset: 2px;
  box-shadow: 0 0 0 0.2rem rgba(13, 110, 253, 0.25);
}
```

## ポイント解説

### 1. CSS Grid System とメディアクエリ

レスポンシブデザインの基本は、CSS Media Queries を使用して画面サイズに応じてレイアウトを変更することです。今回は 768px 以下をモバイル、576px 以下を小型モバイルとして定義しています。

### 2. WAI-ARIA（Web Accessibility Initiative - Accessible Rich Internet Applications）

アクセシビリティ向上のための W3C 標準です。`aria-label`、`aria-expanded`、`role`属性などを適切に使用することで、スクリーンリーダーなどの支援技術が正しく情報を伝達できます。

### 3. CSS 環境変数（CSS Environment Variables）

`prefers-color-scheme`、`prefers-contrast`、`prefers-reduced-motion`などの CSS 環境変数を使用して、ユーザーのシステム設定を尊重した UI を提供できます。

### 4. プログレッシブエンハンスメント

基本機能はすべてのブラウザで動作し、対応ブラウザでは追加機能を提供するアプローチです。今回の UI 改善も、レスポンシブ機能が無効でも基本機能は利用できる設計になっています。

## 今日の成果

UI/UX 改善により、以下が実現できました：

1. **マルチデバイス対応**: スマートフォン、タブレット、デスクトップで最適な表示
2. **アクセシビリティ向上**: 障害のある方や高齢者も利用しやすいインターフェース
3. **ユーザー体験向上**: 直感的で使いやすいインタラクション
4. **将来拡張性**: 新しいデバイスや要件にも対応しやすい柔軟な設計

### 動作確認手順

1. `task run`でサーバーを起動
2. ブラウザの開発者ツールでレスポンシブモードを有効化
3. 様々な画面サイズでレイアウトの変化を確認
4. ダークモード設定を変更して表示を確認
5. キーボードのみでナビゲーションを確認
6. 高コントラストモードでの表示を確認

## まとめ

- レスポンシブデザインで全デバイスに対応した使いやすい UI 実現
- WAI-ARIA を活用したアクセシブルなコンポーネント実装
- CSS 環境変数でユーザー設定を尊重したダークモード・高コントラスト対応
- キーボードナビゲーションで誰でも操作可能なインターフェース構築

## 更新履歴

- Day 11: 初版作成
