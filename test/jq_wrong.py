"""Filters, options and input that are broken a little: OLD and NEW must refuse the same ones, with the same
output, message and exit code. jq_wrong.py OLD NEW SECONDS WORKERS [SEED]"""
import multiprocessing as mp, os, random, resource, shutil, subprocess, sys, tempfile, time
OLD, NEW = [os.path.abspath(x) for x in sys.argv[1:3]]; SECS, WORKERS = float(sys.argv[3]), int(sys.argv[4]); SEED = int(sys.argv[5]) if len(sys.argv) > 5 else int(time.time())
F = r""".|.a|.a.b|.[]|.[0]|.[-1]|.[1:]|.[:2]|.["a"]|."a"|.a[]|.a?|.[]?|..|.. \| numbers|keys|length|map(.a)|map(select(.a > 1))|select(.a == "x")|.a // "none"|.a as $x \| $x|. as [$a, $b] \| $a|. as {a: $x} \| $x|. as {$a} \| $a|{a, b: .c}|{(.a|tostring): 1}|{"a b": 2}|{$__loc__}|[.[] \| .a]|if .a then 1 else 2 end|if . then 1 elif .b then 2 else 3 end|if .a then 1 end|try error("x") catch .|try .a.b|.a = 1|.a \|= . + 1|.a += 1|.a //= 3|del(.a)|to_entries|from_entries|with_entries(.value \|= tostring)|reduce .[] as $x (0; . + $x)|foreach .[] as $x (0; . + 1; [$x, .])|def f(x): x + 1; f(1)|def f: 1; f|def f($a; $b): $a + $b; f(1; 2)|label $out \| 1, break $out|limit(2; .[])|first(.[])|"\(.a) b"|"a\tb\u00e9"|@base64|@json "x\(.)"|@csv|@tsv|test("a")|test("a"; "i")|capture("(?<x>a)")|sub("a"; "b")|gsub("[a-z]"; "")|split(",")|join(",")|ascii_downcase|ltrimstr("a")|tonumber|tostring|type|sort_by(.a)|group_by(.a)|unique|min_by(.a)|add|any|all|range(3)|range(0; 10; 3)|[limit(3; repeat(1))]|input|inputs|$ENV.HOME|env.HOME|$x|$named|todate|fromdate|-1|-.a|1 + 2 * 3 % 4|1 / 0|.a and .b|not|. == null|"a" * 3|[1,2] - [2]|{} + {a: 1}|{a: {b: 1}} * {a: {c: 2}}|walk(.)|paths|getpath(["a","b"])|setpath(["a"]; 1)|tojson|fromjson|implode|explode|splits("a")|ascii|@text|@uri|@sh|@html|infinite|nan|input_line_number|halt|halt_error|error|error(null)|$__prog_args|ltrimstr(1)|has("a")|has(0)|in({a: 1})|inside([1])|contains([1])|index("a")|flatten|flatten(-1)|floor|sqrt|pow(2; 3)|log|tojson \| fromjson|limit(0; 1)|until(. > 100; . * 2)|while(. < 10; . + 1)|.[1.5]|.[null]|.["a","b"]|.[.a]|# comment|. # comment|import "a" as a; .|include "a"; .|?//|. as [$a] ?// $a \| $a""".replace("\\|", "\0").split("|")
F = [f.replace("\0", "|") for f in F]
P = list("[](){}|,.:;$\"'\\?/*+-%=<>!#@ \n") + ["//", "|=", "==", "..", "?//", "\\(", "\\u12", "\\q", " as ", " and ", " or ", " end", " then ", "if ", "try ", "def f: ", "reduce ", "$x", "$y", "f", ".a", "1", "0x1", "1e", "1e999", "00", ".5", "5.", "\"", "\u00e9", "__loc__", "foo", "foo(1)", "map", "length(1)", "@foo", "@base64d", "..a", ".[", "]", "&", "~", "^", "`", "\\"]
D = ['{"a":1,"b":[1,2,{"c":"x,y"}],"c":null}', '[{"a":3},{"a":1},{"a":"x"}]', '"a,b"', '5', 'null', '[]', '{}', '[1,2,3]', '{"a":{"b":2}}', 'true false', '1\n2\n3', '{"a":"\\u00e9"}', '"2015-03-05T23:51:47Z"', '[["a",1]]', '']
B = ["{", "}", "[", "]", ",", ":", "\"", "'", "\\", "\\u12", "\\ud800", "nul", "NaN", "nan", "tru", "1.", "-", "+1", "01", "1e", "\n", "\x00", "\x01", "\ufeff", "\u00e9", "//", "#", " ", "Infinity", "-nan", "1e1000"]
O = [["-c"], ["-r"], ["-j"], ["-s"], ["-n"], ["-e"], ["-S"], ["-R"], ["-Rs"], ["--tab"], ["--indent", "3"], ["--indent", "9"], ["--indent", "-1"], ["--indent", "x"], ["--indent"], ["--arg", "x", "1"], ["--arg", "x"], ["--arg"], ["--argjson", "x", "{\"a\":1}"], ["--argjson", "x", "{a"], ["--argjson", "x"], ["--args"], ["--jsonargs"], ["--foo"], ["-z"], ["-cr"], ["-cz"], ["--raw-output"], ["--raw-outpu"], ["-h"], ["--rawfile", "x", "none"], ["--slurpfile", "x", "none"], ["--exit-status"], ["-a"], ["-C"], ["-M"], ["--seq"], ["--stream"], ["-f"], ["-L"], ["--"], ["--unbuffered"], ["--raw-output0"], ["--ascii-output"], ["--build-configuration"]]
def hurt(r, s, parts, times):
    for _ in range(times):
        i = r.randrange(len(s) + 1); k = r.random()
        if k < .35 and s: s = s[:i] + s[i + 1:]
        elif k < .75: s = s[:i] + r.choice(parts) + s[i:]
        elif k < .9 and s: j = min(len(s), i + r.randint(1, 5)); s = s[:i] + s[i:j] * 2 + s[j:]
        elif s: j = r.randrange(len(s) + 1); a, b = min(i, j), max(i, j); s = s[:a] + s[b:]
    return s
def child(w, q):
    r = random.Random(SEED * 1000 + w); d = tempfile.mkdtemp(prefix="jw", dir="/dev/shm"); os.chdir(d); end = time.time() + SECS; n = refused = 0; bad = []
    while time.time() < end and len(bad) < 8:
        f = r.choice(F)
        if r.random() < .4: f = r.choice(["({}) |= {}", "({}) = {}", "path({})", "del({})", "{} + {}", "{} * {} - 1", "{} == {}", "{} and {}", "{} or {} // 1", "[{}, {}]", "[{} | {}]", "{a: ({}), b: ({})}", "try ({}) catch {}", "({})? // {}", "{} as $x | {}", "reduce ({}) as $x (0; {})", "foreach .[]? as $x ({}; {})", "first({}), {}", "[limit(3; {})]", "def f: {}; f | {}", "label $l | {}, break $l, {}", "-({})", "[.[]? | {}]", "({})[{}]", "{} |= {} // 1"]).replace("{}", f, 1).replace("{}", r.choice(F), 1)
        elif r.random() < .4: f = r.choice(["{} | {}", "{}, {}", "[{}] | {}", "({}) | {}", "{} // {}", "if {} then {} else . end"]).replace("{}", f, 1).replace("{}", r.choice(F), 1)
        f = hurt(r, f, P, r.choice([0, 1, 1, 1, 2, 3])).replace("\0", "").replace("now", "nan"); t = r.choice(D)
        if r.random() < .3: t = hurt(r, t, B, r.randint(1, 2))
        o = [x for _ in range(r.choice([0, 0, 1, 1, 2, 3])) for x in r.choice(O)]; pipe = r.random() < .5; a = o + [f] + ([] if pipe else ["f"]); res = []
        if r.random() < .05: a = [f] + o + ([] if pipe else ["f"])
        if r.random() < .03: a = [x for x in a if x != f]
        open("f", "wb").write(t.encode("utf8", "surrogatepass"))
        for b in (OLD, NEW):
            try:
                p = subprocess.run(["jq"] + a, executable=b, env={"PATH": "/nonexistent", "LC_ALL": "C.UTF-8", "HOME": "/x"}, input=open("f", "rb").read() if pipe else b"", capture_output=True, timeout=3, preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_AS, (4 << 30, 4 << 30)))
                res.append(("still running",) if p.returncode < 0 else (p.returncode, p.stdout, p.stderr))
            except (subprocess.TimeoutExpired, ValueError): res.append(("still running",))
        n += 1; refused += res[0][0] not in (0, "still running")
        if res[0] != res[1]: bad.append((a, pipe, t, *res))
    os.chdir("/"); shutil.rmtree(d); q.put((n, refused, bad))
if __name__ == "__main__":
    q = mp.Queue(); ps = [mp.Process(target=child, args=(w, q)) for w in range(WORKERS)]; [p.start() for p in ps]; res = [q.get() for _ in ps]; [p.join() for p in ps]; bad = [b for x in res for b in x[2]]
    print("seed", SEED, "calls", sum(x[0] for x in res), "refused by the original", sum(x[1] for x in res), "different", len(bad))
    for a, p, t, x, y in sorted(bad, key=lambda b: len(str(b[0])))[:16]: print(a, "pipe" if p else "file", repr(t), "\n   old", *(str(v)[:260] for v in x), "\n   new", *(str(v)[:260] for v in y))
    sys.exit(bool(bad))
