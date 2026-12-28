"""Times every row, ours and the opponents' in turn on one machine.
climb.py BIN DATA OUT.json [--set main|second] [--tier tiny,mid,large,huge] [--only REGEX] [--secs S]
BIN holds ours (`sed` or `jq` or both; rows of a missing one are left out), if wanted an older build (`sed-base`, `jq-base`), and the opponents
(`uused`, `jq18`, `jaq`, `sd`, `jsift` and so on, see TOOLS), and `peak` (see peak.c). A rival with its
own language does the same work in its own words, see OWN; it sits a row out where it has none. The originals come from /usr/bin. Inputs are made in DATA once.
Prints the median time and peak memory of each, and how ours compares with the best opponent
whose answer equals the original's byte for byte. A different answer is marked `!`.
JSON includes raw millisecond samples, exit codes and output hashes. Only successful
reference calls are ranked. Peak RSS is measured outside the timed runs."""
import sys, os, fcntl, tempfile, subprocess, re, json, time, random, signal, hashlib, statistics, datetime, platform, argparse, threading
P = argparse.ArgumentParser(); P.add_argument("bin"); P.add_argument("data"); P.add_argument("out"); P.add_argument("--set", default="main"); P.add_argument("--tier", default="tiny,mid,large")
P.add_argument("--only", default=""); P.add_argument("--secs", type=float, default=0); P.add_argument("--tools", default=""); P.add_argument("--commit", default="?"); A = P.parse_args()
A.bin = os.path.abspath(A.bin); A.out = os.path.abspath(A.out)
SECOND = A.set == "second"; D = os.path.join(A.data, A.set); os.makedirs(D, exist_ok=True); os.chdir(D)
SIZE = {"k": 40_000, "m": 1_000_000, "l": 100_000_000, "h": 1_000_000_000} if not SECOND else {"k": 23_000, "m": 2_600_000, "l": 61_000_000, "h": 640_000_000}
TOOLS = {"sed": ["sed", "sed-base", "sed-compat", "/usr/bin/sed", "bsed", "uused", "busybox", "toybox", "bsdsed", "/usr/bin/perl", "sd", "rg", "/usr/bin/mawk", "/usr/bin/gawk", "/usr/bin/grep"], "jq": ["jq", "jq-base", "jq-compat", "/usr/bin/jq", "bjq", "jq18", "jaq", "gojq", "xq", "yq", "mlr", "jj", "jql", "dasel", "rq", "jsift"]}
WORDS = ("return value const error string buffer index count config request response handler import export default function while path name user".split() if not SECOND
         else "der die und line total sum table column row Größe naïve width height parse token stream open close flush drain queue".split())

def once(name, make):
    if not os.path.exists(name):
        with open(name + ".part", "wb") as f: make(f)
        os.rename(name + ".part", name)
    return name
def repeat(f, size, block):
    """Writes blocks until SIZE; every block has its own text, from 24 made ones."""
    r = random.Random(7 if not SECOND else 1907); made = [block(r, i) for i in range(24)]; n = i = 0
    while n < size: b = made[(i * 7 + i // 24) % 24]; f.write(b); n += len(b); i += 1
def code(r, i):
    out = []
    for _ in range(900 if not SECOND else 350):
        k = r.random(); w = [r.choice(WORDS) for _ in range(r.randint(2, 9 if not SECOND else 16))]
        out.append("" if k < .1 else "}" if k < .17 else f"fn {w[0]}_{r.randint(1, 99)}({w[1]}: {r.choice(WORDS)}) {{" if k < .24 else "    " * r.randint(0, 3) + " ".join(w) + f" = {r.randint(0, 9999)};" + (" // foo" if k > .93 else ""))
    return ("\n".join(out) + "\n").encode()
def record(r, i): return {"id": r.randint(1, 10**6), "name": " ".join(r.choice(WORDS) for _ in range(2)), "kind": r.choice(["a", "b", "c", "d"]), "score": round(r.random() * 100, 3), "ok": r.random() < .5, "tags": [r.choice(WORDS) for _ in range(r.randint(0, 4))], "n": {"x": r.randint(-9, 9), "note": r.choice([None, "plain", "caf\u00e9 \"q\"", "a\nb"])}}
def rows(r, i): return b"".join(json.dumps(record(r, j), ensure_ascii=SECOND, separators=(",", ":") if not SECOND else None).encode() + b"\n" for j in range(300))
def array(f, size):
    f.write(b"["); n = 0; first = True; r = random.Random(3 + SECOND); made = [b",\n".join(rows(r, 0).strip().split(b"\n")) for _ in range(24)]
    while n < size: b = made[(n // 1000) % 24]; f.write(b if first else b"," + b); first = False; n += len(b)
    f.write(b"]\n")
def deep(f, size):  # 120 levels: jq 1.7.1 refuses more than 256
    one = b'{"a":[' * 60 + b"1" + b"]}" * 60; f.write(b"[" + b",".join([one] * (size // len(one))) + b"]")
def wide(f, size):
    r = random.Random(5); f.write(b"{" + b",".join(b'"key_%d":%d' % (i * 7919 % 10**7, r.randint(0, 10**6)) for i in range(size // 22)) + b"}")
def text(s): return once(f"t{s}.txt", lambda f: repeat(f, SIZE[s], code))
def oneline(s): return once(f"line{s}.txt", lambda f: repeat(f, SIZE[s], lambda r, i: code(r, i).replace(b"\n", b" ")))
def nd(s): return once(f"n{s}.json", lambda f: repeat(f, SIZE[s], rows))
def arr(s): return once(f"a{s}.json", lambda f: array(f, SIZE[s]))
def dp(s): return once(f"deep{s}.json", lambda f: deep(f, SIZE[s]))
def wd(s): return once(f"w{s}.json", lambda f: wide(f, SIZE[s]))
def small(): return once("small.json", lambda f: f.write(json.dumps({"name": "x", "version": "1.2.3", "list": [{"id": i, "state": "open" if i % 3 else "done", "title": f"item {i}"} for i in range(12)]}, indent=2).encode()))
def tiny(): return once("one.txt", lambda f: f.write(b"one line\n"))
def many(): return [once(f"many{i}.txt", lambda f: f.write(b"some text here\n" * 140)) for i in range(20)]

# tier, name, tool, arguments, file maker, how the input arrives: "file" as the last argument, "pipe", or "none"
# The second vocabulary lacks config and user. Keep the no-match pipe row,
# and also exercise matches in both sets, including multibyte text in the gap.
GAP = "open.*close" if SECOND else "request.*response"
RANGE = "100,200p" if not SECOND else "37,90p"
def big_range(s): return {"m": "20000,20040p", "l": "1900000,1900040p", "h": "18000000,18000040p"}[s] if not SECOND else {"m": "9000,9100p", "l": "700000,700400p", "h": "7000000,7000001p"}[s]
R = [("tiny", "start", "sed", ["-n", "1p"], tiny, "file"), ("tiny", "-n N,Mp file", "sed", ["-n", RANGE], lambda: text("k"), "file"), ("tiny", "-n N,Mp pipe", "sed", ["-n", RANGE], lambda: text("k"), "pipe"),
     ("tiny", "s/^ *// pipe", "sed", ["s/^ *//"], lambda: text("k"), "pipe"), ("tiny", "s/re/x/g pipe", "sed", ["s/[a-z]*_[0-9]*/X/g"], lambda: text("k"), "pipe"), ("tiny", "-E s/(..)/ pipe", "sed", ["-E", r"s/fn ([a-z]+)_([0-9]+)/\2 \1/"], lambda: text("k"), "pipe"),
     ("tiny", "-n /a/,/b/p file", "sed", ["-n", "/^fn /,/^}/p"], lambda: text("k"), "file"), ("tiny", "-i s/a/a/", "sed", ["-i", "s/line/line/"], tiny, "file"), ("tiny", "-i 20 files", "sed", ["-i", "s/text/text/"], many, "file"),
     ("tiny", "start", "jq", ["-n", "1"], None, "none"), ("tiny", "-r .name file", "jq", ["-r", ".name"], small, "file"), ("tiny", "select pipe", "jq", ["-c", '.list[]|select(.state=="open")|.id'], small, "pipe"),
     ("tiny", "object pipe", "jq", ['.list|map({id,t:.title})'], small, "pipe"), ("tiny", "test pipe", "jq", ["-r", '.list[]|select(.title|test("1"))|"\\(.id) \\(.title)"'], small, "pipe"), ("tiny", "--arg", "jq", ["-r", "--arg", "v", "3", '.list[]|select(.id==($v|tonumber))|.title'], small, "file"), ("tiny", ". pipe", "jq", ["."], small, "pipe")]
for s, t in (("m", "mid"), ("l", "large"), ("h", "huge")):
    R += [(t, f"{s} -n N,Mp", "sed", ["-n", big_range(s)], lambda s=s: text(s), "file"), (t, f"{s} s/lit/x/g", "sed", ["s/error/fault/g"], lambda s=s: text(s), "file"), (t, f"{s} s/re/x/g", "sed", ["s/[a-z]*_[0-9]*/X/g"], lambda s=s: text(s), "file"), (t, f"{s} s/;$//", "sed", ["s/;$//"], lambda s=s: text(s), "file"),
          (t, f"{s} one long line", "sed", ["s/error/fault/g"], lambda s=s: oneline(s), "file"), (t, f"{s} lines -r .name", "jq", ["-r", ".name"], lambda s=s: nd(s), "file"), *([] if s == "h" else [(t, f"{s} array length", "jq", ["length"], lambda s=s: arr(s), "file"), (t, f"{s} array .", "jq", ["."], lambda s=s: arr(s), "file")])]  # at 1 GB jq itself runs out of 32 GB
    if s != "h":
        R += [(t, f"{s} -E s/(..)/", "sed", ["-E", r"s/fn ([a-z]+)_([0-9]+)/\2 \1/"], lambda s=s: text(s), "file"), (t, f"{s} /re/d", "sed", ["/foo$/d"], lambda s=s: text(s), "file"), (t, f"{s} -n /a/,/b/p", "sed", ["-n", "/^fn error/,/^}/p"], lambda s=s: text(s), "file"), (t, f"{s} -n /re/p pipe", "sed", ["-n", "/config.*user/p"], lambda s=s: text(s), "pipe"), (t, f"{s} s/lit/x/g pipe", "sed", ["s/error/fault/g"], lambda s=s: text(s), "pipe"),
              (t, f"{s} array select", "jq", ["-c", '.[]|select(.kind=="a" and .score>50)|{id,name}'], lambda s=s: arr(s), "file"), (t, f"{s} group_by", "jq", ["-c", "group_by(.kind)|map({k:.[0].kind,n:length})"], lambda s=s: arr(s), "file"), (t, f"{s} lines -c select", "jq", ["-c", "select(.n.x>0)"], lambda s=s: nd(s), "pipe"),
              (t, f"{s} deep -c .", "jq", ["-c", "."], lambda s=s: dp(s), "file"), (t, f"{s} wide keys", "jq", ["keys|length"], lambda s=s: wd(s), "file"), (t, f"{s} wide .", "jq", ["."], lambda s=s: wd(s), "file"), (t, f"{s} [..]|length", "jq", ["[..]|length"], lambda s=s: arr(s), "file")]
        R += [
            (t, f"{s} -n gap hits pipe", "sed", ["-n", f"/{GAP}/p"], lambda s=s: text(s), "pipe"),
            (t, f"{s} -E swap global", "sed", ["-E", r"s/fn ([a-z]+)_([0-9]+)/\2 \1/g"], lambda s=s: text(s), "pipe"),
            (t, f"{s} lines -c select file", "jq", ["-c", "select(.n.x>0)"], lambda s=s: nd(s), "file"),
            (t, f"{s} array names", "jq", ["-r", ".[]|.name"], lambda s=s: arr(s), "file"),
        ]
# The same work in a rival's own words: arguments, or a function of the set's numbers. "<" first means
# that it reads the file as standard input. A wrong answer shows as `!`, so these need no trust.
def _perl(name, tier):
    a, b = (int(x) for x in (RANGE if tier == "tiny" else big_range({"mid": "m", "large": "l", "huge": "h"}[tier]))[:-1].split(","))
    G = {"start": ["-ne", "if ($. == 1) { print; last }"], "-n N,Mp file": ["-ne", f"print if $. >= {a}; last if $. >= {b}"], "-n N,Mp": ["-ne", f"print if $. >= {a}; last if $. >= {b}"], "-n N,Mp pipe": ["-ne", f"print if $. >= {a} && $. <= {b}"], "s/^ *// pipe": ["-pe", "s/^ *//"],
         "s/re/x/g pipe": ["-pe", "s/[a-z]*_[0-9]*/X/g"], "s/re/x/g": ["-pe", "s/[a-z]*_[0-9]*/X/g"], "-E s/(..)/ pipe": ["-pe", "s/fn ([a-z]+)_([0-9]+)/$2 $1/"], "-E s/(..)/": ["-pe", "s/fn ([a-z]+)_([0-9]+)/$2 $1/"], "-n /a/,/b/p file": ["-ne", "print if /^fn /.../^}/"], "-n /a/,/b/p": ["-ne", "print if /^fn error/.../^}/"],
         "-i s/a/a/": ["-pi", "-e", "s/line/line/"], "-i 20 files": ["-pi", "-e", "s/text/text/"], "s/lit/x/g": ["-pe", "s/error/fault/g"], "s/lit/x/g pipe": ["-pe", "s/error/fault/g"], "one long line": ["-pe", "s/error/fault/g"], "s/;$//": ["-pe", "s/;$//"], "/re/d": ["-ne", "print unless /foo$/"], "-n /re/p pipe": ["-ne", "print if /config.*user/"]}
    G["-n gap hits pipe"] = ["-ne", f"print if /{GAP}/"]
    G["-E swap global"] = ["-pe", "s/fn ([a-z]+)_([0-9]+)/$2 $1/g"]
    return G.get(name)
_RG = ["--no-config", "-N", "--no-filename", "--color", "never"]
OWN = {"/usr/bin/perl": _perl,
    "sd": {"s/^ *// pipe": ["^ *", ""], "s/re/x/g pipe": ["[a-z]*_[0-9]*", "X"], "s/re/x/g": ["<", "[a-z]*_[0-9]*", "X"], "-E s/(..)/ pipe": ["fn ([a-z]+)_([0-9]+)", "${2} $1"], "-E s/(..)/": ["<", "fn ([a-z]+)_([0-9]+)", "${2} $1"], "-i s/a/a/": ["-F", "line", "line"], "-i 20 files": ["-F", "text", "text"], "s/lit/x/g": ["<", "-F", "error", "fault"], "s/lit/x/g pipe": ["-F", "error", "fault"], "one long line": ["<", "-F", "error", "fault"], "s/;$//": ["<", ";$", ""]},
    "rg": {"s/^ *// pipe": _RG + ["--passthru", "-r", "", "^ *"], "s/re/x/g pipe": _RG + ["--passthru", "-r", "X", "[a-z]*_[0-9]*"], "s/re/x/g": _RG + ["--passthru", "-r", "X", "[a-z]*_[0-9]*"], "-E s/(..)/ pipe": _RG + ["--passthru", "-r", "$2 $1", "fn ([a-z]+)_([0-9]+)"], "-E s/(..)/": _RG + ["--passthru", "-r", "$2 $1", "fn ([a-z]+)_([0-9]+)"], "s/lit/x/g": _RG + ["--passthru", "-r", "fault", "error"], "s/lit/x/g pipe": _RG + ["--passthru", "-r", "fault", "error"], "one long line": _RG + ["--passthru", "-r", "fault", "error"], "s/;$//": _RG + ["--passthru", "-r", "", ";$"], "/re/d": _RG + ["-v", "foo$"], "-n /re/p pipe": _RG + ["config.*user"]},
    "yq": {"-r .name file": ["-p", "json", ".name"], "select pipe": ["-p", "json", '.list[]|select(.state=="open")|.id'], "object pipe": ["-p", "json", "-o", "json", '.list|map({"id":.id,"t":.title})'], ". pipe": ["-p", "json", "-o", "json", "."], "lines -r .name": ["-p", "json", "-o", "yaml", "-N", ".name"], "array length": ["-p", "json", "length"], "array .": ["-p", "json", "-o", "json", "."], "lines -c select": ["-p", "json", "-o", "json", "-I", "0", "select(.n.x > 0)"], "wide keys": ["-p", "json", "keys|length"], "wide .": ["-p", "json", "-o", "json", "."], "deep -c .": ["-p", "json", "-o", "json", "-I", "0", "."]},
    "jj": {"-r .name file": ["<", "name"], "lines -r .name": ["<", "-l", "..#.name"], "array length": ["<", "#"], "array .": ["<", "-p", "@this"], ". pipe": ["-p", "@this"], "wide .": ["<", "-p", "@this"], "deep -c .": ["<", "-u", "@this"], "wide keys": ["<", "@keys.#"]},
    "jql": {"-r .name file": ["-r", '"name"'], ". pipe": ["!"], "lines -r .name": ["<", "-s", "-r", '"name"'], "wide .": ["<", "!"], "array .": ["<", "!"]},
    "dasel": {"-r .name file": ["<", "-i", "json", "name"], ". pipe": ["-i", "json"], "array length": ["<", "-i", "json", "len($root)"], "array .": ["<", "-i", "json"]},
    "rq": {"-r .name file": ["$.name"], "array length": ["-r", "count", "$[*]"], "wide keys": ["-r", "count", "$.*"], "[..]|length": ["-r", "count", "$..*"]},
    "jsift": {"lines -c select": ["n.x", "gt", "0"], "lines -r .name": ["SELECT", "name"]}}
OWN["sd"]["-E swap global"] = ["fn ([a-z]+)_([0-9]+)", "${2} $1"]
OWN["rg"]["-E swap global"] = _RG + ["--passthru", "-r", "$2 $1", "fn ([a-z]+)_([0-9]+)"]
OWN["rg"]["-n gap hits pipe"] = _RG + [GAP]
OWN["/usr/bin/grep"] = {
    "/re/d": ["-v", "foo$"], "-n /re/p pipe": ["config.*user"], "-n gap hits pipe": [GAP],
}
for awk in ("/usr/bin/mawk", "/usr/bin/gawk"):
    OWN[awk] = {
        "s/lit/x/g": ['{gsub(/error/,"fault")}1'], "s/lit/x/g pipe": ['{gsub(/error/,"fault")}1'],
        "s/re/x/g": ['{gsub(/[a-z]*_[0-9]*/,"X")}1'], "s/;$//": ['{sub(/;$/,"")}1'],
        "/re/d": ["!/foo$/"], "-n /re/p pipe": ["/config.*user/"], "-n gap hits pipe": [f"/{GAP}/"],
    }
YQ_COMPACT = ["-p", "json", "-o", "json", "-I", "0", "-N"]
OWN["yq"].update({
    "lines -c select file": YQ_COMPACT + ["select(.n.x > 0)"],
    "array names": ["-p", "json", "-o", "yaml", "-N", ".[] | .name"],
    "array select": YQ_COMPACT + ['.[] | select(.kind == "a" and .score > 50) | {"id":.id,"name":.name}'],
    "group_by": YQ_COMPACT + ['group_by(.kind) | map({"k":.[0].kind,"n":length}) | sort_by(.k)'],
    "[..]|length": YQ_COMPACT + ["[..] | length"],
})
OWN["mlr"] = {
    "-r .name file": ["--ijson", "--onidx", "cut", "-f", "name"],
    "array names": ["--ijson", "--onidx", "cut", "-f", "name"],
    "lines -r .name": ["--ijson", "--onidx", "cut", "-f", "name"],
    "array length": ["--ijson", "--onidx", "count"],
    "lines -c select": ["--ijson", "--ojsonl", "filter", '$n["x"] > 0'],
    "lines -c select file": ["--ijson", "--ojsonl", "filter", '$n["x"] > 0'],
    "array select": ["--ijson", "--ojsonl", "filter", '$kind == "a" && $score > 50', "then", "cut", "-f", "id,name"],
}
OWN["jj"]["array names"] = ["<", "-l", "#.name"]
OWN["jsift"]["lines -c select file"] = ["n.x", "gt", "0"]
def words(t, tier, name, args, how):
    """What rival T is called with for a row, and how its input arrives; None when it sits it out."""
    if t == "bsdsed" and args[0] == "-i": return ["-i", ""] + args[1:], how  # its suffix is a word of its own
    if t == "xq" and how == "file": return args, "in"  # it reads standard input only
    if t == "yq" and tier in ("large", "huge"): return None  # it takes about a tenth of a second for each MB
    if t not in OWN: return args, how
    own = OWN[t](name, tier) if callable(OWN[t]) else OWN[t].get(name)
    if own is None: return None
    return (own[1:], "in") if own[0] == "<" else (own, how)
ENV = {"PATH": "/usr/bin:/bin", "LC_ALL": "C.UTF-8", "HOME": "/tmp"}

SCRATCH = "/dev/shm"
try:
    with tempfile.NamedTemporaryFile(dir=SCRATCH): pass
except OSError:
    SCRATCH = None  # Let tempfile choose a writable directory.

LIMIT = 60  # seconds for a rival's first call in a row; one that needs longer is left out of it
def find(t): return t if t[0] == "/" else os.path.join(A.bin, t)
def run(path, tool, args, src, how, out=None, peak=False, err=None):
    """One call, started as a shell does, without Python's ignored SIGPIPE. Answers seconds, peak MB and the exit code."""
    files = [] if how != "file" else src if isinstance(src, list) else [src]; act = []; feeder = None; close = []
    # Some tools stop at the first match when stdout is /dev/null. Use
    # a real file for every call and check its length outside the timer.
    sink = open(out, "wb") if out else tempfile.TemporaryFile(dir=SCRATCH)
    fd = sink.fileno()
    if how == "pipe":
        r, w = os.pipe(); n = os.path.getsize(src)
        try:
            capacity = fcntl.fcntl(w, fcntl.F_GETPIPE_SZ)
        except (AttributeError, OSError):
            capacity = 0  # Never block preloading a pipe of unknown size.
        if n <= capacity:
            with open(src, "rb") as source: os.write(w, source.read())
        else:
            feeder = os.posix_spawn("/bin/cat", ["cat", src], ENV, file_actions=[(os.POSIX_SPAWN_DUP2, w, 1), (os.POSIX_SPAWN_CLOSE, r)], setsigdef=[signal.SIGPIPE])
        os.close(w)
        act.append((os.POSIX_SPAWN_DUP2, r, 0)); close.append(r)
    else: act.append((os.POSIX_SPAWN_OPEN, 0, src if how == "in" else "/dev/null", os.O_RDONLY, 0))
    act += [(os.POSIX_SPAWN_DUP2, fd, 1), (os.POSIX_SPAWN_OPEN, 2, err or "/dev/null", os.O_WRONLY, 0)]
    argv = [tool] + args + files
    if peak: pr, pw = os.pipe(); act.append((os.POSIX_SPAWN_DUP2, pw, 3)); argv = ["peak", path] + argv; path = os.path.join(A.bin, "peak"); close.append(pw)
    s = time.perf_counter(); pid = os.posix_spawn(path, argv, ENV, file_actions=act, setpgroup=0, setsigdef=[signal.SIGPIPE]); stop = threading.Timer(LIMIT, os.killpg, (pid, 9)) if out else None
    if stop: stop.start()
    _, st, ru = os.wait4(pid, 0); e = time.perf_counter() - s
    if stop: stop.cancel()
    length = os.fstat(fd).st_size
    sink.close()
    for c in close: os.close(c)
    if feeder: os.waitpid(feeder, 0)
    if peak:
        rss, st = map(int, os.read(pr, 99).split()); os.close(pr)
        return e, rss / (1024**2 if sys.platform == "darwin" else 1024), st, length
    return e, 0, st, length
def digest(path, tool, args, src, how):
    """What a call prints, how it ends, and for edits whether every file was really written anew."""
    edits = any(a.startswith(("-i", "-pi")) for a in args) or (tool == "sd" and how == "file"); files = src if isinstance(src, list) else [src]
    if edits: before = [os.stat(f).st_ino for f in files]
    h = hashlib.blake2b()
    with tempfile.NamedTemporaryFile(dir=SCRATCH) as output, tempfile.NamedTemporaryFile() as errors:
        status = os.waitstatus_to_exitcode(run(path, tool, args, src, how, out=output.name, err=errors.name)[2])
        length = os.fstat(output.fileno()).st_size
        stderr = errors.read(4096)
        while block := output.read(1 << 22): h.update(block)
    if edits:
        h.update(b"written" if all(os.stat(f).st_ino != b for f, b in zip(files, before)) else b"untouched")
        for f in files:
            with open(f, "rb") as edited: h.update(edited.read())
    return status, h.hexdigest()[:16], stderr.decode("utf-8", "backslashreplace"), length
def disk(t):
    """The program's size, with the libraries that only it brings along."""
    if sys.platform == "darwin": return None  # No ldd.
    n = os.path.getsize(os.path.realpath(find(t)))
    for l in subprocess.run(["ldd", find(t)], capture_output=True, text=True).stdout.splitlines():
        q = l.split("=>")[-1].split()
        if q and q[0][0] == "/" and not re.search(r"/(ld-linux|libc|libm|libdl|libpthread|librt|libgcc_s)[.-]", q[0]): n += os.path.getsize(os.path.realpath(q[0]))
    return n
def show(x): return f"{x * 1000:.2f}ms" if x < .1 else f"{x * 1000:.0f}ms" if x < 10 else f"{x:.1f}s"
secs = {"tiny": 1.5, "mid": 1.0, "large": 2.5, "huge": 0.1}; done = []
def save(): json.dump({"commit": A.commit, "machine": f"{os.cpu_count()} x {platform.processor() or platform.machine()}", "date": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "set": A.set, "disk": {t: disk(t) for x in TOOLS for t in TOOLS[x] if os.path.exists(find(t))}, "rows": done}, open(A.out, "w"), indent=1)
for tier, name, tool, args, make, how in R:
    if not os.path.exists(find(tool)) or tier not in A.tier.split(",") or (A.only and not re.search(A.only, f"{tool} {name}")): continue
    src = make() if make else None; key = name if tier == "tiny" else name.split(" ", 1)[1]; W = {t: words(t, tier, key, args, how) for t in TOOLS[tool] if os.path.exists(find(t)) and (not A.tools or t in A.tools.split(","))}; who = [t for t in W if W[t]]
    if not who: continue
    a0 = {t: tool if t not in OWN else os.path.basename(t) for t in who}; ref = digest("/usr/bin/" + tool, tool, args, src, how); same = {}; slow = []; answers = {}; failures = {}
    for t in who[:]:
        began = time.time()
        answers[t] = status, digest_out, message, length = digest(find(t), a0[t], W[t][0], src, W[t][1])
        # rg and grep return 1 for no matches. Preserve its actual status, including signals.
        same[t] = ref[0] == 0 and ref[1] == digest_out and ref[3] == length and not message and not ref[2] and (status == 0 or (t in ("rg", "/usr/bin/grep") and status == 1))
        if time.time() - began >= LIMIT: slow.append(t); who.remove(t); same[t] = False
    # Measure peak RSS separately so the time excludes peak's fork and exec.
    T = {t: [] for t in who}; M = {t: 0 for t in who}
    for t in who:
        for _ in range(3 if tier == "tiny" else 1):
            _, m, st, length = run(find(t), a0[t], W[t][0], src, W[t][1], peak=True)
            M[t] = max(M[t], m)
            if os.waitstatus_to_exitcode(st) != answers[t][0] or length != answers[t][3]:
                same[t] = False
                failures.setdefault(t, []).append([os.waitstatus_to_exitcode(st), length])
    end = time.perf_counter() + (A.secs or secs[tier]) * len(who); n = 0
    while who and (time.perf_counter() < end or n < (5 if tier in ("tiny", "mid") else 3)):
        for t in (who if n % 2 == 0 else reversed(who)):
            e, _, st, length = run(find(t), a0[t], W[t][0], src, W[t][1])
            T[t].append(e * 1000)
            if os.waitstatus_to_exitcode(st) != answers[t][0] or length != answers[t][3]:
                same[t] = False
                failures.setdefault(t, []).append([os.waitstatus_to_exitcode(st), length])
        n += 1
    med = {t: statistics.median(v) / 1000 for t, v in T.items()}; opp = [t for t in who if t not in (tool, tool + "-base", tool + "-compat") and same[t]]
    row = {"tier": tier, "tool": tool, "row": name, "runs": n, "ms": {t: med[t] * 1000 for t in who}, "mb": M, "same": same, "slow": slow,
           "samples_ms": T, "unexpected_status_or_length": failures, "reference": ref, "answers": answers, "commands": {t: W[t] for t in answers}}
    if same.get(tool) and opp:
        b = min(opp, key=lambda t: med[t]); row["best"] = "original" if b == "/usr/bin/" + tool else os.path.basename(b); row["times"] = med[b] / med[tool]
        mb = min((M[t] for t in opp if M[t] > 0), default=None)
        row["memory"] = mb / M[tool] if mb is not None and M[tool] > 0 else None
    memory = {t: f"{M[t]:.1f}M" if M[t] > 0 else "unknown" for t in who}
    done.append(row); save(); print(f"{tool:3} {name:22}", " ".join(f"{('orig' if t == '/usr/bin/' + tool else os.path.basename(t))}{'' if same[t] else '!'} {show(med[t])}/{memory[t]}" for t in who), f"| {row['times']:.2f}x of {row['best']}, memory {format(row['memory'], '.2f') + 'x' if row['memory'] is not None else 'unknown'}" if "times" in row else "", flush=True)
t = [r for r in done if "times" in r]
if t: print("rows", len(t), "time lost", sum(r["times"] < 1 for r in t), "memory lost", sum(r["memory"] is not None and r["memory"] < 1 for r in t))
