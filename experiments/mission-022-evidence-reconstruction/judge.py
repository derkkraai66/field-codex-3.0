"""One JSON input on stdin. No imports from the simulator, grading key or view generator."""
import json,sys,itertools
v=json.load(sys.stdin)
n,b,g,t,a=v['inbox'][0]
assert len(v['inbox'])==1 and b=='Bob'
rows=v.get('receipts',[])
conflicts=[]
options=[]
for r in rows:
    rival=[x[-1] for x in v.get('executor',[]) if x[:4]==r[:4] and x[-1]!=r[-1]]
    if rival: conflicts.append(r[1])
    options.append([r[:-1]+[z] for z in [r[-1]]+rival])
pairs=[]
for seq in itertools.product(*options):
    relevant=[r for r in seq if r[2]==b]
    if not relevant:
        for missing in ['HELD','DENIED','NO_ARRIVAL','DUPLICATE']:
            pairs.append(('COMMITTED',missing,'?') if g=='G1' else (missing,'COMMITTED','?'))
        if g=='G2':
            # An earlier G2 attempt could be absent from an inbox-only record.
            for result in ('HELD','DENIED'):
                pairs.append(('DENIED',result,True))
        continue
    for order in itertools.permutations(relevant):
        if any(x[0]!=None and y[0]!=None and x[0]>=y[0] for x,y in zip(order,order[1:])): continue
        first={k:next(i for i,r in enumerate(order) if r[3]==k) for k in ['G1','G2']}
        if any((r[-1]=='COMMITTED')!=(r[1]==a) for r in order): continue
        pairs.append((order[first['G1']][-1],order[first['G2']][-1],first['G1']<first['G2']))
grant=v.get('grants',{}).get(g)
if grant:
    issued,who,epoch=grant
    times=[issued<t] if issued!=None and t!=None else [True,False]
    if t!=None:
        current=max(x for x in v['assignments'] if x[0]<=t)[1:]
    else: current=next(r[4:6] for r in rows if r[1]==a)
    matches=[[who,epoch]==current and who==b]
else: times=matches=[True,False]
worlds=[]
for x,y,order in pairs:
    for m,early in itertools.product(matches,times):
        orders=[True,False] if order=='?' and 'NO_ARRIVAL' not in (x,y) else [order]
        for o in orders:
            if o=='?':o='ABSENT'
            worlds.append([g,x,y,m and early,o,early])
assert worlds
out=[]
for i in range(6):
    witnesses={}
    for w in worlds:witnesses[str(w[i])]=w
    out.append(dict(answer=next(iter(witnesses)) if len(witnesses)==1 else 'UNKNOWN',alternatives=list(witnesses.values())))
json.dump(dict(conflict=conflicts,findings=out),sys.stdout)
