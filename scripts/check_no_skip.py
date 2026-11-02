#!/usr/bin/env python3
"""
教材のステップ連続性チェックスクリプト

ステップ番号が連続しているか（飛ばしがないか）をチェックします。
"""

import re
import sys
from pathlib import Path
from typing import List


def check_file(file_path: Path) -> List[str]:
    """
    マークダウンファイルをチェックして、問題を返す

    Returns:
        問題のリスト
    """
    issues = []

    with open(file_path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    # ステップ番号を抽出
    step_pattern = re.compile(r"^###\s+Step\s+(\d+)\.(\d+):", re.IGNORECASE)
    steps = []

    for i, line in enumerate(lines, 1):
        match = step_pattern.match(line)
        if match:
            major = int(match.group(1))
            minor = int(match.group(2))
            steps.append((i, major, minor, line.strip()))

    if not steps:
        return ["ステップが見つかりませんでした"]

    # ステップの連続性をチェック
    for i in range(len(steps) - 1):
        current_line, current_major, current_minor, current_text = steps[i]
        next_line, next_major, next_minor, next_text = steps[i + 1]

        # メジャー番号が変わった場合
        if next_major != current_major:
            # メジャー番号は+1であるべき
            if next_major != current_major + 1:
                issues.append(
                    f"行{next_line}: メジャーステップが飛んでいます "
                    f"({current_major} → {next_major})\n  {next_text}"
                )
            # マイナー番号は1から始まるべき
            if next_minor != 1:
                issues.append(
                    f"行{next_line}: 新しいメジャーステップのマイナー番号が1から始まっていません "
                    f"(Step {next_major}.{next_minor})\n  {next_text}"
                )
        # 同じメジャー番号の場合
        else:
            # マイナー番号は+1であるべき
            if next_minor != current_minor + 1:
                issues.append(
                    f"行{next_line}: マイナーステップが飛んでいます "
                    f"(Step {current_major}.{current_minor} "
                    f"→ Step {next_major}.{next_minor})\n  {next_text}"
                )

    # 最初のステップが1.1から始まっているかチェック
    first_line, first_major, first_minor, first_text = steps[0]
    if first_major != 1 or first_minor != 1:
        issues.insert(
            0,
            f"行{first_line}: 最初のステップがStep 1.1から始まっていません "
            f"(Step {first_major}.{first_minor})\n  {first_text}",
        )

    return issues


def main():
    """メイン処理"""
    if len(sys.argv) < 2:
        print("使い方: python check_no_skip.py <markdown_file>")
        sys.exit(1)

    file_path = Path(sys.argv[1])

    if not file_path.exists():
        print(f"エラー: ファイルが見つかりません: {file_path}")
        sys.exit(1)

    print(f"チェック中: {file_path}")
    issues = check_file(file_path)

    if issues:
        print(f"\n❌ {len(issues)}個のステップ連続性の問題が見つかりました:\n")
        for issue in issues:
            print(f"  {issue}\n")
        sys.exit(1)
    else:
        print("\n✅ すべてのステップが連続しています")
        sys.exit(0)


if __name__ == "__main__":
    main()
