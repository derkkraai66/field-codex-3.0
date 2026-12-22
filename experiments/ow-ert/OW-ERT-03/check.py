import gzip,json,csv,statistics as st,random
from pathlib import Path
from multiprocessing import Pool
C=set(range(576))
def step(i,d):
    if d==0:return (i-24)%576
    if d==2:return (i+24)%576
    return i//24*24+(i%24+(1 if d==1 else -1))%24
squares=[{i,step(i,1),step(i,2),step(step(i,1),2)} for i in range(576)]
def fixed(a):
    s=[q for q in squares if q<=a]
    return len(s),set().union(*s)
def dirs(a,i):
    return {d for d in range(4) if step(i,d) not in a or step(step(i,d),d) not in a}
def compare(a,b):
    more=less=swap=0
    for i in C-a-b:
        x,y=dirs(a,i),dirs(b,i)
        more+=len(x)>len(y);less+=len(x)<len(y);swap+=len(x)==len(y) and x!=y
    return dict(common=len(C-a-b),more=more,less=less,swap=swap,equal=len(C-a-b)-more-less,opened=len(b-a),closed=len(a-b))
def check(seed):
    start,T=json.load(gzip.open('runs/%d.json.gz'%seed))
    def rng(n):return random.Random(seed*10000+n)
    assert sorted(rng(0).sample(range(576),160))==start
    boards={m:set(start) for m in 'PSMB'}
    rows=[];impact=[];first=None;reloc=0;direct=None;undo=None
    for n in range(201):
        history={}
        for m,a in boards.items():
            turns=[]
            if n:
                pos,seq,hexmap=T[m][n-1]
                rs=rng(1000+n);x=rs.randrange(576)
                while x in a:x=rs.randrange(576)
                assert pos==x
                last=None
                r=rng(2000+n)
                for k,v in enumerate(seq):
                    assert r.random()>=.03
                    d=r.randrange(4);assert int(v,16)%4==d
                    j=step(pos,d);z=step(j,d)
                    act=0 if j not in a else 2 if m=='S' or z in a else 1
                    assert int(v,16)//4==act
                    turns.append((pos,d,act))
                    if act==1:
                        a.symmetric_difference_update([j,z]);last=(j,z)
                    if act!=2:pos=j
                assert len(seq)==30 or (len(seq)<30 and r.random()<.03)
                if m=='B' and n==60 and last:
                    a.symmetric_difference_update(last);undo=last
                if m=='M':a=set(rng(n).sample(range(576),160));boards[m]=a
                assert len(a)==160 and int(hexmap,16)==sum(2**j for j in a)
            history[m]=turns
            if n in [0,10,30,60,61,70,100,150,200]:
                count,locked=fixed(a)
                rows.append(dict(seed=seed,mode=m,n=n,squares=count,fixed=len(locked)))
        if n>60:
            if T['P'][n-1][0]!=T['B'][n-1][0]:reloc+=1
            for k,(p,b) in enumerate(zip(history['P'],history['B']),1):
                if p[:2]==b[:2] and p[2]!=b[2]:
                    if not first:first=[n,k,*p,b[2]]
                    if direct is None and (p[2]==2)!=(b[2]==2):direct=[n,k,*p,b[2]]
        if n in [60,61,70,100,150,200]:
            impact.append(dict(seed=seed,n=n,**compare(boards['P'],boards['B'])))
    assert T['P'][:59]==T['B'][:59] and T['P'][59][:2]==T['B'][59][:2]
    return rows,impact,dict(seed=seed,undo=undo,first=first,direct=direct,relocations=reloc)
if __name__=='__main__':
    with Pool(5) as pool:R=pool.map(check,range(300,380))
    for name,L in [('structure',[x for r in R for x in r[0]]),('impact',[x for r in R for x in r[1]]),('steps',[r[2] for r in R])]:
        with open(name+'.csv','w') as f:
            w=csv.DictWriter(f,fieldnames=L[0]);w.writeheader();w.writerows(L)
    for m in 'PSM':
        for n in [0,60,100,200]:
            a=[x for r in R for x in r[0] if x['mode']==m and x['n']==n]
            print(m,n,*[st.mean(x[k] for x in a) for k in ['squares','fixed']])
    print('P>M',sum(r[0][-4]['squares']>r[0][-2]['squares'] for r in R))
    for j in range(6):
        a=[r[1][j] for r in R];print(a[0]['n'],'both',sum(min(x['more'],x['less'])>0 for x in a),'distinct',sum(x['opened']>0 for x in a),'mean',*[st.mean(x[k] for x in a) for k in ['more','less','opened']])
    print({k:sum(bool(r[2][k]) for r in R) for k in R[0][2]})
