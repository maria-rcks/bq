# All the numbers

Fastest in 42 of 55 tests, tied in 4, behind in 9. That counts both tables below, always against the best of all the others. bq takes the least memory of all in 28 of 55 tests.

Each cell is the median time and the peak memory. The best time of a test is bold.

| Input | Call | bq | jq 1.7.1 | jq 1.8.2 | jaq 3.2.0 | gojq 0.12.21 | xq 0.5.0 | yq 4.55.1 | jj 1.9.2 | jql 9.0.6 | dasel 3.12.1 | rq 0.10.1 | jsift 3.1.0 | Against the best other |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| small | `-n 1` | **1.46 ms**, 3.1 MB | 4.02 ms, 3.7 MB | 3.24 ms, 2.5 MB | 4.06 ms, 10 MB | 5.85 ms, 5.7 MB | 5.87 ms, 7.9 MB | – | – | – | – | – | – | 2.2x faster |
| small | `-r .name` | **1.12 ms**, 3.0 MB | 4.01 ms, 3.7 MB | 3.14 ms, 2.5 MB | 3.78 ms, 11 MB | 5.52 ms, 6.0 MB | 5.62 ms, 8.0 MB | 9.89 ms, 11 MB | 3.04 ms, 2.0 MB | 1.83 ms, 5.2 MB | other answer | other answer | – | 1.6x faster |
| small | `.list[]\|select(.state=="open")\|.id` | **1.28 ms**, 3.0 MB | 4.14 ms, 3.6 MB | 3.18 ms, 2.5 MB | 3.81 ms, 10 MB | 5.43 ms, 6.0 MB | 5.77 ms, 7.9 MB | 9.46 ms, 11 MB | – | – | – | – | – | 2.5x faster |
| small | `.list\|map({id,t:.title})` | **1.41 ms**, 3.4 MB | 4.11 ms, 3.5 MB | 3.30 ms, 2.5 MB | 3.98 ms, 10 MB | 5.63 ms, 5.8 MB | other answer | 11 ms, 12 MB | – | – | – | – | – | 2.3x faster |
| small | `select(.title\|test("1"))` | **1.60 ms**, 3.8 MB | 4.42 ms, 3.9 MB | 3.57 ms, 2.6 MB | 4.31 ms, 11 MB | 5.78 ms, 6.0 MB | 6.24 ms, 8.2 MB | – | – | – | – | – | – | 2.2x faster |
| small | `--arg v 3`, `select` | **1.15 ms**, 3.5 MB | 3.74 ms, 3.6 MB | 2.89 ms, 2.5 MB | 3.68 ms, 11 MB | 5.10 ms, 6.0 MB | other answer | – | – | – | – | – | – | 2.5x faster |
| small | `.` | **1.15 ms**, 2.8 MB | 3.86 ms, 3.7 MB | 2.94 ms, 2.5 MB | 3.46 ms, 10 MB | other answer | other answer | 9.07 ms, 12 MB | 2.74 ms, 2.1 MB | other answer | other answer | – | – | 2.4x faster |
| 1 MB | `-r .name`, one object a line | **6.12 ms**, 4.5 MB | 27 ms, 3.7 MB | 25 ms, 2.5 MB | 26 ms, 12 MB | 94 ms, 12 MB | 32 ms, 8.0 MB | other answer | other answer | 14 ms, 5.3 MB | – | – | 7.20 ms, 1.9 MB | 1.2x faster |
| 1 MB | `length`, one array | **5.04 ms**, 3.7 MB | 45 ms, 16 MB | 55 ms, 15 MB | 33 ms, 28 MB | 83 ms, 16 MB | 68 ms, 21 MB | 178 ms, 72 MB | 13 ms, 8.2 MB | – | other answer | 5.48 ms, 4.3 MB | – | level |
| 1 MB | `.`, one array | **6.92 ms**, 4.1 MB | 68 ms, 17 MB | 69 ms, 16 MB | 58 ms, 28 MB | other answer | other answer | other answer | other answer | other answer | other answer | – | – | 8.3x faster |
| 1 MB | `.[]\|select(...)\|{id,name}` | **5.30 ms**, 4.1 MB | 51 ms, 16 MB | 54 ms, 15 MB | 43 ms, 28 MB | 81 ms, 17 MB | other answer | – | – | – | – | – | – | 8.2x faster |
| 1 MB | `group_by(.kind)\|map({k,n})` | **4.53 ms**, 3.4 MB | 74 ms, 17 MB | 76 ms, 16 MB | 48 ms, 34 MB | 84 ms, 19 MB | other answer | – | – | – | – | – | – | 10.7x faster |
| 1 MB | `-c select(.n.x>0)`, one object a line | **9.65 ms**, 3.1 MB | 45 ms, 3.7 MB | 41 ms, 2.5 MB | 43 ms, 10 MB | other answer | other answer | other answer | – | – | – | – | 11 ms, 3.7 MB | level |
| 1 MB | `-c .`, 120 levels deep | **6.93 ms**, 5.1 MB | 135 ms, 89 MB | 128 ms, 88 MB | 138 ms, 70 MB | 210 ms, 60 MB | 110 ms, 57 MB | 6.5 s, 448 MB | 14 ms, 11 MB | – | – | – | – | 2.0x faster |
| 1 MB | `keys\|length`, one huge object | 4.97 ms, 4.5 MB | 64 ms, 12 MB | 61 ms, 12 MB | 34 ms, 26 MB | 75 ms, 15 MB | 76 ms, 17 MB | 133 ms, 65 MB | 20 ms, 8.9 MB | – | – | **4.36 ms**, 4.1 MB | – | 1.1x slower, rq 0.10.1 |
| 1 MB | `.`, one huge object | **6.28 ms**, 4.9 MB | 48 ms, 12 MB | 54 ms, 12 MB | 33 ms, 22 MB | other answer | other answer | 148 ms, 61 MB | 14 ms, 11 MB | other answer | – | – | – | 2.2x faster |
| 1 MB | `[..]\|length` | **30 ms**, 19 MB | 77 ms, 19 MB | 90 ms, 20 MB | 48 ms, 32 MB | 156 ms, 30 MB | other answer | – | – | – | – | other answer | – | 1.6x faster |
| 100 MB | `-r .name`, one object a line | **102 ms**, 6.5 MB | 1.8 s, 3.6 MB | 1.8 s, 2.5 MB | 1.8 s, 104 MB | 8.0 s, 14 MB | 1.9 s, 7.9 MB | – | other answer | 836 ms, 5.2 MB | – | – | 112 ms, 11 MB | level |
| 100 MB | `length`, one array | 121 ms, 2.9 MB | 3.5 s, 1.3 GB | 4.0 s, 1.3 GB | 2.2 s, 1.5 GB | 4.0 s, 909 MB | 4.3 s, 1.3 GB | – | 253 ms, 321 MB | – | other answer | **99 ms**, 99 MB | – | 1.2x slower, rq 0.10.1 |
| 100 MB | `.`, one array | **364 ms**, 99 MB | 4.8 s, 1.4 GB | 5.4 s, 1.4 GB | 4.5 s, 1.5 GB | other answer | other answer | – | other answer | other answer | other answer | – | – | 12.4x faster |
| 100 MB | `.[]\|select(...)\|{id,name}` | **217 ms**, 102 MB | 3.4 s, 1.3 GB | 3.7 s, 1.3 GB | 3.6 s, 1.5 GB | 4.8 s, 1.0 GB | other answer | – | – | – | – | – | – | 15.5x faster |
| 100 MB | `group_by(.kind)\|map({k,n})` | **146 ms**, 3.4 MB | 8.9 s, 1.4 GB | 9.2 s, 1.4 GB | 4.7 s, 1.7 GB | 5.9 s, 1.2 GB | 10.7 s, 1.4 GB | – | – | – | – | – | – | 32.2x faster |
| 100 MB | `-c select(.n.x>0)`, one object a line | **271 ms**, 3.1 MB | 3.0 s, 3.6 MB | 3.2 s, 2.5 MB | 3.4 s, 10 MB | other answer | other answer | – | – | – | – | – | 387 ms, 5.3 MB | 1.4x faster |
| 100 MB | `-c .`, 120 levels deep | 368 ms, 194 MB | 13.6 s, 8.6 GB | 12.5 s, 8.6 GB | 9.5 s, 5.7 GB | 15.1 s, 5.3 GB | 9.8 s, 5.0 GB | – | **314 ms**, 453 MB | – | – | – | – | 1.2x slower, jj 1.9.2 |
| 100 MB | `keys\|length`, one huge object | 206 ms, 162 MB | 9.3 s, 1.0 GB | 10.1 s, 1.0 GB | 5.5 s, 815 MB | 8.5 s, 842 MB | 15.3 s, 1.0 GB | – | 740 ms, 404 MB | – | – | **74 ms**, 93 MB | – | 2.8x slower, rq 0.10.1 |
| 100 MB | `.`, one huge object | **345 ms**, 163 MB | 5.5 s, 1.0 GB | 6.4 s, 1.1 GB | 3.9 s, 713 MB | other answer | other answer | – | 515 ms, 409 MB | other answer | – | – | – | 1.5x faster |
| 100 MB | `[..]\|length` | **2.3 s**, 1.5 GB | 6.7 s, 1.6 GB | 8.0 s, 1.7 GB | 4.9 s, 2.0 GB | 9.6 s, 2.2 GB | other answer | – | – | – | – | other answer | – | 2.1x faster |
| 1 GB | `-r .name`, one object a line | 550 ms, 6.3 MB | 15.4 s, 3.5 MB | 16.2 s, 2.5 MB | 15.2 s, 964 MB | 58.4 s, 14 MB | 14.5 s, 7.9 MB | – | other answer | 6.8 s, 5.2 MB | – | – | **400 ms**, 11 MB | 1.4x slower, jsift 3.1.0 |

## A second set

Other sizes, words and line lengths. It is never looked at while making bq faster, so it shows whether the gains hold elsewhere.

| Input | Call | bq | jq 1.7.1 | jq 1.8.2 | jaq 3.2.0 | gojq 0.12.21 | xq 0.5.0 | yq 4.55.1 | jj 1.9.2 | jql 9.0.6 | dasel 3.12.1 | rq 0.10.1 | jsift 3.1.0 | Against the best other |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| small | `-n 1` | **0.99 ms**, 3.1 MB | 2.86 ms, 3.7 MB | 2.38 ms, 2.5 MB | 3.08 ms, 10 MB | 3.49 ms, 5.7 MB | 4.44 ms, 7.9 MB | – | – | – | – | – | – | 2.4x faster |
| small | `-r .name` | **0.89 ms**, 3.0 MB | 2.81 ms, 3.7 MB | 2.24 ms, 2.5 MB | 2.82 ms, 11 MB | 3.55 ms, 5.8 MB | 4.21 ms, 8.0 MB | 6.35 ms, 11 MB | 1.69 ms, 2.1 MB | 1.20 ms, 5.2 MB | other answer | other answer | – | 1.3x faster |
| small | `.list[]\|select(.state=="open")\|.id` | **1.07 ms**, 3.0 MB | 3.26 ms, 3.6 MB | 2.50 ms, 2.5 MB | 3.24 ms, 10 MB | 4.01 ms, 5.8 MB | 4.83 ms, 8.0 MB | 7.10 ms, 11 MB | – | – | – | – | – | 2.3x faster |
| small | `.list\|map({id,t:.title})` | **1.12 ms**, 3.4 MB | 3.41 ms, 3.7 MB | 2.69 ms, 2.5 MB | 3.26 ms, 10 MB | 4.10 ms, 6.0 MB | other answer | 8.11 ms, 12 MB | – | – | – | – | – | 2.4x faster |
| small | `select(.title\|test("1"))` | **1.30 ms**, 3.8 MB | 3.20 ms, 3.8 MB | 2.63 ms, 2.6 MB | 3.29 ms, 11 MB | 4.04 ms, 6.0 MB | 4.72 ms, 8.2 MB | – | – | – | – | – | – | 2.0x faster |
| small | `--arg v 3`, `select` | **1.08 ms**, 3.5 MB | 3.12 ms, 3.7 MB | 2.55 ms, 2.5 MB | 3.18 ms, 11 MB | 3.93 ms, 5.9 MB | other answer | – | – | – | – | – | – | 2.4x faster |
| small | `.` | **1.09 ms**, 2.8 MB | 3.49 ms, 3.7 MB | 2.72 ms, 2.5 MB | 3.59 ms, 10 MB | other answer | other answer | 7.99 ms, 12 MB | 2.26 ms, 2.1 MB | other answer | other answer | – | – | 2.1x faster |
| 2.6 MB | `-r .name`, one object a line | **7.22 ms**, 6.2 MB | 40 ms, 3.7 MB | 40 ms, 2.5 MB | 39 ms, 13 MB | 139 ms, 13 MB | 46 ms, 7.9 MB | other answer | other answer | 21 ms, 5.3 MB | – | – | other answer | 2.8x faster |
| 2.6 MB | `length`, one array | 5.71 ms, 5.2 MB | 62 ms, 33 MB | 92 ms, 32 MB | 42 ms, 49 MB | 83 ms, 29 MB | 90 ms, 37 MB | 211 ms, 150 MB | 13 ms, 14 MB | – | other answer | **4.81 ms**, 5.8 MB | – | 1.2x slower, rq 0.10.1 |
| 2.6 MB | `.`, one array | **10 ms**, 5.6 MB | 98 ms, 35 MB | 112 ms, 34 MB | 95 ms, 49 MB | other answer | other answer | other answer | other answer | other answer | other answer | – | – | 9.4x faster |
| 2.6 MB | `.[]\|select(...)\|{id,name}` | **7.62 ms**, 5.8 MB | 69 ms, 33 MB | 89 ms, 32 MB | 73 ms, 49 MB | 104 ms, 32 MB | other answer | – | – | – | – | – | – | 9.1x faster |
| 2.6 MB | `group_by(.kind)\|map({k,n})` | **6.09 ms**, 3.4 MB | 128 ms, 35 MB | 132 ms, 34 MB | 75 ms, 56 MB | 108 ms, 35 MB | 199 ms, 40 MB | – | – | – | – | – | – | 12.3x faster |
| 2.6 MB | `-c select(.n.x>0)`, one object a line | **18 ms**, 3.4 MB | 68 ms, 3.7 MB | 73 ms, 2.5 MB | 71 ms, 10 MB | other answer | other answer | other answer | – | – | – | – | other answer | 3.7x faster |
| 2.6 MB | `-c .`, 120 levels deep | **10 ms**, 8.2 MB | 321 ms, 226 MB | 269 ms, 225 MB | 267 ms, 159 MB | 381 ms, 144 MB | 292 ms, 136 MB | 13.8 s, 1.1 GB | 21 ms, 18 MB | – | – | – | – | 2.0x faster |
| 2.6 MB | `keys\|length`, one huge object | 5.73 ms, 7.2 MB | 113 ms, 25 MB | 114 ms, 26 MB | 61 ms, 35 MB | 117 ms, 33 MB | 175 ms, 34 MB | 156 ms, 147 MB | 19 ms, 15 MB | – | – | **3.60 ms**, 5.7 MB | – | 1.6x slower, rq 0.10.1 |
| 2.6 MB | `.`, one huge object | **9.99 ms**, 7.4 MB | 85 ms, 25 MB | 91 ms, 26 MB | 59 ms, 31 MB | other answer | other answer | 233 ms, 138 MB | 17 ms, 16 MB | other answer | – | – | – | 1.7x faster |
| 2.6 MB | `[..]\|length` | **60 ms**, 39 MB | 157 ms, 39 MB | 183 ms, 43 MB | 95 ms, 59 MB | 212 ms, 59 MB | other answer | – | – | – | – | other answer | – | 1.6x faster |
| 61 MB | `-r .name`, one object a line | **40 ms**, 6.2 MB | 857 ms, 3.7 MB | 871 ms, 2.5 MB | 852 ms, 69 MB | 3.2 s, 13 MB | 944 ms, 8.0 MB | – | other answer | 446 ms, 5.2 MB | – | – | other answer | 11.2x faster |
| 61 MB | `length`, one array | 79 ms, 2.9 MB | 1.5 s, 709 MB | 2.2 s, 715 MB | 1.2 s, 853 MB | 2.0 s, 496 MB | 2.6 s, 708 MB | – | 161 ms, 229 MB | – | other answer | **61 ms**, 61 MB | – | 1.3x slower, rq 0.10.1 |
| 61 MB | `.`, one array | **217 ms**, 62 MB | 2.4 s, 748 MB | 3.2 s, 753 MB | 2.6 s, 853 MB | other answer | other answer | – | other answer | other answer | other answer | – | – | 11.0x faster |
| 61 MB | `.[]\|select(...)\|{id,name}` | **153 ms**, 63 MB | 2.0 s, 711 MB | 2.4 s, 716 MB | 2.2 s, 855 MB | 2.6 s, 557 MB | 3.4 s, 708 MB | – | – | – | – | – | – | 12.8x faster |
| 61 MB | `group_by(.kind)\|map({k,n})` | **94 ms**, 3.4 MB | 5.3 s, 751 MB | 5.3 s, 761 MB | 2.7 s, 925 MB | 3.1 s, 635 MB | other answer | – | – | – | – | – | – | 28.9x faster |
| 61 MB | `-c select(.n.x>0)`, one object a line | **317 ms**, 3.4 MB | 1.3 s, 3.6 MB | 1.3 s, 2.5 MB | 1.4 s, 10 MB | other answer | other answer | – | – | – | – | – | other answer | 4.1x faster |
| 61 MB | `-c .`, 120 levels deep | **216 ms**, 120 MB | 7.7 s, 5.2 GB | 6.4 s, 5.2 GB | 6.1 s, 3.5 GB | 8.4 s, 3.2 GB | 5.8 s, 3.0 GB | – | 220 ms, 304 MB | – | – | – | – | level |
| 61 MB | `keys\|length`, one huge object | 133 ms, 100 MB | 6.1 s, 576 MB | 6.2 s, 575 MB | 3.3 s, 446 MB | 5.2 s, 484 MB | 9.9 s, 594 MB | – | 456 ms, 261 MB | – | – | **39 ms**, 58 MB | – | 3.4x slower, rq 0.10.1 |
| 61 MB | `.`, one huge object | **214 ms**, 101 MB | 3.3 s, 576 MB | 4.0 s, 617 MB | 2.3 s, 402 MB | other answer | other answer | – | 363 ms, 287 MB | other answer | – | – | – | 1.7x faster |
| 61 MB | `[..]\|length` | **1.3 s**, 828 MB | 3.4 s, 826 MB | 3.9 s, 871 MB | 2.3 s, 1.1 GB | 4.6 s, 1.2 GB | other answer | – | – | – | – | other answer | – | 1.8x faster |

## Against whom

"Other answer" means that the output differs from jq 1.7.1's, so that time doesn't count. A dash means that the program can't do it, or would need more than a minute for one call. yq, jj, jql, dasel, rq and jsift have a language of their own, so they do the same work in their own words, and only the tests they have words for. A missing newline at the very end is forgiven.

jq 1.7.1 is Debian 13's build, the one bq follows. jq 1.8.2, jaq, gojq and xq take the same filters. jsift uses all cores. yq needs about a tenth of a second for each MB, so it only ran up to 2.6 MB.

Left out: Miller and super, which are made for tables, and projects with only a handful of users.

Size of the program: bq 3.8 MB, jq 1.7.1 1.1 MB, jq 1.8.2 2.3 MB, jaq 3.2.0 4.4 MB, gojq 0.12.21 6.1 MB, xq 0.5.0 6.4 MB, yq 4.55.1 15.5 MB, jj 1.9.2 2.7 MB, jql 9.0.6 1.6 MB, dasel 3.12.1 12.9 MB, rq 0.10.1 4.9 MB, jsift 3.1.0 5.2 MB. The sizes include the libraries that only this program brings along, not the C library.

## How it was measured

On a virtual machine with 16 cores of an AMD EPYC and 32 GB of memory, in a Debian 13 image. All programs take turns on a test, so a slow moment hits all of them. The time is the median, the memory the peak of the process. Input comes from memory and output goes to `/dev/null`. The input is made up; `test/climb.py` makes it.

Everything ran twice, and the tables show the mean of the two medians. Between the two runs the lead over the best other moved by 16% in a typical row, and by more than 38% in one row of ten. "Tied" (level in the table) means that the lead is under 5% in one of the runs, or that the two runs disagree about who leads.

To repeat it, put the programs in a folder and run

```sh
cc -O2 -static -o BIN/peak test/peak.c
python3 test/climb.py BIN DATA OUT.json --tier tiny,mid,large,huge
python3 test/climb.py BIN DATA SECOND.json --set second --tier tiny,mid,large
```

`BIN` holds `jq`, which is bq, and the rivals under the names in `test/climb.py`, `DATA` is a folder for about 6 GB of input.
