from audit import audit,controls
import gzip,json,csv,statistics as st
from collections import Counter,defaultdict
from multiprocessing import Pool
def world(pair):
    seed,m=pair; p=seed%12; rows=[];clocks=[];pre=[];details=[];counts=Counter()
    for x in [0,1]:
        L,E=json.load(gzip.open(f'data/{seed}-{m}-{x}.json.gz'))
        pre.append([e for e in L if e[0]<600])
        C=defaultdict(list);events=[];offers={};end={}
        for t,k,n,*args in L:
            counts[k]+=1
            if k=='wake':C[n].append(t);continue
            events.append([t,k,n,*args])
            if k=='offer':offers[n]=(t,*args)
            if k in ('no','yes','expire'):end[n]=k
        audit(events,E);clocks.append(C)
        for w in range(4):
            incoming=[];other=[];by=defaultdict(list);dest=Counter()
            for n,(t,a,b,d) in offers.items():
                if int(t//600)!=w or a==p:continue
                if b==p:incoming.append(d);dest[end.get(n,'open')]+=1
                else:other.append(d)
                by[a,b==p].append(d)
            details.append({a:st.mean(by[a,True])-st.mean(by[a,False]) for a in range(12) if by[a,True] and by[a,False]})
            e=[(a,b) for t,n,a,b in E if int(t//600)==w]
            out=sum(a==p for a,b in e);rec=sum(b==p for a,b in e)
            N=len(incoming);dur=st.mean(incoming) if N else None
            rows.append(dict(seed=seed,person=p,mode=m,shock=x,window=w,invites=N,share=N/(N+len(other)),duration=dur,diff=dur-st.mean(other) if N else None,expired=dest['expire'],pending=dest['open'],received=rec,initiated=out,participation=rec+out,rest=len(e)-rec-out,total=len(e),partners=len({a+b-p for a,b in e if p in (a,b)})))
    assert pre[0]==pre[1]
    for i in range(12):
        assert len(clocks[0][i])==len(clocks[1][i])==480
        for j,(a,b) in enumerate(zip(clocks[0][i],clocks[1][i])):
            t=j//5*25
            assert t<=a<t+25 and abs(b-(t+(a-t)/4 if i==p and t>=600 else a))<1e-9
    for j in range(4):
        shared=details[j].keys() & details[j+4].keys()
        for h in (j,j+4):rows[h]['matched']=st.mean(details[h][a] for a in shared) if shared else None
    return rows,counts
if __name__=='__main__':
    controls()
    with Pool(5) as pool:res=pool.map(world,[(s,m) for m in 'GRVF' for s in range(100,160)])
    rows=[r for rr,c in res for r in rr];print(sum((c for rr,c in res),Counter()))
    with open('results.csv','w') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0]);writer.writeheader();writer.writerows(rows)
    for m in 'GRVF':
        a=[rr for rr,c in res if rr[0]['mode']==m]
        def delta(r,k,w=3):return r[w+4][k]-r[w][k]
        print(m,'exclusion',sum(delta(r,'share')<min(0,delta(r,'share',1)) for r in a))
        for k in ['share','diff','matched','participation','total']:
            z=[delta(r,k) for r in a if all(r[i][k]!=None for i in [3,7])]
            print(k,len(z),sum(x>0 for x in z),sum(x<0 for x in z),round(st.mean(z),5))
        for j in [1,5,2,6,3,7]:
            b=[r[j] for r in a]
            print(j,*[round(st.mean(r[k] for r in b if r[k]!=None),4) for k in list(rows[0])[5:]],round(sum(r['expired'] for r in b)/sum(r['invites']-r['pending'] for r in b),4))
