"""Which line jq says it is on: values beside and across the 4,095 bytes it reads at a time.
jq_count.py OLD NEW [SEED]"""
import subprocess, os, random, sys, tempfile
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
print("line numbers",n,"different",bad)
os.unlink(P); sys.exit(bad > 0)
