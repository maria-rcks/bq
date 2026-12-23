#!/bin/bash
# jq_tests.sh [FOLDER] : fetches jq 1.7.1 and runs its test files through /usr/bin/jq and out/jq.
# Nothing of it is kept in this repository.
set -euo pipefail
h=$(cd "$(dirname "$0")/.." && pwd); w=${1:-$(mktemp -d)}; cd "$w"
mkdir -p jq-1.7.1 && curl -fsSL https://github.com/jqlang/jq/archive/refs/tags/jq-1.7.1.tar.gz | tar -xz -C jq-1.7.1 --strip-components=1
python3 "$h/test/jq_suite.py" "$PWD/jq-1.7.1" original=/usr/bin/jq ours="$h/out/jq"
