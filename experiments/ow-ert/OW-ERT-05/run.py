import numpy as np, csv,os
from multiprocessing import Pool
modes='O N B1 B3 B7 A7 X1 X3 X7'.split()
def setup(seed):
 r=np.random.default_rng(seed);a=np.zeros((24,24),np.int8)
 for c,k in [(4,1),(14,2)]:a[9:15,c:c+6]=k*(r.random((6,6))<.35)
 return a,r.integers(0,2,(120,24,24),dtype=np.int8)
def run(seed):
 a,coin=setup(seed)
 z=np.repeat(a[None],len(modes),0);z[1,z[1]==2]=0
 L=np.array([0,0,1,3,7,7,1,3,7],np.int8)[:,None,None]
 blocked=np.array([0,0,2,2,2,1,3,3,3],np.int8)[:,None,None]
 wait=np.zeros_like(z);H=[z.copy()];R=[];V=[]
 for t in range(120):
    p=np.pad(z,((0,0),(1,1),(1,1)),mode='wrap')
    adj=np.stack([p[:,i:i+24,j:j+24] for i in range(3) for j in range(3) if (i,j)!=(1,1)])
    adj=np.maximum(adj,0)
    eligible=((adj>0).sum(axis=0)==2)&(z==0)
    first=np.take_along_axis(adj,(adj>0).argmax(axis=0)[None],axis=0)[0]
    child=np.where(coin[t],adj.sum(axis=0,dtype=np.int8)-first,first)
    claim=(wait>0)&(z==0)
    veto=eligible&claim&((blocked&child)!=0)
    R.append(claim.sum((1,2)));V.append(veto.sum((1,2)))
    new=np.where(z>0,-z,np.where(eligible&~veto,child,0)).astype(np.int8)
    wait=np.where(z==-1,L,np.where(new!=0,0,np.maximum(wait-1,0))).astype(np.int8)
    z=new;H.append(z.copy())
 H=np.stack(H);R=np.array(R);V=np.array(V)
 np.savez_compressed('data/%s.npz'%seed,H=H,R=R,V=V,coins=np.packbits(coin))
 return [[seed,m,*[int((H[:,i]==c).any(axis=(1,2)).sum()) for c in [1,2]],int(V[:,i].sum()),int(R[:,i].sum())] for i,m in enumerate(modes)]
if __name__=='__main__':
 os.makedirs('data',exist_ok=True)
 with Pool(5) as pool:r=pool.map(run,range(500,756))
 with open('results.csv','w') as f:
    w=csv.writer(f);w.writerow(['seed','mode','durationA','durationB','veto','claims']);w.writerows(x for rr in r for x in rr)
