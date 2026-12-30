"""Runs the tests/*.test files of a jq source tree through the plain command line, so any jq can be
measured. jq_suite.py JQ_SOURCE_TREE NAME=BINARY...   The first binary is the reference."""
import re,sys,subprocess,json,os,concurrent.futures as cf
root=sys.argv[1]; bins=[a.split('=',1) for a in sys.argv[2:]]
def load(p):
    L=open(p,'rb').read().split(b'\n'); i=0; T=[]
    def skip(l): return not l.strip() or l.lstrip().startswith(b'#')
    while i<len(L):
        if skip(L[i]): i+=1; continue
        if L[i].startswith(b'%%FAIL'):
            i+=1
            prog=L[i]; i+=1; T.append((prog,None,None))
            while i<len(L) and L[i].strip(): i+=1
            continue
        prog=L[i]; inp=L[i+1] if i+1<len(L) else b''; i+=2; out=[]
        while i<len(L) and not skip(L[i]): out.append(L[i]); i+=1
        T.append((prog,inp,out))
    return T
def run(b,a,i):
    try: p=subprocess.run([b]+(['-L',root+'/tests/modules'] if any(re.search(r'\b(import|include|modulemeta|get_search_list)\b',x) for x in a) else [])+a,input=i,capture_output=True,timeout=20,cwd=root,env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8','HOME':'/x'}); return p.returncode,p.stdout,p.stderr
    except (subprocess.TimeoutExpired,ValueError): return 'X',b'',b''
def ok(b,t):
    prog,inp,want=t
    r=run(b,['-c',prog.decode('utf8','surrogateescape')],inp or b'null')
    if want is None: return r[0]==3
    ref=[run(REF,['-c','.'],w)[1] for w in want]
    return r[1]==b''.join(ref)
REF=bins[0][1]
with cf.ThreadPoolExecutor(12) as P:
    for f in sorted(os.listdir(root+'/tests')):
        if not f.endswith('.test'): continue
        T=load(root+'/tests/'+f); row=[]
        for n,b in bins:
            R=list(P.map(lambda t:ok(b,t),T)); row.append(f'{n} {sum(R)}/{len(T)}')
            if n!=bins[0][0]:
                for t,g in zip(T,R):
                    if not g: print('   FAIL',n,f,t[0][:110])
            else:
                for t,g in zip(T,R):
                    if not g: print('   REFMISS',f,t[0][:110],run(b,['-c',t[0].decode('utf8','surrogateescape')],t[1] or b'null')[:2],t[2])
        # Beside passing: the very same output, messages and exit status for every program in the file.
        alike=[t for t in T if run(bins[0][1],['-c',t[0].decode('utf8','surrogateescape')],t[1] or b'null')!=run(bins[-1][1],['-c',t[0].decode('utf8','surrogateescape')],t[1] or b'null')]
        for t in alike: print('   NOT ALIKE',f,t[0][:110])
        print(f,' | '.join(row),'| not alike',len(alike))
