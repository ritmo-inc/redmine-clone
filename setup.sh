#!/bin/bash

# 色の定義
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}Redmine Clone セットアップスクリプト${NC}\n"

# asdfがインストールされているか確認
if ! command -v asdf &> /dev/null; then
    echo -e "${YELLOW}asdfをインストールしています...${NC}"
    git clone https://github.com/asdf-vm/asdf.git ~/.asdf --branch v0.13.1
    echo '. "$HOME/.asdf/asdf.sh"' >> ~/.bashrc
    echo '. "$HOME/.asdf/completions/asdf.bash"' >> ~/.bashrc
    source ~/.bashrc
fi

# Pythonプラグインのインストールと設定
echo -e "${GREEN}Pythonをセットアップしています...${NC}"
asdf plugin add python || true
asdf install python 3.12.8
asdf local python 3.12.8

# Poetryのインストールと設定
echo -e "${GREEN}Poetryをセットアップしています...${NC}"
asdf plugin add poetry || true
asdf install poetry 2.0.1
asdf local poetry 2.0.1
poetry config virtualenvs.in-project true

# 依存関係のインストール
echo -e "${GREEN}依存関係をインストールしています...${NC}"
poetry install

# 環境変数の設定
if [ ! -f .env ]; then
    echo -e "${GREEN}.env ファイルを作成しています...${NC}"
    cp .env.example .env
    # セキュアなシークレットキーの生成
    SECRET_KEY=$(python -c 'import secrets; print(secrets.token_hex(32))')
    sed -i "s/your-secret-key-here/$SECRET_KEY/" .env
fi

# データベースの初期化
echo -e "${GREEN}データベースを初期化しています...${NC}"
poetry run flask db upgrade

# シードデータの投入
echo -e "${GREEN}シードデータを投入しています...${NC}"
poetry run python -m app.seed

echo -e "\n${GREEN}セットアップが完了しました！${NC}"
echo -e "以下のコマンドで開発サーバーを起動できます："
echo -e "${YELLOW}poetry run flask run${NC}"
