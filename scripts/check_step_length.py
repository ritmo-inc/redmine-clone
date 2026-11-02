#!/usr/bin/env python3
"""
教材のステップ長チェックスクリプト

各ステップのコード量が30行以内に収まっているかをチェックします。
"""

import re
import sys
from pathlib import Path
from typing import List, Tuple


def check_file(file_path: Path) -> List[Tuple[int, str, int]]:
    """
    マークダウンファイルをチェックして、問題があるステップを返す

    Returns:
        問題のあるステップのリスト [(行番号, ステップ名, コード行数)]
    """
    issues = []

    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()
        lines = content.split("\n")

    # ステップごとにチェック
    step_pattern = re.compile(r"^###\s+Step\s+\d+\.\d+:\s*(.+)", re.IGNORECASE)

    current_step_line = None
    current_step_name = None
    current_step_content = []

    for i, line in enumerate(lines, 1):
        match = step_pattern.match(line)
        if match:
            # 前のステップをチェック
            if current_step_line is not None:
                code_lines = count_code_lines("\n".join(current_step_content))
                if code_lines > 30:
                    issues.append((current_step_line, current_step_name, code_lines))

            # 新しいステップ開始
            current_step_line = i
            current_step_name = match.group(1).strip()
            current_step_content = [line]
        elif current_step_line is not None:
            current_step_content.append(line)

    # 最後のステップをチェック
    if current_step_line is not None:
        code_lines = count_code_lines("\n".join(current_step_content))
        if code_lines > 30:
            issues.append((current_step_line, current_step_name, code_lines))

    return issues


def count_code_lines(content: str) -> int:
    """
    コンテンツ内のコード行数をカウント

    ```で囲まれたコードブロックの行数を合計します（コメント行も含む）
    """
    code_blocks = re.findall(r"```[\s\S]*?```", content)
    total_lines = 0

    for block in code_blocks:
        # コードブロックの開始行（```python など）と終了行（```）を除外
        lines = block.split("\n")[1:-1]
        # 空行を除外
        code_lines = [line for line in lines if line.strip()]
        total_lines += len(code_lines)

    return total_lines


def main():
    """メイン処理"""
    if len(sys.argv) < 2:
        print("使い方: python check_step_length.py <markdown_file>")
        sys.exit(1)

    file_path = Path(sys.argv[1])

    if not file_path.exists():
        print(f"エラー: ファイルが見つかりません: {file_path}")
        sys.exit(1)

    print(f"チェック中: {file_path}")
    issues = check_file(file_path)

    if issues:
        print(f"\n❌ {len(issues)}個のステップで30行ルール違反が見つかりました:\n")
        for line_num, step_name, code_lines in issues:
            print(f"  行{line_num}: {step_name}")
            print(f"    → コード行数: {code_lines}行（30行を超えています）\n")
        sys.exit(1)
    else:
        print("\n✅ すべてのステップが30行以内に収まっています")
        sys.exit(0)


if __name__ == "__main__":
    main()
