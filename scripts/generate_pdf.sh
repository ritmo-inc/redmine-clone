#!/bin/bash
#
# マークダウンからPDFを生成するスクリプト
#
# 必要なツール:
# - pandoc: sudo apt-get install pandoc
# - texlive: sudo apt-get install texlive texlive-lang-japanese texlive-xetex
#

set -e

# 色の定義
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 使い方
if [ $# -lt 1 ]; then
    echo "使い方: $0 <markdown_file> [output_pdf]"
    echo "例: $0 material/01_setup_environment.md output/01_setup_environment.pdf"
    exit 1
fi

MARKDOWN_FILE="$1"
OUTPUT_PDF="${2:-${MARKDOWN_FILE%.md}.pdf}"

if [ ! -f "$MARKDOWN_FILE" ]; then
    echo -e "${RED}エラー: ファイルが見つかりません: $MARKDOWN_FILE${NC}"
    exit 1
fi

# 出力ディレクトリを作成
OUTPUT_DIR=$(dirname "$OUTPUT_PDF")
mkdir -p "$OUTPUT_DIR"

echo "========================================="
echo "PDF生成開始"
echo "入力ファイル: $MARKDOWN_FILE"
echo "出力ファイル: $OUTPUT_PDF"
echo "========================================="
echo ""

# Pandocがインストールされているかチェック
if ! command -v pandoc &> /dev/null; then
    echo -e "${RED}エラー: pandocがインストールされていません${NC}"
    echo "インストール方法:"
    echo "  Ubuntu/Debian: sudo apt-get install pandoc texlive texlive-lang-japanese texlive-xetex"
    echo "  macOS: brew install pandoc basictex"
    exit 1
fi

# Pandocでの PDF変換（日本語対応）
echo -e "${YELLOW}Pandocで変換中...${NC}"
pandoc "$MARKDOWN_FILE" \
    -o "$OUTPUT_PDF" \
    --pdf-engine=xelatex \
    --variable mainfont="Noto Sans CJK JP" \
    --variable CJKmainfont="Noto Sans CJK JP" \
    --variable geometry:margin=1in \
    --variable fontsize=11pt \
    --variable linestretch=1.5 \
    --toc \
    --toc-depth=3 \
    --number-sections \
    --highlight-style=tango \
    --metadata title="Flask教材" \
    --metadata author="教材作成システム" \
    2>&1

if [ $? -eq 0 ]; then
    echo ""
    echo "========================================="
    echo -e "${GREEN}✅ PDF生成が完了しました！${NC}"
    echo "出力先: $OUTPUT_PDF"
    echo "========================================="
    exit 0
else
    echo ""
    echo "========================================="
    echo -e "${RED}❌ PDF生成に失敗しました${NC}"
    echo "========================================="
    exit 1
fi
