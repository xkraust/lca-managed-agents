#!/usr/bin/env bash
set -euo pipefail

python -m pip install --no-cache-dir --root-user-action=ignore resvg-py==0.5.0 pandas openpyxl matplotlib
mkdir -p /workspace
