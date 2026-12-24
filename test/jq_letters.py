"""Which characters outside ASCII an ASCII pattern with the flag `i` can touch in jq: every character of Unicode against
every text of one, two and three ASCII letters, and against sets. Only those in `folding_letter` (sure.blood) may.
jq_letters.py JQ [WORKERS]"""
import concurrent.futures as cf, itertools, json, os, string, subprocess, sys
JQ = sys.argv[1]; W = int(sys.argv[2]) if len(sys.argv) > 2 else 8
KNOWN = {0xDF, 0x17F, 0x1E9E, 0x212A, *range(0xFB00, 0xFB07)}
CHARS = [c for c in range(0x80, 0x110000) if not 0xD800 <= c < 0xE000 and c not in KNOWN]
DATA = json.dumps("\n" + "\n".join(map(chr, CHARS)) + "\n", ensure_ascii=False).encode()
ODD = json.dumps("\n" + "\n".join(map(chr, sorted(KNOWN))) + "\n").encode()
def ask(f, data, arg):
    p = subprocess.run([JQ, "-c", "--argjson", "p", json.dumps(arg), f], input=data, capture_output=True, env={"PATH": "/usr/bin:/bin", "HOME": "/x"}); assert p.returncode == 0, p.stderr[-300:]; return json.loads(p.stdout)
FOUND = '. as $s | [$p[] | . as $q | select($s | test($q; "i"))]'
letters = string.ascii_lowercase; plain = [*letters, *string.digits, *(map("".join, itertools.product(letters, repeat=2))), *(map("".join, itertools.product(letters, repeat=3)))]
sets = [f"[{a}]" for a in letters] + ["[a-z]", "[A-Z]", "[0-9a-z_-]"]
# In a set that leaves letters out no other character may be missing: this finds one after the end of a line that the set doesn't take.
out = [f"\\n(?![^\\n{a}])." for a in [*letters, "a-z", "A-Z", "a-z0-9_.-"]]
parts = [plain[i::W * 4] for i in range(W * 4)] + [sets, out]
with cf.ThreadPoolExecutor(W) as pool:
    hits = [x for r in pool.map(lambda p: ask(FOUND, DATA, p), parts) for x in r]; odd = [x for r in pool.map(lambda p: ask(FOUND, ODD, p), parts) for x in r]
print("characters", len(CHARS), "patterns", len(plain) + len(sets) + len(out), "that the known letters answer to", len(odd), "different", len(hits))
if hits or not odd: print(hits[:40]); sys.exit(1)
