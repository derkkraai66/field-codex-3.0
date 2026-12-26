import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np
from scipy.spatial.distance import cdist
from scipy.sparse.csgraph import connected_components
import json, csv, hashlib, pathlib, time
P=pathlib.Path(__file__).parent
N=96; DT=.025; T=90; STEP=10; PULSE=720; R=3.; CORE=1.35
def unit(a):
    q=np.linalg.norm(a,axis=-1,keepdims=True)
    return np.divide(a,q,out=np.zeros_like(a),where=q>1e-10)
def initial(seed):
    rng=np.random.default_rng(seed)
    x=unit(rng.normal(size=(N,3)))*4.3*rng.random((N,1))**(1/3)
    v=unit(rng.normal(size=(N,3)))*.85
    return x,v,unit(rng.normal(size=3)),unit(rng.normal(size=3))
def metrics(x,v,ids):
    xr=x[ids]-x[ids].mean(0); vr=v[ids]-v[ids].mean(0)
    L=np.cross(xr,vr); m=unit(L).mean(0); C=np.linalg.norm(m)
    Q=np.linalg.norm(np.cross(unit(xr),unit(vr)),axis=1).mean()
    return {'ids':ids.tolist(),'C':float(C),'Q':float(Q),'axis':unit(m).tolist(),'center':x[ids].mean(0).tolist(),'coherent':bool(C>=.65 and Q>=.72)}
def groups(x,v):
    d=cdist(x,x); _, lab=connected_components(d<CORE,directed=False)
    out=[metrics(x,v,ids) for k in np.unique(lab) if len(ids:=np.flatnonzero(lab==k))>=8]
    return sorted(out,key=lambda a: (-len(a['ids']),a['ids'][0]))
def jac(a,b):
    s,t=set(a['ids']),set(b['ids']); return len(s&t)/len(s|t)
def directional(a,b):
    return float(np.dot(a['axis'],b['axis']))
def matching(a,b):
    return jac(a,b)>=.5 and directional(a,b)>=.6
