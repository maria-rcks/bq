/* Random calls of alloc.c, with the content of every block checked. Without -fno-builtin the compiler
   takes it for granted that a malloc works, and the last check fails.
   clang -O2 -mavx2 -fno-builtin alloc.c mem.c test/alloc_test.c -o alloc_test && ./alloc_test [SEED] */
#include <errno.h>
#include <malloc.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define N 4000
static unsigned char *p[N]; static size_t n[N]; static unsigned char tag[N];
static void bad(const char *w, int i) { printf("BAD %s, block %d of %zu bytes\n", w, i, n[i]); exit(1); }
static void check(int i) { for (size_t k = 0; k < n[i]; k += (n[i] > 5000 ? 509 : 1)) if (p[i][k] != tag[i]) bad("content", i); if (n[i] && p[i][n[i] - 1] != tag[i]) bad("end", i); }
static size_t size(void) { int r = rand() % 100; return r < 70 ? rand() % 300 : r < 90 ? rand() % 5000 : r < 98 ? rand() % 400000 : rand() % 6000000; }
int main(int c, char **v) {
    srand(c > 1 ? atoi(v[1]) : 1);
    for (long t = 0; t < 1000000; t++) {
        int i = rand() % N, r = rand() % 10;
        if (p[i]) check(i);
        if (r < 4 && p[i]) { size_t o = n[i], m = size(); unsigned char *q = realloc(p[i], m); if (!q) bad("realloc", i); for (size_t k = 0; k < (o < m ? o : m); k += (m > 5000 ? 509 : 1)) if (q[k] != tag[i]) bad("moved content", i); p[i] = q; n[i] = m; }
        else { free(p[i]); n[i] = size(); if (r == 4) { size_t a = (size_t)16 << rand() % 9; if (posix_memalign((void **)&p[i], a, n[i]) || ((uintptr_t)p[i] & (a - 1))) bad("alignment", i); } else if (r == 5) { p[i] = calloc(1, n[i]); for (size_t k = 0; k < n[i]; k++) if (p[i][k]) bad("zeroes", i); } else p[i] = malloc(n[i]); if (!p[i] || ((uintptr_t)p[i] & 15)) bad("malloc", i); }
        if (malloc_usable_size(p[i]) < n[i]) bad("usable size", i);
        tag[i] = (unsigned char)rand(); memset(p[i], tag[i], malloc_usable_size(p[i]) < 9000 ? malloc_usable_size(p[i]) : n[i]);
    }
    volatile size_t huge = SIZE_MAX - 100; if (malloc(huge) || errno != ENOMEM || calloc(huge / 2, 4) || realloc(p[0], huge)) bad("too much", 0);
    puts("alloc: 1000000 calls, every block kept its content"); return 0;
}
