from native import *
from scipy.signal import convolve2d
# onafhankelijke herberekening met convolutie en expliciete padzoeker
from collections import deque
def route(a,y=37,x=26):
    if a[y,x]:return []
    q=deque([(y,x)]);parent={(y,x):None}
    while q:
        i,j=q.popleft()
        if min(i,j,79-i,79-j)==0:
            k=(i,j);p=[]
            while k is not None:p.append(k);k=parent[k]
            return p
        for z in [(i+1,j),(i-1,j),(i,j-1),(i,j+1)]:
            if z not in parent and not a[z]:q.append(z);parent[z]=(i,j)
    return []
def verify(h):
    for a,b in zip(h,h[1:]):
        n=convolve2d(a,np.ones((3,3)),mode='same')-a
        assert np.array_equal(b,(n==3)|((n==2)&(a==1)))
def test(c):
    a=read('D51')[0]|img(c)
    h=history(a,80)
    r=[bool(route(b)) for b in h]
    return [str(c),int(not h[:,37,26].any() and all(r[-10:])),int(any(r)),int(h[:,37,26].any())]
if __name__=='__main__':
    a=read('A440');b=read('D51');verify(a);verify(b)
    assert np.array_equal(a[80]^b[0],img(json.load(open('hits.json'))[51][5]))
    for h in [a[80:],b]:
        assert not h[:,37,26].any()
        print([i+80 for i,z in enumerate(h) if route(z)])
    with Pool(5) as pool:
        r=pool.map(test,combinations(product(range(53,56),range(33,36)),5))
    write('shapes',['cells','strict','ever','occupied'],r)
    print(len(r),sum(x[1] for x in r),sum(x[2] for x in r))
