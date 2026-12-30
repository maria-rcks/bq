#!/bin/bash
# run.sh [SECONDS] : every comparison of out/jq with jq 1.7.1 in /usr/bin/jq. Needs Python 3, about
# 4 GB of memory and 1 GB in /dev/shm. jq_tests.sh runs jq's own tests.
cd "$(dirname "$0")/.." || exit 2; s=${1:-30} n=$PWD/out/jq bad=0
[ -x "$n" ] || { echo "run ./build first"; exit 2; }
/usr/bin/jq --version | grep -q '1\.7' || echo "note: /usr/bin/jq is not jq 1.7.1, so differences may be the version's"
d=$(mktemp -d); trap 'rm -rf "$d"' EXIT; cp "$n" "$d/jq"
echo "== jq_fuzz.py"; python3 test/jq_fuzz.py "$n" "$s" 4 || bad=1
echo "== jq_lines.py"; python3 test/jq_lines.py /usr/bin/jq "$n" "$s" 4 || bad=1
echo "== jq_wide.py"; python3 test/jq_wide.py /usr/bin/jq "$n" "$s" 4 || bad=1
echo "== jq_zones.py"; python3 test/jq_zones.py /usr/bin/jq "$n" || bad=1
echo "== jq_order.py"; python3 test/jq_order.py /usr/bin/jq "$n" 8 100 || bad=1
echo "== jq_wrong.py"; python3 test/jq_wrong.py /usr/bin/jq "$n" "$s" 4 || bad=1
echo "== jq_argfiles.sh"; bash test/jq_argfiles.sh /usr/bin/jq "$n" || bad=1
echo "== jq_partial.py"; python3 test/jq_partial.py /usr/bin/jq "$n" || bad=1
echo "== jq_letters.py"; python3 test/jq_letters.py /usr/bin/jq || bad=1
echo "== jq_count.py"; python3 test/jq_count.py /usr/bin/jq "$n" || bad=1
echo "== jq_flow.py"; python3 test/jq_flow.py /usr/bin/jq "$n" || bad=1
echo "== jq_loops.py"; python3 test/jq_loops.py /usr/bin/jq "$n" || bad=1
echo "== alone.sh"; bash test/alone.sh "$n" || bad=1
echo "== on_path.sh"; bash test/on_path.sh "$d" jq || bad=1
if command -v clang > /dev/null; then
  echo "== alloc_test.c"; clang -O2 -mavx2 -fno-builtin alloc.c mem.c test/alloc_test.c -o out/alloc_test && out/alloc_test || bad=1
fi
exit $bad
