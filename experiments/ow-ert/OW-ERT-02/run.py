import random,heapq,itertools,json,gzip,os
from collections import defaultdict
def gate(consent,withdrawn,broken=False):
    return len(consent)==2 and (broken or not withdrawn)
def run(seed,mode,shock):
    R=range(12)
    rng=[random.Random(seed*100+i) for i in R]
    peers=[[j for j in R if i!=j] for i in R]
    W=[defaultdict(lambda:1) for i in R]
    D=[defaultdict(lambda:1) for i in R]
    busy=[False]*12
    inbox=[[] for i in R]
    state={}; q=[]; count=itertools.count()
    log=[]; receipts=[]
    def plan(t,k,i):
        heapq.heappush(q,(t,next(count),k,i))
    for i in R:
        clock=random.Random(900000+seed*100+i)
        for t in range(0,2400,25):
            for j in range(5):
                x=(j+clock.random())*5
                plan(t+(x/4 if shock and i==seed%12 and t>=600 else x),'wake',i)
    def pick(r,options,w,learn):
        return r.choices(options,[w[x] if learn else 1 for x in options])[0]
    while q:
        t,_,k,i=heapq.heappop(q)
        if t>=2400: break
        if k=='wake':
            r=rng[i]
            log.append([t,'wake',i])
            if busy[i]: continue
            live=[n for n in inbox[i] if state[n][3]=='open']
            inbox[i]=live
            if live:
                n=r.choice(live)
                a,b,d,_,s=state[n]; assert b==i
                if r.random()<.15:
                    log.append([t,'no',n,b]); busy[a]=False;state[n][3]='closed'
                    continue
                busy[b]=True;state[n][3]='accepted'
                log.append([t,'yes',n,b])
                for j in (a,b):
                    if rng[j].random()<.1: plan(t+rng[j].uniform(.01,1.99),'stop',(n,j))
                plan(t+2,'commit',n)
            else:
                b=pick(r,peers[i],W[i],True)
                d=pick(r,[2,5,8],{x:D[i][b,x] for x in (2,5,8)} if mode=='R' else D[i],True)
                if mode=='V': d=8
                n=len(state);state[n]=[i,b,d,'open',set()]
                busy[i]=True;inbox[b].append(n)
                log.append([t,'offer',n,i,b,d]);plan(t+d,'expire',n)
        elif k=='expire':
            if state[i][3]=='open':
                busy[state[i][0]]=False;state[i][3]='closed';log.append([t,'expire',i])
        elif k=='stop':
            n,j=i;state[n][4].add(j);log.append([t,'stop',n,j])
        else:
            a,b,d,status,s=state[i];assert status=='accepted'
            if gate({a,b},s):
                receipts.append([t,i,a,b]);log.append([t,'effect',i])
                if mode!='F' or t<600: W[a][b]+=3;W[b][a]+=3
                D[a][(b,d) if mode=='R' else d]+=1
            else: log.append([t,'blocked',i])
            busy[a]=busy[b]=False;state[i][3]='closed'
    with gzip.open(f'data/{seed}-{mode}-{shock}.json.gz','wt',compresslevel=2) as f:
        json.dump([log,receipts],f,separators=(',',':'))
if __name__=='__main__':
    os.makedirs('data',exist_ok=True)
    from multiprocessing import Pool
    with Pool(5) as pool:
        pool.starmap(run,itertools.product(range(100,160),'GRVF',[0,1]))
