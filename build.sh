#!/usr/bin/env bash
# Collect only the code Lambda needs into build/ (no tests, no virtual environment).
set -euo pipefail
rm -rf build
mkdir -p build
cp -r src build/src
find build -name "__pycache__" -type d -prune -exec rm -rf {} +
echo "Build ready in build/"
