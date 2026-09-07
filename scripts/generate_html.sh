#!/bin/bash
#
# マークダウンからHTMLを生成するスクリプト
#
# 必要なツール:
# - pandoc: sudo apt-get install pandoc
#

set -e

# 色の定義
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 使い方
if [ $# -lt 1 ]; then
    echo "使い方: $0 <markdown_file> [output_html]"
    echo "例: $0 material/01_setup_environment.md output/01_setup_environment.html"
    exit 1
fi

MARKDOWN_FILE="$1"
OUTPUT_HTML="${2:-${MARKDOWN_FILE%.md}.html}"

if [ ! -f "$MARKDOWN_FILE" ]; then
    echo -e "${RED}エラー: ファイルが見つかりません: $MARKDOWN_FILE${NC}"
    exit 1
fi

# 出力ディレクトリを作成
OUTPUT_DIR=$(dirname "$OUTPUT_HTML")
mkdir -p "$OUTPUT_DIR"

echo "========================================="
echo "HTML生成開始"
echo "入力ファイル: $MARKDOWN_FILE"
echo "出力ファイル: $OUTPUT_HTML"
echo "========================================="
echo ""

# Pandocがインストールされているかチェック
if ! command -v pandoc &> /dev/null; then
    echo -e "${RED}エラー: pandocがインストールされていません${NC}"
    echo "インストール方法:"
    echo "  Ubuntu/Debian: sudo apt-get install pandoc"
    echo "  macOS: brew install pandoc"
    exit 1
fi

# CSSスタイル
CSS_STYLE='
<style>
body {
    font-family: "Noto Sans CJK JP", "Hiragino Kaku Gothic ProN", "Hiragino Sans", "Yu Gothic", "Meiryo", sans-serif;
    line-height: 1.8;
    max-width: 900px;
    margin: 40px auto;
    padding: 0 20px;
    font-size: 16px;
    color: #333;
    background-color: #f5f5f5;
}
article {
    background-color: white;
    padding: 40px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.1);
    border-radius: 8px;
}
h1 { color: #2c3e50; border-bottom: 3px solid #3498db; padding-bottom: 10px; }
h2 { color: #34495e; border-bottom: 2px solid #ecf0f1; padding-bottom: 8px; margin-top: 40px; }
h3 { color: #7f8c8d; margin-top: 30px; }
code {
    background-color: #282c34;
    color: #abb2bf;
    padding: 2px 6px;
    border-radius: 3px;
    font-family: "Consolas", "Monaco", "Courier New", monospace;
    font-size: 14px;
}
pre {
    background-color: #282c34;
    color: #abb2bf;
    padding: 16px;
    border-radius: 6px;
    overflow-x: auto;
    line-height: 1.5;
}
pre code {
    background-color: transparent;
    padding: 0;
}
table {
    width: 100%;
    border-collapse: collapse;
    margin: 20px 0;
}
table th {
    background-color: #1e4d7b;
    color: white;
    padding: 12px;
    text-align: left;
}
table td {
    border: 1px solid #ddd;
    padding: 10px;
}
table tr:nth-child(even) {
    background-color: #f9f9f9;
}
blockquote {
    border-left: 4px solid #3498db;
    padding-left: 20px;
    margin-left: 0;
    color: #555;
    font-style: italic;
}
a { color: #3498db; text-decoration: none; }
a:hover { text-decoration: underline; }
.toc { background-color: #ecf0f1; padding: 20px; border-radius: 6px; margin-bottom: 30px; }
</style>
'

# Pandocで HTML変換
echo -e "${YELLOW}Pandocで変換中...${NC}"
pandoc "$MARKDOWN_FILE" \
    -o "$OUTPUT_HTML" \
    --standalone \
    --toc \
    --toc-depth=3 \
    --number-sections \
    --highlight-style=tango \
    --metadata title="Flask教材" \
    --metadata charset="UTF-8" \
    --include-in-header=<(echo "$CSS_STYLE") \
    2>&1

if [ $? -eq 0 ]; then
    echo ""
    echo "========================================="
    echo -e "${GREEN}✅ HTML生成が完了しました！${NC}"
    echo "出力先: $OUTPUT_HTML"
    echo "ブラウザで開く: file://$(realpath "$OUTPUT_HTML")"
    echo "========================================="
    exit 0
else
    echo ""
    echo "========================================="
    echo -e "${RED}❌ HTML生成に失敗しました${NC}"
    echo "========================================="
    exit 1
fi
