/* peak PROGRAM ARGV0 ARG... : runs one program and writes "KILOBYTES STATUS" to descriptor 3.
   Python can't see this itself: a program started from it is credited with Python's own peak.
   cc -O2 -static -o BIN/peak peak.c */
#include <stdio.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <unistd.h>
int main(int n, char **a) {
    if (n < 3) return 2;
    pid_t p = fork();
    if (p == 0) { close(3); execv(a[1], a + 2); _exit(127); }
    int st; struct rusage u; char b[64];
    if (p < 0 || wait4(p, &st, 0, &u) < 0) return 2;
    return write(3, b, snprintf(b, sizeof b, "%ld %d", u.ru_maxrss, st)) < 0;
}
