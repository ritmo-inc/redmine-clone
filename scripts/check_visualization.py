#!/usr/bin/env python3
"""
教材の視覚化チェックスクリプト

各ステップに最低1つの視覚要素があるかをチェックします。
"""

import re
import sys
from pathlib import Path
from typing import List, Tuple


def check_file(file_path: Path) -> List[Tuple[int, str]]:
    """
    マークダウンファイルをチェックして、問題があるステップを返す

    Returns:
        問題のあるステップのリスト [(行番号, 問題の説明)]
    """
    issues = []

    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()
        lines = content.split("\n")

    # ステップごとにチェック
    step_pattern = re.compile(r"^###\s+Step\s+\d+\.\d+:", re.IGNORECASE)

    current_step_line = None
    current_step_content = []

    for i, line in enumerate(lines, 1):
        if step_pattern.match(line):
            # 前のステップをチェック
            if current_step_line is not None:
                if not has_visual_element("\n".join(current_step_content)):
                    issues.append(
                        (
                            current_step_line,
                            f"ステップに視覚要素がありません: {lines[current_step_line-1][:50]}",
                        )
                    )

            # 新しいステップ開始
            current_step_line = i
            current_step_content = [line]
        elif current_step_line is not None:
            current_step_content.append(line)

    # 最後のステップをチェック
    if current_step_line is not None:
        if not has_visual_element("\n".join(current_step_content)):
            issues.append(
                (
                    current_step_line,
                    f"ステップに視覚要素がありません: {lines[current_step_line-1][:50]}",
                )
            )

    return issues


def has_visual_element(content: str) -> bool:
    """
    コンテンツに視覚要素が含まれているかチェック

    視覚要素:
    - mermaid図
    - 表（| で始まる行が3行以上）
    - アスキーアートのディレクトリツリー
    - コードブロック
    """
    # mermaid図
    if "```mermaid" in content:
        return True

    # 表（| で始まる行が3行以上）
    table_lines = [line for line in content.split("\n") if line.strip().startswith("|")]
    if len(table_lines) >= 3:
        return True

    # ディレクトリツリー（├── または └── を含む）
    if "├──" in content or "└──" in content:
        return True

    # コードブロック（```で囲まれている）
    code_blocks = re.findall(r"```[\s\S]*?```", content)
    if len(code_blocks) > 0:
        return True

    return False


def main():
    """メイン処理"""
    if len(sys.argv) < 2:
        print("使い方: python check_visualization.py <markdown_file>")
        sys.exit(1)

    file_path = Path(sys.argv[1])

    if not file_path.exists():
        print(f"エラー: ファイルが見つかりません: {file_path}")
        sys.exit(1)

    print(f"チェック中: {file_path}")
    issues = check_file(file_path)

    if issues:
        print(f"\n❌ {len(issues)}個の問題が見つかりました:\n")
        for line_num, message in issues:
            print(f"  行{line_num}: {message}")
        sys.exit(1)
    else:
        print("\n✅ すべてのステップに視覚要素があります")
        sys.exit(0)


if __name__ == "__main__":
    main()
