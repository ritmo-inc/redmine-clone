#!/usr/bin/env bash
# 読者が Day1 を始める前に手元にあるツリー（Day0 の scaffold）を、app/ と
# material/_meta/scaffold-manifest.json から作る。販売 ZIP（make zip-export）はこの出力を固める。
#
# 使い方: bash scripts/build-scaffold.sh [出力先（既定 build/scaffold）] [--repo DIR]
#
# manifest に区分の無い tracked ファイルが1本でもある、または manifest のエントリがどの tracked
# ファイルにも当たらないときは exit 1 で止め、何も作らない（区分の漏れたファイルが黙って配られたり、
# 黙って落ちたりしないようにするため）。出力先は毎回消して作り直すので、何度実行しても同じツリーになる。
# .git は作らない（Day4 で読者が git init -b main を実行するため）。
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
exec python3 "$here/curriculum-qa/scaffold_manifest.py" build "$@"
