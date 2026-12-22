import random,os,json,gzip,csv
from multiprocessing import Pool
W=21;size=W*W;door=10;center=220;full=(1<<size)-1
def bit(i):return 1<<i
left=sum(bit(i) for i in range(0,size,W));right=left<<(W-1)
def neighbor(i,d):
 if (d==1 and i%W==20) or (d==3 and i%W==0):return -1
 j=i+(-W,1,W,-1)[d]
 return j if 0<=j<size else -1
def reach(obs):
 free=full^obs;r=bit(door)
 while True:
    q=r|(((r<<W)|(r>>W)|((r&~left)>>1)|((r&~right)<<1))&free)
    if q==r:return r^bit(door)
    r=q
def attempt(w,b,p,d):
 j=neighbor(p,d)
 if j in (-1,door) or w&bit(j):return b,p
 if b&bit(j):
    k=neighbor(j,d)
    if k in (-1,door) or (w|b)&bit(k):return b,p
    b^=bit(j)|bit(k)
 return b,j
def cnt(x):return x.bit_count()
def one(seed):
 rng=random.Random(seed);w=b=0
 for i in range(size):
    if i in (door,center):continue
    u=rng.random()
    if u<.16:w|=bit(i)
    elif u<.41:b|=bit(i)
 initial=b;N=reach(w|b);p=center
 tape=[rng.randrange(4) for _ in range(120)]
 history=[];U=seen=cost=0
 for d in tape[:60]:
    b,p=attempt(w,b,p,d);r=reach(w|b|bit(p));history.append([hex(b),p,hex(r)])
    U|=N&~r;seen|=r;cost+=cnt(N&~r)
 D=reach(w|b);F=r;G=D&~N;L=N&~D;E=D&~F
 strict=E&~(N|initial|seen|bit(p))
 net=cnt(G)-cnt(L)
 h1=int(cnt(G)>max(cnt(U),1) and cnt(G&~initial)>cnt(L&~b))
 h2=int(bool(strict))
 row=dict(seed=seed,N=cnt(N),F=cnt(F),D=cnt(D),G=cnt(G),L=cnt(L),U=cnt(U),net=net,gain_free=cnt(G&~initial),loss_free=cnt(L&~b),E=cnt(E),restored=cnt(E&N),new_exit=cnt(E&~N),strict=cnt(strict),H1=h1,H2=h2,cost=cost)
 for k in (15,60,120):row['balance'+str(k)]=k*net-cost
 blocks=[initial,b,b,b];pos=[None,None,p,p];post=[];noise=[]
 keep=G;stay=strict
 for d in tape[60:]:
    blocks[3],pos[3]=attempt(w,blocks[3],pos[3],d)
    actions=[(rng.randrange(size),rng.randrange(4)) for i in range(20)];noise.append(actions)
    for i,di in actions:
        j=neighbor(i,di)
        if j in (-1,door) or w&bit(j):continue
        for k,bk in enumerate(blocks):
            if bk&bit(i) and not bk&bit(j) and pos[k]!=j:blocks[k]^=bit(i)|bit(j)
    maps=[reach(w|v|(bit(x) if x!=None else 0)) for v,x in zip(blocks,pos)]
    n,z,f,c=maps;res=G&z&~n;s=strict&z&~(n|f|c);keep&=res;stay&=s
    post.append([[hex(v) for v in blocks],pos[3],[hex(v) for v in maps]])
 row.update(endG=cnt(res),continuousG=cnt(keep),endStrict=cnt(s),continuousStrict=cnt(stay),postNet=cnt(z)-cnt(n))
 with gzip.open(f'data/{seed}.json.gz','wt',compresslevel=3) as file:
    json.dump(dict(seed=seed,w=hex(w),initial=hex(initial),N=hex(N),D=hex(D),tape=tape,history=history,noise=noise,post=post,strict=hex(strict),keep=hex(keep),stay=hex(stay)),file,separators=(',',':'))
 return row
if __name__=='__main__':
 os.makedirs('data',exist_ok=True)
 with Pool(5) as pool:r=pool.map(one,range(20000,20512))
 with open('results.csv','w') as f:
    q=csv.DictWriter(f,fieldnames=r[0]);q.writeheader();q.writerows(r)
