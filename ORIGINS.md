# Where bq comes from

bq was written by an AI model, called "the author" here. This page lists the projects whose source the author opened while writing it. Tests count as source.

## In this repository

**Blood's `bjq`** (Anomaly, MIT), at commit d5715270f6fe of [anomalyco/blood](https://github.com/anomalyco/blood). All of `jq/` started there. It follows jq 1.8; the changes here make it follow 1.7.1 and hand calls over. Written new were `jq/cover.blood`, `original/`, `build`, `mem.c`, `alloc.c`, `start.c`, and everything in `test/`. The error messages in `original/words.blood` are what Debian's C library answers when it is asked for each number.

**Blood's `regex` package and standard library** (Anomaly, MIT). Read to use them. The build fetches `regex`.

**musl** (MIT). Its static library is linked into the program. `mem.c` and `alloc.c`, which take the place of its copying and its `malloc`, were written here after watching what the finished program does. This part of the record wasn't searched for opened files of musl's; its license would allow that.

The way it is built, with musl and as one piece, comes from bcore, a sister project under MIT, whose build script was read. The search for the original in `start.c` was taken in parts from bproc's `build/start.c`, another one, also under MIT.

## Read, but not in this repository

**jq 1.7.1** (MIT). Its source package was downloaded and built, to run its tests.

- In `src/` the author searched the C files for messages and their length limits, and opened parts of `builtin.c` and `jv_print.c`. Comments that came with `bjq` cite `execute.c` and `jv_unicode.c`, so its authors read those.
- For pipe bindings, the author read `src/jv_file.c` and the UTF-8 boundary handling in `src/jv_unicode.c`.
- The author wrote a program that reads jq's test files `jq.test`, `man.test`, `manonig.test`, `onig.test`, `base64.test` and `optional.test`, and looked at the cases that failed.

**jq 1.8.1** (MIT). Built, and its tests run, for comparison.

**mawk 1.3.4** (GPL-2.0). The first 60 lines of `hash.c` and the `#define` lines of `array.c` were read for an awk that was then given up. Nothing here does that job.

**The other programs in [docs/numbers.md](docs/numbers.md)** were only run, for the numbers.

**glibc** (LGPL-2.1-or-later). No file was opened by the author as far as the record shows. Two pieces of `bjq` said in their comments that they follow glibc's code: the parser for `strptime`, and the cube root. Both were taken out, and those calls go to the original. Other comments that name glibc describe what it prints.

**GNU sed 4.9 and GNU diffutils 3.10** (GPL-3.0-or-later). The author read output and scripts of GNU sed's tests before starting on bq, for another tool, and two functions of diffutils' `src/analyze.c` after most of bq was written. Neither has anything to do with JSON, and nothing here does their job.

The rest was learned by running jq and comparing. The record of the work was searched for the parts where bq was written, up to the last third, not from end to end.

## What follows for the license

What was read for the parts written here is under MIT, so bq is too.
