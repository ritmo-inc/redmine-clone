#!/bin/bash
#
# 教材の品質を自動チェックするスクリプト
#

set -e

# 色の定義
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 使い方
if [ $# -lt 1 ]; then
    echo "使い方: $0 <markdown_file>"
    echo "例: $0 material/01_setup_environment.md"
    exit 1
fi

MARKDOWN_FILE="$1"

if [ ! -f "$MARKDOWN_FILE" ]; then
    echo -e "${RED}エラー: ファイルが見つかりません: $MARKDOWN_FILE${NC}"
    exit 1
fi

echo "========================================="
echo "教材品質チェック開始"
echo "対象ファイル: $MARKDOWN_FILE"
echo "========================================="
echo ""

# チェック結果を保存
FAILED=0

# 1. 視覚化チェック
echo -e "${YELLOW}[1/3] 視覚化チェック...${NC}"
if python3 scripts/check_visualization.py "$MARKDOWN_FILE"; then
    echo ""
else
    FAILED=$((FAILED + 1))
    echo ""
fi

# 2. 30行ルールチェック
echo -e "${YELLOW}[2/3] 30行ルールチェック...${NC}"
if python3 scripts/check_step_length.py "$MARKDOWN_FILE"; then
    echo ""
else
    FAILED=$((FAILED + 1))
    echo ""
fi

# 3. ステップ連続性チェック
echo -e "${YELLOW}[3/3] ステップ連続性チェック...${NC}"
if python3 scripts/check_no_skip.py "$MARKDOWN_FILE"; then
    echo ""
else
    FAILED=$((FAILED + 1))
    echo ""
fi

# 結果表示
echo "========================================="
if [ $FAILED -eq 0 ]; then
    echo -e "${GREEN}✅ すべてのチェックに合格しました！${NC}"
    echo "========================================="
    exit 0
else
    echo -e "${RED}❌ $FAILED 個のチェックに失敗しました${NC}"
    echo "========================================="
    exit 1
fi
