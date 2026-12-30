#!/bin/bash
# on_path.sh DIR TOOL: the same everyday command lines with TOOL found in DIR first, and without
# it. DIR holds the replacement under the original's name. Prints every line that differs.
dir=$1 tool=${2:-jq}; w=$(mktemp -d); trap 'rm -rf "$w"' EXIT; cd "$w" || exit 1
mkdir d; echo '{"name":"x","v":[1,2.50,{"a":null}],"t":"é"}' > d/a.json; echo '{"name":"y z","v":[]}' > d/b.json; echo '{"name":' > d/bad.json
printf '#!/bin/sh\nset -e\nn=$(jq -r .name "$1")\necho "got $n"\njq -e .missing "$1" >/dev/null || echo "none $?"\n' > s.sh
printf '#!/usr/bin/env -S jq -rf\n.name\n' > f.jq; printf '.v|length' > g.jq; chmod +x s.sh f.jq
cat > cases <<'C'
jq --version
jq -r .name d/a.json
env jq -c .v d/a.json
env -i PATH="$PATH" jq . d/a.json
env -i "$(command -v jq)" . d/a.json
env -u HOME LC_ALL=C jq . d/a.json
env -u HOME LANG=de_DE.UTF-8 jq .nope.x.y d/a.json
sh -c 'jq -r .name d/a.json'
sh s.sh d/a.json
./s.sh d/bad.json
bash -c 'command jq -c . d/a.json'
exec 3<d/a.json; jq -c . <&3
ls d/*.json | xargs -n1 jq -c .name
ls d/*.json | xargs jq -c .name
printf 'd/a.json\0d/b.json\0' | xargs -0 -P4 -n1 jq -c .v | sort
yes d/a.json | head -200 | xargs -P16 -n1 jq -r .name | sort | uniq -c
find d -name 'a*' -exec jq .v {} \;
find d -name '[ab].json' -exec jq .name {} +
cat d/a.json | jq -c .v | jq -c '.[1]'
jq -n '[1,2]' | jq '.[]' | jq -s add
jq . <<< '{"a":1}'
jq . /dev/stdin < d/a.json
jq . /dev/fd/0 < d/a.json
jq -c . <(cat d/a.json)
jq -f g.jq d/a.json
jq -rf f.jq d/a.json
./f.jq d/a.json
x=$(jq -r '.name|@sh' d/a.json); echo "$x"
jq --arg v "$(cat d/a.json)" -n '$v|fromjson|.name'
jq '.name="q"' d/a.json > t.json && mv t.json d/c.json && cat d/c.json
set -o pipefail; jq . d/bad.json | cat; echo $?
jq . d/nope.json; echo $?
jq; echo $?
jq . < /dev/null; echo $?
jq . <&-; echo $?
jq -n 1 >&-; echo $?
jq -n 1 > /dev/full; echo $?
timeout 5 jq -n 'range(3)'
nice -n 5 jq -n '"n"'
nohup jq -n 1 2>/dev/null
setsid -w jq -n 2
(ulimit -v 400000; jq -c . d/a.json; echo $?)
(ulimit -s 256; jq -c . d/a.json; echo $?)
(ulimit -s 256; jq -n '[limit(3;repeat(1))]'; echo $?)
(ulimit -n 6; jq -c . d/a.json; echo $?)
(ulimit -s 512; jq -n '1|sin' >/dev/null; ulimit -s)
jq -n '[range(100000)]|length' & wait
jq -n '"bg"' < /dev/null & wait $!; echo $?
cd d && jq .name a.json
while read -r f; do jq -r .name "$f"; done < <(ls d/[ab].json)
while read -r f; do jq -n '1' ; echo "$f"; done < <(ls d/[ab].json)
printf '%s\n' '{"a":1}' '{"a":2}' | while IFS= read -r l; do jq .a <<< "$l"; done
trap '' PIPE; jq -n 'range(100000)' 2>/dev/null | head -1; echo ${PIPESTATUS[0]}
jq -n 'range(1000000)' | head -1; echo ${PIPESTATUS[0]}
python3 -c "import subprocess as s;print(s.run(['jq','-c','.'],input=b'[1, 2]',capture_output=True))"
python3 -c "import os;os.execvp('jq',['jq','-n','3'])"
python3 -c "import subprocess as s;print(s.run('jq .a',shell=True,input=b'{',capture_output=True).returncode)"
jq -c '[.v[]?|tostring]|reverse' d/a.json d/b.json
env -i TZ=Asia/Tokyo "$(command -v jq)" -n '1e9|localtime|todate'
command -V jq | sed 's/ .*//'
ln -s "$(command -v jq)" ./link; ./link -c .v d/a.json; ./link .v.x d/a.json 2>&1 | sed 's/^[^:]*: //'
C
n=0 bad=0
while IFS= read -r c; do
  c=${c//jq/$tool}; n=$((n+1))
  cp -r d d.keep; a=$(PATH=/usr/bin:/bin bash -c "$c" 2>&1; echo "s$?"); rm -rf d link; mv d.keep d
  cp -r d d.keep; b=$(PATH=$dir:/usr/bin:/bin bash -c "$c" 2>&1; echo "s$?"); rm -rf d link; mv d.keep d
  a=${a//\/usr\/bin\/$tool/TOOL}; b=${b//$dir\/$tool/TOOL}
  [ "$a" = "$b" ] || { bad=$((bad+1)); printf 'DIFF %s\n--- original\n%s\n--- new\n%s\n' "$c" "$(head -c 500 <<< "$a")" "$(head -c 500 <<< "$b")"; }
done < cases
echo "$tool on PATH: $n command lines, $bad different"
[ $bad = 0 ]
