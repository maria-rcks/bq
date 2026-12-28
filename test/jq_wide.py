"""Objects with many keys, some of them twice, also inside each other, through every filter that has to
know whether a key comes twice. jq_wide.py OLD NEW SECONDS WORKERS [SEED]"""
import os, random, subprocess, json, sys, tempfile, time, multiprocessing as mp
OLD, NEW = sys.argv[1:3]; SECS, WORKERS = float(sys.argv[3]), int(sys.argv[4]); SEED = int(sys.argv[5]) if len(sys.argv) > 5 else int(time.time())
F = [["length"], ["keys|length"], ["keys_unsorted|length"], ["."], ["-c", "."], ["-cS", "."], ["-c", "keys"], ["keys_unsorted"], ["-c", "keys_unsorted"], ["-c", "select(.k1!=null)"], ["-c", "select(.k1==null)"], [".k1"], ["-c", ".k1=5"], ["-c", "del(.k2)"], ["-c", ".[]?"], ["-c", "to_entries|length"], ["-c", "[.[]?|objects]|length"], ["-c", "{k1,k3}"], ["-c", "with_entries(.)"], ["-s", "length"], ["-sc", "map(.k1)"], ["[..]|length"]]
def obj(r, depth=0):
    k = r.choice([0, 1, 2, 31, 32, 33, 34, 64, 65, 500, 1023, 1024, 1025, 2049, 5000] if depth == 0 else [0, 2, 31, 32, 33, 40, 300]); keys = [r.choice(["k%d", "k%d", "key_%d", "%d", "a long key name number %d", "\u00e9%d", "q\"%d"]) % r.randrange(r.choice([k * k + 9, 10**9, max(k, 1) * 50])) for _ in range(k)]
    if r.random() < .6: keys = list(dict.fromkeys(keys))
    out = []
    for x in keys:
        v = r.choice(["1", "null", "[1,2]", '{"a":1,"a":2}', '"x"', '"a\\nb"', "1.50", "{}"]) if depth > 1 or r.random() > 3 / (k + 1) else obj(r, depth + 1) if r.random() < .7 else "[" + obj(r, depth + 1) + "," + obj(r, depth + 1) + "]"
        q = json.dumps(x, ensure_ascii=r.random() < .5); out.append((q if r.random() > .02 else q.replace("k", "\\u006b", 1)) + ":" + v)
    return "{" + r.choice([",", ",", ", ", ",\n"]).join(out) + "}"
def child(w, q):
    r = random.Random(SEED * 1000 + w); end = time.time() + SECS; n = 0; bad = []
    while time.time() < end and len(bad) < 5:
        s = r.choice(["\n", " ", ""]).join(obj(r) if r.random() < .8 else "[" + obj(r) + "]" for _ in range(r.choice([1, 1, 2, 3]))) + r.choice(["", "\n"])
        for f in r.sample(F, 6):
            a, b = (subprocess.run(["jq", *f], executable=e, input=s.encode(), capture_output=True) for e in (OLD, NEW)); n += 1
            if (a.returncode, a.stdout, a.stderr) != (b.returncode, b.stdout, b.stderr): bad.append((f, len(s), a.returncode, b.returncode, len(a.stdout), len(b.stdout), a.stderr[:100], b.stderr[:100])); open(f"/tmp/wide-{SEED}-{w}-{len(bad)}", "w").write(s)
    q.put((n, bad))
if __name__ == "__main__":
    q = mp.Queue(); ps = [mp.Process(target=child, args=(w, q)) for w in range(WORKERS)]; [p.start() for p in ps]; res = [q.get() for _ in ps]; [p.join() for p in ps]; bad = [b for x in res for b in x[1]]
    # The next key after 131,072 splits the hash buffer. Check duplicates on
    # either side of that split and validate the values even after a match.
    prefix = b"{" + b",".join(b'"k%d":0' % i for i in range(131072))
    checks = 0
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "object.json")
        env = os.environ | {"HOME": d, "BLOOD_JQ_ORIGINAL": os.path.join(d, "missing")}
        for tail in (b'}', b',"end":1}', b',"k0":1}', b',"end":1,"end":2}', br',"\u006b1":1}',
                     b',"a":-0.5e2,"b":true,"c":null,"d":"ok"}', b',"bad":1e+}', b',"bad":',
                     b',"end":1,"bad":[0,]}', b',"k0":1,"bad":{"x":', b',"end":1}\n{"k":1,"k":2}'):
            data = prefix + tail
            with open(path, "wb") as out:
                out.write(data)
            for f in ("keys|length", "keys_unsorted|length", "length"):
                for pipe in (False, True):
                    args = ["jq", f] + ([] if pipe else [path])
                    a, b = (subprocess.run(args, executable=e, env=env, capture_output=True,
                                           input=data if pipe else b"") for e in (OLD, NEW))
                    checks += 1
                    if (a.returncode, a.stdout, a.stderr) != (b.returncode, b.stdout, b.stderr):
                        bad.append((f, pipe, tail, a.returncode, b.returncode, a.stdout, b.stdout, a.stderr, b.stderr))
    print("seed", SEED, "wide cases", sum(x[0] for x in res) + checks, "different", len(bad)); [print("  ", *b) for b in bad[:8]]; sys.exit(bool(bad))
