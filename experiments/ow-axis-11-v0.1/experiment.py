from model import *
import model_candidates,model_strict
import csv,time,sys
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from verify09 import check_step
def baseline40(seed,n):
 dt=.025/n;F=replay(init(seed),0,1600*n,dt)
 p=np.load(P/'reference'/f'{seed}_groei_050_050_{n}.npz')
 for k,fr in enumerate(F[::10*n]):
  for key,val in [('frames',[fr.s.x,fr.s.v]),('pause',fr.s.pause),('choice',fr.choice),('net',np.packbits(fr.on,axis=1,bitorder='little')),('old',np.packbits(fr.s.credit>0,axis=1,bitorder='little')),('aware',fr.s.known)]:
   assert np.array_equal(p[key][k],val), (seed,n,k,key)
 return F
def same(A,B):
 return all(np.array_equal(a,b) for a,b in zip((*A.s,A.on,A.choice),(*B.s,B.on,B.choice)))
def verify_one(fr,nexts,dt,omit):
 cur,nxt=check_step(**fr.s._asdict(),dt=dt,suppress=omit)
 assert np.array_equal(cur['on'],fr.on) and np.array_equal(cur['choice'],fr.choice)
 for key,value in nxt.items():
  expected=getattr(nexts,key)
  if value.dtype==bool:assert np.array_equal(expected,value)
  else:assert np.max(np.abs(expected-value))<2e-12
 assert np.array_equal(nxt['credit']>0,nexts.credit>0)
def fixedgeo(fr,seed):
 from cores import groups,directional
 refs=REFS[str(seed)]
 match=[];gg=groups(fr.s.x,fr.s.v)
 for ids in refs:
  g=next((x for x in gg if x['ids']==ids),None)
  if g is None or not g['coherent']:return [0,0]
  match.append(g)
 geo=all(abs(directional(match[i],match[j]))<=.85 for i,j in [(0,1),(0,2),(1,2)])
 d=cdist(fr.s.x,fr.s.x)
 pos=fr.on|((d>.65)&(d<2))
 linked=all(pos[np.ix_(refs[i],refs[j])].any() for i,j in [(0,1),(0,2),(1,2)])
 return [int(geo),int(geo and linked)]
FIELDS=['t','remote','union','jac','points','cum_pairs','cum_points','radius','outside','cum_outside','new_points_outside','new_pairs_outside','both_ends_outside','pair_distA','pair_distB']
def calculate(row,ref,n,mode='blocked',detail=None,old=None):
 dt=.025/n;t,a,b,e,f=map(int,[row['start'],row['a']-1,row['b']-1,row['end'],row['forgot']]);h=f+1000*n
 pair=(a,b)
 upper=np.triu(np.ones((96,96),bool),1);upper[list(pair)]=False;upper[:,list(pair)]=False
 B=ref[t].s
 for k in range(t,f):
  fr,B=step(B,dt,pair if k<e else None)
  if detail:verify_one(fr,B,dt,pair if k<e else None)
 A=ref[f].s
 fun=step if mode=='blocked' else (model_candidates.step if mode=='candidate' else model_strict.step)
 seen=np.zeros((96,96),bool);seen_points=np.zeros(96,bool);seen_far=seen_points.copy();cum_first=np.full(96,-1,int)
 first=last=firstfar=None;first_newfar=None;first_newpairfar=None;run=longest=count=farstates=0
 stats=[];all_frames=[];geom=[];at=[];maxrad=0;maxfar=None;new_far_points=0;new_far_pairs=0;bothfar=0
 minpair=np.array([np.inf,np.inf]);near_count=np.zeros(2,int)
 if old:
  free_r=old['recontact'];free_start=old['F'];assert abs(f*dt-free_start)<1e-10
  free_until=int(round(free_r/dt)) if free_r is not None else h-f+1
 if detail in ('example','longest'):
  prev=dict(np.load(P/f'reference/axis10-{detail}.npz'));pre_on=np.unpackbits(prev['on'],axis=-1,bitorder='little').astype(bool)
 else:prev=None
 for k in range(f,h+1):
  sa,sb=A,B
  U,A=fun(A,dt,pair);V,B=fun(B,dt,pair)
  assert not U.on[a,b] and not V.on[a,b]
  assert sa.credit[a,b]==sa.credit[b,a]==sb.credit[a,b]==sb.credit[b,a]==0
  if detail:
   if mode=='blocked':
    verify_one(U,A,dt,pair);verify_one(V,B,dt,pair)
   if prev is not None and k-f<free_until:
    for z,fr in enumerate([U,V]):
     assert np.array_equal(fr.s.x,prev['x'][k-f,z]) and np.array_equal(fr.s.v,prev['v'][k-f,z])
     assert np.array_equal(fr.on,pre_on[k-f,z]) and np.array_equal(fr.choice,prev['choice'][k-f,z])
  duo=np.array([np.linalg.norm(s.x[a]-s.x[b]) for s in (sa,sb)])
  minpair=np.minimum(minpair,duo);near_count+=(duo>.65)&(duo<2)
  diff=(U.on^V.on)&upper;un=(U.on|V.on)&upper
  nums=int(diff.sum());u=int(un.sum())
  pts=diff.any(0)|diff.any(1);new=pts&~seen_points;cum_first[new]=k-f
  dd=np.minimum(np.linalg.norm(sa.x[:,None]-sa.x[list(pair)],axis=2).min(1),np.linalg.norm(sb.x[:,None]-sb.x[list(pair)],axis=2).min(1))
  rad=float(dd[pts].max()) if pts.any() else 0
  far=pts&(dd>12)
  newfar=far&new;newpairfar=(diff&~seen)&(far[:,None]|far[None,:]);both=diff&far[:,None]&far[None,:]
  new_far_points+=int(newfar.sum());new_far_pairs+=int(newpairfar.sum());bothfar+=int(both.sum())
  seen|=diff;seen_points|=pts;seen_far|=far
  if far.any():
   farstates+=1
   if firstfar is None:firstfar=k
  if newfar.any() and first_newfar is None:first_newfar=k
  if newpairfar.any() and first_newpairfar is None:first_newpairfar=k
  if rad>maxrad:
   maxrad=rad
   point=int(np.argmax(np.where(pts,dd,-1)));partners=np.flatnonzero(diff[point]|diff[:,point])+1
   maxfar=dict(step=k-f,point=point+1,partners=partners.tolist(),distances=[[float(np.linalg.norm(s.x[point]-s.x[j])) for j in pair] for s in (sa,sb)])
  if nums:
   if first is None:first=k
   last=k;count+=1;run+=1;longest=max(longest,run)
  else:run=0
  vals=[k*dt,nums,u,nums/u if u else 0,int(pts.sum()),int(seen.sum()),int(seen_points.sum()),rad,int(far.sum()),int(seen_far.sum()),int(newfar.sum()),int(newpairfar.sum()),int(both.sum()),float(duo[0]),float(duo[1])]
  if old and mode=='blocked' and k-f<free_until and (k-f)%(10*n)==0:
   p=old['series'][(k-f)//(10*n)];assert np.allclose(p[:10],vals[:10],rtol=0,atol=1e-10)
  if detail:
   stats.append(vals);geom.append([fixedgeo(z,row['seed']) for z in [U,V]]);all_frames.append([U,V])
  if (k-f)%(10*n)==0:at.append(vals)
 tau=lambda k:None if k is None else (k-f)*dt
 out=dict(seed=row['seed'],n=n,a=a+1,b=b+1,t=t*dt,E=e*dt,F=f*dt,mode=mode,first=tau(first),last=tau(last),n_states=count,longest_steps=longest,cum_pairs=int(seen.sum()),cum_points=int(seen_points.sum()),cum_outside=int(seen_far.sum()),maxrad=maxrad,firstfar=tau(firstfar),farstates=farstates,first_newfar=tau(first_newfar),first_newpairfar=tau(first_newpairfar),new_far_points=new_far_points,new_far_pairs=new_far_pairs,bothfar=bothfar,maxfar=maxfar,minpair=minpair.tolist(),local_attractive_steps=near_count.tolist(),series=at)
 if detail:
  data=dict(t=np.arange(f,h+1)*dt,pair=np.array(pair),stats=np.array(stats),geom=np.array(geom),first_points=cum_first)
  for key in ['x','v','pause','choice','on','credit']:
   z=np.stack([[getattr(fr.s,key) if hasattr(fr.s,key) else getattr(fr,key) for fr in cs] for cs in all_frames])
   if key=='on':z=np.packbits(z,axis=-1,bitorder='little')
   if key=='credit':z=z[:,:, [a,b],[b,a]]
   data[key]=z
  np.savez_compressed(P/(detail+'.npz'),**data);(P/(detail+'.json')).write_text(json.dumps(out,indent=2))
 return out
def key(r):return r['seed'],r['n'],r['a'],r['b']
def task(args):
 r,mode=args;return calculate(r,REF,N,mode,old=OLD[key(r)])
def save(rows,name='results'):
 (P/(name+'.json')).write_text(json.dumps(rows,separators=(',',':')))
 flat=[{k:v for k,v in row.items() if k!='series'} for row in rows]
 with open(P/(name+'.csv'),'w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=flat[0]);w.writeheader();w.writerows(flat)
if __name__=='__main__':
 t=time.time();cases=[i for i in json.load(open(P/'cases.json')) if i['valid']];OLD={key(r):r for r in json.load(open(P/'axis10.json'))};resume='--resume' in sys.argv;rows=json.load(open(P/'results.json')) if resume else [];alt=json.load(open(P/'sensitivity.json')) if resume else []
 for SEED,N in [(64,1),(67,1),(64,2),(67,2)]:
  take=[i for i in cases if i['seed']==SEED and i['n']==N]
  special={(64,1):('example',63,76),(64,2):('longest',58,86)}
  computed=all(key(i) in {key(x) for x in rows} for i in take)
  if computed and ((SEED,N) not in special or (P/(special[SEED,N][0]+'.npz')).exists()):continue
  REF=baseline40(SEED,N)
  selected={key(take[i]) for i in np.random.default_rng(1100+SEED+N).choice(len(take),12,replace=False)}
  selected|={(64,1,63,76),(64,2,58,86)}
  print(SEED,N,len(take),'baseline verified',flush=True)
  jobs=[(r,'blocked') for r in take]+[(r,'candidate') for r in take if key(r) in selected]
  if not computed:
   with ProcessPoolExecutor(8,mp_context=get_context('fork')) as workers:
    items=list(workers.map(task,jobs,chunksize=1))
   rows += [r for r in items if r['mode']=='blocked'];alt += [r for r in items if r['mode']=='candidate']
   save(rows);save(alt,'sensitivity')
   print(SEED,N,'complete, elapsed',round(time.time()-t,2),'crossed',sum(r['maxrad']>12 for r in items if r['mode']=='blocked'),flush=True)
  # Store full traces for two pre-chosen cases
  special={(64,1):('example',63,76),(64,2):('longest',58,86)}
  if (SEED,N) in special:
   name,a,b=special[SEED,N];r=next(x for x in take if x['a']==a and x['b']==b)
   out=calculate(r,REF,N,'blocked',name,OLD[key(r)])
   assert out==next(x for x in rows if key(x)==key(r))
   print(name,{k:v for k,v in out.items() if k!='series'},flush=True)
   if name=='example':
    s=REF[r['forgot']].s;v=s
    for _ in range(1000*N+1):
     fr,s=step(s,.025/N,(a-1,b-1));qr,v=step(v,.025/N,(a-1,b-1));assert same(fr,qr)
    assert all(np.array_equal(a,b) for a,b in zip(s,v))
    print('Equal-history sham exact after common blockade',flush=True)
  del REF
