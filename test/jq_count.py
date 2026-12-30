"""Which line jq says it is on: values beside and across the 4,095 bytes it reads at a time.
jq_count.py OLD NEW [SEED]"""
import subprocess, os, random, shutil, sys, tempfile
J = [os.path.abspath(x) for x in sys.argv[1:3]]; r = random.Random(int(sys.argv[3]) if len(sys.argv) > 3 else 3); P = tempfile.mktemp(); bad=n=0
for q in range(700):
    t=""
    for _ in range(r.randint(1,9)):
        k=r.random(); w=r.choice([1,3,50,4080,4090,4093,4094,4095,4096,4097,5000,8185,8189,8190,8191,12000]) if k<.6 else 2
        t+=r.choice(['"'+"a"*max(0,w-2)+'"',"1","[1,2]","{\"a\":\""+"b"*w+"\"}","null","\n","\n\n"," "*r.choice([1,4094,4095])])+r.choice([" ","\n","\n",""," \n"])
    if r.random()<.15: t+=r.choice(["{","]","nul","\"x"])
    open(P,"w").write(t)
    for a in (["-c","input_line_number"],["-n","[inputs|input_line_number]"],["-c","[input_line_number,(try input catch 9|length?),input_line_number]"],["-n","try input catch .,input_line_number"],["-c","error"],["-R","input_line_number"]):
        for how in ("f","p"):
            o=[]
            for b in J: p=subprocess.run([b]+a+([P] if how=="f" else []),input=t.encode() if how=="p" else b"",capture_output=True); o.append((p.returncode,p.stdout,p.stderr))
            n+=1
            if o[0]!=o[1]: bad+=1; bad<6 and print("DIFF",a,how,[len(x) for x in t.split("\n")][:12],repr(t[:60]),*(str(x)[-160:] for x in o))
# Files that end in the middle of something, run into each other, are missing or are folders.
d = tempfile.mkdtemp(); K = ["1", "12", '"x"', "[1]", '{"a":1}', "null", "nan", "true", '"', "[", "{", "]", "n", "tru", "-", "1e", "\n", "\n", " ", "\n\n", " \n", '"a\nb"', ",", ":", "\0"]
for q in range(3000):
    F = [f"{d}/{i}" for i in range(r.randint(1, 3))]
    for f in F: open(f, "w").write("".join(r.choice(K[:8] + K[16:21] if r.random() < .85 else K) for _ in range(r.randint(0, 5))))
    pipe = r.random() < .3; i = open(F[0], "rb").read() if pipe else b""
    if r.random() < .1: F.insert(r.randint(0, len(F)), r.choice([d, d + "/none"]))
    a = r.choice([["-c", "[.,input_line_number,input_filename]"], ["-c", ".a"], ["-nc", "[inputs|input_line_number]"], ["-nc", "try input catch .,input_line_number,(try input catch .),input_line_number"], ["-c", "input"], ["-sc", "."], ["-c", "[.,input_line_number,(try input catch 9),input_line_number]"], ["-c", "error"], ["-R", "[.,input_line_number]"], ["--stream", "-c", "[.,input_line_number]"], ["--seq", "-c", "."], ["-nc", "reduce inputs as $x (0;.+1)|input_line_number"], ["-nc", "first(inputs)|input_line_number"]])
    x, y = ((p.returncode, p.stdout, p.stderr) for p in (subprocess.run(["jq"] + a + ([] if pipe else F), executable=b, input=i, capture_output=True) for b in J)); n += 1
    # What a first `n` alone is called hangs on a byte that jq never set.
    if x[2].replace(b"numeric ", b"") == y[2].replace(b"numeric ", b""): x, y = x[:2], y[:2]
    if x != y: bad += 1; bad < 6 and print("DIFF", a, pipe, [open(f, "rb").read() if os.path.isfile(f) else f for f in F], x, y)
shutil.rmtree(d)
print("line numbers",n,"different",bad)
os.unlink(P); sys.exit(bad > 0)
