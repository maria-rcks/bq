# All the numbers

Fastest in 22 of 55 tests, tied in 23, behind in 10. That counts both tables below, always against the best of all the others. bq takes the least memory of all in 28 of 55 tests.

Each cell is the median time and the peak memory. The best time of a test is bold.

| Input | Call | bq | jq 1.7.1 | bjq 0.0.22 | jq 1.8.2 | jaq 3.2.0 | gojq 0.12.21 | xq 0.5.0 | yq 4.55.1 | jj 1.9.2 | jql 9.0.6 | dasel 3.12.1 | rq 0.10.1 | jsift 3.1.0 | Against the best other |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| small | `-n 1` | **0.51 ms**, 2.7 MB | 1.96 ms, 3.7 MB | 0.69 ms, 4.5 MB | 1.46 ms, 2.4 MB | 1.67 ms, 10 MB | 1.70 ms, 6.3 MB | 2.75 ms, 8.7 MB | – | – | – | – | – | – | 1.4x faster |
| small | `-r .name` | **0.55 ms**, 3.2 MB | 2.04 ms, 3.7 MB | 0.75 ms, 4.4 MB | 1.54 ms, 2.4 MB | 1.74 ms, 11 MB | 1.93 ms, 6.3 MB | 2.89 ms, 8.7 MB | 3.75 ms, 16 MB | 1.02 ms, 2.1 MB | 0.72 ms, 5.3 MB | other answer | other answer | – | 1.3x faster |
| small | `.list[]\|select(.state=="open")\|.id` | **0.57 ms**, 3.2 MB | 2.00 ms, 3.7 MB | 0.74 ms, 4.4 MB | 1.51 ms, 2.4 MB | 1.71 ms, 10 MB | 1.84 ms, 6.2 MB | 2.83 ms, 8.7 MB | 3.68 ms, 16 MB | – | – | – | – | – | 1.3x faster |
| small | `.list\|map({id,t:.title})` | **0.52 ms**, 3.5 MB | 1.80 ms, 3.5 MB | 0.65 ms, 4.8 MB | 1.34 ms, 2.4 MB | 1.52 ms, 10 MB | 1.62 ms, 6.5 MB | other answer | 3.59 ms, 16 MB | – | – | – | – | – | 1.2x faster |
| small | `select(.title\|test("1"))` | **0.75 ms**, 3.9 MB | 2.15 ms, 3.8 MB | 0.89 ms, 5.3 MB | 1.63 ms, 2.6 MB | 1.80 ms, 11 MB | 1.99 ms, 6.6 MB | 2.99 ms, 8.7 MB | – | – | – | – | – | – | 1.2x faster |
| small | `--arg v 3`, `select` | **0.67 ms**, 3.6 MB | 2.27 ms, 3.7 MB | 0.84 ms, 4.8 MB | 1.72 ms, 2.4 MB | 1.90 ms, 11 MB | 2.03 ms, 6.3 MB | other answer | – | – | – | – | – | – | 1.3x faster |
| small | `.` | **0.56 ms**, 3.1 MB | 2.13 ms, 3.7 MB | 0.78 ms, 4.2 MB | 1.56 ms, 2.4 MB | 1.85 ms, 10 MB | other answer | other answer | 3.99 ms, 16 MB | 1.05 ms, 2.2 MB | other answer | other answer | – | – | 1.4x faster |
| 1 MB | `-r .name`, one object a line | **2.78 ms**, 4.1 MB | 17 ms, 3.7 MB | 3.52 ms, 5.6 MB | 16 ms, 2.5 MB | 18 ms, 12 MB | 51 ms, 12 MB | 20 ms, 8.7 MB | other answer | other answer | 9.87 ms, 5.3 MB | – | – | 3.87 ms, 2.0 MB | 1.3x faster |
| 1 MB | `length`, one array | **2.77 ms**, 4.0 MB | 24 ms, 16 MB | 3.08 ms, 5.4 MB | 27 ms, 15 MB | 19 ms, 28 MB | 40 ms, 16 MB | 35 ms, 21 MB | 85 ms, 76 MB | 4.91 ms, 8.3 MB | – | other answer | 2.99 ms, 4.6 MB | – | level |
| 1 MB | `.`, one array | **4.62 ms**, 4.4 MB | 40 ms, 17 MB | 4.71 ms, 5.7 MB | 50 ms, 16 MB | 29 ms, 27 MB | other answer | other answer | other answer | other answer | other answer | other answer | – | – | level |
| 1 MB | `.[]\|select(...)\|{id,name}` | **3.43 ms**, 4.3 MB | 33 ms, 16 MB | 3.60 ms, 5.5 MB | 30 ms, 15 MB | 25 ms, 28 MB | 41 ms, 17 MB | other answer | – | – | – | – | – | – | level |
| 1 MB | `group_by(.kind)\|map({k,n})` | **3.41 ms**, 4.0 MB | 47 ms, 17 MB | 3.42 ms, 4.9 MB | 47 ms, 16 MB | 26 ms, 34 MB | 50 ms, 19 MB | 68 ms, 23 MB | – | – | – | – | – | – | level |
| 1 MB | `-c select(.n.x>0)`, one object a line | 3.76 ms, 3.4 MB | 26 ms, 3.7 MB | 7.25 ms, 5.0 MB | 32 ms, 2.5 MB | 30 ms, 10 MB | other answer | other answer | other answer | – | – | – | – | **3.57 ms**, 3.3 MB | level |
| 1 MB | `-c .`, 120 levels deep | **3.67 ms**, 4.2 MB | 95 ms, 89 MB | 4.03 ms, 5.4 MB | 80 ms, 88 MB | 85 ms, 69 MB | 135 ms, 60 MB | 79 ms, 58 MB | 5.2 s, 448 MB | 7.14 ms, 8.3 MB | – | – | – | – | level |
| 1 MB | `keys\|length`, one huge object | 2.66 ms, 4.9 MB | 26 ms, 12 MB | 4.74 ms, 8.7 MB | 31 ms, 12 MB | 17 ms, 26 MB | 36 ms, 15 MB | 27 ms, 18 MB | 63 ms, 69 MB | 7.12 ms, 7.9 MB | – | – | **2.30 ms**, 4.2 MB | – | 1.2x slower, rq 0.10.1 |
| 1 MB | `.`, one huge object | **3.66 ms**, 5.2 MB | 30 ms, 12 MB | 5.66 ms, 8.4 MB | 33 ms, 12 MB | 15 ms, 22 MB | other answer | other answer | 78 ms, 64 MB | 5.86 ms, 9.2 MB | other answer | – | – | – | 1.5x faster |
| 1 MB | `[..]\|length` | **17 ms**, 19 MB | 46 ms, 19 MB | 38 ms, 31 MB | 44 ms, 20 MB | 31 ms, 32 MB | 85 ms, 30 MB | other answer | – | – | – | – | other answer | – | 1.9x faster |
| 100 MB | `-r .name`, one object a line | **36 ms**, 5.5 MB | 1.3 s, 3.7 MB | 131 ms, 4.7 MB | 1.4 s, 2.4 MB | 1.5 s, 106 MB | 4.1 s, 13 MB | 1.5 s, 8.7 MB | – | other answer | 742 ms, 5.3 MB | – | – | 46 ms, 12 MB | 1.3x faster |
| 100 MB | `length`, one array | 110 ms, 3.1 MB | 2.3 s, 1.3 GB | 111 ms, 4.6 MB | 2.8 s, 1.3 GB | 3.3 s, 1.5 GB | 2.8 s, 908 MB | 3.2 s, 1.3 GB | – | 207 ms, 259 MB | – | other answer | **80 ms**, 99 MB | – | 1.4x slower, rq 0.10.1 |
| 100 MB | `.`, one array | 298 ms, 99 MB | 3.3 s, 1.4 GB | **296 ms**, 100 MB | 3.6 s, 1.4 GB | 3.5 s, 1.5 GB | other answer | other answer | – | other answer | other answer | other answer | – | – | level |
| 100 MB | `.[]\|select(...)\|{id,name}` | 186 ms, 103 MB | 2.4 s, 1.3 GB | **177 ms**, 103 MB | 2.6 s, 1.3 GB | 3.2 s, 1.5 GB | 3.1 s, 1.0 GB | 4.4 s, 1.3 GB | – | – | – | – | – | – | level |
| 100 MB | `group_by(.kind)\|map({k,n})` | 131 ms, 4.0 MB | 5.4 s, 1.4 GB | **118 ms**, 4.8 MB | 5.5 s, 1.4 GB | 3.2 s, 1.7 GB | 3.6 s, 1.2 GB | other answer | – | – | – | – | – | – | 1.1x slower, bjq 0.0.22 |
| 100 MB | `-c select(.n.x>0)`, one object a line | 210 ms, 3.4 MB | 2.2 s, 3.7 MB | 413 ms, 4.9 MB | 2.2 s, 2.4 MB | 2.5 s, 10 MB | other answer | other answer | – | – | – | – | – | **45 ms**, 5.8 MB | 4.7x slower, jsift 3.1.0 |
| 100 MB | `-c .`, 120 levels deep | **224 ms**, 99 MB | 13.0 s, 8.6 GB | 232 ms, 100 MB | 10.3 s, 8.6 GB | 8.7 s, 5.7 GB | 11.6 s, 5.3 GB | 7.0 s, 5.0 GB | – | 237 ms, 428 MB | – | – | – | – | level |
| 100 MB | `keys\|length`, one huge object | 159 ms, 163 MB | 6.3 s, 1.0 GB | 1.8 s, 431 MB | 6.6 s, 1.0 GB | 5.0 s, 815 MB | 5.2 s, 842 MB | 9.3 s, 1.0 GB | – | 979 ms, 314 MB | – | – | **46 ms**, 93 MB | – | 3.4x slower, rq 0.10.1 |
| 100 MB | `.`, one huge object | **246 ms**, 163 MB | 3.9 s, 1.0 GB | 1.9 s, 431 MB | 4.1 s, 1.1 GB | 2.6 s, 713 MB | other answer | other answer | – | 405 ms, 410 MB | other answer | – | – | – | 1.6x faster |
| 100 MB | `[..]\|length` | **1.7 s**, 1.5 GB | 4.9 s, 1.6 GB | other answer | 5.4 s, 1.7 GB | 5.5 s, 2.0 GB | 6.2 s, 2.2 GB | other answer | – | – | – | – | other answer | – | 3.0x faster |
| 1 GB | `-r .name`, one object a line | 317 ms, 5.3 MB | 13.8 s, 3.6 MB | 1.3 s, 4.6 MB | 13.6 s, 2.4 MB | 14.2 s, 962 MB | 39.6 s, 13 MB | 15.3 s, 8.5 MB | – | other answer | 7.5 s, 5.2 MB | – | – | **294 ms**, 12 MB | level |

## A second set

Other sizes, words and line lengths. It is never looked at while making bq faster, so it shows whether the gains hold elsewhere.

| Input | Call | bq | jq 1.7.1 | bjq 0.0.22 | jq 1.8.2 | jaq 3.2.0 | gojq 0.12.21 | xq 0.5.0 | yq 4.55.1 | jj 1.9.2 | jql 9.0.6 | dasel 3.12.1 | rq 0.10.1 | jsift 3.1.0 | Against the best other |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| small | `-n 1` | 1.01 ms, 2.7 MB | 1.93 ms, 3.7 MB | **0.71 ms**, 4.4 MB | 1.74 ms, 2.4 MB | 2.01 ms, 10 MB | 2.45 ms, 6.5 MB | 2.96 ms, 8.7 MB | – | – | – | – | – | – | level |
| small | `-r .name` | **0.67 ms**, 3.2 MB | 2.00 ms, 3.7 MB | 0.75 ms, 4.5 MB | 1.57 ms, 2.4 MB | 1.78 ms, 11 MB | 2.10 ms, 6.3 MB | 2.79 ms, 8.7 MB | 3.80 ms, 16 MB | 1.04 ms, 1.9 MB | 0.69 ms, 5.3 MB | other answer | other answer | – | level |
| small | `.list[]\|select(.state=="open")\|.id` | **0.62 ms**, 3.2 MB | 2.10 ms, 3.7 MB | 0.72 ms, 4.5 MB | 1.56 ms, 2.4 MB | 1.76 ms, 10 MB | 1.87 ms, 6.3 MB | 2.85 ms, 8.6 MB | 3.78 ms, 16 MB | – | – | – | – | – | level |
| small | `.list\|map({id,t:.title})` | **0.67 ms**, 3.5 MB | 2.13 ms, 3.7 MB | 0.78 ms, 4.8 MB | 1.65 ms, 2.5 MB | 1.82 ms, 10 MB | 2.01 ms, 6.3 MB | other answer | 4.35 ms, 16 MB | – | – | – | – | – | level |
| small | `select(.title\|test("1"))` | **0.72 ms**, 3.9 MB | 2.07 ms, 3.9 MB | 0.83 ms, 5.3 MB | 1.60 ms, 2.6 MB | 1.78 ms, 11 MB | 1.91 ms, 6.5 MB | 2.83 ms, 8.7 MB | – | – | – | – | – | – | 1.1x faster |
| small | `--arg v 3`, `select` | **0.58 ms**, 3.6 MB | 1.98 ms, 3.7 MB | 0.72 ms, 4.8 MB | 1.52 ms, 2.4 MB | 1.72 ms, 11 MB | 1.80 ms, 6.3 MB | other answer | – | – | – | – | – | – | 1.2x faster |
| small | `.` | **0.46 ms**, 3.1 MB | 1.78 ms, 3.6 MB | 0.60 ms, 4.3 MB | 1.33 ms, 2.4 MB | 1.51 ms, 10 MB | other answer | other answer | 3.26 ms, 16 MB | 0.84 ms, 2.2 MB | other answer | other answer | – | – | 1.3x faster |
| 2.6 MB | `-r .name`, one object a line | **4.39 ms**, 5.4 MB | 34 ms, 3.7 MB | 5.62 ms, 7.0 MB | 33 ms, 2.4 MB | 35 ms, 13 MB | 89 ms, 12 MB | 39 ms, 8.7 MB | other answer | other answer | 18 ms, 5.3 MB | – | – | other answer | level |
| 2.6 MB | `length`, one array | 5.31 ms, 5.5 MB | 59 ms, 33 MB | 5.69 ms, 6.9 MB | 68 ms, 32 MB | 41 ms, 49 MB | 80 ms, 29 MB | 84 ms, 38 MB | 219 ms, 153 MB | 11 ms, 14 MB | – | other answer | **3.68 ms**, 6.1 MB | – | 1.4x slower, rq 0.10.1 |
| 2.6 MB | `.`, one array | **8.85 ms**, 5.9 MB | 91 ms, 35 MB | 10 ms, 7.2 MB | 85 ms, 34 MB | 91 ms, 49 MB | other answer | other answer | other answer | other answer | other answer | other answer | – | – | level |
| 2.6 MB | `.[]\|select(...)\|{id,name}` | **6.80 ms**, 6.2 MB | 59 ms, 33 MB | 6.82 ms, 7.1 MB | 72 ms, 32 MB | 55 ms, 49 MB | 95 ms, 32 MB | other answer | – | – | – | – | – | – | level |
| 2.6 MB | `group_by(.kind)\|map({k,n})` | 5.75 ms, 4.0 MB | 88 ms, 35 MB | **5.13 ms**, 4.9 MB | 94 ms, 34 MB | 54 ms, 56 MB | 95 ms, 35 MB | other answer | – | – | – | – | – | – | 1.1x slower, bjq 0.0.22 |
| 2.6 MB | `-c select(.n.x>0)`, one object a line | **15 ms**, 3.6 MB | 52 ms, 3.7 MB | 15 ms, 4.9 MB | 50 ms, 2.4 MB | 62 ms, 10 MB | other answer | other answer | other answer | – | – | – | – | other answer | level |
| 2.6 MB | `-c .`, 120 levels deep | **6.96 ms**, 5.7 MB | 219 ms, 226 MB | 8.08 ms, 7.0 MB | 198 ms, 225 MB | 296 ms, 159 MB | 295 ms, 143 MB | 198 ms, 137 MB | 12.8 s, 1.1 GB | 17 ms, 17 MB | – | – | – | – | 1.2x faster |
| 2.6 MB | `keys\|length`, one huge object | 5.11 ms, 7.5 MB | 72 ms, 25 MB | 9.25 ms, 13 MB | 68 ms, 26 MB | 41 ms, 35 MB | 87 ms, 33 MB | 81 ms, 35 MB | 134 ms, 149 MB | 16 ms, 15 MB | – | – | **3.28 ms**, 5.7 MB | – | 1.6x slower, rq 0.10.1 |
| 2.6 MB | `.`, one huge object | **7.28 ms**, 7.7 MB | 67 ms, 25 MB | 11 ms, 14 MB | 68 ms, 26 MB | 34 ms, 31 MB | other answer | other answer | 165 ms, 142 MB | 10 ms, 17 MB | other answer | – | – | – | 1.4x faster |
| 2.6 MB | `[..]\|length` | **37 ms**, 40 MB | 101 ms, 39 MB | 89 ms, 66 MB | 112 ms, 43 MB | 64 ms, 59 MB | 159 ms, 60 MB | other answer | – | – | – | – | other answer | – | 1.7x faster |
| 61 MB | `-r .name`, one object a line | **20 ms**, 5.4 MB | 700 ms, 3.6 MB | 81 ms, 4.7 MB | 702 ms, 2.4 MB | 740 ms, 69 MB | 1.8 s, 13 MB | 796 ms, 8.6 MB | – | other answer | 372 ms, 5.3 MB | – | – | other answer | 4.0x faster |
| 61 MB | `length`, one array | 66 ms, 3.1 MB | 1.1 s, 709 MB | 67 ms, 4.6 MB | 1.4 s, 715 MB | 961 ms, 853 MB | 1.3 s, 496 MB | 1.6 s, 709 MB | – | 94 ms, 166 MB | – | other answer | **42 ms**, 62 MB | – | 1.6x slower, rq 0.10.1 |
| 61 MB | `.`, one array | 170 ms, 62 MB | 1.7 s, 748 MB | **168 ms**, 63 MB | 1.9 s, 753 MB | 1.7 s, 853 MB | other answer | other answer | – | other answer | other answer | other answer | – | – | level |
| 61 MB | `.[]\|select(...)\|{id,name}` | **102 ms**, 64 MB | 1.2 s, 711 MB | 103 ms, 64 MB | 1.4 s, 716 MB | 2.1 s, 855 MB | 1.7 s, 556 MB | 2.3 s, 709 MB | – | – | – | – | – | – | level |
| 61 MB | `group_by(.kind)\|map({k,n})` | 77 ms, 4.0 MB | 2.6 s, 751 MB | **75 ms**, 4.8 MB | 2.7 s, 761 MB | 2.1 s, 925 MB | 1.8 s, 634 MB | other answer | – | – | – | – | – | – | level |
| 61 MB | `-c select(.n.x>0)`, one object a line | 298 ms, 3.6 MB | 1.1 s, 3.5 MB | **270 ms**, 4.9 MB | 1.1 s, 2.4 MB | 1.3 s, 10 MB | other answer | other answer | – | – | – | – | – | other answer | level |
| 61 MB | `-c .`, 120 levels deep | 134 ms, 62 MB | 7.0 s, 5.2 GB | 161 ms, 63 MB | 4.6 s, 5.2 GB | 4.3 s, 3.5 GB | 6.8 s, 3.2 GB | 4.6 s, 3.0 GB | – | **129 ms**, 265 MB | – | – | – | – | level |
| 61 MB | `keys\|length`, one huge object | 92 ms, 101 MB | 3.3 s, 576 MB | 891 ms, 246 MB | 3.3 s, 575 MB | 2.4 s, 446 MB | 2.7 s, 488 MB | 4.7 s, 595 MB | – | 416 ms, 203 MB | – | – | **31 ms**, 58 MB | – | 3.0x slower, rq 0.10.1 |
| 61 MB | `.`, one huge object | **147 ms**, 101 MB | 2.0 s, 576 MB | 923 ms, 247 MB | 2.2 s, 617 MB | 1.5 s, 401 MB | other answer | other answer | – | 316 ms, 254 MB | other answer | – | – | – | 2.2x faster |
| 61 MB | `[..]\|length` | **921 ms**, 828 MB | 2.4 s, 826 MB | other answer | 2.8 s, 871 MB | 2.6 s, 1.1 GB | 3.4 s, 1.2 GB | other answer | – | – | – | – | other answer | – | 2.6x faster |

## Against whom

"Other answer" means that the output differs from jq 1.7.1's, so that time doesn't count. A dash means that the program can't do it, or would need more than a minute for one call. yq, jj, jql, dasel, rq and jsift have a language of their own, so they do the same work in their own words, and only the tests they have words for. A missing newline at the very end is forgiven.

jq 1.7.1 is Debian 13's build, the one bq follows. bjq is Anomaly's, from which bq is made, built from the source of Blood 0.0.22; it follows jq 1.8. rq counts an object's doubled key twice and doesn't notice broken JSON, so it has less to do. jq 1.8.2, jaq, gojq and xq take the same filters. jsift uses all cores. yq needs about a tenth of a second for each MB, so it only ran up to 2.6 MB.

Left out: Miller and super, which are made for tables, and projects with only a handful of users.

Size of the program: bq 3.9 MB, jq 1.7.1 1.1 MB, bjq 0.0.22 3.6 MB, jq 1.8.2 2.3 MB, jaq 3.2.0 4.4 MB, gojq 0.12.21 6.1 MB, xq 0.5.0 6.4 MB, yq 4.55.1 15.5 MB, jj 1.9.2 2.7 MB, jql 9.0.6 1.6 MB, dasel 3.12.1 12.9 MB, rq 0.10.1 4.9 MB, jsift 3.1.0 5.2 MB. The sizes include the libraries that only this program brings along, not the C library.

## How it was measured

On a virtual machine with 16 cores of an AMD EPYC and 32 GB of memory, in a Debian 13 image. The machine was quiet: other guests took less than a thousandth of its time. All programs take turns on a test, so a slow moment hits all of them. The time is the median, the memory the peak of the process. Input comes from memory and output goes to `/dev/null`. The input is made up; `test/climb.py` makes it.

Everything ran twice, and the tables show the mean of the two medians. Between the two runs the lead over the best other moved by 10% in a typical row, and by more than 27% in one row of ten. "Tied" (level in the table) means that the lead is under 5% in one of the runs, or that the two runs disagree about who leads.

## Running the current benchmarks

The current runner adds raw names from an array and file input for the JSON lines selection. Put Miller in `BIN` as `mlr` to include it. The runner also translates array selection, grouping and recursive counting for yq.

The tables above predate these additions. New runs check the final newline too. Each JSON row retains individual times in milliseconds, peak RSS in MiB from a separate run, the arguments and input mode, exit codes and output hashes. A `!` marks a mismatch and excludes that result from the ranking.

Use `jq` for the build under test. Add `jq-base` for an earlier build and `jq-compat` for the compatibility build. Both are excluded from the rival ranking. The runner checks stderr and writes stdout to temporary files even during timing. It prefers `/dev/shm` and falls back to the system temporary directory. Allow enough space for the largest output. It checks status and output length again on each run.

Zero peak RSS means the measurement is unavailable. The JSON retains the raw zero. The memory ratio uses the lowest positive peak among matching rivals and is null if either side lacks a positive measurement.

Put the programs in a folder and run

```sh
cc -O2 -static -o BIN/peak test/peak.c
uv run --no-project python test/climb.py BIN DATA OUT.json --tier tiny,mid,large,huge
uv run --no-project python test/climb.py BIN DATA SECOND.json --set second --tier tiny,mid,large
```

`BIN` holds `jq`, which is bq, and the rivals under the names in `test/climb.py`, `DATA` is a folder for about 6 GB of input.
