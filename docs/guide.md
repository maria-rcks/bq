# bq in detail

## Build

You need Linux on x86-64 with a processor that has AVX2, [Blood](https://blood-lang.org) 0.0.28, clang 16 or newer, lld, and musl's static library (`musl-tools` on Debian and Ubuntu).

```sh
./build          # makes out/jq
test/run.sh      # compares it with /usr/bin/jq, which should be jq 1.7.1
```

`BLOOD_TOOLS_OFF` and `BLOOD_JQ_ORIGINAL`, with which earlier versions went to another jq, do nothing any more.

## How it works

There are two ways through the program, and both give the same answers.

**The engine** (`engine/`) has all of jq: its grammar, compiler, functions, options, modules, dates and regular expressions. It follows jq's own design step by step, down to the parser's tables, because the order in which things are worked out shows in which error comes first, and because jq tells in places whether two values are the same piece of memory.

**The fast paths** (`jq/`) are there for what most calls do: paths, `select`, `map`, objects and arrays, grouping and sorting, strings and simple patterns, on one file or standard input. They read less than a full parser has to and use several cores. `jq/sure.blood` and `jq/cover.blood` say which calls they take. That is decided before any input is read, so nothing gets lost on the way to the engine; pipes given to `--slurpfile` and `--rawfile` aren't opened until then.

## What still differs from jq

- `cbrt`, `log10`, `gamma`, `lgamma`, `lgamma_r`, `tgamma`, `sinh`, `cosh`, `tanh`, `erf`, `erfc`, `j0`, `j1`, `y0`, `y1`, `jn` and `yn` come from the C library that bq is linked with, and can differ from glibc's in the last digit. The other functions differ in fewer than 4 of 1,000 results, also by one digit.
- Where jq stops with a failed assertion, as in `-1 | strftime(1)`, bq gives an error message or an answer.
- `--run-tests` isn't there, and `--debug-trace` prints no trace. `--debug-dump-disasm` works.
- Regular expressions that try more than ten million ways end with jq's error, but not at exactly the same count. Some that jq gives up on get an answer, because bq sees earlier that something is missing in the text.
- Messages and dates are in English, whatever the locale.
- `--build-configuration` and `$JQ_BUILD_CONFIGURATION` say what Debian's jq says, for scripts that look there.

## Tests

`test/run.sh` compares both programs, with jq 1.7.1 in `/usr/bin/jq`: random and broken filters, options, patterns, dates and data, operators in every order, large files, objects with many keys, time zones, endless filters, pipes that are closed early, and what is left on standard input for the next program. `test/alone.sh` puts a trap in the place of every other jq and shows that nothing starts it.

`test/jq_tests.sh` fetches jq's own test files and runs them through the command line. All programs in them give the same output, messages and exit codes as in Debian's jq.
