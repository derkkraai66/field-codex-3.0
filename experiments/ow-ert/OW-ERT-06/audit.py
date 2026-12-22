import gzip,json,csv
from multiprocessing import Pool
def decode(s):
 return {i for i,v in enumerate(bin(int(s,16))[2:][::-1]) if v=='1'}
def move(i,d):
 y,x=divmod(i,21);u,v=[(-1,0),(0,1),(1,0),(0,-1)][d];y+=u;x+=v
 if 0<=y<21 and 0<=x<21:return y*21+x
nei=[[move(i,d) for d in range(4)] for i in range(441)]
def bfs(blocked):
 assert 10 not in blocked
 done={10};q=[10]
 for i in q:
    for j in nei[i]:
        if j!=None and j not in blocked and j not in done:done.add(j);q.append(j)
 return done-{10}
def check(row):
 seed=row['seed'];tr=json.load(gzip.open('data/%d.json.gz'%seed))
 w=decode(tr['w']);b0=decode(tr['initial']);N=bfs(w|b0);assert N==decode(tr['N'])
 def push(b,p,d):
    j=nei[p][d]
    if j in (None,10) or j in w:return p
    if j in b:
        k=nei[j][d]
        if k in (None,10) or k in w or k in b:return p
        b.remove(j);b.add(k)
    return j
 b=b0.copy();p=220;U=set();seen=set();cost=0
 for t,(bb,pp,r) in enumerate(tr['history']):
    p=push(b,p,tr['tape'][t]);assert b==decode(bb) and p==pp and p not in b|w
    F=bfs(w|b|{p});assert F==decode(r);U.update(N-F);seen.update(F);cost+=len(N-F)
 D=bfs(w|b);assert D==decode(tr['D'])
 G=D-N;L=N-D;E=D-F;S=E-N-b0-seen-{p}
 assert S==decode(tr['strict']) and L<=U and E<=D and F<=D
 res=dict(N=len(N),F=len(F),D=len(D),G=len(G),L=len(L),U=len(U),net=len(D)-len(N),gain_free=len(G-b0),loss_free=len(L-b),E=len(E),restored=len(E&N),new_exit=len(E-N),strict=len(S),H1=int(len(G)>max(len(U),1) and len(G-b0)>len(L-b)),H2=int(bool(S)),cost=cost)
 for k in (15,60,120):res['balance'+str(k)]=k*res['net']-cost
 boxes=[b0.copy(),b.copy(),b.copy(),b.copy()];q=p;kept=G.copy();stayed=S.copy();extra=[]
 for i,(bb,pp,rr) in enumerate(tr['post']):
    q=push(boxes[3],q,tr['tape'][60+i])
    maps=[]
    for j,(blocks,person) in enumerate(zip(boxes,[None,None,p,q])):
        for a,d in tr['noise'][i]:
            if a in blocks:
                dest=nei[a][d]
                if dest not in (None,10,person) and dest not in w and dest not in blocks:
                    blocks.remove(a);blocks.add(dest)
        assert blocks==decode(bb[j]) and q==pp and len(blocks)==len(b0) and not blocks&w
        m=bfs(w|blocks|{person});assert m==decode(rr[j]);maps.append(m)
    n,z,f,c=maps;g=(G&z)-n;ss=(S&z)-n-f-c;kept&=g;stayed&=ss
    if S:extra.append([seed,i+1,len(S),len(S&z),len(S&n),len(S&f),len(S&c),len((S&z)-n-f),len(ss)])
 res.update(endG=len(g),continuousG=len(kept),endStrict=len(ss),continuousStrict=len(stayed),postNet=len(z)-len(n))
 assert len(res)==len(row)-1 and all(row[k]==v for k,v in res.items())
 return extra
if __name__=='__main__':
 rows=[{k:int(v) for k,v in r.items()} for r in csv.DictReader(open('results.csv'))]
 assert [r['seed'] for r in rows]==list(range(20000,20512))
 with Pool(5) as pool:out=pool.map(check,rows)
 with open('after.csv','w') as f:
    q=csv.writer(f);q.writerow('seed tick strict D N F C D_without_NF D_without_NFC'.split());q.writerows(a for r in out for a in r)
 print('OK',len(out),'worlds, 60 moves, 4 x 60 follow-up states per world')
