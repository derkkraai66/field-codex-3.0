from run import *
def verify(seed):
 d=np.load('data/%s.npz'%seed);H=d['H'];coin=np.unpackbits(d['coins']).reshape(120,24,24)
 a,r=setup(seed);assert np.array_equal(coin,r)
 for i,m in enumerate(modes):
    length=int(m[1]) if len(m)==2 else 0
    start=a.copy()
    if m=='N':start[start==2]=0
    assert np.array_equal(start,H[0,i])
    until={};acts=[]
    for t in range(120):
        h=H[t,i];nxt=np.minimum(-h,0)
        neighbors={}
        for y,x in zip(*np.where(h>0)):
            y,x=int(y),int(x)
            for dy in [-1,0,1]:
                for dx in [-1,0,1]:
                    if not (dx or dy):continue
                    p=((y-dy)%24,(x-dx)%24)
                    if h[p]==0:neighbors.setdefault(p,[]).append((dy,dx,h[y,x]))
        assert sum(v>=t for v in until.values())==d['R'][t,i]
        count=0
        for p,parents in neighbors.items():
            if len(parents)!=2:continue
            val=sorted(parents)[coin[t][p]][2]
            if until.get(p,-1)>=t and m[0] in ('X','AB'[val-1]):
                acts.append((t+1,*p));count+=1
            else:
                nxt[p]=val;until.pop(p,None)
        assert count==d['V'][t,i] and np.array_equal(nxt,H[t+1,i])
        for p in zip(*np.where(h==-1)):until[p]=t+length
    if m=='B7':
        delta=np.where((H[:,0]!=H[:,i]).any(axis=(1,2)))[0]
        if len(delta):
            k=int(delta[0]);points=np.argwhere(H[k,0]!=H[k,i]).tolist()
            assert sorted(points)==sorted([[y,x] for t,y,x in acts if t==k])
            assert all(H[k,0,y,x]==2 and H[k,i,y,x]==0 for y,x in points)
            print(seed,'first O/B7',k,points,'total B7 veto',len(acts))
    if m.startswith('X') and seed in (604,721):print(seed,m,acts[:3])
if __name__=='__main__':
 sel=[int(r['seed']) for r in csv.DictReader(open('screen.csv')) if r['X7a']]
 with open('cases.csv','w') as f:
    w=csv.writer(f);w.writerow(['seed','mode','durationA','durationB','veto','claims'])
    for s in sel:w.writerows(run(s))
 for s in [604,721]+sel:verify(s)
 print('verified',len(sel)+2)
