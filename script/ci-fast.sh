#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
poetry run black . --check
poetry run isort . --check
poetry run flake8 .
poetry run mypy .
