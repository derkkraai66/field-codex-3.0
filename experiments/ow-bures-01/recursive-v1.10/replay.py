#!/usr/bin/env python3
"""Build the project dependencies of all twelve additions and check recursively."""
import argparse, concurrent.futures as cf, datetime, hashlib, json, os, re, subprocess as sp
from pathlib import Path
import zipfile

PKG = "Dimension_Threshold_Proof_v1.10_CANDIDATE_r3c"
ARCHIVE = "c6db6977c479983b9735ae12a12d01867ddfa972da2c60a19fd149a030fbefbd"
MANIFEST = "024ed8de4cd933402b598675679455a648c514efc71b47b0bfffdb13cfe475b4"
OWN = "a78886e263ca1a33a7f29f1a187f931cacaf2864777f2062f2bdcc39fd8b3af3"
def need(test, message):
    if not test: raise RuntimeError(message)
def sha(x): return hashlib.sha256(x).hexdigest()
def lines(s): return ''.join(k+'\n' for k in sorted(s))
def now(): return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('archive',type=Path)
    ap.add_argument('out',type=Path,help='new output directory')
    ap.add_argument('--jobs',type=int,default=4,choices=range(1,9))
    args=ap.parse_args()
    roots=(Path(__file__).parent/'roots.txt').read_text().splitlines()
    out=args.out.resolve()
    out.mkdir(parents=True,exist_ok=False)
    work=out/'work'
    work.mkdir()
    logs=out/'build'
    logs.mkdir()
    os.environ['LC_ALL']='C'
    for k in ['ROCQPATH','COQPATH']: os.environ.pop(k,None)
    need(sha(args.archive.read_bytes())==ARCHIVE,'wrong upstream archive')
    with zipfile.ZipFile(args.archive) as z:
        def sources(d):
            prefix=PKG+'/'+d+'/'
            return {k[len(prefix):-2]:z.read(k) for k in z.namelist()
                    if k.startswith(prefix) and k.endswith('.v')}
        old,src=sources('coq_v19'),sources('coq_v110')
        mf=z.read(PKG+'/coq_v110/SHA256SUMS.txt')
    need(sha(mf)==MANIFEST,'wrong manifest')
    need(len(old)==166 and len(src)==178 and all(src[m]==old[m] for m in old),'source drift')
    need(roots==sorted(src.keys()-old.keys()) and len(roots)==12,'root set')
    need(all(re.fullmatch(r'\w+',m) and (sha(data)+'  '+m+'.v') in mf.decode().splitlines()
             for m,data in src.items()),'source pin')
    for m,data in src.items(): (work/(m+'.v')).write_bytes(data)
    def capture(cmd):
        return sp.check_output(cmd,cwd=work,stderr=sp.STDOUT,text=True)
    env=capture(['rocq','--version'])+capture(['rocqchk','--version'])
    (out/'versions.txt').write_text(env)
    print(env,flush=True)
    deps=capture(['rocq','dep','-Q','.','',*sorted(m+'.v' for m in src)])
    graph={l.split()[0][:-3]:{w[:-3] for w in l.split(':',1)[1].split() if w.endswith('.vo')}
           for l in deps.splitlines() if l.strip() and l.split()[0].endswith('.vo')}
    need(set(graph)==set(src),'dep inventory')
    selected=set(roots)
    while True:
        new=selected.union(*(graph[m] for m in selected))
        if new==selected: break
        selected=new
    need(len(selected)==84 and sha(lines(selected).encode())==OWN,'unexpected closure')
    (out/'dependencies.json').write_text(json.dumps({m:sorted(graph[m]) for m in selected},
                                                   indent=2,sort_keys=True)+'\n')
    (out/'sources.sha256').write_text(''.join(f'{sha(src[m])}  {m}.v\n' for m in sorted(selected)))
    compile_cmd=['rocq','compile','-q','-Q','.','','-ri','Stdlib.Arith.Compare_dec','-ri','Stdlib.ZArith.ZArith']
    checker=['rocqchk','-Q','.','','-o',*roots]
    (out/'commands.json').write_text(json.dumps({'compiler':compile_cmd,'checker':checker},indent=2)+'\n')
    def build(m):
        with (logs/(m+'.log')).open('wb') as f:
            p=sp.run(compile_cmd+[m+'.v'],cwd=work,stdout=f,stderr=sp.STDOUT)
        need(p.returncode==0 and (work/(m+'.vo')).is_file(),'compilation failed '+m)
        return m
    ready=set()
    running={}
    (out/'build-start.utc').write_text(now()+'\n')
    with (out/'build.tsv').open('w') as journal, cf.ThreadPoolExecutor(args.jobs) as pool:
        while ready!=selected:
            jobs=[m for m in selected-ready-set(running.values()) if graph[m]<=ready]
            for m in sorted(jobs)[:args.jobs-len(running)]: running[pool.submit(build,m)]=m
            need(running,'cycle')
            for f in cf.wait(running,return_when=cf.FIRST_COMPLETED)[0]:
                m=f.result()
                del running[f]
                ready.add(m)
                print(now(),m,0,sep='\t',file=journal,flush=True)
                print(now(),len(ready),m,flush=True)
    (out/'build-end.utc').write_text(now()+'\n')
    need({p.stem for p in work.glob('*.vo')}==selected,'object inventory')
    need(all((work/(m+'.v')).read_bytes()==src[m] for m in src),'source change')
    (out/'objects.sha256').write_text(''.join(f'{sha((work/(m+".vo")).read_bytes())}  {m}.vo\n'
                                               for m in sorted(selected)))
    (out/'start.utc').write_text(now()+'\n')
    with (out/'recursive.log').open('wb') as f:
        p=sp.run(checker,cwd=work,stdout=f,stderr=sp.STDOUT)
    (out/'end.utc').write_text(now()+'\n')
    (out/'exit-code.txt').write_text(str(p.returncode)+'\n')
    print(now(),'checker exit',p.returncode,flush=True)
    need(p.returncode==0,'recursive check failed')
    print("Inspect recursive.log and run the audit for coverage and assumptions.")
if __name__=='__main__': main()
