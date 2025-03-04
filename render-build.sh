#!/usr/bin/env bash
# カスタムビルドスクリプト for Render

# Exit on error
set -o errexit

# Python 3.12.8をダウンロードしてインストール
curl -O https://www.python.org/ftp/python/3.12.8/Python-3.12.8.tgz
tar -xzf Python-3.12.8.tgz
cd Python-3.12.8
./configure --enable-optimizations
make -j8
sudo make altinstall
cd ..
rm -rf Python-3.12.8 Python-3.12.8.tgz

# Poetry 2.0.1をインストール
curl -sSL https://install.python-poetry.org | POETRY_VERSION=2.0.1 python3 -

# プロジェクトをインストール
poetry install
