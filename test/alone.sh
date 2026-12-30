#!/bin/bash
# alone.sh JQ [REAL] : what our jq does on a machine without another one. In a mount namespace of its own a trap
# lies over every jq in the usual places, and anything that starts it is found out. Then the same calls with as little
# address space as the original gets along with. Needs unshare with user namespaces, or root.
new=$(realpath "$1") real=${2:-/usr/bin/jq} w=$(mktemp -d); trap 'rm -rf "$w"' EXIT; bad=0
printf '#!/bin/sh\necho "$0 $*" >> %s/caught\nexit 99\n' "$w" > "$w/trap"; chmod 755 "$w/trap"; echo '{"a":[1,2.50,{"b":null}],"t":"é"}' > "$w/j"; cp "$new" "$w/jq"; cp "$real" "$w/real"
cat > "$w/calls" <<'C'
. j
-c '.a|map(tojson)' j
--seq -c . j
-R 'length' j
-s . j j
-n '[limit(3;repeat(1))]'
-n '"a1b2"|[match("[a-z]\\d";"g").string]'
-n 'def f: reduce range(5) as $i (0;.+$i); f'
-n '1e9|todate'
-n '0|localtime|mktime'
--stream -c . j
-C . j
-n '$nope'
-n '{'
--nope
. nofile
-n --slurpfile x <(cat j) '$x|length'
-n --rawfile x <(cat j) '$x|ascii_downcase'
-n 'input' < j
. < j
-c 'try error({a:1}) catch .a' j
-n 'import "x" as x; 1'
-n '[1,2]|debug|stderr|halt_error'
--version
-h
C
cat > "$w/run" <<'R'
cd "$1" || exit 2
for p in /usr/bin/jq /bin/jq /usr/local/bin/jq; do [ -e $p ] && mount --bind "$1/trap" "$(realpath $p)" 2> /dev/null; done
command -v jq > /dev/null && { jq x; [ -s caught ] || { echo "the trap doesn't work"; exit 2; }; : > caught; }
while IFS= read -r c; do for b in real jq; do eval "(exec -a jq ./$b $c)" > "$b.out" 2>&1; echo "s$?" >> "$b.out"; done; cmp -s real.out jq.out || { echo "WRONG: $c"; diff real.out jq.out | head -5; echo x >> wrong; }; done < calls
exit 0
R
n=$(wc -l < "$w/calls"); if [ "$(id -u)" = 0 ]; then unshare -m bash "$w/run" "$w"; else unshare -rm bash "$w/run" "$w"; fi || exit 2
[ -s "$w/caught" ] && { echo "WRONG: another jq was started:"; cat "$w/caught"; bad=1; }
[ -s "$w/wrong" ] && bad=1
# where things land in memory changes from start to start, so several times each
cd "$w" || exit 2
{ for a in '-c .' '-c .a|map(tojson)'; do for mb in 4 5 6 7 8 9 10 12 16; do for b in real jq; do
  fine=0; for _ in 1 2 3 4 5 6 7 8; do (ulimit -c 0; ulimit -v $((mb * 1024)); exec "./$b" $a < j > "$b.out" 2> /dev/null) 2> /dev/null && [ -s "$b.out" ] && fine=$((fine + 1)); done
  [ $b = real ] && theirs=$fine; done; [ "$theirs" -lt 8 ] || [ $fine = 8 ] || { echo "WRONG: $a with $mb MB of address space: right $fine times of 8, the original always"; bad=1; }; done; done; } 2> /dev/null
echo "alone: $n calls, another jq started $(wc -l < "$w/caught" 2> /dev/null || echo 0) times, wrong $bad"; exit $bad
