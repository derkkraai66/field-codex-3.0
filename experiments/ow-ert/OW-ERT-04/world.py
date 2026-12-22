import numpy as np, scipy.ndimage as nd, csv,json,os
from multiprocessing import Pool
from itertools import product,combinations
def blank():return np.zeros((80,80),np.uint8)
def img(coords):
    a=blank()
    for y,x in coords:a[y,x]=1
    return a
def step(a):
    p=np.pad(a,1)
    n=sum(p[i:i+80,j:j+80] for i,j in product(range(3),repeat=2) if i!=1 or j!=1)
    return ((n==3)|((n==2)&a.astype(bool))).astype(np.uint8)
def history(a,n):
    L=[a]
    for i in range(n):L.append(step(L[-1]))
    return np.array(L)
def access(a):
    l,_=nd.label(a==0)
    ids=np.unique(np.r_[l[0],l[-1],l[:,0],l[:,-1]])
    return np.isin(l,ids[ids>0])
def coords(a):return np.argwhere(a).tolist()
def shift(c,d):return (np.array(c)+d).tolist()
def find(a):
    l,k=nd.label(a,np.ones((3,3)));out=[]
    for i,(sy,sx) in enumerate(nd.find_objects(l),1):
        y,x=sy.start,sx.start
        c=coords(l==i)
        if not 3<=len(c)<=20 or min(y,x,80-sy.stop,80-sx.stop)<2:continue
        if any(a[u-2:u+3,v-2:v+3].sum()>(l[u-2:u+3,v-2:v+3]==i).sum() for u,v in c):continue
        q=shift(c,[25-y,25-x]);h=history(img(q),8)
        f=coords(h[4])
        if len(f)!=len(q):continue
        d=np.subtract(f[0],q[0])
        if d.any() and f==shift(q,d) and coords(h[8])==shift(q,d*2):
            out.append((y,x,i,c,d.tolist()))
    return sorted(out)
def save(name,h):np.savez_compressed('data/'+name,frames=np.packbits(h,axis=-1))
def natural(seed):
    a=blank();a[16:64,16:64]=np.random.default_rng(seed).random((48,48))<.28
    h=history(a,160);save('A'+str(seed),h)
    hits=[[seed,t,*z] for t in (40,80,120) for z in find(h[t])]
    enclosed=(h[40]==0)&~access(h[40])
    always=enclosed&~h[40:].any(axis=0)
    opened=np.zeros_like(always);n=blank()
    if always.any():
        for b in h[41:]:
            n=(n+1)*access(b)
            opened|=(n>=10)&always
    return [seed,len(hits),int(enclosed.sum()),int(always.sum()),int(opened.sum())],hits
def write(name,header,rows):
    with open(name+'.csv','w') as f:
        w=csv.writer(f);w.writerow(header);w.writerows(rows)
def target(y,x):return [[y-1,x],[y+1,x],[y,x-1],[y,x+1]]
def trial(args):
    kind,dy,dx,y,x,c=args
    wall=img(target(y,x));assert np.array_equal(step(wall),wall) and not access(wall)[y,x]
    a=img(c)|wall
    assert a.sum()==len(c)+4 and not access(a)[y,x]
    h=history(a,100);save(f'{kind}_{dy}_{dx}',h)
    reach=np.array([access(b) for b in h]);r=reach[:,y,x];occ=h[:,y,x]
    strict=not occ.any() and r[-10:].all()
    loss=reach[0]&~h.any(axis=0)&~reach[-10:].any(axis=0)
    return [kind,dy,dx,y,x,int(strict),int(r.any()),int(occ.any()),int(r[-1]),int(np.argmax(r)) if r.any() else -1,int(loss.sum()),int(h[0].sum()),int(h[-1].sum())]
if __name__=='__main__':
    os.makedirs('data',exist_ok=True)
    with Pool(5) as pool:
        res=pool.map(natural,range(400,500))
        write('natural',['seed','hits','enclosed40','always_empty','reopened'],[r[0] for r in res])
        hits=[h for r in res for h in r[1]]
        json.dump(hits,open('hits.json','w'))
        if not hits:raise SystemExit('Geen treffer')
        seed,t,y,x,i,c,d=hits[0];print(hits[0],flush=True)
        q=shift(c,[40-y,40-x]);Y,X=np.max(q,axis=0).tolist()
        u,v=np.rint(np.mean(q,axis=0)).astype(int)+8*np.array(d)
        other=next([list(j) for j in p] for p in combinations(product(range(40,Y+1),range(40,X+1)),len(q)) if np.min(p,axis=0).tolist()==[40,40] and np.max(p,axis=0).tolist()==[Y,X] and [list(j) for j in p]!=q)
        jobs=[]
        for kind,s in [('B',q),('C',other)]:
            save(kind+'solo',history(img(s),100))
            jobs.extend((kind,j,k,u+j,v+k,s) for j,k in product(range(-4,5),repeat=2))
        write('trial','kind dy dx y x strict ever occupied final first loss count0 count100'.split(),pool.map(trial,jobs))
