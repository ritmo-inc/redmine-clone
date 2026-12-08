#!/bin/bash
set -e

echo "Setting up MCP servers..."

# 同じ名前の再登録で途中終了しないようにする。一覧は1回だけ読み、
# 行頭の記号やコロン/ハイフンの揺れを許す。登録した名前は cache に足す。
mcp_list_cache=""
mcp_list_loaded=0

ensure_mcp_list_loaded() {
  if [ "$mcp_list_loaded" -eq 0 ]; then
    mcp_list_cache="$(claude mcp list 2>/dev/null || true)"
    mcp_list_loaded=1
  fi
}

mcp_registered() {
  local name="$1"
  local line first
  ensure_mcp_list_loaded
  while IFS= read -r line; do
    line="$(printf '%s' "$line" | sed 's/^[[:space:]]*//')"
    case "$line" in
      -*) line="${line#-}" ;;
      \**) line="${line#\*}" ;;
      •*) line="${line#•}" ;;
    esac
    line="$(printf '%s' "$line" | sed 's/^[[:space:]]*//')"
    first="${line%%[[:space:]:]*}"
    if [ "$first" = "$name" ]; then
      return 0
    fi
  done <<EOF
$mcp_list_cache
EOF
  return 1
}

mark_mcp_registered() {
  local name="$1"
  if [ -n "$mcp_list_cache" ]; then
    mcp_list_cache="${mcp_list_cache}"$'\n'"${name}: added"
  else
    mcp_list_cache="${name}: added"
  fi
}

add_mcp_if_missing() {
  local name="$1"
  shift
  if mcp_registered "$name"; then
    echo "注意: ${name} は登録済みのため追加を飛ばします"
    return 0
  fi
  claude mcp add "$name" "$@"
  mark_mcp_registered "$name"
}

# github-remote (HTTP transport)
add_mcp_if_missing github-remote --transport http --scope user https://api.githubcopilot.com/mcp/

# notion-remote (HTTP transport) - add your notion remote URL here if available
# claude mcp add notion-remote --transport http --scope user https://your-notion-remote-url/

# serena
add_mcp_if_missing serena --scope user -- /home/kouiso/.local/bin/uvx --from git+https://github.com/oraios/serena serena start-mcp-server

# vscode
add_mcp_if_missing vscode --scope user -- npx -y github:malvex/mcp-server-vscode

# chrome-devtools
add_mcp_if_missing chrome-devtools --scope user -- npx -y chrome-devtools-mcp@latest

# playwright
add_mcp_if_missing playwright --scope user -- npx -y @playwright/mcp@latest

# puppeteer
add_mcp_if_missing puppeteer --scope user -- npx -y @modelcontextprotocol/server-puppeteer

# tavily (API キーは環境変数 TAVILY_API_KEY から読む)
# 空や空白だけの値は未設定として扱う
tavily_key="${TAVILY_API_KEY:-}"
if mcp_registered tavily; then
  echo "注意: tavily は登録済みのため変更しません。以前の script で登録した値が残る場合は claude mcp remove tavily 後に再実行してください"
elif [ -n "${tavily_key//[[:space:]]/}" ]; then
  claude mcp add tavily --scope user --env "TAVILY_API_KEY=\${TAVILY_API_KEY}" -- npx -y tavily-mcp@latest
  mark_mcp_registered tavily
else
  echo "注意: TAVILY_API_KEY が空のため tavily の設定を飛ばします"
fi

# filesystem
add_mcp_if_missing filesystem --scope user -- npx -y @modelcontextprotocol/server-filesystem /workspace /home/node

# mobile-mcp (with ANDROID_HOME)
add_mcp_if_missing mobile-mcp --scope user --env ANDROID_HOME=/home/kouiso/Android/SDK -- node /home/node/.mcp-servers/mobile-mcp/lib/index.js

# figma (thirdstrandstudio - full Figma API implementation, all methods)
# API トークンは環境変数 FIGMA_TOKEN から読む（キーをファイルに書かない）
# Get your token from: https://www.figma.com/developers/api#access-tokens
figma_token="${FIGMA_TOKEN:-}"
if mcp_registered figma; then
  echo "注意: figma は登録済みのため変更しません。以前の script で登録した値が残る場合は claude mcp remove figma 後に再実行してください"
elif [ -n "${figma_token//[[:space:]]/}" ]; then
  claude mcp add figma --scope user --env "FIGMA_TOKEN=\${FIGMA_TOKEN}" -- npx -y @thirdstrandstudio/mcp-figma
  mark_mcp_registered figma
else
  echo "注意: FIGMA_TOKEN が空のため figma の設定を飛ばします"
fi

# sqlite
add_mcp_if_missing sqlite --scope user -- npx -y mcp-server-sqlite-npx /workspace/database.db

# github
add_mcp_if_missing github --scope user -- npx -y @modelcontextprotocol/server-github

# notion
add_mcp_if_missing notion --scope user -- npx -y @modelcontextprotocol/server-notion

# gdrive
add_mcp_if_missing gdrive --scope user -- npx -y @modelcontextprotocol/server-gdrive

# postgres
add_mcp_if_missing postgres --scope user -- npx -y @modelcontextprotocol/server-postgres postgresql://localhost/mydb

echo "MCP servers setup complete!"
