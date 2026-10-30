#!/usr/bin/env python3
"""
シードデータ（管理者・一般ユーザー・サンプルのプロジェクトとタスク）を入れるスクリプト

テーブルは作らない。先に `flask db upgrade` でテーブルを作ってから実行する。
中身は `flask seed` と同じ app.seed.seed_test_data で、ユーザーが1人でもいれば何もしない。
"""
import logging

from app import create_app
from app.seed import seed_test_data


def main() -> None:
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
    )
    app = create_app()
    with app.app_context():
        seed_test_data()


if __name__ == "__main__":
    main()
