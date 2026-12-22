import os,random,gzip,json
from multiprocessing import Pool
N=24
cells=range(N*N)
def near(i,d):
    y,x=divmod(i,N)
    return ((y+(-1,0,1,0)[d])%N)*N+(x+(0,1,0,-1)[d])%N
nb=[[near(i,d) for d in range(4)] for i in cells]
def generate(seed):
    def draw(n):return set(random.Random(seed*10000+n).sample(cells,160))
    start=draw(0)
    traces={}
    for mode in 'PSMB':
        a=start.copy()
        log=[]
        for n in range(1,201):
            r=random.Random(seed*10000+1000+n)
            idx=r.randrange(576)
            while idx in a:idx=r.randrange(576)
            pos=idx;last=None;steps=''
            r=random.Random(seed*10000+2000+n)
            for k in range(30):
                if r.random()<.03:break
                d=r.randrange(4);j=nb[pos][d];z=nb[j][d]
                if j not in a:
                    act=0;pos=j
                elif z not in a and mode!='S':
                    act=1;pos=j;a.remove(j);a.add(z);last=(j,z)
                else:act=2
                steps+='0123456789ab'[4*act+d]
            if mode=='B' and n==60 and last:
                a.remove(last[1]);a.add(last[0])
            if mode=='M':a=draw(n)
            log.append([idx,steps,format(sum(1<<j for j in a),'0144x')])
        traces[mode]=log
    with gzip.open('runs/%s.json.gz'%seed,'wt') as f:json.dump([sorted(start),traces],f,separators=(',',':'))
if __name__=='__main__':
    os.makedirs('runs',exist_ok=True)
    with Pool(5) as pool:pool.map(generate,range(300,380))
