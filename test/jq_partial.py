"""Filters that give some output and then fail, paths that are none, odd dates and odd patterns: OLD beside NEW.
jq_partial.py OLD NEW"""
import os, subprocess, sys
OLD, NEW = [os.path.abspath(x) for x in sys.argv[1:3]]
D = '{"a":{"b":2},"c":[1,"x"],"d":5}'
F = r'''..["a","b"]
.[]["a","b"]
.[]["b"]
.[].b
(.a,.c,.d)["b"]
(.a,.c)[("b",0)]
[.a,.c,.d][] | .b
.[("a","zz")][("b","c")]
(.a,.d)["b"]?
.a[("b","x")], .d[0]
.[] | .["b"]
(1,2,error("x"))
[1,2,error("x")]
(1,error("x"),2)|tostring
{a:(1,error("x"))}
{(("a","b",1)):1}
{a:(1,2),b:(3,error("y"))}
(1,2)+(3,error("z"))
(1,error("z"))+(3,4)
(1,2,"a")-1
.[]|length|.+1
(3,0)as $x|1/$x
first(1,error("x"))
limit(3;1,2,error("x"))
range(0,1;3,"a")
range(3)|if .==2 then error("q") else . end
.c[]|.+1
.c[]|tonumber
.c|map(.+1)
(.c[0:1],.d[0:1])
.c[(0,1,"a")]
.c[("a",0)]
.a|(.b,.b.c)
"\(1,2)\(3,error("w"))"
@json "\(1,error("w"))"
.c|(.[0],.[1])|-.
-(.c[])
(.c[]|numbers),(.d|keys)
.c[]|ascii_downcase
.c|.[]|=(.+1)
(1,2)|try error("x") catch .
[.[]|try .b catch "no"]
.d|(1,.[])
getpath(["a","b"],["d","b"])
(.a,.d)|has("b")
.c|join(",",1)
split("a","b")
.c[]|test("x")
("ab",1)|test("a")
("a,b",1)|split(",")
(1,"x")|. as [$a]|$a
.[]as [$a]|$a
.[]as {b:$a}|$a
.a as {("b","c"):$x}|$x
to_entries[]|.value.b
.c|.[1:][0].x
def f(x): x,x; f(1,error("k"))
def f($x): $x; f(1,error("k"))
reduce (1,error("k")) as $x (0;.+$x)
foreach (1,2,error("k")) as $x (0;.+$x)
foreach (1,2,3) as $x (0;.+$x;if .==3 then error("k") else . end)
label $f|1,break $f,2
(.d,.c)|.[0]
.["c","d"][0]
.["d","c"][0]
input
1,input
(1,2)as $x|(3,error("m"))
[limit(2;1,2,error("x"))]
until(.>3;error("x"))
.a.b,.a.b.c
if (true,error("i")) then 1 else 2 end
if (false,true) then 1 else error("e") end
(true,error("i")) and true
(false,error("i")) or true
(null,error("i"))//5
(null,1,error("i"))//5
(error("i"),1)//5
[1,null,2]|(.[]//error("u"))
.a["b","c"]|=5
.c|del(.[0,1,"a"])
.c|(.[5]="x"),(.["q"]=1)
.[]|=empty
$ENV|type,error("v")
splits("a")
"a1b"|[splits("1")],error
("x"|error)?,2
(1,2|error)?
[.[]|(1/0)?]
path(.a and .b)
path(.a or .c)
del(.a or .c)
del(.a and .d)
path(.a|.b and .c)
[paths(.a? and true)]
path(.a // .c)
path(if .a and .d then .a else .c end)
path(select(.a and .d)|.a)
.a|=(.b and 1)
(.a|select(.b and true)|.b)=9
(if .a and .d then .a else .c end)=1
to_entries|map(select(.key and .value))|length
path(first(.a,.c))
path(.a+1)
path(-.a)
path(.a==1)
pick(.a and .b)
limit(1;.a and .c)|=3
path(any)
path(not)
path(.a|not)
(.a|not)=1
(.a==1)=1
(.d+1)=1
(-.d)|=1
path(1)
path(.[0:1])
path(.c[0:1])
path(getpath(["a","x"]))
path(error)
path(empty)
path(.a?)
path(..)
. |ltrimstr(1)|=5
(.a|ltrimstr("x"))|=5
(.c[1]|ltrimstr("q"))|=5
(.c[1]|ltrimstr("x"))|=5
(.c[1]|rtrimstr("q"))|=5
(.c[1]|tostring)|=5
(.d|tonumber)|=6
(.d|floor)|=6
(.d|ceil)|=6
(.d|round)|=6
(.d|fabs)|=6
(.d|sqrt)|=6
(.d+0)|=6
(.d+null)|=6
(null+.d)|=6
(.d*1)|=6
(.a+null)|=6
(.a+{})|=6
(.a*{})|=6
(.c+[])|=6
(.c-[])|=6
(.c|sort)|=6
(.c|flatten)|=6
(.c|unique)|=6
(.c|map(.))|=6
(.c|add)|=6
(.c[0:])|=[6]
(.a|with_entries(.))|=6
(.a|del(.x))|=6
(.a|delpaths([]))|=6
(.a|setpath([];.))|=6
(.a|setpath(["b"];2))|=6
(.c|tojson|fromjson)|=6
(.c[1]|ascii_downcase)|=6
(.c[1]|@text)|=6
(.c[1]|explode|implode)|=6
(.a|to_entries|from_entries)|=6
(.c[1]|"\(.)")|=6
(.c|join(","))|=6
(.a|.)|=6
(.a|if true then . else 1 end)|=6
(.a|try . catch 1)|=6
(.a|[.]|.[0])|=6
(.a|[.][0])|=6
(.a as $x|$x)|=6
(.a as $x|.a)|=6
(.a|first(.))|=6
(.a|limit(1;.))|=6
(.a|until(true;.))|=6
(.a|reduce 1 as $i (.;.))|=6
(.a|reduce 1 as $i (.;.b))|=6
(.a|foreach 1 as $i (.;.;.))|=6
(.a|recurse)|=6
(.a|walk(.))|=6
(.a|env|.x)|=6
(.a|input_line_number)|=6
(.a|type)|=6
(.c|min)|=6
(.c|max)|=6
(.c|last)|=6
(.c|first)|=6
(.c|nth(0))|=6
(.c|reverse)|=6
(.c|to_entries)|=6
(.c|any)|=6
(.c|contains([]))|=6
(.a|getpath([]))|=6
(.a|getpath(["b"]))|=6
(.a|select(true))|=6
(.a|empty)|=6
(.c|.[1:]|.[0])|=6
(.d|-(-.))|=6
(.d,.a|values)|=6
(.c|transpose?)|=6
(.a|error?)|=6
.
.
[1:]
.a . [0:1]
.c . [0]
[nth(0;1,2,3,4)]
[nth(1;1,2,3,4)]
[nth(0.5;1,2,3,4)]
[nth(1.5;1,2,3,4)]
[nth(2.000001;1,2,3,4)]
[nth(1e-20;1,2,3,4)]
[nth(1e-7;1,2,3,4)]
[nth(3.9;1,2,3,4)]
[nth(4;1,2,3,4)]
[nth(1e17;1,2,3,4)]
[nth(-1;1,2,3,4)]
[nth(-0.5;1,2,3,4)]
[nth(nan;1,2,3,4)]
[nth(null;1,2,3,4)]
[nth("a";1,2,3,4)]
[nth(true;1,2,3,4)]
[nth([];1,2,3,4)]
[nth(0,1;1,2,3,4)]
[nth(1.5,0.5;1,2,3,4)]
[limit(0;1,2,3,4)]
[limit(1;1,2,3,4)]
[limit(0.5;1,2,3,4)]
[limit(1.5;1,2,3,4)]
[limit(2.000001;1,2,3,4)]
[limit(1e-20;1,2,3,4)]
[limit(1e-7;1,2,3,4)]
[limit(3.9;1,2,3,4)]
[limit(4;1,2,3,4)]
[limit(1e17;1,2,3,4)]
[limit(-1;1,2,3,4)]
[limit(-0.5;1,2,3,4)]
[limit(nan;1,2,3,4)]
[limit(null;1,2,3,4)]
[limit("a";1,2,3,4)]
[limit(true;1,2,3,4)]
[limit([];1,2,3,4)]
[limit(0,1;1,2,3,4)]
[limit(1.5,0.5;1,2,3,4)]
debug
.a|debug
[.c[]|debug]
debug("x")
stderr
.a|stderr|.b
1|until((.>3,.>9);.+1)
[1|until(.>3;.+1)]
1|until(.>3,error("c");.+1)
1|while(.<3,.<5;.+1)
1|[while(.<4;.+1)]
1|while(.<4;.+1,.+2)
1|until(.>4;.+1,error("n"))
1|while(.<3;if .==2 then error("w") else .+1 end)
"b" as $k|..[$k]
"b" as $k|.[][$k]
"b" as $k|(.a,.c)[$k]
"b" as $k|.a[$k]
"b" as $k|[.a][][$k]
0 as $k|.[]|.[$k]
.[][.d]
.c[.c[0]]
"a" as $k|.[$k:]
1 as $k|.c[$k:]
1 as $k|(.c,.d)[$k:]
.c[(0,"a"):]
.c[:(1,"a")]
.[][0:1]
.[][(0,1):]
.? as $x|$x
..? as $x|$x
.a? as $x|$x
.[]? as $x|$x
. as $x|$x
.. as $x|$x
.a?.b? as $x|$x
.[] [] ?
.[][]?
.[] ?
.d [] ?
.d[]	?
.d . a ?
.d.a ?
.d .a?
.d ["a"] ?
.d[0:1] ?
.d [ 0 : 1 ]?
..?
.. ?
. ?
.a ? .b
.d ? // 1
.d?//1
.d ?//1
.d."a" ?
.d."a"?
.d|.[] ?
.d as [$x] | $x
{a:1} . a
[1] [0]
"ab" [0:1]
(.d) [] ?
.c [ 0 ]
.c[]  .x ?
.[ "a" ] . b
"2015-3-5T1:2:3Z"|fromdate
"2015-03- 05T23:51:47Z"|fromdate
" 2015-03-05T23:51:47Z"|fromdate
"2015-03-05T23:51:47Z "|fromdate
"2015-03-05T23:51:47Zx"|fromdate
"2015 -03-05T23:51:47Z"|fromdate
"2015-03-05T23:51:61Z"|fromdate
"2015-03-05T23:51:62Z"|fromdate
"2015-02-31T23:51:47Z"|fromdate
"2015-00-05T23:51:47Z"|fromdate
"15-03-05T23:51:47Z"|fromdate
"0015-03-05T23:51:47Z"|fromdate
"2015-03-05T24:51:47Z"|fromdate
"2015-03-05T23:51:47z"|fromdate
"2015-03-05t23:51:47Z"|fromdate
"20150-03-05T23:51:47Z"|fromdate
"2015-03-05T23:51:47Z\n"|fromdate
"1969-12-31T23:59:59Z"|fromdate
"0000-01-01T00:00:00Z"|fromdate
"9999-12-31T23:59:60Z"|fromdate
"2015-003-05T23:51:47Z"|fromdate
"2015-03-05T23:51:47.5Z"|fromdate
"2015-03-05 23:51:47Z"|fromdate
"2015-03-05T  3:51:47Z"|fromdate
"2015-03-05T23:51:47Z  x"|fromdate
""|fromdate
"aB-b[1]x"|[match("[a--z]";"g").string]
"aB-b[1]x"|[match("[]a]";"g").string]
"aB-b[1]x"|[match("[^]a]";"g").string]
"aB-b[1]x"|[match("[a&&b]";"g").string]
"aB-b[1]x"|[match("[[a]b]";"g").string]
"aB-b[1]x"|[match("[[:alpha:]]";"g").string]
"aB-b[1]x"|[match("[a";"g").string]
"aB-b[1]x"|[match("a)";"g").string]
"aB-b[1]x"|[match("(a";"g").string]
"aB-b[1]x"|[match("(?<x>a)";"g").string]
"aB-b[1]x"|[match("(?<1x>a)";"g").string]
"aB-b[1]x"|[match("(?<x-y>a)";"g").string]
"aB-b[1]x"|[match("(?<>a)";"g").string]
"aB-b[1]x"|[match("*a";"g").string]
"aB-b[1]x"|[match("a{2,1}";"g").string]
"aB-b[1]x"|[match("a{1,}";"g").string]
"aB-b[1]x"|[match("a{";"g").string]
"aB-b[1]x"|[match("[z-a]";"g").string]
"aB-b[1]x"|[match("\q";"g").string]
"aB-b[1]x"|[match("a**";"g").string]
"aB-b[1]x"|[match("a++";"g").string]
"aB-b[1]x"|[match("(?i)b";"g").string]
"aB-b[1]x"|[match("(?<x>a)\k<x>";"g").string]
"aB-b[1]x"|[match("\1";"g").string]
"aB-b[1]x"|[match("(?#c)a";"g").string]
"aB-b[1]x"|[match("[\w-]";"g").string]
"aB-b[1]x"|[match("[a-]";"g").string]
"aB-b[1]x"|[match("[-a]";"g").string]
"aB-b[1]x"|[match("x|";"g").string]
"aB-b[1]x"|[match("|x";"g").string]
"aB-b[1]x"|[match("()";"g").string]
"aB-b[1]x"|[match("a{,2}";"g").string]
"aB-b[1]x"|[match("(?=x)";"g").string]
"aB-b[1]x"|[match("(?<!a)B";"g").string]
[1,2,3,4,5]|del(.[-2:][])
[1,2,3,4,5]|del(.[1:3]|..)
[1,2,3,4,5]|del(.[1:3]|recurse)
[1,2,3,4,5]|.[:2]==.[-2:]
[1,2,3,4,5]|[.[:2],.[-2:]]|unique
[1,2,3,4,5]|index(.[1:2])
recurse_down
(walk(.)|empty)=7
del(walk(.)|select(false))
.a , . ? as $y | 1
def f: break $__loc__; 1
.x = .c // 7
.d += .y // 1
"\(.a)-\é(.b)"
split([];empty)
"a,1"|capture("(?|x>a)")
1720000000|strftime("%Ec %Od")
0|strftime("%100000d")|length
[[nan]]|. - .
["ß","ẞ","ss","SS"]|map(test("ss";"i"))
["ﬀ","ﬁ","ﬂ","ﬃ","ﬆ","ſ","K","Å"]|map([test("ff";"i"),test("fi";"i"),test("fl";"i"),test("ffi";"i"),test("st";"i"),test("s";"i"),test("k";"i"),test("[a-z]";"i"),test("\\w";"i")])
"straße"|sub("strasse";"x";"i")
"Straße STRASSE"|gsub("s+";"x";"i")
["ß","ﬁ","K","ſ","é","É","ǆ","İ","ı"]|map([test("ss"),test("fi"),test("k"),test("s"),test("\\w"),test("[a-z]"),test("[^a-z]"),test("."),test("^\\w$")])
[[nan]]|. as $x|. == $x
[[nan]]|IN(..)
[[nan]]|[.[0],.[0]]|unique
[[nan]]|.+.|unique
[[nan]]|[.,.]|unique
[[nan]]|[.[],.[]]|unique
[[nan]]|[.[0],.[0]]|group_by(.)|length
[[nan]]|[.[0],.[0]]|unique_by(.)
[[nan]]|[..]|map(.[0]?)|unique
[[nan]]|{a:.,b:.}|.a==.b
[[nan]]|{a:.,b:.}|[.[]]|unique
[[nan]]|. as $x|[.,$x]|unique
[[nan]]|[limit(3;.[],.[])]|unique
[[nan]]|{a:.}|.b=.a|[.[]]|unique
[[nan]]|unique
[{"a":1,"b":2},{"a":2}]|[..|.a|map(.b)]
[..|.b|.c]
[{"a":[nan]},{"a":[nan]}]|map(.a)|unique
[{"a":[nan],"v":1},{"a":[nan],"v":2}]|group_by(.a)
[{"a":nan,"v":1},{"a":nan,"v":2},{"a":1,"v":3}]|sort_by(.a)
[{"a":nan,"v":1},{"a":nan,"v":2},{"a":1,"v":3}]|[min_by(.a),max_by(.a)]
{([]):1}
1/0
-1*2
.a? //"x"
.a?//"x"
{a:1,}
..[0]
.a .b
[.[]|.b]?
@base64d
"\(1;2)"
1 as $x | -$x
.c | map((.[]? + .a?), reverse)
.c | map(floor, .a | .b[] | .[0])'''.split("\n")
bad = 0
for f in F:
    x, y = ((p.returncode, p.stdout, p.stderr) for p in (subprocess.run(["jq", "-c", f], executable=b, input=D.encode(), capture_output=True) for b in (OLD, NEW)))
    if x != y: bad += 1; print("DIFFERENT", f, "\n   old", *x, "\n   new", *y)
# one odd byte in a file large enough for several cores
import shutil, tempfile
P = tempfile.mktemp(); row = b'{"id":7,"name":"some text","n":{"x":1}}\n'; many = row * 40000
for odd in (b'{"id":8,"name":"del \x7f"}\n', b'{"id":8,"na\x7fme":1}\n', b'{"id":8,"name":"\\ud800"}\n', b'{"id":8,\x7f"name":1}\n', b'{"id":8,"name":"\xff"}\n', b'{"id":8,"name":"\x01"}\n', b'{"id":8,"id":9}\n', b'nan\n', b'{"id":8}{"id":9}\n'):
    for at in (0, 13000, 29999, 40000):
        with open(P, "wb") as f: f.write(many[: at * len(row)] + odd + many[at * len(row):])
        for g in (".name", ".", "select(.id>7)"):
            x, y = ((p.returncode, p.stdout, p.stderr) for p in (subprocess.run(["jq", "-c", g, P], executable=b, capture_output=True) for b in (OLD, NEW))); F.append(g)
            if x != y: bad += 1; print("DIFFERENT", odd, at, g, x[0], y[0], len(x[1]), len(y[1]), x[2][:100], y[2][:100])
# searches that give up: an engine with a limit has to say so, and must not answer "not there"
for f, t in (('test("(a|a)*$")', "a" * 21 + "c"), ('test("(?:a|a)*$")', "a" * 21 + "c"), ('test("(a|b|ab)*$")', "ab" * 20 + "c"), ('test("[a-z]+$")', "a" * 20000 + "! abc"), ('[scan("[a-z]+$")]', "a" * 20000 + "! abc"), ('sub("[a-z ]+$";"")|length', "a" * 20000 + "! abc"), *((g, "a" * 30 + "c") for g in ('sub("(a|a)*b|c";"X")', '[scan("(a|a)*b|c")]', 'select(test("(a|a)*b|c"))', 'test("(a|a)*b|c")', 'test("(a|aa){1,30}b|c")')), ('test("a*a*b|c")', "a" * 3000 + "c")):
    x, y = ((p.returncode, p.stdout, p.stderr) for p in (subprocess.run(["jq", "-c", f], executable=b, input=('"' + t + '"').encode(), capture_output=True) for b in (OLD, NEW))); F.append(f)
    if x != y: bad += 1; print("DIFFERENT", f, len(t), [str(v)[:90] for v in x + y])
# every class of characters on every character there is
import json
EACH = json.dumps([chr(c) for c in range(1, 0x110000) if not 0xD800 <= c < 0xE000], ensure_ascii=False).encode()
for p in (r"\w", r"\d", r"\s", ".", "[^a-z]", r"[^\w]", r"[\d.]", r"[^\s]", "[a-z]", "s", "^.$", "$"):
    f = f"map(test({json.dumps(p)}))"; x, y = (subprocess.run(["jq", "-c", f], executable=b, input=EACH, capture_output=True).stdout for b in (OLD, NEW)); F.append(f)
    if x != y: bad += 1; print("DIFFERENT", f, "on", sum(i != j for i, j in zip(json.loads(x), json.loads(y))), "characters")
# a file that is cut while several cores read it: the end is missing, and that has to be said
if shutil.which("strace"):
    open(P, "wb").write(b"".join(b'{"id":%d,"msg":"hello there hello there"}\n' % i for i in range(20000)))
    for first in range(1, 9):
        p = subprocess.run(["strace", "-f", "-qq", "-o", "/dev/null", "-e", "trace=pread64", "-e", f"inject=pread64:retval=0:when={first}+", NEW, "-c", ".id", P], capture_output=True, env=os.environ | {"BLOOD_JQ_ORIGINAL": OLD}); F.append("cut")
        if p.returncode == 0 and p.stdout.count(b"\n") != 20000: bad += 1; print("SILENT about a file that was cut, from read", first, "on:", p.stdout.count(b"\n"), "of 20000 lines")
else: print("note: no strace, so files that are cut while they are read were not tried")
# definitions of the user's own come first, and break the call when they are broken
home = tempfile.mkdtemp()
for text in ("{", "def f: 1", "def length: 7;"):
    open(home + "/.jq", "w").write(text); x, y = ((p.returncode, p.stdout, p.stderr) for p in (subprocess.run(["jq", "-c", "length"], executable=b, input=D.encode(), capture_output=True, env=os.environ | {"HOME": home}) for b in (OLD, NEW))); F.append(text)
    if x != y: bad += 1; print("DIFFERENT with ~/.jq", text, x, y)
shutil.rmtree(home)
# Exceed the one-pass pretty buffer before changing the final row. A failed
# array must not leak a formatted prefix, even after a complete document.
pretty_env = os.environ | {"HOME": P + ".home", "BLOOD_JQ_ORIGINAL": P + ".missing"}
prefix = b'[' + br'{"x":[true,false,null],"y":"a\\b\n\""},' * 2200
for tail in (
    br'{"a\"b":"\\\"\b\f\n\r\t","slash":"\/","u":"\u0041\uD834\uDD1E"}]',
    '{"café":"Größe","日本語":"雪"}]'.encode(),
    br'{"a":1,"\u0061":2,"b":3,"b":4}]',
    br'[0.0000001,1e-12,-0,1.200e+20,123456789012345678901]]',
    b'[' * 35 + br'"abc\"def"' + b']' * 36,
    br'{"x":[1,]}]',
    br'{"x":"\q"}]',
    br'{"x":"unfinished',
    br'{"x":true}',
):
    t = b'{"before":1}' + b'\n' + prefix + tail
    with open(P, "wb") as data:
        data.write(t)
    for args, data_in in (([P], None), ([], t)):
        results = []
        for b in (OLD, NEW):
            p = subprocess.run(["jq", ".", *args], executable=b, input=data_in, capture_output=True, env=pretty_env)
            results.append((p.returncode, p.stdout, p.stderr))
        F.append(".")
        if results[0] != results[1]:
            bad += 1
            print("DIFFERENT pretty array", args, tail[-80:], [(rc, len(out), err) for rc, out, err in results])
# Count complete array elements only. A malformed child or a row split across
# reads must still reach the parser with the right position and earlier results.
count_env = os.environ | {"HOME": P + ".home", "BLOOD_JQ_ORIGINAL": P + ".missing"}
for t in (
    br'[{},[],null,true,false,-0.5e+2,{"a":1,"a":[{},{"k\u0065y":"\\\""}]}] []',
    br'[{"a":[1,2]},{"a":{"x":"\uD834\uDD1E"}},["\n","a,b]"]]',
    br'[] [{"a":[1,2]},{"a":{"b":[1,]}}]',
    br'[{"a":1},{"b":"\q"}]',
    br'[{"a":1},{"b":"\uD800"}]',
    br'[{"a":1},{"b":[}]]',
    br'[{"a":1},{"b":false,}]',
    br'[{"a":1},{"b":1e+}]',
    br'[{"a":1},{"b":[{"x":"unfinished',
    # The scan of a short key may cover part or all of its string value.
    # Whitespace and escapes before the value must not change its offset.
    *(b'[{"k"' + sep + br'"text","z":"end"},' + b' ' * 32 + b'{}]'
      for sep in (b':', b'\n:', b':\t', b'\t:\n', b' : ')),
    *(b'[{"k":"' + b'x' * n + br'"},' + b' ' * 32 + b'{}]' for n in (0, 26, 27, 28)),
    *(b'[{"' + b'k' * n + br'":"first","key":"' + b'x' * n + br'\"tail"},' + b' ' * 32 + b'{}]'
      for n in (0, 1, 30, 31, 32, 33)),
    *(b'[] [{"' + b'k' * n + br'\q":0},' + b' ' * 32 + b'{}]' for n in (0, 29, 30, 31, 32)),
    b'[{"key":"a\x01b"},' + b' ' * 32 + b'{}]',
    b'[{"key":"' + b'x' * 31 + 'é'.encode() + b'"}]',
    b'[' + b'{"a":1},' * 8191 + br'{"k\u0065y":[{},true,null]}]',
    b'[' + b'{"a":1},' * 8191 + br'{"k\u0065y":[{},true,]}]',
    b'[' + b'{"a":[' * 65 + b'1' + b']}' * 65 + b']',
):
    with open(P, "wb") as data:
        data.write(t)
    for args, data_in in (([P], None), ([], t)):
        results = []
        for b in (OLD, NEW):
            p = subprocess.run(["jq", "length", *args], executable=b, input=data_in, capture_output=True, env=count_env)
            results.append((p.returncode, p.stdout, p.stderr))
        F.append("length")
        if results[0] != results[1]:
            bad += 1
            print("DIFFERENT array length", args, t[-80:], *results)
array_env = os.environ | {"HOME": P + ".home", "BLOOD_JQ_ORIGINAL": P + ".missing"}
# Select and project the last value of each key. A bad row invalidates
# its entire array, including earlier matches, but not a previous array.
hit = br'{"id":7,"name":"first","kind":"a","score":51}'
for t in (
    br'[{"kind":"a","score":51,"kind":"b"},{"score":0,"kind":"a","score":52,"id":0,"id":2}]',
    br'[{"k\u0069nd":"a","score":53,"name":"x","na\u006de":"y"},{"kind":"a","score":55,"sc\u006fre":0}]',
    br'[{},{"kind":"a"},{"score":60},{"kind":"a","score":50},{"kind":"a","score":50.001}]',
    br'[{"kind":"\u0061","score":"x","name":"a\nb"},{"kind":"a","score":false},{"kind":"a","score":[],"id":{}}]',
    br'[{"kind":"a","score":70,"name":"\u0061","name":"b","tail":[{},{"id":3}]}]',
    # Shared prefixes and colliding key buckets, including cached misses.
    br'[{"kind":"a","score":60,"id":7,"di":3},{"kindness":"a","score":65},{"kind":"a","score":80,"di":1,"id":4,"identifier":2}]',
    br'[{"kind":"a","score":60,"name":"one"},{"kind":"a","score":90,"nameX":9,"name":"two","n":1}]',
    # The closing quote is the eighth cached byte. Longer keys must
    # still advance by their full length, even beyond a byte-sized count.
    br'[{"kind":"a","score":70,"id":1,"idextra":2},{"idextra":3,"idextraX":4,"kind":"a","score":80,"id":5}]',
    b'[' + hit + b',{"kind":"a","score":90,"' + b'id' * 129 + b'":0,"id":6}]',
    b'[' + hit + br',{"kind":"a","score":99,"id":0,"id":1}]',
    b'[' + hit + b',42]',
    b'[' + hit + b'] [' + (hit + b',') * 2048 + br'{"kind":"b","tail":[1,]}]',
    b'[' + hit + br',{"kind":"b","unused":{"x":"\q"}}]',
    b'[' + hit + br',{"kind":"a","score":77,}]',
):
    with open(P, "wb") as data:
        data.write(t)
    f = '.[]|select(.kind=="a" and .score>50)|{id,name}'
    results = []
    for b in (OLD, NEW):
        p = subprocess.run(["jq", "-c", f, P], executable=b, capture_output=True, env=array_env)
        results.append((p.returncode, p.stdout, p.stderr))
    F.append(f)
    if results[0] != results[1]:
        bad += 1
        print("DIFFERENT projection", t[-80:], *results)
# Repeated group keys must use the last field value, preserve the first row
# of each group in jq order and validate the rest of the row. Disable hand-off.
for t in (
    br'[{"kind":"z","id":1},{"kind":"a"},{"kind":null},{},null,{"kind":true},{"kind":false},{"kind":2},{"kind":2.0},{"kind":[]},{"kind":{}}]',
    br'[{"kind":"z"},{"kind":"a"},{"kind":"z","kind":"a"},{"kind":"z","k\u0069nd":"a"},{"k\u0069nd":"z","kind":"a"},{"kind":"\u0061"},{"kind":"z","other":[{"kind":"a"}]}]',
    br'[{"kind":"z"},{"kind":"a","kind":{"x":1}},{"kind":[],"kind":"z"},{"kind":"z","kind":null},{}]',
    br'[{"kind":{"x":2}},{"kind":{"x":1}},{"kind":{"x":2},"kind":{}},{"kind":{"x":2}}]',
    br'[{"kind":"a"},{"kind":"a","tail":[1,]}]',
    br'[{"kind":"a"},{"kind":"a","tail":{"bad":"\q"}}]',
    br'[{"kind":"a"},{"kind":"a"},2]',
    br'[{"kind":"b"},{"kind":"b"},{"kind":"b"},{"kind":"a"},{"kind":"a"},{"kind":"a","k\u0069nd":"b"},{}] []',
    b'[{"kind":"a"},{"kind":"a"},\n {"kind":"a"},\t{"kind":"a","tail":[1,]}]',
    br'[{"kind":"a"},{"kind":"a"},{"kind":"a"},]',
    br'[{"kind":"a"},{"kind":"a"},{"kind":"a"}{"kind":"a"}]',
    b'[{"kind":"a"},' + b'{"kind":"a"},' * 5040 + br'{"kind":"a","kind":"b"}]',
    b'[{"kind":"a"},' + b' ' * 65512 + br'{"kind":"a","k\u0069nd":"b"},{"kind":"b"}]',
):
    with open(P, "wb") as data:
        data.write(t)
    for f in ("group_by(.kind)|map({k:.[0].kind,n:length})", "unique_by(.kind)", "group_by(.kind.x)|map(length)"):
        results = []
        for b in (OLD, NEW):
            p = subprocess.run(["jq", "-c", f, P], executable=b, capture_output=True, env=array_env)
            results.append((p.returncode, p.stdout, p.stderr))
        F.append(f)
        if results[0] != results[1]:
            bad += 1
            print("DIFFERENT group", t[-80:], f, *results)
# `nan` in all its spellings, in a file, a pipe and a file as standard input, under everything that weighs values
for t in (b"[[nan],[nan]]", b"[NaN,1,nan]", b'[{"a":nan,"v":1},{"a":nan,"v":2},{"a":1}]', b"[[-nan],[nan1]]", b"nan", b'["nan","banana"]', b"[1e1000,-1e1000]", b"[1e308,1e308,-1e308,-1e308]", b"[[Infinity,-Infinity]]", b"[[1" + b"0" * 250 + b"e99,-1" + b"0" * 250 + b"e99]]", b'[{"a":Infinity,"b":-Infinity},{"a":Infinity,"b":-Infinity}]', b"[-Infinity,-1e999]", b"[1e999,Infinity,1.00]", b"[inf,1e309,-1e-400]", b"[1" + b"0" * 400 + b",Infinity]", b"[9007199254740993,9007199254740992,9007199254740993.0]", b'["info","Infinity","1e999","3e123"]', b" " * 1048575 + b"[[nan],[nan]]", b" " * 1048570 + b"[[nan],[nan]]"):
    open(P, "wb").write(t)
    for f in ("unique", "[.[],.[]]|unique", ".+.|unique", "[.,.]|unique", "sort", "sort_by(.a?)", "group_by(.)|length", "[min,max]", "map(.<1)", "map(.==.)", ".[0]==.[1]", "[.[0]<.[1],.[0]>=.[1]]", "[add]|unique", "{a:.,b:.}|.a==.b", "map(.a?)|unique", "[.[]|.v?]|sort", "map(add)|[.,.]|unique", "[.[]|[.[0]?+.[1]?]]|[.,.]|unique", "map([.a?+.b?])|[.,.]|unique|length", "map(.a? += 1)|sort", "[.[]|\"\\(.)-\"]|unique"):
        for how in ("name", "stdin", "pipe"):
            x, y = ((p.returncode, p.stdout, p.stderr) for p in (subprocess.run(["jq", "-c", f, *([P] if how == "name" else [])], executable=b, capture_output=True, **({"input": t} if how == "pipe" else {"stdin": open(P, "rb")})) for b in (OLD, NEW))); F.append(f)
            if x != y: bad += 1; print("DIFFERENT", t[-40:], f, how, x, y)
# input that breaks off or runs together, in every way three signs can
import itertools
for t in ("".join(p) for k in (1, 2, 3) for p in itertools.product('1n"{}[], \n', repeat=k)):
    for a in (["-c", "."], ["-cs", "."]):
        x, y = ((p.returncode, p.stdout, p.stderr) for p in (subprocess.run(["jq", *a], executable=b, input=t.encode(), capture_output=True) for b in (OLD, NEW))); F.append(t)
        # after an `n` alone jq looks at a byte it never set, and calls the literal numeric or not by that
        if "n" in t: x, y = ((c, o, e.replace(b"numeric ", b"")) for c, o, e in (x, y))
        if x != y: bad += 1; print("DIFFERENT", a, repr(t), x, y)
for a in (["-n", "$ARGS", "--jsonargs", "-ana"], ["-n", "$ARGS", "--args", "a"], [".", "--", "x"], ["-n", "$__prog_args"], ["-nr", "@text", "-c"]):
    x, y = ((p.returncode, p.stdout, p.stderr) for p in (subprocess.run(["jq", *a], executable=b, input=b"", capture_output=True) for b in (OLD, NEW))); F.append(a)
    if x != y: bad += 1; print("DIFFERENT", a, x, y)
os.unlink(P); print("filters", len(F), "different", bad); sys.exit(bad > 0)
