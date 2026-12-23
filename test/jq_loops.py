"""Loops longer than a million rounds, documents with over a million values, and loops that never end:
OLD beside NEW. jq_loops.py OLD NEW   Needs about 4 GB of memory."""
import subprocess, sys, concurrent.futures as cf
OLD, NEW = sys.argv[1:3]
open("/tmp/big.json", "w").write("[" + ",".join(["[1,2]"] * 500000) + "]")
C = [["-n", f] for f in ["0|until(.>=1000000;.+1)", "0|until(.>=2500000;.+1)", "[0,5]|map(until(.>=1200000;.+1))", "[0|while(.<1500000;.+1)]|length", "last(0|while(.<1500000;.+1))", "[limit(1200000;0|while(true;.+1))]|length", "[0|recurse(if .<1500000 then .+1 else empty end)]|length", "last(0|recurse(if .<1500000 then .+1 else empty end))", "[range(0;1500000)]|length", "[range(0;1500000;1)]|add", "reduce range(0;1500000) as $i (0;.+$i)", "last(range(\"a\";\"b\";\"\"))", "[limit(1100000;range([];[1];[]))]|length", "first(0|until(.>1100000;.+1),9)", "0|[until(.>=1100000;.+1)|.+1]", "0|until(.>=(1100000,1100001);.+1)", "{a:0}|until(.a>=1000001;.a+=1)", "0|try until(.>=1000001;if .==1000000 then error(\"x\") else .+1 end) catch .", "[0]|path(until(true;.[0]))", "[[[[1]]]]|[path(until(type==\"number\";.[0]))]"]]
C += [[f, "/tmp/big.json"] for f in ["[..]|length", "[recurse]|length", "[..|numbers]|add", "[recurse(.[]?)]|length", "last(..)", "[paths]|length", "[leaf_paths]|length", "map(add)|add"]]
def run(b, a):
    try: p = subprocess.run(["jq", "-c"] + a, executable=b, capture_output=True, timeout=50, stdin=subprocess.DEVNULL); return p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired: return "timeout", b"", b""
with cf.ThreadPoolExecutor(12) as P: R = list(zip(C, P.map(lambda c: run(OLD, c), C), P.map(lambda c: run(NEW, c), C)))
bad = 0
for c, x, y in R:
    if x != y: bad += 1; print("DIFF", c, str(x)[:160], "|", str(y)[:160])
print("loops", len(R), "different", bad)
for f in ["0|while(true;.+1)", "0|recurse(.+1)", "0|until(.<0;.+1)", "nan|until(.>100;.*2)", "[]|until(false;.)"]:
    x, y = [subprocess.run(["bash", "-c", 'ulimit -v 4000000; timeout 4 "$0" -n "$1" | head -3 | tr "\\n" " "; echo "${PIPESTATUS[0]}"', b, f], capture_output=True).stdout for b in (OLD, NEW)]
    if x != y: bad += 1; print("ENDLESS", f, x, y)
print("different in all", bad); sys.exit(bad > 0)
