"""Random filters, options and JSON through /usr/bin/jq and NEW, both called `jq`; prints every
difference in output, messages (also merged, as with 2>&1) and exit code.
jq_fuzz.py NEW SECONDS WORKERS [SEED]"""
import sys, os, random, subprocess, time, json, tempfile, shutil, multiprocessing as mp

OLD, NEW = "/usr/bin/jq", sys.argv[1]
SECS, WORKERS = float(sys.argv[2]), int(sys.argv[3])
SEED = int(sys.argv[4]) if len(sys.argv) > 4 else int(time.time())
KEYS = ["a", "b", "id", "name", "items", "x y", "é", "status", "count", "a_long_key_name_that_goes_past_thirty_bytes"]
WORDS = ["", "a", "foo", "bar,baz", "é", "日本語テキスト", "😀 ok", "2026-01-02T03:04:05Z", "12", " 7 ", "a\tb", 'q"uote', "back\\slash", "<b>&'", "x" * 40, "line\nbreak", "\u0000", "a\u0000b", "\u0000A é", "\u007f", "YWJj", "a b c", "é,a,é b", "日a本,a", "ab,é,ab", "1.50", "0x10", "2024-02-30", "YQ==", "YQ", "=", "%C3%A9%2", "a.b.c", "/x/y.ts"]

def value(r, d=0):
    k = r.random()
    if d > 3 or k < .5:
        return r.choice([None, True, False, 0, 1, -1, 2, 10, 3.5, -0.0, 1e17, 1e-7, 1e300, 123456789012, 0.1, 100000000000000000000] + [r.choice(WORDS)] * 14)
    if k < .75: return [value(r, d + 1) for _ in range(r.randint(0, 4))]
    return {r.choice(KEYS): value(r, d + 1) for _ in range(r.randint(0, 5))}

def text(r):
    parts = []
    for _ in range(r.choice([0, 1, 1, 1, 1, 2, 3, 40])):
        t = json.dumps(value(r), ensure_ascii=r.random() < .3, indent=r.choice([None, None, 2]))
        if r.random() < .04: t = r.choice(["1.0", "1.10", "1e2", "nan", "NaN", "-0", "0001", "1E+5", "100000000000000000000000001", "0.10000000000000000001", "[1,2", '{"a":1,}', "{a:1}", "'x'", "tru", '"\\ud800"', '"\\x"', "]", "1 2", "[1 2]", '{"a" 1}', '"unclosed', "# c", "\ufeff1"])
        parts.append(t)
    if r.random() < .01: n = r.choice([200, 255, 256, 257, 300, 9000]); parts.append(r.choice(["[" * n + "]" * n, '{"a":' * n + "1" + "}" * n, "[" * n]))
    b = r.choice(["\n", " ", "\n\n"]).join(parts).encode("utf8", "surrogatepass") + r.choice([b"\n", b"\n", b""])
    if r.random() < .12:
        for _ in range(r.randint(1, 4)): i = r.choice([0, len(b), r.randint(0, len(b))]); b = b[:i] + b"\0" * r.choice([1, 1, 2]) + b[i:]
    if r.random() < .03 and b: i = r.randrange(len(b)); b = b[:i] + bytes([r.choice([0xff, 0xc3, 0x80, 0])]) + b[i:]
    return b

RX = ["", "a", "(a)?", "(?<x>a)?", "(?<x>[a-z]+)", "[a-z]+(?<x>\\d)?", "( )*", "\\s+", "(?<x>.)(?<y>.)?", "^", "$", "a|b", "(?<x>o)|(?<y>a)", "[^a-z]", "é", "\\bo", "(?=o)", "(a)(b)?", ".*", ".", "[", "(", "\\d{2,}", "(?i)A", "o*", "\\W", "(?<n>b)a(?<x>r)"]
STR = lambda r: json.dumps(r.choice(WORDS[1:9] + [",", "a", "o", "", " "]), ensure_ascii=False)
ZERO = "length keys keys_unsorted values add any all sort unique reverse min max first last tostring tonumber tojson fromjson type floor sqrt ascii_downcase ascii_upcase explode flatten to_entries from_entries not empty paths leaf_paths recurse ascii utf8bytelength transpose arrays objects strings numbers booleans nulls scalars iterables trim ltrim rtrim abs tostream env.HOME halt error infinite nan isnan isvalid(.) input_line_number todate fromdate gmtime mktime now|type halt_error @text @json @csv @tsv @html @uri @sh @base64 @base64d ceil round fabs log exp10 significand isinfinite isnormal splits($x) getpath([]) input inputs debug stderr $__loc__ input_filename min_by(.a) $ENV|type ltrimstr(1) tojson|fromjson".split(" ")
def path(r):
    s = "".join(r.choice([".a", ".b", ".id", ".name", ".items", '."x y"', ".[0]", ".[-1]", ".[]", ".[]?", ".a?", ".[1:]", ".[:2]", ".[-2:]", '["é"]' if False else '.["é"]', ".status", ".count", ".[1.5]", ".[null]", ".a_long_key_name_that_goes_past_thirty_bytes"]) for _ in range(r.randint(1, 3)))
    return s
def expr(r, d=0):
    k = r.random()
    if d > 3 or k < .28: return r.choice([".", path(r), path(r), path(r), "..", "1", "0", "-1", "2.5", "null", "true", STR(r), "[]", "{}", "$x", "$j", "1e1000", "100000000000000000000"])
    e = lambda: expr(r, d + 1)
    if k < .42: return r.choice(ZERO)
    if k < .55: return f"{e()} | {e()}"
    if k < .63: return f"({e()} {r.choice(['+', '-', '*', '/', '%', '==', '!=', '<', '<=', '>', 'and', 'or', '//', ','])} {e()})"
    if k < .80:
        f = r.choice("map select map_values sort_by group_by unique_by min_by max_by any all with_entries recurse path del to_entries|map first last isempty error add has contains inside index rindex indices startswith endswith ltrimstr rtrimstr split join test match capture scan sub gsub ascii splits range limit nth until while getpath delpaths tojson|ltrimstr strftime strptime flatten combinations walk env|has input|select INDEX GROUP_BY IN ascii_downcase|test paths leaf_paths bsearch setpath todate|test".split(" "))
        two = {"sub", "gsub", "limit", "until", "while", "nth", "setpath", "any", "all", "range", "test", "match", "INDEX", "splits", "scan", "capture", "IN"}
        a = r.choice([e(), e(), STR(r), "length", ".a", "[\"a\"]", ". > 1", "type"])
        return f"{f}({a}; {e()})" if f in two and (r.random() < .5 or f in {"sub", "gsub", "limit", "until", "while", "setpath"}) else f"{f}({a})"
    return r.choice([lambda: f"[{e()}]", lambda: "{" + f"a: {e()}, {r.choice(['b', '$x', '(' + STR(r) + ')', chr(34) + 'k' + chr(34)])}: {e()}" + "}", lambda: "{a, b, id}", lambda: f'"v \\({e()}) w"', lambda: f"if {e()} then {e()} else {e()} end", lambda: f"if {e()} then {e()} end",
        lambda: f"try {e()} catch .", lambda: f"({e()})?", lambda: f"reduce {path(r)} as $i (0; . + {r.choice(['1', '$i', '($i|length)'])})", lambda: f"foreach {path(r)} as $i ({e()}; {e()}; [$i, .])", lambda: f"{e()} as $v | [$v, {e()}]", lambda: f"{path(r)} {r.choice(['=', '|=', '+=', '-=', '*=', '//='])} {e()}",
        lambda: f"def f: {e()}; [f, f]", lambda: f"@{r.choice(['csv', 'tsv', 'json', 'sh', 'html', 'uri', 'base64'])} {json.dumps('z')[:-1]} \\({e()})\"", lambda: f"label $o | {e()} | ., break $o", lambda: f". as [$p, $q] | [$q, $p]", lambda: f". as {{a: $p}} | $p", lambda: f"[limit(3; {e()})]", lambda: f"first({e()})", lambda: f"[{r.choice(['match', 'capture', 'scan', 'test', 'splits', 'sub', 'gsub'])}({json.dumps(r.choice(RX), ensure_ascii=False)}{r.choice(['', '; null', '; ' + chr(34) + r.choice(['g', 'i', 'gi', 'x', 'n', 'gn', 's', 'l', 'z']) + chr(34)])})]", lambda: f"{r.choice(['sub', 'gsub'])}({json.dumps(r.choice(RX), ensure_ascii=False)}; {r.choice([STR(r), json.dumps('<')[:-1] + chr(92) + '(.x))' + chr(34)])}{r.choice(['', '; ' + chr(34) + 'g' + chr(34)])})", lambda: "-" + path(r), lambda: e() + r.choice(["}", " |", ")", " foo", " +", "'"])])()

FORMS = """.[]|.name
map(.id)|add
[.[]?|select(.status=="a")]|length
to_entries|map("\\(.key)=\\(.value)")|.[]
to_entries[]|[.key,(.value|tostring)]|@tsv
keys|join(",")
.items|length
.items[]?|{id,name}
group_by(.a)?
map(select(.a!=null))|sort_by(.a)|reverse
[.[]|.a?//"none"]|unique
with_entries(select(.value!=null))
del(.a,.b)
del(.[0],.[2])
.a.b.c?//empty
[paths|map(tostring)|join(".")]
[leaf_paths]
reduce .[] as $x (0; if ($x|type)=="number" then .+$x else . end)
reduce .[]? as $x (null; empty)
reduce .[]? as $x (0; .+1, .+2)
foreach .[]? as $x (0; .+1; [$x,.])
foreach .[]? as $x (0; empty; .)
foreach .[]? as $x (0; (.+1,.+2))
[range(5)]|.[1:3]
[range(0;10;3)]
[range(3,1)]
.[-1:]
.[:-1]
.[2:1]
first,last
.[0]=1
.a="x"
.a|=.+1
.a+=1
.["new"]=1
.[]+=1
.[]|=empty
map_values(empty)
map_values(.+1)?
..|numbers
[..|strings]|length
[..|select(type=="boolean")]
tostring|length
tojson|fromjson
@json
@text
@base64
@base64d
@uri
@urid
@sh
@html
split(",")
split(",";null)
split(", *";"g")
ascii_downcase
ascii_upcase
explode
explode|implode
[1114112]|implode
[55296]|implode
ltrimstr("a")
rtrimstr("c")
startswith("a")
endswith("c")
index(",")
rindex("a")
indices("a")
indices(",")
indices([1])
indices(1)
inside("abc")
contains("a")
contains({a:1})
contains([1])
has(0)
has("a")
in([1,2])
flatten
flatten(1)
flatten(-1)
transpose
tonumber
tonumber?
floor,ceil,round,sqrt
pow(.;2),log2,exp2,cbrt,trunc
fabs,significand,logb,gamma,lgamma,tgamma,frexp,modf
ldexp(.;2),scalb(.;1),scalbln(.;1),nearbyint
infinite,-infinite,nan|tostring
[nan]|sort
nan<nan
[nan,1]|min,max
.<1
1,1.0,1.10,100000000000000000001,1e3,1E-5
-(1)
-.
.*2
./3
.%3
5%-2
5%2.7
1e10%3
"abc"/"b"
"abc"*2
"abc"*0
[1,2,2]-[2]
{a:1}+{b:2}
{a:{b:1}}*{a:{c:2}}
null+1
not
true and (false,true)
(false,true) or false
.a//.b//"z"
(.[]?//1)
if . then 1 end
if .==null then "n" elif .==1 then "one" else "o" end
if (true,false) then 1 else 2 end
try error catch .
try error(null) catch .
try error({a:1}) catch .a
error(null)?
error("x")?
[.[]|try tonumber catch "bad"]
.a?.b?
[limit(0;1,2)]
[limit(1;.[]?)]
[first(range(10))]
[until(.>100;.*2)?]
[while(.<10;.+3)?]
[recurse(if .<3 then .+1 else empty end)?]
isempty(.[]?)
any,all
any(.>1)?
[splits(" ")]
test("a")
test("A";"i")
[match("a";"g").offset]
[match("é|a";"g")|.offset,.length]
capture("(?<y>[0-9]+)-(?<m>[0-9]+)")
[scan("[a-z]+")]
[scan("([a-z])([a-z])?")]
sub("a";"b")
gsub("[aeiou]";"<\\(.)>")?
gsub("(?<v>[aeiou])";"<\\(.v)>")
gsub("";"-")
gsub("^";">")
gsub("\\s+";" ")
todate
fromdate
fromdateiso8601
todate?
gmtime
gmtime|mktime
gmtime|todate
strftime("%Y-%m-%d %H:%M:%S %j %a %b %Z %s %e %u %U")
strptime("%Y-%m-%dT%H:%M:%SZ")
strptime("%Y-%m-%d")
strflocaltime("%H %Z")
localtime|mktime
dateadd("seconds";10)?
date
1700000000000|todate
-62135596800|todate
-99999999999|todate,(gmtime|mktime)
1e12|gmtime|todate
253402300800|todate
.5|todate
reduce range(255) as $i (1;[.])
reduce range(257) as $i (1;[.])|tojson|length
reduce range(300) as $i (1;{a:.})|tojson
reduce range(300) as $i ("";"["+.+"]")|fromjson
def f:if .>=5000 then . else .+1|f end;0|f
getpath(["a","b"])
getpath(["a",0])?
[getpath(["a"],["b"])]
setpath(["a","b"];1)
setpath([];1)
delpaths([["a"],["b"]])
to_entries|from_entries
from_entries
[{name:"a",value:1},{key:null,value:2},{k:"z",v:3}]|from_entries
[{key:false},{key:1}]|from_entries
unique_by(length)?
min_by(.a),max_by(.a)
walk(if type=="object" then del(.a) else . end)
walk(if type=="array" then sort else . end)
env|type
$ENV.HOME
input_filename
input_line_number
$__loc__
$__prog_args
splits
ascii
@json "x\\(.)"
@csv "\\([.])"
[.[]?|tojson]|join("|")
join("-")
join(", ")
. as [$a,$b]|{$a,$b}
. as {a:$x,b:[$y]}|[$x,$y]
.[]? as [$a] ?// $a|[$a]
. as {$a,b:$c}|$a,$c
{(.a|tostring):1}
{a,"b":2,"c d":3,@base64 "x":4,$x}
{"a":(1,2)}
{a:1,b:(3,4)}|.b
{(1):2}
def f(x):x*2;f(3)
def f($a;$b):$a+$b;f(1;2)
def fac:if .<2 then 1 else .*(.-1|fac) end;5|fac
[.[]?]|sort
sort
sort_by(.a,.b)
sort_by(-.a)?
group_by(type)
unique
add
add/length
length
utf8bytelength
keys_unsorted
map(has("a"))
map(in({"a":1}))
splits("a";null)
ascii(65)
tojson|length
combinations
[combinations(2)]
[.[]?|scalars]
getpath(["x"])|not
limit(3;.[]?)
nth(1)
nth(0,2;.[]?)
[.[]?|(.a,.b)?]
label $f|.[]?|if .==1 then break $f else . end
input?
[inputs]
IN(1,2)
IN(.[]?;1,2)
INDEX(.id)?
INDEX(.[]?;.id)?
GROUP_BY(.a)
ascii_downcase?|@json
tostream
[tostream]|fromstream(.[])
fromstream(tostream)
[1|truncate_stream([[0],1],[[1,0],2],[[1,0]],[[1]])]
getpath(["a"])=3
paths(type=="number")
[paths(..)]
pick(.a)
pick(.[0])
pick(.a.b)
debug("x")
have_literal_numbers
@text "a\\(1+1)b"
"\\u00e9\\ud83d\\ude00"
"a" as $x|"b" as $y|$x+$y
[.[]?|select(.a|test("x"))?]
.. |= .
..|=(if type=="number" then .+1 else . end)
.a[1:3]
.a[1:]=[9]
.[1:]|=map(.)
# comment
.a # trailing
tojson|test("a")
splits(", ")
ltrimstr(1),rtrimstr(null)
halt_error
halt_error(3)
"\\(1;2)"
.a.
.[
{a:}
}
if
"abc
.a b
$undefined
foo(1)
@nope
import "x" as x; .
include "x"; .
1 as $x
reduce . as $x
.a | | .b
try
..a
...
.a..b
.1a
.[1,2]
.["a","b"]?
."a"
."a"."b"?
.a."b"
."a\\(1)"
?
!
.a=1|.b=2
.a==1
.a!=1
.a<=1
. and""".split("\n")

def case(r, d):
    a = []
    for o, p in (("-c", .5), ("-r", .3), ("-n", .06), ("-s", .08), ("-e", .2), ("-S", .08), ("-R", .06), ("-j", .04), ("-a", .04), ("--tab", .02), ("-M", .02), ("--unbuffered", .02), ("--raw-output0", .02), ("--stream", .02), ("--seq", .01), ("-C", .01), ("--nope", .005), ("--stream-errors", .005)):
        if r.random() < p: a.append(o)
    if r.random() < .04: a += ["--indent", str(r.randint(-1, 8))]
    a += ["--arg", "x", r.choice(WORDS[:16]), "--argjson", "j", json.dumps(value(r))]
    f = r.choice(FORMS) if r.random() < .5 else expr(r)
    a.append(f)
    files = []
    if r.random() < .4:
        for i in range(r.choice([1, 1, 2])):
            open(f"{d}/in{i}.json", "wb").write(text(r)); files.append(f"in{i}.json")
        if r.random() < .06: files.insert(r.randint(0, len(files)), r.choice(["missing.json", ".", "-"]))
    if r.random() < .02: a += ["--args", "p1"]; files = []
    return a + files, text(r)

def run(b, a, i, d, merged):
    env = {"PATH": "/usr/bin:/bin", "HOME": "/h", "LC_ALL": "C.UTF-8", "TZ": "UTC"}
    try:
        p = subprocess.run(["jq"] + a, executable=b, input=i, stdout=subprocess.PIPE, stderr=subprocess.STDOUT if merged else subprocess.PIPE, cwd=d, env=env, timeout=5)
        return p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired: return "timeout", b"", b""
    except ValueError: return None

def child(w, q):
    r = random.Random(SEED * 1000 + w); d = tempfile.mkdtemp(prefix="jqf"); end = time.time() + SECS; n = 0; bad = []; ok = 0
    while time.time() < end and len(bad) < 40:
        a, i = case(r, d); merged = r.random() < .3
        x, y = run(OLD, a, i, d, merged), run(NEW, a, i, d, merged)
        # jq runs away (and is stopped) or crashes on some filters; those have no answer to match.
        if x is None or x[0] in ("timeout", -6, -11): continue
        n += 1; ok += x[0] == 0
        if x != y:
            bad.append((a, i, x, y, merged)); k = f"/tmp/jq-fuzz-{SEED}-{w}-{len(bad)}"; shutil.copytree(d, k, dirs_exist_ok=True); open(k + "/case.json", "w").write(json.dumps({"args": a, "stdin": i.decode("latin-1"), "merged": merged}))
    shutil.rmtree(d); q.put((n, bad, ok))

if __name__ == "__main__":
    q = mp.Queue(); ps = [mp.Process(target=child, args=(w, q)) for w in range(WORKERS)]
    [p.start() for p in ps]; res = [q.get() for _ in ps]; [p.join() for p in ps]
    bad = [b for x in res for b in x[1]]
    print("seed", SEED, "cases", sum(x[0] for x in res), "exit 0:", sum(x[2] for x in res), "different", len(bad))
    import re, collections
    def shape(z):
        t = re.sub(rb'"(?:[^"\\]|\\.)*"?|\(.*?\)|\d+', b"_", z)[:60]
        return t
    groups = collections.defaultdict(list)
    for c in bad:
        a, i, x, y, m = c
        k = 2 if x[1] == y[1] and x[2] != y[2] else 1; u, v = x[k], y[k]
        j = next((t for t in range(min(len(u), len(v))) if u[t] != v[t]), min(len(u), len(v)))
        s = max(u.rfind(b"\n", 0, j) + 1, j - 60)
        w = slice(s, s + 130)
        kind = (x[0], y[0], shape(u[w]), shape(v[w])) if b"jq: " in u[w] or b"jq: " in v[w] else (x[0], y[0], "output", "")
        groups[kind].append((len(" ".join(a)) + len(i) // 4, a, i, u[w], v[w], m))
    for kind, cs in sorted(groups.items(), key=lambda g: -len(g[1]))[:int(os.environ.get("SHOW", "30"))]:
        _, a, i, u, v, m = min(cs, key=lambda c: c[0])
        print(len(cs), "x", kind[0], kind[1], [t for t in a if t not in ("--arg", "--argjson")], i[:int(os.environ.get("INPUT", "60"))], "MERGED" if m else "", "\n   old", u, "\n   new", v)
    sys.exit(bool(bad))
