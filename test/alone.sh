#!/bin/bash
# alone.sh FOLDER TOOL... : what a tool does when the original is missing, or is one of ours. FOLDER holds
# ours. Run it as root in a throwaway container: it changes /usr/bin.
d=$(realpath "$1"); shift; bad=0; w=$(mktemp -d); chmod 755 "$w"
no() { bad=$((bad + 1)); echo "WRONG: $*"; }
for t in "$@"; do
  case $t in sed) call=(--version) ;; jq) call=(--seq .) ;; gzip) call=(--list) ;; tar) call=(--version) ;; esac
  V=BLOOD_$(echo "$t" | tr a-z A-Z)_ORIGINAL; o=$(command -v "$t"); cp "$o" "$w/real-$t"; want=$("$w/real-$t" "${call[@]}" < /dev/null 2>&1 | sed "s#$w/real-##g" 2> /dev/null || true)
  # every call must end by itself, soon, with 127 and one sentence that names the tool
  gone() { local out c; out=$(cd /; "${@:2}" < /dev/null 2>&1); c=$?; [ $c = 127 ] && [ "$(printf '%s\n' "$out" | wc -l)" = 1 ] || no "$t, $1: exit $c, $(printf %s "$out" | head -c 150)"; }
  found() { local out c; out=$(cd /; "${@:2}" < /dev/null 2>&1); c=$?; [ $c != 127 ] && [ $c != 124 ] && [ $c != 101 ] || no "$t, $1: exit $c, $(printf %s "$out" | head -c 150)"; }
  R="timeout 5"
  rm -f /usr/bin/$t /bin/$t; gone "no original" $R "$d/$t" "${call[@]}"
  cp "$d/$t" /usr/bin/$t; gone "in the original's place" $R $t "${call[@]}"; gone "two copies" $R "$d/$t" "${call[@]}"; gone "the wish is a copy" env $V=/usr/bin/$t $R "$d/$t" "${call[@]}"
  cp "$d/$t" /usr/local/bin/$t; gone "three copies" $R /usr/local/bin/$t "${call[@]}"; rm /usr/local/bin/$t
  ln -sf "$d/$t" /usr/bin/$t; gone "through a link" $R $t "${call[@]}"
  rm /usr/bin/$t; cp "$d/$t" /usr/bin/$t; chmod 111 /usr/bin/$t; gone "can't be read" setpriv --reuid 1000 --clear-groups $R /usr/bin/$t "${call[@]}"
  other=$([ $t = sed ] && echo jq || echo sed); cp "$d/$other" /usr/bin/$t; chmod 755 /usr/bin/$t; gone "another tool of ours there" $R "$d/$t" "${call[@]}"
  printf '#!/bin/sh\nexec %s "$@"\n' "$d/$t" > /usr/bin/$t; gone "a script that leads back" $R "$d/$t" "${call[@]}"
  printf '#!%s\n' "$d/$t" > /usr/bin/$t; gone "a script run by ours" $R "$d/$t" "${call[@]}"
  if [ $t = sed ]; then
    # without an original nothing comes out half: all of it, or one sentence
    printf 'abc\nd\303\251f\nx\n' > "$w/odd"; printf 'abc\ndef\n' > "$w/plain"; rm -f /usr/bin/sed
    gone "odd text in a file" $R "$d/sed" 's/\w/X/' "$w/odd"; gone "a pipe that may turn odd" bash -c "cat '$w/odd' | '$d/sed' 's/\w/X/'"
    [ "$(PATH=/usr/bin:/bin "$d/sed" 's/\w/X/' "$w/plain" | tr '\n' ,)" = "Xbc,Xef," ] || no "plain text without an original"
  fi
  cp "$w/real-$t" /usr/bin/$t; found "the original" $R "$d/$t" "${call[@]}"
  chmod 111 /usr/bin/$t; found "the original, only to be run" setpriv --reuid 1000 --clear-groups $R "$d/$t" "${call[@]}"
  printf '#!/bin/sh\n# %s is not used here\nexec %s "$@"\n' "$d/$t" "$w/real-$t" > /usr/bin/$t; chmod 755 /usr/bin/$t; found "a script around the original" $R "$d/$t" "${call[@]}"
  cp "$d/$t" /usr/bin/$t; found "the wish is the original" env $V="$w/real-$t" $R "$d/$t" "${call[@]}"
  rm /usr/bin/$t; cp "$w/real-$t" /usr/bin/$t
  # as little address space as the original gets along with
  case $t in sed) less=(s/1/2/) ;; jq) less=(-c .) ;; gzip) less=(-c) ;; tar) less=(-tf "$w/little.tar") ;; esac; tar -cf "$w/little.tar" -C / etc/hostname; echo '{"a":1}' | "$w/real-$t" "${less[@]}" > "$w/$t.want"
  echo '{"a":1}' > "$w/one"
  for mb in 4 5 6 7 8 9 10 12 16; do
    # where things land in memory changes from start to start, so several times each
    fine=0; for x in real new; do for _ in 1 2 3 4 5 6 7 8; do
      [ $x = real ] && p=$w/real-$t || p=$d/$t; (ulimit -c 0; ulimit -v $((mb * 1024)); exec "$p" "${less[@]}" < "$w/one" > "$w/$x.out" 2> /dev/null) && cmp -s "$w/$x.out" "$w/$t.want" 2> /dev/null && fine=$((fine + 1))
    done 2> /dev/null; [ $x = real ] && { theirs=$fine; fine=0; }; done
    [ $theirs -lt 8 ] || [ $fine = 8 ] || no "$t with $mb MB of address space: right $fine times of 8, the original always"
  done
done
echo "alone: $# tools, wrong $bad"; rm -rf "$w"; exit $((bad > 0))
