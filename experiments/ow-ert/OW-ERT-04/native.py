# Verkennend: iedere detectie afzonderlijk wegnemen op de oorspronkelijke plek.
from world import *
def read(name):return np.unpackbits(np.load('data/'+name+'.npz')['frames'],axis=2)
def repeat(arg):
    i,(seed,t,y,x,num,c,d)=arg
    h=read('A'+str(seed))[t:]
    a=h[0].copy()
    for u,v in c:a[u,v]=0
    b=history(a,160-t);save('D'+str(i),b)
    candidates=~(h.any(axis=0)|b.any(axis=0)|access(a)|access(h[0]))
    goals=[]
    if candidates.any():
        r=np.array([access(z) for z in h]);s=np.array([access(z) for z in b])
        for u,v in coords(candidates):
            x1=r[:,u,v];x2=s[:,u,v]
            if x1[-10:].all() and not x2.any():goals.append([u,v,'open',int(x1.argmax())+t])
            if x2[-10:].all() and not x1.any():goals.append([u,v,'close',int(x2.argmax())+t])
    return [i,seed,t,int(candidates.sum()),goals]
if __name__=='__main__':
    with Pool(5) as pool:r=pool.map(repeat,enumerate(json.load(open('hits.json'))))
    json.dump(r,open('native.json','w'))
    print(sum(x[3] for x in r),[x for x in r if x[-1]])
