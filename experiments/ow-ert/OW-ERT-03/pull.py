# Verkennende tegenproef. Bij een vrije stap komt een blok direct achter de bewoner mee.
from check import *
def pull(seed):
    start,T=json.load(gzip.open('runs/%d.json.gz'%seed))
    a=set(start);log=[];broken=0
    for n,(old,seq,_) in enumerate(T['P'],1):
        r=random.Random(seed*10000+1000+n)
        i=r.randrange(576)
        while i in a:i=r.randrange(576)
        before=fixed(a)[1]
        for c in seq:
            d=int(c,16)%4;j=step(i,d);z=step(j,d);h=step(i,(d+2)%4)
            if j in a:
                if z in a:continue
                a.remove(j);a.add(z)
            elif h in a:a.remove(h);a.add(i)
            i=j
        assert len(a)==160 and i not in a
        count,locked=fixed(a);broken+=len(before-a)
        log.append(dict(seed=seed,n=n,squares=count,fixed_geometry=len(locked),maphex=format(sum(1<<j for j in a),'0144x')))
    return log
if __name__=='__main__':
    with Pool(5) as pool:R=pool.map(pull,range(300,380))
    with open('pull.csv','w') as f:
        w=csv.DictWriter(f,fieldnames=R[0][0]);w.writeheader()
        for r in R:w.writerows(r)
    p=[int(x['squares']) for x in csv.DictReader(open('structure.csv')) if x['mode']=='P' and x['n']=='200']
    print('pull squares',st.mean(r[-1]['squares'] for r in R),'fewer',sum(r[-1]['squares']<v for r,v in zip(R,p)))
