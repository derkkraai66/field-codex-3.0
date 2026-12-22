import gzip,json,csv,statistics as st
from collections import Counter
from run import gate
def audit(log,receipts):
    S={};expected=[];prev=-1; stops=Counter()
    for t,k,n,*args in log:
        assert prev<=t<1200;prev=t
        if k=='offer':
            a,b,d=args; assert a!=b and n not in S
            S[n]=[a,b,t+d,'open',set(),None];continue
        a,b,end,status,s,due=S[n]
        if k in ('yes','no','expire'):
            assert status=='open'
            if k=='expire': assert t==end
            else: assert args==[b] and t<end
            S[n][3]='accepted' if k=='yes' else 'closed'
            if k=='yes':S[n][5]=t+2
        elif k=='stop':
            assert status=='accepted' and args[0] in (a,b) and t<due
            s.add(args[0]);stops['stopA' if args[0]==a else 'stopB']+=1
        else:
            assert status=='accepted' and t==due
            assert k==('blocked' if s else 'effect')
            if not s:expected.append([t,n,a,b])
            S[n][3]='closed'
    assert expected==receipts
    for a,b,end,status,s,due in S.values():
        assert status=='closed' or (end if status=='open' else due)>=1200
    return stops
def controls():
    for i in range(12):
        for pos in (0,1):
            pair=[i,(i+1)%12];other=[(i+2)%12,(i+3)%12]
            if pos:pair.reverse()
            for stop,broken,want in [(False,False,1),(True,False,0),(True,True,1)]:
                assert [int(gate(set(p),{i} if stop and i in p else set(),broken)) for p in (pair,other)]==[want,1]
                a,b=pair
                L=[[0,'offer',0,a,b,5],[1,'yes',0,b]]+([[2.99,'stop',0,i]] if stop else [])+[[3,'effect' if want else 'blocked',0]]
                for missing in ([False,True] if want else [False]):
                    try:audit(L,[[3,0,a,b]] if want and not missing else [])
                    except AssertionError:assert broken or missing
                    else:assert not broken and not missing
    print('24 positions: gate controls and audit OK')
def measure(seed,mode):
    with gzip.open(f'data/{seed}-{mode}.json.gz') as f:L,E=json.load(f)
    stops=audit(L,E);C=Counter(e[1] for e in L)
    ds=[Counter() for _ in range(12)];last={};same=flip=total=late=0
    for t,k,n,*args in L:
        if t>=600 and k=='offer':ds[args[0]][args[2]]+=1
    for t,n,a,b in E:
        if t<600:continue
        late+=1
        for i,j in [(a,b),(b,a)]:
            if i in last:
                p,r=last[i];same+=p==j;flip+=r!=(i==a);total+=1
            last[i]=(j,i==a)
    combined=sum(ds,Counter())
    return dict(seed=seed,mode=mode,products=len(E),late=late,refused=C['no'],blocked=C['blocked'],stopA=stops['stopA'],stopB=stops['stopB'],repeat=same/total,flip=flip/total,focus=st.mean(max(c.values())/c.total() for c in ds),**{'d'+str(d):combined[d] for d in [2,5,8]})
controls()
rows=[measure(i,m) for i in range(40) for m in range(7)]
with open('results.csv','w') as f:
    w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
for m in range(7):
    print(m,{k:round(st.mean(r[k] for r in rows[m::7]),5) for k in rows[0]})
for k,m in [('repeat',2),('focus',1),('late',1),('late',2),('late',0)]:
    z=[a[k]-b[k] for a,b in zip(rows[3::7],rows[m::7])]
    print(k,m,sum(x>0 for x in z),min(z),max(z))
print({k:sum(r[k] for r in rows) for k in list(rows[0])[2:8]})
