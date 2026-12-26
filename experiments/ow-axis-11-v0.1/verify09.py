"""Controle voor de twee getoonde trajecten met een aparte implementatie.

Per stap worden 4.560 ongeordende paren berekend. De krachten per paar
worden met tegengesteld teken bij beide uiteinden opgeteld. De berekening
neemt telkens de opgeslagen begintoestand van één stap. Er is geen
simulatorcode geïmporteerd.
"""
from pathlib import Path
import numpy as np
import json

P = Path(__file__).resolve().parent
N = 96
A, B = np.triu_indices(N, 1)
LIM = 2.e-12
errors = {}


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def compare(k, expected, actual, label):
    if expected.dtype.kind == 'f':
        error = float(np.max(np.abs(expected-actual)))
        errors[k] = max(error, errors.get(k, 0.))
        check(error < LIM, f'{label} {k} afwijking {error}')
    else:
        check(np.array_equal(expected, actual), f'{label} {k} afwijking')


def ramp(z):
    y = z.clip(0, 1)
    return 3*y**2 - 2*y**3


def scatter(values):
    return np.bincount(A, values, N) - np.bincount(B, values, N)


def check_step(x, v, credit, load, pause, known, dt, suppress=None):
    ref = x[B] - x[A]
    dist = np.linalg.norm(ref, axis=1)
    apart = np.sum(ref * (v[B]-v[A]), axis=1) > 0
    eligible = (dist > 2) & (dist < 12)
    possible = eligible & apart & ~(pause[A] | pause[B])
    old = credit > 0.
    # Fracties in de twee klassen worden uit de gerichte omliggende paren
    # berekend. Positieve gelijke fracties vallen in de klasse 'oud'.
    i, j = np.concatenate((A[eligible], B[eligible])), np.concatenate((B[eligible], A[eligible]))
    classes = i * 2 + old[i,j]
    all_counts = np.bincount(classes, minlength=2*N).reshape(N,2)
    yes = np.tile(possible[eligible], 2)
    ready = np.bincount(classes[yes], minlength=2*N).reshape(N,2)
    ratios = ready / np.maximum(all_counts, 1)
    choose = known & (ready.sum(axis=1) > 0)
    choice = np.zeros(N, np.uint8)
    choice[choose] = 1 + (ratios[choose,0] > ratios[choose,1])
    ok_a = (choice[A] == 0) | (choice[A] == 2-old[A,B])
    ok_b = (choice[B] == 0) | (choice[B] == 2-old[B,A])
    active = possible & ok_a & ok_b
    if suppress is not None:
        p, q = sorted(suppress)
        active[(A == p) & (B == q)] = False
    on = np.zeros_like(credit, bool)
    on[A,B] = on[B,A] = active
    extra = .0015 * ramp(2*(dist-2)) * ramp((12-dist)/2) * active
    local = np.where(dist<.65, 4*(dist-.65),
                     (1.25/9)*(dist-.65)*(3-dist)**2 * ramp((2-dist)/.30))
    norms = np.divide(local+extra, dist, out=np.zeros_like(dist), where=dist>1e-9)
    force = np.column_stack([scatter(norms*z) for z in ref.T])
    speed = np.linalg.norm(v, axis=1)
    velocity = v + dt*(force + (2.2*(.85/speed - 1))[:,None]*v)
    position = x + dt*velocity
    travel = np.linalg.norm(dt*velocity, axis=1)
    dose = np.bincount(A,extra,N) + np.bincount(B,extra,N)
    z = load.copy()
    z[pause] -= travel[pause]
    z[~pause] += dose[~pause] * dt
    exiting = pause & (z <= 0)
    entering = ~pause & (z >= .05)
    z[entering] = .5
    z[exiting] = 0
    nxt_pause = (pause ^ entering) ^ exiting
    nxt_known = known | entering
    balance = (credit - travel[:,None]).clip(min=0.)
    h, k = np.nonzero(on)
    count = np.bincount(h, minlength=N)
    balance[h,k] = (credit[h,k].clip(min=.30) + 4*travel[h]/np.sqrt(count[h])).clip(max=2.70)
    return {'choice':choice, 'on':on}, {'x':position, 'v':velocity, 'pause':nxt_pause,
        'known':nxt_known, 'credit':balance, 'load':z}


def previous_reference(data):
    filenames = [P/'reference'/'64_groei_050_050_1.npz',
                 P.parent/'axis08'/'runs'/'64_groei_050_050_1.npz']
    src = next((f for f in filenames if f.is_file()), None)
    if src is None:
        print('Geen archief AXIS-08 in reference of ../axis08/runs. Vergelijking overgeslagen.')
        return
    with np.load(src, allow_pickle=False) as archive:
        mask = np.isclose(data['t'] * 4, np.round(data['t'] * 4), rtol=0., atol=1e-8)
        idx = np.rint(data['t'][mask] * 4).astype(int)
        check(idx.size > 0, 'Geen overlap met referentie')
        for k,r in [('x',archive['frames'][idx,0]), ('v',archive['frames'][idx,1]),
                 ('known',archive['aware'][idx]), ('choice',archive['choice'][idx]),
                 ('pause',archive['pause'][idx]), ('on',np.unpackbits(archive['net'][idx], axis=-1,bitorder='little')),
                 ('old',np.unpackbits(archive['old'][idx], axis=-1,bitorder='little'))]:
            x = data[k][0,mask] if k!='old' else data['credit'][0,mask]>0
            check(np.array_equal(x, r), f'AXIS-08 afwijking in {k}')
        print(f'{len(idx)} exacte overeenkomsten met AXIS-08 op interval 0,25 voor posities, snelheden, geheugenvlaggen, eerdere pauze, actuele pauze, keuze en contact.')


def fixed_cores(d, branch):
    # Strengere controle met exacte oorspronkelijke leden van elke kern.
    groups = json.loads((P/'refs.json').read_text())['64']
    passed = 0
    def normalise(x):
        norms = np.linalg.norm(x, axis=-1, keepdims=True)
        return x/np.where(norms > 1e-10, norms, np.inf)
    for x,v,on in zip(d['x'][branch],d['v'][branch],d['on'][branch]):
        distance = np.linalg.norm(x[None,:,:]-x[:,None,:],axis=2)
        adjacent = distance < 1.35
        attractive = on | ((distance > .65) & (distance < 2.))
        axes, success = [], True
        for g in groups:
            comp = adjacent[g[0]].copy()
            while True:
                larger = adjacent[comp].any(axis=0)
                if np.array_equal(larger,comp):
                    break
                comp = larger
            if np.flatnonzero(comp).tolist() != g:
                success = False
                break
            u = x[g] - x[g].mean(axis=0)
            w = v[g] - v[g].mean(axis=0)
            rotations = np.cross(normalise(u), normalise(w))
            mean_axis = normalise(rotations).mean(axis=0)
            if np.linalg.norm(mean_axis)<.65 or np.linalg.norm(rotations,axis=1).mean()<.72:
                success = False
                break
            axes.append(normalise(mean_axis))
        if success:
            for a,b in [(0,1),(0,2),(1,2)]:
                if abs(np.dot(axes[a],axes[b]))>.85 or not attractive[np.ix_(groups[a],groups[b])].any():
                    success = False
        passed += int(success)
    print(f"Vaste oorspronkelijke kernleden met drie onderscheiden draaiassen én drie koppelingen in {'AB'[branch]} op {passed}/{len(d['t'])} toestanden.")


def verify(d):
    t = d['t']
    a,b = map(int,d['pair'])
    c,e = map(int,d['link'])
    k0,k1,k2,k3 = [int(d[k]) for k in ('start','end','forgot','effect')]
    check(0<=k0<k1<=k2<=k3<len(t), 'Volgorde meetpunten')
    check(np.all(np.abs(np.diff(t)-.025)<1.e-10), 'Tijdstap')
    check(len({a,b}) == 2 and len({c,e}) == 2 and len({a,b,c,e}) == 3, 'Paar en derde punt')
    check(d['x'].dtype == d['credit'].dtype == d['v'].dtype == d['load'].dtype == np.float64, 'Nauwkeurigheid')
    for k in ('x','v','credit','pause','load','known','choice'):
        check(np.array_equal(d[k][0,:k0+1],d[k][1,:k0+1]), f'Voor ingreep verschillende {k}')
    check(np.array_equal(d['on'][0,:k0],d['on'][1,:k0]), 'Contacten voor ingreep')
    y0,y1 = d['on'][:,k0]
    check((y0!=y1).sum() == 2, 'Andere verbindingen veranderen onmiddellijk')
    check(d['on'][0,k0:k1,a,b].all() and not d['on'][1,k0:k1,a,b].any(), 'Ingreep')
    check(not d['on'][:,k1:,a,b].any(), 'Punten maken opnieuw contact')
    direct = d['credit'][:,:,a,b] + d['credit'][:,:,b,a]
    check((direct[:,k0] == 0).all(), 'Paar aan begin al in geheugen')
    check((direct[0,k0+1:k2]>0).all() and (direct[0,k2:]==0).all(), 'Vergeten traject A')
    check((direct[1,k0:]==0).all(), 'Vergeten traject B')
    check(d['on'][0,k3,c,e] != d['on'][1,k3,c,e], 'Verschil met derde punt ontbreekt')
    for r in range(2):
        for i in range(len(t)):
            step = {k:d[k][r,i] for k in ('x','v','credit','pause','load','known')}
            label = f"{'AB'[r]} t={t[i]:.4f}"
            active, after = check_step(**step, dt=.025, suppress=(a,b) if r==1 and k0<=i<k1 else None)
            for k, expected in active.items():
                compare(k, expected,d[k][r,i],label)
            if i+1 < len(t):
                for k, expected in after.items():
                    compare(k, expected, d[k][r,i+1], label)
                    if k == 'credit':
                        check(np.array_equal(expected>0,d[k][r,i+1]>0), 'Geheugenstatus '+label)
    print(f'Beide trajecten gecontroleerd over {len(t)} toestanden en {len(t)-1} integratiestappen per traject.')
    print('Grootste absolute afwijkingen per stap', errors)
    print(f'Paar {a+1} en {b+1} vanaf t={t[k0]:.3f} tot exclusief t={t[k1]:.3f} alleen in A.')
    print(f'Beide budgetten in beide trajecten nul vanaf t={t[k2]:.3f}, geen onderling contact meer tot en met t={t[-1]:.3f}.')
    changed = d['on'][0,:,c,e] ^ d['on'][1,:,c,e]
    first = k2+int(np.flatnonzero(changed[k2:])[0])
    count = int(changed[k2:].sum())
    print(f'Verbinding {c+1} met {e+1} verschilt op {count} stappen vanaf t={t[k2]:.3f}. Eerste verschil in dit venster op t={t[first]:.3f}.')
    print(f'Op t={t[k3]:.3f} is het contact in A {int(d["on"][0,k3,c,e])} en in B {int(d["on"][1,k3,c,e])}.')
    check(len(t)-1 == k2 + 40, 'Venster van één tijdseenheid na F')
    delta = (d['on'][0,k2+1:,c,e].astype(int) - d['on'][1,k2+1:,c,e].astype(int))
    best = 0
    for value in (-1,1):
        changed_edges = np.flatnonzero(np.diff(np.r_[False,delta==value,False]))
        lengths = changed_edges[1::2]-changed_edges[::2]
        best = max(best, int(max(lengths,default=0)))
    print(f'Langste verschil met dezelfde richting voor dit paar in (F,F+1] bedraagt {best} opeenvolgende stappen.')
    previous_reference(d)
    for r in range(2):
        fixed_cores(d, r)


def check_pool(seed,n):
    # De extra controle rekent het groeimodel opnieuw uit. Alleen de fysieke
    # variabelen worden elke 0,25 na een tolerantietest opnieuw ingelezen.
    # De budgetten, belastingen, pauzes en keuzes lopen ononderbroken door.
    with np.load(P/'reference'/f'{seed}_groei_050_050_{n}.npz') as raw:
        reference = {k:raw[k] for k in ('frames','choice','pause','net','old','aware')}
    labels = np.full(N,-1,int)
    for i, g in enumerate(json.loads((P/'refs.json').read_text())[str(seed)]):
        labels[g]=i
    between=(labels[A]>=0)&(labels[B]>=0)&(labels[A]!=labels[B])
    left, right = A[between], B[between]
    with np.load(P/'input'/f'{seed}.npz', allow_pickle=False) as raw:
        state = dict(x=raw['x'],v=raw['v'],credit=np.zeros((N,N)),
                load=np.zeros(N),pause=np.zeros(N,bool),known=np.zeros(N,bool))
    global full_states, full_contacts
    full_states, full_contacts = [], []
    hits, remembered = [], []
    for i in range(640*n+1):
        if i%(10*n)==0:
            b=i//(10*n)
            for k,arr in zip(('x','v'),reference['frames'][b]):
                check(np.allclose(state[k],arr,atol=LIM,rtol=0), f'Afwijkende fysieke toestand {seed}/{n} {i}')
                state[k] = arr
            check(np.array_equal(state['known'],reference['aware'][b]), 'Eerdere pauze')
            check(np.array_equal(state['pause'],reference['pause'][b]), 'Pauze')
            check(np.array_equal(np.packbits(state['credit']>0,axis=1,bitorder='little'),reference['old'][b]), 'Budgetvlag')
        current,after = check_step(**state, dt=.025/n)
        if i%(10*n)==0:
            check(np.array_equal(reference['choice'][b],current['choice']), 'Keuzes')
            check(np.array_equal(reference['net'][b],np.packbits(current['on'],axis=1,bitorder='little')), 'Contacten')
        full_states.append(state.copy())
        full_contacts.append(current['on'][A,B])
        hits.append(current['on'][left,right])
        remembered.append((state['credit'][left,right]>0)|(state['credit'][right,left]>0))
        state=after
    hit=np.array(hits)
    memory=np.array(remembered)
    candidates=[]
    for j,(a,b) in enumerate(zip(left,right)):
        first=np.flatnonzero(hit[:,j] & ~memory[:,j])
        for start in first[(first>=200*n)&(first<=520*n)]:
            if not hit[start:start+2*n,j].all(): continue
            zero=np.flatnonzero(~memory[start+1:600*n+1,j])
            if not len(zero): continue
            f=int(start+1+zero[0])
            off=np.flatnonzero(~hit[start:f+1,j])
            if not len(off): continue
            end=int(start+off[0])
            if hit[end:f+1,j].any(): continue
            candidates.append((int(start),int(a),int(b),end,f))
            break
    candidates.sort()
    rng=np.random.default_rng(9080+seed)
    selected=[candidates[u] for u in rng.choice(len(candidates),min(96,len(candidates)),replace=False)]
    invalid=sum(hit[end:f+40*n+1,(left==a)&(right==b)].any() for start,a,b,end,f in selected)
    print(f'Veld {seed}, tijdstap {.025/n}. Tot t=16 zijn 65 steekproefmomenten conform AXIS-08. {len(candidates)} kandidaten, {len(selected)} getrokken, {invalid} daarvan met hercontact in A t/m F+1.')
    observed = [r for r in json.loads((P/'cases.json').read_text()) if r['seed']==seed and r['n']==n]
    listed = [(r['start'],r['a']-1,r['b']-1,r['end'],r['forgot']) for r in observed]
    check(sorted(listed)==sorted(selected), 'Verschil bij steekproef')
    return observed


def stats(u,v,a,b,n):
    # Elke rij betreft een moment na F. Kolommen zijn ongeordende paren.
    diff = u.astype('i1')-v.astype('i1')
    ha=(A==a)|(A==b)
    hb=(B==a)|(B==b)
    out={}
    for name, mask in [('other',ha^hb),('remote',~(ha|hb))]:
        matrix=diff[:,mask & (diff!=0).any(0)]
        out[name]=int(np.any(matrix))
        out[name+'_steps']=int(np.count_nonzero(matrix))
        strong=False
        if matrix.size:
            windows=np.lib.stride_tricks.sliding_window_view(matrix,4*n,axis=0)
            strong=bool((np.abs(windows.sum(axis=-1))==4*n).any())
        out['strong_'+name]=int(strong)
    return out


def check_case(r):
    n=r['n']
    a,b=r['a']-1,r['b']-1
    edge=np.flatnonzero((A==a)&(B==b))[0]
    start,end,f,h=r['start'],r['end'],r['forgot'],r['window_end']
    check(h==f+40*n, 'Lengte venster')
    s=full_states[start]
    control=[]
    for frame in range(start,h+1):
        if frame==f:
            frozen=s
        now,s=check_step(**s, dt=.025/n, suppress=(a,b) if frame<end else None)
        if frame>=end: control.append(now['on'][A,B])
    control=np.array(control)
    expected=dict(returnA=int(any(k[edge] for k in full_contacts[end:h+1])),returnB=int(control[:,edge].any()))
    expected['valid']=int(not(expected['returnA'] or expected['returnB']))
    if expected['valid']:
        reference=full_states[f]
        check(all(x['credit'][a,b]==x['credit'][b,a]==0 for x in (reference,frozen)), 'Paarbudgetten op F')
        base=control[f-end+1:]
        actual=np.stack(full_contacts[f+1:h+1])
        expected.update(stats(actual,base,a,b,n))
        for mode in ('pos','intern'):
            s={k:reference[k] if ((k in ('x','v'))==(mode=='pos')) else frozen[k] for k in frozen}
            rows=[]
            for frame in range(f,h+1):
                now,s=check_step(**s, dt=.025/n)
                rows.append(now['on'][A,B])
            expected[mode+'_return']=int(any(x[edge] for x in rows))
            for key, value in stats(np.array(rows[1:]),base,a,b,n).items():
                expected[mode+'_'+key]=value
    mist={k:(r.get(k),v) for k,v in expected.items() if r.get(k)!=v}
    return mist


def all_cases():
    from concurrent.futures import ProcessPoolExecutor
    import multiprocessing as mp
    for seed,n in ((64,1),(67,1),(64,2),(67,2)):
        rows=check_pool(seed,n)
        with ProcessPoolExecutor(max_workers=5,mp_context=mp.get_context('fork')) as workers:
            mistakes=list(workers.map(check_case,rows,chunksize=2))
        bad=[(row['a'],row['b'],diff) for row,diff in zip(rows,mistakes) if diff]
        print(f'{len(rows)} gevallen nagerekend, waarvan {len(bad)} afwijkend voor uitval of verschillen in de contacten met derden en tussen derden, inclusief hybride trajecten.')
        if bad:
            print(bad[:3])
        check(not bad,'Afwijking bij herberekening')


def check_swap(d):
    # Achteraf gekozen vergelijking. Verplaats één getal, laat alle overige
    # variabelen van de ontvangende tak intact en reken daarna vrij door.
    f = int(d['forgot'])
    point = 38
    u,v = d['link']
    a,b = d['pair']
    check((u,v)==(75,92) and abs(d['t'][f]-13.05)<1.e-10, 'Andere casus dan 76 met 93')
    check(not d['pause'][:,f,point].any(), 'Punt 39 is al in pauze')
    print('Aanvullende wisselproef bij F voor de belasting van punt 39.')
    for recipient in (1,0):
        donor = 1-recipient
        s={k:d[k][recipient,f].copy() for k in ('x','v','credit','pause','load','known')}
        before=s['load'][point]
        after=d['load'][donor,f,point]
        s['load'][point]=after
        net,pauses=[],[]
        for _ in range(f,len(d['t'])):
            pauses.append(s['pause'][point])
            current,s=check_step(**s,dt=.025)
            net.append(current['on'])
        net=np.array(net)
        check(not net[:,a,b].any(), 'Hernieuwd contact van het oorspronkelijke paar na de wissel')
        check(np.array_equal(net[-4:,u,v],d['on'][donor,-4:,u,v]), 'Wissel zonder verwacht contactpatroon')
        check((net[-4:,u,v]!=d['on'][recipient,-4:,u,v]).all(), 'Onvoldoende verschil na wissel')
        mismatch=int((net!=d['on'][donor,f:]).sum()//2)
        first_pause=f+int(np.flatnonzero(pauses)[0])
        first_orig=f+int(np.flatnonzero(d['pause'][recipient,f:,point])[0])
        print(f"Tak {'AB'[recipient]}, {before:.6f} naar {after:.6f}. Begin eerstvolgende pauze 39 verschuift van {d['t'][first_orig]:.3f} naar {d['t'][first_pause]:.3f}.")
        print(f"Verbinding 76 met 93 in de laatste vier toestanden na wissel {net[-4:,u,v].astype(int).tolist()}. Overige afwijkende paarstappen t.o.v. de donortak over [F,F+1] samen {mismatch}.")
    print('Het herstel van de toestand van deze verbinding geeft dus geen volledig herstel van het netwerk.')


if __name__ == '__main__':
    with np.load(P/'showcase.npz',allow_pickle=False) as archive:
        data=dict(archive)
        verify(data)
        check_swap(data)
    all_cases()
