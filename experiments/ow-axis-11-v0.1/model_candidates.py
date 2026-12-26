import os
os.environ['OPENBLAS_NUM_THREADS']='1'
from pathlib import Path
import numpy as np,json
from scipy.spatial.distance import cdist
from cores import unit
from typing import NamedTuple
P=Path(__file__).parent
REFS=json.load(open(P/'refs.json'))
class State(NamedTuple):
 x:np.ndarray
 v:np.ndarray
 credit:np.ndarray
 pause:np.ndarray
 load:np.ndarray
 known:np.ndarray
class Frame(NamedTuple):
 s:State
 on:np.ndarray
 choice:np.ndarray
def init(seed):
 p=np.load(P/'input'/f'{seed}.npz')
 return State(p['x'],p['v'],np.zeros((96,96)),np.zeros(96,bool),np.zeros(96),np.zeros(96,bool))
def smooth(u):
 u=np.clip(u,0,1);return u*u*(3-2*u)
def step(s,dt,omit=None):
 x,v,credit,pause,load,known=s;old=credit>0
 d=cdist(x,x); q=np.maximum(0,1-d/3.)
 local=np.where(d<.65,-4*(.65-d),1.25*(d-.65)*q*q)
 u=np.clip((2.-d)/.30,0,1);local=np.where(d<.65,local,local*u*u*(3-2*u))
 w=smooth((d-2)/.5)*smooth((12-d)/2)
 prod=x@v.T;h=np.diag(prod);dot=(h[:,None]+h[None,:])-(prod+prod.T)
 tail=.0015*w;tail[dot<=0]=0
 free=~pause;tail[~(free[:,None]&free[None,:])]=0
 can=tail>0;within=(d>2)&(d<12)
 if omit is not None:
  r,j=omit;can[r,j]=can[j,r]=False;within[r,j]=within[j,r]=False
 t=can.sum(1);a=(can&old).sum(1);b=(within&old).sum(1);c=t-a;dd=within.sum(1)-b
 decide=known&free&(t>0);ch=np.zeros(96,np.uint8)
 ch[decide]=np.where((a*np.maximum(1,dd)>=c*np.maximum(1,b))[decide],1,2)
 banned=((ch==1)[:,None]&~old)|((ch==2)[:,None]&old)
 tail[banned|banned.T]=0
 if omit is not None:
  r,j=omit;tail[r,j]=tail[j,r]=0
 F=tail+local;on=tail>0;deg=on.sum(1)
 f=np.divide(F,d,out=np.zeros_like(d),where=d>1e-9)
 acc=f@x-f.sum(axis=1)[:,None]*x
 acc+=2.2*(.85-np.linalg.norm(v,axis=1))[:,None]*unit(v)
 v=v+dt*acc;x=x+dt*v
 travel=dt*np.linalg.norm(v,axis=1)
 z=load+np.where(free,dt*tail.sum(1),-travel)
 go=free&(z>=.05);back=pause&(z<=0)
 z[go]=.5;z[back]=0
 credit=np.where(on,np.minimum(2.7,np.maximum(credit,.30)+4*travel[:,None]/np.sqrt(np.maximum(1,deg))[:,None]),np.maximum(0,credit-travel[:,None]))
 return Frame(s,on,ch),State(x,v,credit,(pause&~back)|go,z,known|go)
def replay(s,lo,hi,dt,pair=None,end=-1):
 frames=[]
 for k in range(lo,hi+1):
  fr,s=step(s,dt,pair if k<end else None);frames.append(fr)
 return frames
def baseline(seed,n):
 dt=.025/n;F=replay(init(seed),0,640*n,dt)
 p=np.load(P/'reference'/f'{seed}_groei_050_050_{n}.npz')
 for k,fr in enumerate(F[::10*n]):
  for key,val in [('frames',[fr.s.x,fr.s.v]),('pause',fr.s.pause),('choice',fr.choice),('net',np.packbits(fr.on,axis=1,bitorder='little')),('old',np.packbits(fr.s.credit>0,axis=1,bitorder='little')),('aware',fr.s.known)]:
   assert np.array_equal(p[key][k],val), (seed,n,k,key)
 return F
def episodes(seed,n,F):
 labels=np.full(96,-1)
 for g,ids in enumerate(REFS[str(seed)]):labels[ids]=g
 cross=np.triu((labels[:,None]!=labels[None,:])&(labels[:,None]>=0)&(labels[None,:]>=0),1)
 on=np.stack([f.on for f in F]);old=np.stack([f.s.credit>0 for f in F])
 init_empty=~old&~old.transpose(0,2,1)
 counts=0;events={}
 for t,a,b in zip(*np.where((init_empty&on&cross)[200*n:520*n+1])):
  t,a,b=int(t)+200*n,int(a),int(b)
  if (a,b) in events:continue
  j=np.flatnonzero(~on[t:,a,b])
  if not len(j) or j[0]<2*n:continue
  end=t+int(j[0])
  r=np.flatnonzero(init_empty[end:600*n+1,a,b])
  if not len(r):continue
  f=end+int(r[0])
  if on[end:f+1,a,b].any():continue
  events[a,b]=(t,a,b,end,f)
 cases=sorted(events.values())
 idx=np.random.default_rng(9080+seed).choice(len(cases),min(96,len(cases)),replace=False)
 return cases,sorted([cases[j] for j in idx])
