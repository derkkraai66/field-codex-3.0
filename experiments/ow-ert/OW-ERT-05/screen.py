from run import *
import ctypes as ct
sim=ct.CDLL('./fast.so').sim
sim.argtypes=[ct.c_void_p,ct.c_void_p,ct.c_int,ct.c_int,ct.c_int]
def screen(seed):
 a,c=setup(seed)
 def do(m):return divmod(sim(a.ctypes.data,c.ctypes.data,{'B':2,'A':1,'X':3}.get(m[0],0),int(m[-1]) if len(m)>1 else 0,int(m=='N')),1000)
 if seed<1000:return [do(m) for m in modes]
 z=[seed];o=do('O');z.extend(o)
 if o==(121,121):
    n=do('N');z.extend(n)
    if n[0]<121:
        b=do('B7');z.extend(b)
        if b[1]<b[0]<121:
            x=do('X7');z.extend(x)
            if x[0]<121:
                a7=do('A7');z.extend(a7)
                if a7[0]==121:
                    z.append('hit')
                    r=run(seed)
                    assert [tuple(r[modes.index(m)][2:4]) for m in ['O','N','B7','X7','A7']]==[o,n,b,x,a7]
 return z
if __name__=='__main__':
 from collections import Counter
 with Pool(5) as pool:
    rr=pool.map(screen,range(500,756))
    assert [v for u in rr for v in u]==[(int(r['durationA']),int(r['durationB'])) for r in csv.DictReader(open('results.csv'))]
    print('2304 matched',flush=True)
    rr=pool.map(screen,range(1000,9192))
 print(Counter(map(len,rr)),[r for r in rr if r[-1]=='hit'])
 with open('screen.csv','w') as f:
    w=csv.writer(f);w.writerow(['seed','Oa','Ob','Na','Nb','B7a','B7b','X7a','X7b','A7a','A7b','hit']);w.writerows(r+['']*(12-len(r)) for r in rr)
