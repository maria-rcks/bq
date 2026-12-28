# bq in detail

## Build

You need Linux on x86-64 with a processor that has AVX2, [Blood](https://blood-lang.org) 0.0.22, clang 16 or newer, lld, and musl's static library (`musl-tools` on Debian and Ubuntu).

```sh
./build          # makes out/jq
test/run.sh      # compares it with /usr/bin/jq, which should be jq 1.7.1
```

For the default build, keep the original installed, and at version 1.7.1: other versions give other answers in places. bq looks for it in `/usr/bin` and a few other usual folders, or at the absolute path in `BLOOD_JQ_ORIGINAL`. With `BLOOD_TOOLS_OFF=1` every call goes to the original.

## What it does itself

bq checks the options and filter before consuming standard input. It can read regular files during these checks. If bq cannot handle the call, it runs the original with the same arguments.

bq answers filters that are written plainly and use only what has been compared closely with jq: paths, pipes, `select`, `map`, `if`, `//`, objects and arrays, string formats, assignments to plain paths, `test`, `sub`, `gsub` and `scan` with simple patterns, and some 70 functions, with `-r`, `-j`, `-c`, `-n`, `-e`, `-a`, `-S`, `-M`, `--tab`, `--indent`, `--arg`, `--argjson`, `--slurpfile` and `--rawfile`. `jq/sure.blood` has the rules.

With `-n`, one `--rawfile` or `--slurpfile` binding and no input files, bq can read a pipe itself for the filters `$x` and `$x | length`, where `x` is the name of the binding. It checks the filter before opening the pipe and reads the whole binding before printing any values. This works with Bash's `<(...)`, named pipes and piped `/dev/stdin`.

With `--slurpfile`, bq also handles `$x[]` and literal integer indexes from −536,870,911 to 536,870,911, with or without a trailing `?`. `$x[1]` selects the second value and `$x[-2]` the second to last. A missing value gives `null` even with `?`.

Use `$x[] | length` for the length of each row or `$x[0] | length` for the first row. Strings count Unicode code points, arrays count elements and objects count keys. Numbers give their absolute value. A null or missing row gives `0`. A boolean stops the filter with exit status 5 and keeps earlier results, even with `$x[]? | length`. With `-e`, iterating an empty file exits 4.

You can also use `length` after one or two literal field lookups, as in `$x[].id | length`, `$x[0]["a-b"] | length` or `$x[].user.id | length`. A missing or null field gives `0`. In `$x[].user?.id? | length`, each `?` skips rows where its field lookup would fail. A boolean `id` still causes a length error.

For array rows, `$x[][0] | length` measures the first item in each row and `$x[0][-1] | length` measures the last item in the first row. Missing or null items give `0`. Use `$x[][0]? | length` to skip rows that are neither arrays nor null.

To measure a field on an array item, use `$x[][0].id | length` or `$x[0][-1].id | length`. In `$x[0][-1]?.id? | length`, the first `?` skips an invalid index lookup and the second skips an invalid field lookup. A missing `id` gives `0`, while a boolean `id` causes a length error.

For an array in a field, use `$x[].files[0] | length` or `$x[0].files[-1] | length`. In `$x[].files?[0]? | length`, the first `?` skips rows where the field lookup fails and the second skips values that cannot be indexed by number. A missing field or an empty array still gives `0`.

An index or iteration can be followed by up to three literal fields, as in `$x[0].user.id` or `$x[].pull_request.head.sha`. A missing row, a null row or a missing field gives `null`. Each `?` applies only to its own step. For example, `$x[].user?.id` skips a numeric row but still reports a type error if `user` is a number. Use `$x[].user?.id?` to skip both. With `-e`, no output gives exit status 4 and a final result of `false` or `null` gives status 1.

If a row or one of its fields holds an array, you can follow it with one literal integer index in the same range. For array rows, `$x[][0]` selects the first item from each row and `$x[0][-1]` the last item from the first row. For arrays inside objects, use `$x[].files[0]` or `$x[0].files[-1]`. An empty array or a null row gives `null`. Use `$x[][0]?` to skip rows that are neither arrays nor null.

For array rows, one literal field or another bounded integer index can follow the item index. `$x[][0].id` reads the first item's ID from each row. `$x[0][-1].name` reads the last item's name from the first row.

For nested arrays, `$x[][0][-1]` reads the last element of each row's first array. `$x[0][0][1]` reads the second element of the first row's first array. In `$x[][0]?[-1]?`, each `?` suppresses type errors at its own index. Null rows and null items still produce `null`.

Use `$x[0][0][-1] | length` to measure the last element of the first row's first array. A missing or null element gives `0`. In `$x[][0]?[-1]? | length`, the optional indexes skip invalid lookups, but a boolean element still causes a length error.

To read a simple field from each row, use `$x[].id` or `$x[]?.id`. Null rows and missing fields produce `null`. On a string, number, boolean or array, bq keeps the earlier results, reports a type error and exits 5. A JSON parse error, even in the last row, prevents bq from printing any results.

Use `$x[].id?` or `$x[]?.id?` to skip rows that would cause a type error. With `-e`, the last value printed determines the exit status, even if later rows are skipped.

For keys with punctuation or spaces, use a quoted lookup such as `$x[0]["a-b"]` or `$x[-1]["first name"]?`. Both `$x[]["a-b"]` and `$x[]?["a-b"]` stop at the first type error and keep earlier results. Use `$x[]["a-b"]?` to skip those errors. With a pipe, bq leaves keys containing backslash escapes, computed keys and paths with more than three fields to jq. Paths with an array index after the row selector or a final `length` allow at most two lookups after the selector.

End JSON values with a newline when piping them to `--slurpfile`. jq 1.7.1 can omit a final number, boolean or null that ends exactly at a 4,096-byte block boundary. bq follows that behavior for pipes.

These always go to the original:

- other filters with pipe bindings, calls that combine a pipe with another binding or input file, and bindings that read from devices. If jq is missing, bq leaves the pipe unread, reports the error and exits 127.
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

## Standalone

Run `./build --standalone` for `out/standalone/jq`. This build never invokes the original jq. It ignores `BLOOD_TOOLS_OFF` and `BLOOD_JQ_ORIGINAL`.

The Blood parser and evaluator run directly. For example, try `out/standalone/jq -n '[1,[2]] | [..] | length'`. It counts the root, both numbers and the nested array. A top-level array can be counted element by element. A single large element or object can still need a large buffer.

The standalone build skips the compatibility checks for user startup files and uses its own diagnostics. Some valid filters, including user definitions such as `def inc: .+1; 1|inc`, can fail to compile. Check filters, errors and exit codes before substituting it for jq.
