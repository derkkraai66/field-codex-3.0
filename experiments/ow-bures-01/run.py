"""Independent numerical checks of Nerik v1.9 sec. 6.3; no Coq replay."""
import csv, json
from pathlib import Path
import mpmath as m
m.mp.dps = 65
OUT = Path(__file__).resolve().parent / "generated"
DIMS = [4223, 5000, 10000, 1000000, 10**12]
QS = [m.mpf(x) for x in ('0.001','0.1','0.5','0.9','0.999')]
def bisect(f,a,b):
    a,b=m.mpf(a),m.mpf(b)
    fa,fb=f(a),f(b)
    assert fa*fb<0, (a,b,fa,fb)
    for _ in range(220):
        c=(a+b)/2
        if c==a or c==b: break
        fc=f(c)
        if fc==0: return c
        if fa*fc>0: a,fa=c,fc
        else: b,fb=c,fc
    return (a+b)/2
def scalar(s,d):
    t=1/m.mpf(d-1)
    u=(1+t)*s*s-t
    A=2*(1-s); B=u*u; S=A+B
    Q=1/s+(B/s+A*2*(1+t)*u)/S**2
    L=m.log(s*s/(t*(1-s*s)))
    return Q,L
def G(s,d):
    Q,L=scalar(s,d)
    return Q/L
def window(d):
    # W is derivative numerator; use its concavity and bracketed maximum
    def W(s):
        Q,L=scalar(s,d)
        Qp=m.diff(lambda x:scalar(x,d)[0],s)
        return Qp*L-Q*2/(s*(1-s*s))
    sm=bisect(lambda s:m.diff(W,s),m.mpf('.55'),m.mpf('.775'))
    s1=bisect(W,m.mpf('.534'),sm)
    s2=bisect(W,sm,m.mpf('.778'))
    lo,hi=G(s1,d),G(s2,d)
    return lo,hi,s1,s2

def solve(d,q=None,gamma=None):
    if (q is None)==(gamma is None):
        raise ValueError("Specify a single coupling or window fraction")
    lo,hi,s1,s2=window(d)
    g=lo+(hi-lo)*q if gamma is None else m.mpf(gamma)
    if not lo<g<hi:
        raise ValueError("Coupling outside the open window")
    if q is None: q=(g-lo)/(hi-lo)
    a=m.sqrt(1/m.mpf(d))*(1+m.mpf('1e-40'))
    b=1-m.mpf('1e-40')
    f=lambda s:G(s,d)-g
    return q,g,hi-lo,[bisect(f,a,s1),bisect(f,s1,s2),bisect(f,s2,b)]
def eigen(d,s,g):
    p=s*s;l=(1-p)/(d-1)
    A=2*(1-s)
    B=((d*p-1)/(d-1))**2
    S=A+B
    a=-(1+B/S**2)/s
    k=-2*d*A/((d-1)*S**2)
    v=2*s*(1-p)*(m.diff(lambda x:scalar(x,d)[0],s)-g*2/(s*(1-p)))
    block=-4*(g+l*k)
    cross=-2*(p+l)*(k+g*m.log(p/l)/(p-l))
    return p,l,v,block,cross,a,k
def field(R,r,d,g):
    # 3x3 symmetric block with remaining d-3 equal diagonal entries.
    # This represents the real test directions; imaginary mixed entries
    # are related by unitary conjugation. No large matrix allocated.
    p=R[0,0]; s=m.sqrt(p)
    P=m.trace(R*R)+(d-3)*r*r if hasattr(m,'trace') else sum((R*R)[i,i] for i in range(3))+(d-3)*r*r
    A=2*(1-s);B=(d*P-1)/(d-1);S=A+B
    a=-(1+B/S**2)/s;k=-2*d*A/((d-1)*S**2)
    ee,U=m.eigsy(R)
    logR=U*m.diag([m.log(x) for x in ee])*U.T
    H=k*(R-m.eye(3)/d)+g*logR
    H[0,0]+=a
    h=k*(r-1/m.mpf(d))+g*m.log(r)
    RH=R*H
    mu=sum(RH[i,i] for i in range(3))+(d-3)*r*h
    return -2*(RH+H*R)+4*mu*R, -4*r*h+4*mu*r
def fd(d,p,l,g,eps):
    R=m.diag([p,l,l])
    ans=[]
    for mode in ('radial','block','mixed'):
        E=m.zeros(3);tail=0
        if mode=='radial':
            E[0,0]=1;E[1,1]=E[2,2]=tail=-1/m.mpf(d-1);ij=(0,0)
        elif mode=='block':
            E[1,1]=1;E[2,2]=-1;ij=(1,1)
        else:
            E[0,1]=E[1,0]=1;ij=(0,1)
        f1,t1=field(R+eps*E,l+eps*tail,d,g)
        f0,t0=field(R-eps*E,l-eps*tail,d,g)
        D=(f1-f0)/(2*eps); dt=(t1-t0)/(2*eps)
        val=D[ij]
        residual=max([abs(D[i,j]-val*E[i,j]) for i in range(3) for j in range(3)]+[abs(dt-val*tail)])
        ans.append((val,residual))
    return ans
def fmt(x):return m.nstr(x,20)

def run(name, cases):
    rows=[]
    worst=m.mpf(0)
    worst_res=m.mpf(0)
    sign_pass=fd_pass=0
    for d,frac,gamma in cases:
        q,g,width,ss=solve(d,q=frac,gamma=gamma)
        for i,s in enumerate(ss,1):
            p,l,v,b,c,a,k=eigen(d,s,g)
            expect=1 if i==2 else -1
            ok=expect*v>0 and b<0 and c<0
            assert ok
            sign_pass+=1
            vals=[v,b,c]
            errors=[];res=[]
            # paired central differences at two steps, each relative to ell
            # validate all three equilibria, not solely the middle one
            for scale in ('1e-7','1e-9'):
                eps=l*m.mpf(scale)
                fds=fd(d,p,l,g,eps)
                for exact,(obs,r) in zip(vals,fds):
                    errors.append(abs(obs-exact)/max(abs(exact),m.mpf('1e-35')))
                    res.append(r)
            maxerr=max(errors); maxres=max(res)
            assert maxerr<m.mpf('1e-6') and maxres<m.mpf('1e-6')
            worst=max(worst,maxerr);worst_res=max(worst_res,maxres);fd_pass+=6
            rows.append([d,fmt(q),i,fmt(g),fmt(width),fmt(p),*[fmt(x) for x in vals],int(ok),fmt(maxerr),fmt(maxres)])
    with (OUT/f'{name}.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['d','coupling_fraction','equilibrium','gamma','window_width','p','lambda_radial','lambda_block','lambda_mixed','sign_pass','max_relative_fd_error','max_absolute_sector_residual']);w.writerows(rows)
    summary={'dataset':name,'equilibria':len(rows),'sign_pass':sign_pass,'derivative_comparisons_pass':fd_pass,'max_relative_fd_error':fmt(worst),'max_absolute_sector_residual':fmt(worst_res),'precision_digits':m.mp.dps}
    (OUT/f'{name}_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2))

if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so validation checks remain enabled.")
    OUT.mkdir(exist_ok=True)
    run("registered", [(10000,None,"0.299213")])
    run("grid", [(d,q,None) for d in DIMS for q in QS])
    for item in sorted((OUT.parent/"reference").glob("*.*")):
        print(item.name, "identical" if (OUT/item.name).read_bytes() == item.read_bytes()
              else "different bytes, inspect values in generated/ against reference/")
