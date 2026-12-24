/* How a tool finds the original, and never itself or another tool written in Blood. All of those carry the
   same mark. Taken in parts from bproc's build/start.c (MIT). */
#include <fcntl.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <sys/auxv.h>
#include <sys/resource.h>
#include <sys/stat.h>
#include <unistd.h>

/* The linker puts notes first in the file, and strip keeps them because they are loaded with the program. */
__attribute__((used, section(".note.blood-tool"), aligned(4))) static const struct { unsigned name, text, kind; char who[12], what[8]; } mark = {
    sizeof "blood-tool", sizeof "bstream", 1, "blood-tool", "bstream"};

extern void _start(void);
extern char **environ;

static int holds(const char *h, long n, const char *text, long size) { return n > 0 && memmem(h, (size_t)n, text, (size_t)size) != 0; }
static int ours(const char *h, long n) { return holds(h, n, "blood-tool", sizeof "blood-tool"); }

/* The first bytes of a file, or -1. Never waits for the other end of a pipe. */
static long head_of(const char *path, char *h, long size) {
    int fd = open(path, O_RDONLY | O_CLOEXEC | O_NONBLOCK);
    if (fd < 0) return -1;
    long n = 0, k;
    while (n < size && (k = read(fd, h + n, (size_t)(size - n))) > 0) n += k;
    close(fd); return n;
}

static int part_of_path(char c) { return (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || (c >= '0' && c <= '9') || (c && strchr("_/.-+@%:,", c)); }

/* Whether a script leads to a Blood tool: by the program in its first line, or by a path to one, also from
   `$HOME` or `~`. Comments don't count. A script that calls the tool by its name calls itself, with or
   without us; that is its own affair. */
static int script_for_us(const char *h, long n) {
    static char other[1024]; char word[512];
    const char *home = ""; for (char **v = environ; v && *v; v++) if (!strncmp(*v, "HOME=", 5)) home = *v + 5;
    for (long at = 2; at < n;) {
        if (h[at] == '#' && (h[at - 1] == ' ' || h[at - 1] == '\t' || h[at - 1] == '\n')) { while (at < n && h[at] != '\n') at++; continue; }
        long from = at; while (at < n && part_of_path(h[at])) at++;
        if (at == from) { at++; continue; }
        long p = from; int at_home = 0; size_t k = 0;
        if (h[from] == '/' && (h[from - 1] == '~' || (from >= 7 && !memcmp(h + from - 7, "${HOME}", 7)))) at_home = 1;
        if (at - from > 5 && h[from - 1] == '$' && !memcmp(h + from, "HOME/", 5)) { at_home = 1; p = from + 4; }
        if (at_home) { k = strlen(home); if (k > 250) k = 250; memcpy(word, home, k); }
        for (long c = p; c < at && k < sizeof word - 1; c++) word[k++] = h[c];
        word[k] = 0;
        if (word[0] == '/' && ours(other, head_of(word, other, sizeof other))) return 1;
    }
    return 0;
}

static int same(const struct stat *a, const struct stat *b) { return a->st_ino && a->st_dev == b->st_dev && a->st_ino == b->st_ino; }

/* Finds the original called `name`, at the absolute path `wish` if that is one, else in the usual folders.
   Writes its path and answers 1, or 0 when there is none.

   A copy of ours that lost its mark, is packed or can't be read doesn't show what it is and is started. It
   then runs from the very file it would start next, and knows it. */
int bt_find(const char *name, const char *wish, char *path, unsigned long room) {
    static const char *const dirs[] = {"", "/usr/bin/", "/bin/", "/run/current-system/sw/bin/", "/opt/homebrew/bin/", "/usr/local/bin/"};
    static char h[65536]; enum { N = sizeof dirs / sizeof *dirs };
    const char *self = (const char *)getauxval(AT_EXECFN); struct stat me, at[N]; int mine = N, hidden = 0;
    int known = self && *self && !stat(self, &me);
    if (known) hidden = !ours(h, head_of(self, h, 1024));
    for (int pass = 0; pass < 2; pass++) for (int i = 0; i < N; i++) {
        const char *last = i ? name : wish; size_t a = strlen(dirs[i]), b = strlen(last);
        if (a + b + 1 > room) { if (!pass) at[i].st_ino = 0; continue; }
        memcpy(path, dirs[i], a); memcpy(path + a, last, b + 1);
        if (!pass) {
            if (path[0] != '/' || stat(path, &at[i])) {
                at[i].st_ino = 0;
                /* Who names a place gets that one, or the message that nothing is there. */
                if (!i && path[0] == '/') return 1;
            }
            else if (known && same(&at[i], &me) && i < mine) mine = i;
            continue;
        }
        /* Nothing there, this very file, or one that had its turn under another path. */
        int skip = !at[i].st_ino || (known && same(&at[i], &me));
        for (int j = 0; j < i; j++) skip |= same(&at[i], &at[j]);
        if (skip || S_ISDIR(at[i].st_mode)) continue;
        long n = head_of(path, h, 1024);
        if (ours(h, n)) continue;
        if (n >= 64 && !memcmp(h, "\177ELF", 4) && !memcmp(h + 24, &(uintptr_t){(uintptr_t)_start}, 8)) continue;
        if (n > 2 && h[0] == '#' && h[1] == '!' && script_for_us(h, head_of(path, h, sizeof h))) continue;
        /* Two copies that hide what they are could start each other. So when this file is such a one, there is
           no way back to one before it. */
        if (hidden && i < mine && mine < N && (n < 0 || holds(h, n, "UPX!", 4))) continue;
        if (!access(path, X_OK)) return 1;
    }
    return 0;
}

#ifdef EARLY
/* With little address space the original takes over before Blood's runtime asks for its first 2 MB, which
   alone would end the program. EARLY is the tool's name and WISH the variable that names its original. The
   arguments lie right before the environment, with their count in front. */
__attribute__((constructor)) static void little_room(void) {
    struct rlimit r; static char path[4096];
    if (getrlimit(RLIMIT_AS, &r) || r.rlim_cur >= (rlim_t)1 << 30 || !environ) return;
    const char *wish = getenv(WISH);
    if (!bt_find(EARLY, wish ? wish : "", path, sizeof path)) return;
    char **end = environ - 1; long n = 0;
    while (n < 1000000 && ((long *)end)[-1 - n] != n) n++;
    if (n && n < 1000000) execv(path, end - n);
}
#endif
