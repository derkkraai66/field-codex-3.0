import random,heapq,itertools,json,gzip,os
from collections import defaultdict
def gate(consent,withdrawn,broken=False):
    return len(consent)==2 and (broken or not withdrawn)
def run(seed,mode):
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
    for i in R: plan(rng[i].random()*5,'wake',i)
    def pick(r,options,w,learn):
        return r.choices(options,[w[x] if learn else 1 for x in options])[0]
    while q:
        t,_,k,i=heapq.heappop(q)
        if t>=1200: break
        if k=='wake':
            r=rng[i]
            plan(t+r.uniform(1,9),'wake',i)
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
                b=pick(r,peers[i],W[i],mode&1 or mode>=4)
                d=pick(r,[2,5,8],D[i],mode&2)
                if mode in (4,5,6): d=(2,5,8)[mode-4]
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
                W[a][b]+=3;W[b][a]+=3;D[a][d]+=1
            else: log.append([t,'blocked',i])
            busy[a]=busy[b]=False;state[i][3]='closed'
    with gzip.open(f'data/{seed}-{mode}.json.gz','wt') as f:
        json.dump([log,receipts],f,separators=(',',':'))
if __name__=='__main__':
    os.makedirs('data',exist_ok=True)
    for seed in range(40):
        for mode in range(7):run(seed,mode)
