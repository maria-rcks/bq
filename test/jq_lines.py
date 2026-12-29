"""Files of JSON lines big enough for several cores: OLD beside NEW, with odd lines in random places,
where the parallel part has to stop and the ordinary loop goes on.
jq_lines.py OLD NEW SECONDS WORKERS [SEED]"""
import sys, os, random, subprocess, time, json, tempfile, shutil, multiprocessing as mp
OLD, NEW = sys.argv[1:3]; SECS, WORKERS = float(sys.argv[3]), int(sys.argv[4]); SEED = int(sys.argv[5]) if len(sys.argv) > 5 else int(time.time())
FILTERS = [".name", ".n.x", ".", "select(.n.x>0)", "select(.id>500)", "select(.name==\"foo\")", "{id,name}", "select(.id>5)|.name", ".n", ".tags", "select(.n.x>0)|{id,x:.n.x}", ".name|length", "\"\\(.id) \\(.name)\"", ".id,.name", ".tags[0]", "[.id,.name]|@tsv", "with_entries(.)", "keys", ".id+1", ".n.x==1", "select(.ok)", "select(.name|test(\"o\"))"]
FLAGS = [["-c"], ["-c"], ["-r"], [], ["-r", "-c"], ["-j"], ["-e"], ["-ce"], ["-cS"], ["-s", "-c"], ["-a"], ["--tab"], ["-c", "--unbuffered"]]
ODD = ["", "   ", "5", "null", "\"text\"", "[1,2]", "[]", "{}", "{\"id\":1} {\"id\":2}", "{\"id\":1}{\"id\":2}", "{\"id\":1,\n\"name\":\"two lines\"}", "{\n  \"id\": 7,\n  \"n\": {\n    \"x\": 3\n  }\n}", "{\"id\":1,\"id\":2,\"name\":\"twice\"}", "{\"name\":\"del \x7f\"}", "{\"name\":\"\\u00e9 \\ud83d\\ude00 \\/\"}", "{\"name\":\"\\ud800\"}", "{\"n\":5}", "{\"n\":\"text\",\"id\":3}", "{\"id\":\"9\",\"name\":7}", "{\"id\":1e1000,\"name\":\"big\"}", "{\"id\":100000000000000000000,\"name\":null}", "{\"id\":1.10,\"name\":\"zero\"}", "{\"id\":1", "{bad}", "nan", "tru", "{\"id\":1,}", "{\"name\":\"tab\there\"}", "{\"na\\u006de\":\"key\"}", "\ufeff{\"id\":1}", "{\"id\":1}\r", "\r", "{\"id\":1}#x", "{\"name\":\"" + "long " * 5000 + "\"}", "{\"name\":\"" + "x" * 300000 + "\",\"id\":600}", "[" * 300 + "]" * 300] + ["{\"id\":\"" + "y" * n + "\"}" + t for n in (4080, 4084, 4085, 4086, 8180, 12275, 70000) for t in ("[1]", " [1] {\"id\":3}", "")]
def line(r):
    s = json.dumps({"id": r.randint(1, 1000), "name": r.choice(["foo", "bar baz", "caf\u00e9", "a \"b\"", "two\nlines", "", "\u65e5\u672c", "back\\slash"]), "ok": r.random() < .5, "tags": [r.choice("abc") for _ in range(r.randint(0, 3))], "n": {"x": r.randint(-3, 3), "note": r.choice([None, "x", "a\tb"])}, "f": r.choice([1.5, 0.001, 1e-7, 1e17, 100.0, -0.0])}, ensure_ascii=r.random() < .3, separators=r.choice([(",", ":"), (",", ":"), (", ", ": ")]))
    return s
def text(r):
    n = r.choice([524288, 524289, 600000, 900000, 1500000, 2097152 + r.randint(-9, 9), 5000000, 17000000 if r.random() < .15 else 700000]); few = [line(r) for _ in range(r.choice([5, 60, 900]))]; out = []; size = 0
    while size < n: k = r.choice(few); out.append(k); size += len(k.encode()) + 1
    for _ in range(r.choice([0, 0, 0, 1, 1, 2, 9])): out.insert(int(len(out) * r.choice([0, r.random(), r.random(), r.random(), 1])), r.choice(ODD))
    b = "\n".join(out).encode() + r.choice([b"\n", b"\n", b"", b"\n\n", b"  \n"])
    if r.random() < .06: i = r.randrange(len(b)); b = b[:i] + r.choice([b"\xff", b"\xed\xa0\x80", b"\0", b"\x7f"]) + b[i:]
    return b"\xef\xbb\xbf" + b if r.random() < .05 else b
def call(b, a, d, stdin):
    try: p = subprocess.run(["jq"] + a, executable=b, cwd=d, env={"PATH": "/usr/bin:/bin", "LC_ALL": "C.UTF-8", "HOME": "/x"}, stdin=open(d + "/" + stdin, "rb") if stdin else subprocess.DEVNULL, capture_output=True, timeout=60)
    except subprocess.TimeoutExpired: return "timeout", b"", b""
    return p.returncode, p.stdout, p.stderr
def child(w, q):
    r = random.Random(SEED * 1000 + w); d = tempfile.mkdtemp(prefix="jl", dir="/dev/shm"); end = time.time() + SECS; n = 0; bad = []
    while time.time() < end and len(bad) < 4:
        open(d + "/f", "wb").write(text(r))
        for _ in range(5):
            a = r.choice(FLAGS) + [r.choice(FILTERS)]; stdin = None if r.random() < .85 else "f"; x, y = (call(b, a + ([] if stdin else ["f"]), d, stdin) for b in (OLD, NEW)); n += 1
            if x != y and x[0] != "timeout": bad.append((a, stdin, os.path.getsize(d + "/f"), x, y, shutil.copy(d + "/f", f"/tmp/lines-{SEED}-{w}-{len(bad)}")))
    shutil.rmtree(d); q.put((n, bad))
if __name__ == "__main__":
    q = mp.Queue(); ps = [mp.Process(target=child, args=(w, q)) for w in range(WORKERS)]; [p.start() for p in ps]; res = [q.get() for _ in ps]; [p.join() for p in ps]; bad = [b for x in res for b in x[1]]
    # Selected objects must keep input order and last-key-wins semantics,
    # whether copied directly or compacted after the predicate matches.
    picked = br'{"n":{"x":1},"id":0}' + b"\n"
    skipped = br'{"n":{"x":-1}}' + b"\n"
    cases = [
        b'{"n":{"x":1,"x":0}}\n{"n":{"x":0,"x":1}}\n{"n":{"x":2},"n":{}}\n{"n":null}\n{}',
        b'{"n":{"x":1,"\\u0078":0}}\n{"n":{"x":0},"\\u006e":{"x":1}}\n{"n":{"x":1},"id":0,"id":1}',
        b'{"n":{"x":-0.5}}\n{"n":{"x":0.25}}\n{"n":{"x":null}}\n{"n":{"x":1},"o":{"k":1,"k":2}}',
        b'{ "n": { "x": 2 }, "t": "a \\u00e9 \\/" }\n{"n":{"x":1},"t":"\\u0061","t":"b"}',
        # Slide escapes across block boundaries. Spaces inside strings stay,
        # including in keys and after escaped backslashes and quotes.
        b"\n".join(json.dumps({"n": {"x": 1}, "a b": [" " * i + '\\" a b ', " x  y "],
                               "tail": "a\tb\nc"}).encode() for i in range(65)),
        b'{\r\n\t"n" : {"x":1}, "z": [ 2,  3 ], "x y": " spaces " }\n{"n": {"x":1}, "k": 1, "k":2}',
        b'{"n":{"x":1},"bad":[0,]}', b'{"n":{"x":-1},"bad":', br'{"n":{"x":2},"bad":"\q"}',
        # Cross several 256 KiB parts with ordered rows. v690 and v2502 set
        # the same two Bloom masks. Only the last row has a duplicate.
        b"\n".join(b'{"n":{"x":1},"v690":%d,"v2502":2}' % i for i in range(24000))
        + b'\n{"n":{"x":1},"v690":0,"v2502":2,"v690":3}',
    ]
    checks = 0
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "rows")
        env = {"LC_ALL": "C.UTF-8", "HOME": d, "BLOOD_JQ_ORIGINAL": path + ".missing"}
        for body in cases:
            for start in (picked, skipped * 40):
                data = start + body + b"\n" + picked
                with open(path, "wb") as out:
                    out.write(data)
                for pipe in (False, True):
                    args = ["jq", "-ce", "select(.n.x>0)"] + ([] if pipe else [path])
                    a, b = (subprocess.run(args, executable=e, env=env, capture_output=True,
                                           input=data if pipe else b"") for e in (OLD, NEW))
                    checks += 1
                    old, new = [(p.returncode, p.stdout, p.stderr) for p in (a, b)]
                    if old != new:
                        bad.append((args, "pipe" if pipe else None, len(data), old, new, body))
    print("seed", SEED, "cases", sum(x[0] for x in res) + checks, "different", len(bad))
    for a, how, size, x, y, kept in bad[:8]:
        j = next((i for i, (p, q) in enumerate(zip(x[1], y[1])) if p != q), min(len(x[1]), len(y[1])))
        print(a, how or "file", size, "exit", x[0], y[0], "at", j, "of", len(x[1]), len(y[1]), "\n   old", x[1][max(0, j - 40):j + 60], x[2][-150:], "\n   new", y[1][max(0, j - 40):j + 60], y[2][-150:])
    sys.exit(bool(bad))
