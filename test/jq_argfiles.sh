#!/bin/bash
# Compare file bindings, including jq's name in diagnostics and its exit status.
set -eu
old=$1 new=$2
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
export HOME=$d BLOOD_JQ_ORIGINAL=$old
unset BLOOD_TOOLS_OFF
printf '1 2\n' > "$d/data"
mkfifo "$d/fifo"
ln -s fifo "$d/link"
ln -s data "$d/file"

run() { timeout 5 bash -c 'exec -a jq "$@"' _ "$bin" -cn "$@"; }
# Make fresh pipes for each program. A second open of the FIFO would wait forever.
call() {
    case "$1" in
        slurp) run --slurpfile x <(cat "$d/data") '$x' ;;
        raw) run --rawfile x <(printf 'a\0b\n') '$x' ;;
        both) run --slurpfile x <(cat "$d/data") --rawfile y <(printf 'a\0b\n') 'def f: [$x,$y]; f' ;;
        bad) run --slurpfile x <(printf '1 {') '$x' ;;
        stdin) printf '%131072s' a | run --rawfile x /dev/stdin 'def f: $x; f | length' ;;
        fifo)
            timeout 5 bash -c 'cat "$1" > "$2"' _ "$d/data" "$d/fifo" &
            run --slurpfile x "$d/link" 'def f: $x; f' ;;
        regular) BLOOD_JQ_ORIGINAL=$d/missing run --slurpfile x "$d/data" --rawfile y "$d/file" '[$x,$y]' ;;
        ignored) BLOOD_JQ_ORIGINAL=$d/missing run --arg x kept --rawfile x "$d/fifo" '$x' ;;
    esac
}
for name in slurp raw both bad stdin fifo regular ignored; do
    bin=$old want=0
    call "$name" > "$d/want" 2> "$d/error" || want=$?
    bin=$new got=0
    call "$name" > "$d/out" 2> "$d/err" || got=$?
    if [ "$name" = bad ]; then [ "$want" = 2 ]; else [ "$want" = 0 ]; fi
    if [ "$got" != "$want" ] || ! cmp "$d/want" "$d/out" || ! cmp "$d/error" "$d/err"; then
        echo "$name: expected exit $want, got $got" >&2
        cat "$d/err" >&2
        exit 1
    fi
done

# A failed hand-off must leave every byte available to the caller.
for opt in --rawfile --slurpfile; do
    exec 3< <(cat "$d/data")
    got=0
    BLOOD_JQ_ORIGINAL=$d/missing run "$opt" x /dev/fd/3 'def f: $x; f' > "$d/out" 2> "$d/err" || got=$?
    [ "$got" = 127 ] && [ ! -s "$d/out" ] && grep -Fq "$d/missing" "$d/err" || exit 1
    cmp "$d/data" - <&3
    exec 3<&-
done
