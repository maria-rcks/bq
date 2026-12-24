<picture>
  <source media="(prefers-color-scheme: dark)" srcset="logo/wordmark-dark.svg">
  <img src="logo/wordmark-light.svg" alt="bq" height="56">
</picture>

`jq` for Linux, written in [Blood](https://blood-lang.org). Most of it began as `bjq` by [Anomaly](https://github.com/anomalyco/blood), the makers of Blood. It follows jq 1.7.1 in Debian's build: the same output, messages and exit codes, only sooner. What it isn't sure of, it leaves to the original.

## How much faster

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/numbers-dark.svg">
  <img src="docs/numbers-light.svg" alt="Read one field of a small file: bq 1.1 ms, jql 1.8 ms, jj 3.0 ms, jq 1.8 3.1 ms, jaq 3.8 ms, jq 1.7 4.0 ms, gojq 5.5 ms, xq 5.6 ms, yq 9.9 ms. Read a field of each line, 100 MB: bq 102 ms, jsift 112 ms, jql 836 ms, jaq 1.8 s, jq 1.7 1.8 s, jq 1.8 1.8 s, xq 1.9 s, gojq 8.0 s. Pick objects from 100 MB: bq 217 ms, jq 1.7 3.4 s, jaq 3.6 s, jq 1.8 3.7 s, gojq 4.8 s. Group and count, 100 MB: bq 146 ms, jaq 4.7 s, gojq 5.9 s, jq 1.7 8.9 s, jq 1.8 9.2 s, xq 11 s. Print one object of 100 MB: bq 345 ms, jj 515 ms, jaq 3.9 s, jq 1.7 5.5 s, jq 1.8 6.4 s. Count the items of 100 MB: rq 99 ms, bq 121 ms, jj 253 ms, jaq 2.2 s, jq 1.7 3.5 s, jq 1.8 4.0 s, gojq 4.0 s, xq 4.3 s." width="760">
</picture>

Fastest in 42 of 55 tests, tied in 4, behind in 9. Behind are counting the keys of one huge object and the items of a large array, where rq is ahead, reading one field from 1 GB of lines (jsift) and printing 100 MB nested 120 levels deep (jj). All files were in memory, not on a disk.

[All tests](docs/numbers.md)

## Build

You need Linux on x86-64 with a processor that has AVX2, [Blood](https://blood-lang.org) 0.0.22, clang 16 or newer, lld, and musl's static library (`musl-tools` on Debian and Ubuntu).

```sh
./build          # makes out/jq
test/run.sh      # compares it with /usr/bin/jq, which should be jq 1.7.1
```

Keep the original installed, and at version 1.7.1: other versions give other answers in places. bq looks for it in `/usr/bin` and a few other usual folders, or at the absolute path in `BLOOD_JQ_ORIGINAL`. With `BLOOD_TOOLS_OFF=1` every call goes to the original.

## What it does itself

Before it reads any input, bq decides whether it covers a call. If not, the process becomes the original, with the same arguments. It answers filters that are written plainly and use only what has been compared closely with jq: paths, pipes, `select`, `map`, `if`, `//`, objects and arrays, string formats, assignments to plain paths, `test`, `sub`, `gsub` and `scan` with simple patterns, and some 70 functions, with `-r`, `-j`, `-c`, `-n`, `-e`, `-a`, `-S`, `-M`, `--tab`, `--indent`, `--arg`, `--argjson`, `--slurpfile` and `--rawfile`. `jq/sure.blood` has the rules.

These always go to the original:

- several input files, a file that can't be read, and a terminal as output
- a filter or command line with a mistake in it, so that the message is jq's own
- `def`, `reduce`, `foreach`, `try`, `label`, `?//`, comments, dates, `input`, `halt`, and any function that isn't in the list
- operators and arguments that get several values at once, where jq's order decides which error is seen
- comparing two arrays or objects that could both come from the same place in the input
- sorting, grouping, `unique`, `min`, `max` and comparing two values from the input, when there is a `nan`, `Infinity` or a number beyond a double in it
- patterns with the flag `i`, when the input, the filter or a variable has one of eleven letters such as `ß` that jq matches with ASCII ones
- both of these, when the input is a pipe that holds more than about 60 KB or isn't complete within a moment, because bq has to see all of it first
- patterns with `\w`, `\d` or `$`, with more than one `*` or `+`, or with a choice in a repeated group
- every other option, `-s` and `-R` among them, and every call when there is a `~/.jq`
- everything on macOS

## Tests

`test/run.sh` compares both programs on every pair and triple of operators without brackets, on random and on broken filters and data, on large files of JSON lines, on objects with many keys, on dates in every time zone, on endless filters, and on readers that leave early. `test/jq_letters.py` tries every character of Unicode with the flag `i`. `test/alone.sh` checks what happens without an original; it changes `/usr/bin`, so run it only in a throwaway container.

jq's own test files, run through the command line: bq passes the same 723 of 738 as Debian's jq. The others need things the command line can't do, or test what Debian's build changes. `test/jq_tests.sh` fetches them and runs them.

## License

[MIT](LICENSE). [ORIGINS.md](ORIGINS.md) says what was read to write it, and [THIRD-PARTY.md](THIRD-PARTY.md) what is in here from others.
