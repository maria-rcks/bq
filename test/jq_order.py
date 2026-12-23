"""Every pair and every triple of jq's operators beside each other without brackets, and the words that take
an expression among them. jq_order.py OLD NEW [WORKERS] [THREES]
The values are chosen so that another reading gives another answer. THREES is how many of a thousand
triples with the words to take; pairs and triples of plain operators are always complete."""
import collections, concurrent.futures as cf, itertools, os, random, subprocess, sys
OLD, NEW = [os.path.abspath(x) for x in sys.argv[1:3]]; WORKERS = int(sys.argv[3]) if len(sys.argv) > 3 else 8; THREES = int(sys.argv[4]) if len(sys.argv) > 4 else 1000
OPS = ["|", ",", "//", "=", "|=", "+=", "-=", "*=", "/=", "%=", "//=", "or", "and", "==", "!=", "<", "<=", ">", ">=", "+", "-", "*", "/", "%"]
DATA = '{"a":7,"b":null,"c":3,"d":false,"e":[2,5],"f":{"a":4}}'
# what may stand between two operators: a path, so that assignments can work, or a number
SETS = [(".a", ".b", ".c", ".a"), (".b", ".c", ".a", ".d"), (".d", "2", ".a", "3"), (".c", ".a", "5", ".b"), ("7", "2", "3", "2")]
# words and signs that take an expression before, after or around them
BEFORE = ["-", "try ", "def f: .a; ", ". as $x | ", ". as {$a} | ", "reduce .e[] as $x (0; . + $x) ", "if .d then 1 else .c end ", "label $l | ", "[.e[]] | .[] as $y | ", "foreach .e[] as $x (0; . + $x) ", "try error(\"x\") catch ", "- -", "not | ", ".. | numbers | ", "(.a, .c) as $x | "]
AFTER = ["?", " as $x | $x", " | -.", " as $x | $x + 1", " catch 9", "?//1", " | not", "..", "[0]", ".a", "[]?", " as [$x] | $x", " as [$x] ?// $x | $x"]
def filters():
    for s in SETS:
        for a in OPS: yield f"{s[0]} {a} {s[1]}"
        for a, b in itertools.product(OPS, OPS): yield f"{s[0]} {a} {s[1]} {b} {s[2]}"
    for s in SETS[:2]:
        for a, b, c in itertools.product(OPS, OPS, OPS): yield f"{s[0]} {a} {s[1]} {b} {s[2]} {c} {s[3]}"
    r = random.Random(1)
    for s in SETS[:3]:
        for w in BEFORE:
            yield f"{w}{s[0]}"
            for a in OPS:
                yield f"{w}{s[0]} {a} {s[1]}"; yield f"{s[0]} {a} {w}{s[1]}"
                for b in OPS:
                    for f in (f"{w}{s[0]} {a} {s[1]} {b} {s[2]}", f"{s[0]} {a} {w}{s[1]} {b} {s[2]}", f"{s[0]} {a} {s[1]} {b} {w}{s[2]}"):
                        if r.randrange(1000) < THREES: yield f
        for w in AFTER:
            yield f"{s[0]}{w}"
            for a in OPS:
                yield f"{s[0]} {a} {s[1]}{w}"; yield f"{s[0]}{w} {a} {s[1]}"
                for b in OPS:
                    for f in (f"{s[0]}{w} {a} {s[1]} {b} {s[2]}", f"{s[0]} {a} {s[1]}{w} {b} {s[2]}"):
                        if r.randrange(1000) < THREES: yield f
        for w, v in itertools.product(BEFORE, AFTER):
            yield f"{w}{s[0]}{v}"
            for a in OPS: yield f"{w}{s[0]}{v} {a} {s[1]}"; yield f"{w}{s[0]} {a} {s[1]}{v}"; yield f"{s[0]} {a} {w}{s[1]}{v}"
ENV = {"PATH": "/nonexistent", "LC_ALL": "C.UTF-8", "HOME": "/x"}
def run(b, f):
    try: p = subprocess.run(["jq", "-c", f], executable=b, env=ENV, input=DATA.encode(), capture_output=True, timeout=10)
    except subprocess.TimeoutExpired: return ("still running",)
    return p.returncode, p.stdout, p.stderr
def one(f): return f, run(OLD, f), run(NEW, f)
if __name__ == "__main__":
    seen = list(dict.fromkeys(filters())); bad = []; ends = collections.Counter()
    with cf.ThreadPoolExecutor(WORKERS) as P:
        for f, x, y in P.map(one, seen, chunksize=50):
            ends[x[0]] += 1
            if x != y: bad.append((f, x, y))
    print("filters", len(seen), "different", len(bad), "exits of the original", dict(ends))
    silent = [b for b in bad if b[2][0] == 0 and b[1][:2] != b[2][:2]]; print("answered differently without an error", len(silent))
    for f, x, y in (silent + [b for b in bad if b not in silent])[:24]: print("  ", f, "\n      old", *(str(v)[:150] for v in x), "\n      new", *(str(v)[:150] for v in y))
    sys.exit(bool(bad))
