"""How output flows and what is left unread: old beside new. jq_flow.py OLD NEW, both run as `jq`."""
import os, subprocess, sys, time, tempfile, concurrent.futures as cf
OLD, NEW = sys.argv[1:3]
ENV = {"PATH": "/usr/bin:/bin", "LC_ALL": "C.UTF-8", "HOME": "/h"}
def start(b, a, **k): return subprocess.Popen(["jq", *a], executable=b, env=ENV, **k)
def live(b, a, pieces):
    p = start(b, a, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    os.set_blocking(p.stdout.fileno(), False); got, trail = b"", []
    for x in pieces:
        try: p.stdin.write(x); p.stdin.flush()
        except BrokenPipeError: break
        time.sleep(.06)
        try: got += os.read(p.stdout.fileno(), 1 << 20)
        except BlockingIOError: pass
        trail.append(len(got))
    os.set_blocking(p.stdout.fileno(), True)
    try: rest = p.communicate()[0]
    except BrokenPipeError: rest = p.stdout.read(); p.wait()
    return trail, got + rest, p.returncode
rows = b"".join(b'{"id":%d,"name":"row number %d","tags":["a","b"]}\n' % (i, i) for i in range(2500))
def cut(n): return [rows[i:i + n] for i in range(0, min(len(rows), n * 10), n)]
bad = 0
jobs = [(a, p) for a in ([".id"], ["-c", "."], ["."], ["-r", ".name"], ["-c", "select(.id%2==0)|.tags"], [".id.x"], ["-c", ".id, (.name|tonumber)"], ["--unbuffered", ".id"], ["-s", "length"], ["-n", "inputs.id"], ["-R", "."], ["-c", ".id,.nope.a,error(.name)"])
        for p in (cut(700), cut(4096), cut(9000), [rows[:4096], b"{", b"}\n", b"}\n", b"1\n"])]
with cf.ThreadPoolExecutor(12) as pool:
    for (a, p), x, y in pool.map(lambda c: (c, live(OLD, *c), live(NEW, *c)), jobs):
        if x != y: bad += 1; print("FLOW", a, len(p[0]), "old", x[0], x[2], len(x[1]), "new", y[0], y[2], len(y[1]))
def shared(b, a, data, pipe):
    if pipe:
        r, w = os.pipe(); os.write(w, data); os.close(w)
    else:
        f = tempfile.TemporaryFile(); f.write(data); f.seek(0); r = os.dup(f.fileno()); os.lseek(r, 0, 0)
    p = start(b, a, stdin=r, stdout=subprocess.PIPE, stderr=subprocess.PIPE); o = p.communicate(); rest = b""
    while x := os.read(r, 1 << 16): rest += x
    os.close(r); return o, p.returncode, len(rest)
stops = [["-n", "input"], ["-n", "first(inputs)"], ["-n", "1"], ["halt"], ["-c", "., halt"], ["-n", "input, halt"], ["-n", "[limit(3;inputs)]|length"], ["error"], ["halt_error"], ["-n", "try input catch ., input"], ["."], ["-c", ".id"], ["-s", "length"], ["-n", "input_line_number, input, input_line_number"]]
n = 0
for a in stops:
    for d in (rows[:40000], b"1\n2\n3\n", b"1 2 3", b"", b"1\n]\n2\n", rows[:4090] + b"\n12345\n6\n", rows[:20000] + b'{"a" 1}\n' + rows[:9000], b"[" + b"1," * 5000 + b"]]" + b" " * 9000 + b"\n7\n", b"1\n[1,\n2 3]\n4\n"):
        for pipe in (True, False):
            n += 1; x, y = shared(OLD, a, d, pipe), shared(NEW, a, d, pipe)
            if x != y: bad += 1; print("LEFT", a, len(d), "pipe" if pipe else "file", "old", x[1], x[2], x[0][1][:70], "new", y[1], y[2], y[0][1][:70])
print("live", len(jobs), "shared", n, "different", bad); sys.exit(bad > 0)
