from run import *
def score():
 rows=np.array([list(map(int,r[2:])) for r in list(csv.reader(open('results.csv')))[1:]]).reshape(256,9,4)
 A,B=rows[:,:,0],rows[:,:,1]
 for k,m in enumerate(modes):
    print(m,'alive A/B, mean duration A, loss gain, mean veto + claim',sum(A[:,k]==121),sum(B[:,k]==121),round(A[:,k].mean(),2),sum((A[:,0]==121)&(A[:,k]<121)),sum((A[:,0]<121)&(A[:,k]==121)),rows[:,k,2:].mean(axis=0))
 h1=[];h2=[];both=[]
 for i,(a,b) in enumerate(zip(A,B)):
    seed=i+500
    p=a[0]==b[0]==121 and a[1]<121 and b[4]<a[4]<121 and a[8]<121 and a[5]==121
    q=a[0]==121 and a[6]>a[7]>a[8] and a[6]<121
    if q:
        c=np.load(f'data/{seed}.npz')['R'][:a[8],6:].sum(axis=0)
        q=0<c[0]<c[1]<c[2]
    if p:h1.append(seed)
    if q:h2.append(seed)
    if p and q:both.append(seed)
 print('H1',h1,'H2',h2,'overlap',both)
 print('opposite slopes',sum(A[:,0]<A[:,6]),sum((A[:,0]<A[:,6])&(A[:,6]<A[:,7])&(A[:,7]<A[:,8])))
 return h1,h2
if __name__=='__main__':score()
