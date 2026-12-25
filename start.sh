#!/bin/sh
set -eu
cd "$(dirname "$0")"
echo "Open http://127.0.0.1:5050/"
exec python3 -m http.server 5050 --bind 127.0.0.1 --directory site
