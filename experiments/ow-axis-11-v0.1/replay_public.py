"""Re-run the primary, candidate-removal and no-local-force tests from the
original initial conditions without depending on the large historical traces.
The original methods and their historical verification script remain unchanged.
"""
import json, csv, hashlib, sys, time
from pathlib import Path
from multiprocessing import get_context
from concurrent.futures import ProcessPoolExecutor
from experiment import calculate, init, replay, key, save, np, baseline40
P=Path(__file__).parent
def run(job):
    row,mode=job
    return calculate(row,REF,N,mode)
def build(seeds,workers):
    cases=[r for r in json.load(open(P/'cases.json')) if r['valid']]
    all_rows=[]; alt_rows=[]; strict_rows=[]
    global REF,N
    for seed,N in seeds:
        group=[r for r in cases if r['seed']==seed and r['n']==N]
        REF=replay(init(seed),0,1600*N,.025/N)
        sel={key(group[i]) for i in np.random.default_rng(1100+seed+N).choice(len(group),12,replace=False)}
        sel|={(64,1,63,76),(64,2,58,86)}
        jobs=[(r,'blocked') for r in group]+[(r,'candidate') for r in group if key(r) in sel]
        with ProcessPoolExecutor(max_workers=workers,mp_context=get_context('fork')) as pool:
            result=list(pool.map(run,jobs,chunksize=1))
        primary=[r for r in result if r['mode']=='blocked']
        all_rows+=primary;alt_rows +=[r for r in result if r['mode']=='candidate']
        idx={key(r):r for r in group}
        strict_jobs=[(idx[key(r)],'strict') for r in primary if min(r['minpair'])<2]
        with ProcessPoolExecutor(max_workers=workers,mp_context=get_context('fork')) as pool:
            strict_rows+=list(pool.map(run,strict_jobs,chunksize=1))
        print(seed,N,len(primary),sum(r['maxrad']>12 for r in primary),flush=True)
        del REF
    return all_rows,alt_rows,sorted(strict_rows,key=lambda r:(r['seed'],r['n'],next(i for i,c in enumerate(cases) if key(c)==key(r))))
def csv_compare(rows,filename):
    # Compare every original reported scalar/stat dictionary excluding checkpoint series.
    with open(P/filename,newline='') as f: expected=list(csv.DictReader(f))
    actual=[{k:str(v) if v is not None else '' for k,v in row.items() if k!='series'} for row in rows]
    if actual!=expected:
        for i,(a,b) in enumerate(zip(actual,expected)):
            if a!=b:print('First mismatch',filename,i,{k:(a[k],b[k]) for k in a if a[k]!=b[k]});break
        raise AssertionError(filename)
    print(filename, 'all rows exact', len(rows),flush=True)
def main():
    rows,alt,strict=build([(64,1),(67,1),(64,2),(67,2)],int(sys.argv[1]) if len(sys.argv)>1 else 8)
    for name,data in [('results',rows),('sensitivity',alt),('strict',strict)]:
        csv_compare(data,name+'.csv')
        expected=json.load(open(P/'original-result-sha256.json'))[name+'.json']
        actual=hashlib.sha256(json.dumps(data,separators=(',',':')).encode()).hexdigest()
        assert actual==expected,(name,actual,expected)
        print(name+'.json SHA-256 exact',actual)
    assert sum(r['maxrad']>12 for r in rows)==112
    assert sum(r['last']==25.0 for r in rows)==226
    assert sum(r['new_far_pairs']>0 for r in rows)==2
    assert sum(r['maxrad']>12 for r in rows if min(r['minpair'])>=2)+sum(r['maxrad']>12 for r in strict)==112
    print('All three original full JSON result hashes and all CSV values match.')
if __name__=='__main__':main()
