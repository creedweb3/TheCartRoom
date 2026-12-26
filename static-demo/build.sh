#!/usr/bin/env bash
# Builds the static portfolio demo into static-demo/site (Cloudflare Pages: build command `bash static-demo/build.sh`,
# output directory `static-demo/site`).
set -euo pipefail
cd "$(dirname "$0")"
python3 -I fetch_assets.py "$PWD"
python3 -I build_site.py "$PWD" "$PWD/../theme"
