# 教材作成システム

このリポジトリには、Flask初心者向けの30日間学習教材を自動生成・品質チェックするための仕組みが含まれています。

## 📚 システム構成

```
redmine-clone/
├── .claude/
│   ├── instructions.md        # Claude Code用の主要ルール
│   └── settings.json          # Claude Code設定
├── prompt/
│   └── prompt.md              # 詳細な教材作成ガイドライン（1195行）
├── material/
│   └── sample/
│       ├── Python基礎知識ガイド.md    # 参考教材（マークダウン版）
│       ├── Python基礎知識ガイド.pdf   # 参考教材（PDF版）
│       └── tkinter基礎知識ガイド.pdf  # 参考教材（PDF版）
├── scripts/
│   ├── check_visualization.py   # 視覚化チェック
│   ├── check_step_length.py     # 30行ルールチェック
│   ├── check_no_skip.py         # ステップ連続性チェック
│   ├── check_quality.sh         # 統合品質チェック
│   ├── generate_pdf.sh          # PDF生成
│   └── generate_html.sh         # HTML生成
├── .textlintrc                  # 日本語文章校正設定
├── .markdownlint.json           # Markdown品質設定
└── package.json                 # Node.js依存関係
```

## 🚀 セットアップ

### 1. Python環境（品質チェック用）

```bash
# Python 3.11以上が必要
python3 --version
```

### 2. Node.js環境（textlint/markdownlint用）

```bash
# npmで依存関係をインストール
npm install
```

### 3. Pandoc（PDF/HTML生成用）

**Ubuntu/Debian:**
```bash
sudo apt-get install pandoc texlive texlive-lang-japanese texlive-xetex
```

**macOS:**
```bash
brew install pandoc basictex
```

## 📝 教材作成の流れ

### Step 1: Claude Codeで教材を作成

Claude Codeは、`.claude/instructions.md`と`prompt/prompt.md`を自動的に読み込みます。

```bash
# 教材作成を開始（Claude Codeに指示）
"Day 1の教材を作成してください"
```

Claude Codeは以下を自動的に：
- ✅ すべてのステップに視覚要素（mermaid図、表、アスキーアート）を含める
- ✅ 1ステップを30行以内に抑える
- ✅ ステップを飛ばさない
- ✅ `material/sample/Python基礎知識ガイド.md`の形式を踏襲

### Step 2: 品質チェック

作成した教材を自動チェック：

```bash
# 統合品質チェック（視覚化、30行ルール、ステップ連続性）
./scripts/check_quality.sh material/01_setup_environment.md

# 個別チェック
python3 scripts/check_visualization.py material/01_setup_environment.md
python3 scripts/check_step_length.py material/01_setup_environment.md
python3 scripts/check_no_skip.py material/01_setup_environment.md
```

### Step 3: 文章校正

```bash
# Markdownの構文チェック
npm run lint:markdown

# 日本語文章の校正
npm run lint:text

# 日本語文章の自動修正
npm run fix:text
```

### Step 4: HTML/PDF生成

```bash
# HTML生成（ブラウザで確認しやすい）
./scripts/generate_html.sh material/01_setup_environment.md output/01_setup_environment.html

# PDF生成（販売用）
./scripts/generate_pdf.sh material/01_setup_environment.md output/01_setup_environment.pdf
```

## 🎯 教材作成の重要ルール

### 視覚化の絶対ルール

**すべてのステップに最低1つの視覚要素を含めることを義務化**

| Stepの内容 | 必須の視覚要素 |
|-----------|--------------|
| ファイル作成 | ファイル構造図（アスキーアート） |
| 処理フロー | フローチャート（mermaid） |
| データ送受信 | シーケンス図（mermaid） |
| データ構造 | クラス図またはER図（mermaid） |
| 設定・パラメータ | 表 |
| コード変更 | Before/After比較 |

### 禁止事項

❌ **絶対に禁止**:
- 文字だけの長文説明（200文字以上続ける場合は図解必須）
- 「詳細は省略」「ソースコードを参照」などの怠惰な記述
- 複雑な概念を図解なしで説明
- ファイル構造を文章だけで説明
- 1ステップが30行を超える

### 教材の形式

**`material/sample/Python基礎知識ガイド.md`の形式を完全に踏襲**

特徴：
- ✅ 表を多用して情報整理
- ✅ **▼**記号で区切り
- ✅ 概要→実例の流れ
- ✅ コードブロックに実例
- ✅ 丁寧な説明

## 📖 参考資料

- **`.claude/instructions.md`**: Claude Code用の主要ルール（このファイルが最優先）
- **`prompt/prompt.md`**: 詳細な教材作成ガイドライン
- **`material/sample/Python基礎知識ガイド.md`**: 参考教材（マークダウン版）

## 🔧 トラブルシューティング

### 視覚化チェックで失敗する場合

```bash
# ステップに以下のいずれかを追加：
# 1. mermaid図
# 2. 表（| で始まる行が3行以上）
# 3. ディレクトリツリー（├── または └──）
# 4. コードブロック（```で囲む）
```

### 30行ルールで失敗する場合

```bash
# 1ステップのコード量を30行以内に抑える
# 大きな機能は複数のステップに分割する
```

### ステップ連続性チェックで失敗する場合

```bash
# ステップ番号を連続させる
# 例: Step 1.1 → Step 1.2 → Step 1.3 → Step 2.1 → Step 2.2
# NG: Step 1.1 → Step 1.3（Step 1.2が飛んでいる）
```

## 🎨 Mermaid図の例

### フローチャート

```mermaid
flowchart LR
    A[ユーザー登録] --> B[バリデーション]
    B --> C{エラー?}
    C -->|Yes| D[エラー表示]
    C -->|No| E[DB保存]
    E --> F[完了画面]
```

### シーケンス図

```mermaid
sequenceDiagram
    Browser->>Flask: POST /register
    Flask->>Database: ユーザー保存
    Database-->>Flask: 成功
    Flask-->>Browser: リダイレクト
```

## 📊 システムの効果

このシステムにより：

1. **自動品質チェック**: 人間のチェック手間を最小化
2. **視覚化の強制**: 初心者に分かりやすい教材を自動生成
3. **段階的な説明**: ステップを飛ばさず、30行ルールで小さく分割
4. **多形式出力**: Markdown → HTML → PDF → EPUB
5. **文章校正**: textlint/markdownlintで品質保証

## 🚀 次のステップ

1. **GitHub Actions追加**: PR作成時に自動品質チェック
2. **MkDocs導入**: Webサイト形式の教材サイト生成
3. **Marp導入**: スライド形式の教材作成

---

**教材作成システム v1.0**
