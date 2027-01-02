"""Controle uitkomst en verkenning van bijna perfecte overeenkomst."""
import hashlib, csv, json, shutil, tempfile
from pathlib import Path
from collections import Counter,defaultdict
import check
from proef import csvout, metrics

def lees(name):
    with open(name+'.csv',encoding='utf-8',newline='') as f:return list(csv.DictReader(f))

def verify():
    res=check.check()
    counts=json.loads(Path('totalen.json').read_text())
    for k,t in res.items():
        for key,v in t.items():assert v==counts['regels'][k][key]
    pool=defaultdict(list)
    for r in lees('getuigen'):pool[r['case']].append(r)
    assert len(pool)==counts['tegenproeven']==63
    def code(k,col='samen'):return ''.join(r[col] for r in pool[k])
    assert code('hoog_nu')==code('dip_nu')=='10011'
    assert code('hoog_oud')==code('dip_oud')=='11100'
    assert code('hoog_waarde')!=code('dip_waarde')
    assert code('nieuw_nee_waarde')==code('nieuw_ja_waarde')=='10011'
    assert code('nieuw_nee_nu')=='10000'
    assert code('stil_nu')=='00000' and code('laag_nu')=='11100'
    assert code('wel_ja_2_nu')=='11010' and code('stil_2_nu')=='10011'
    assert code('ruimte_8_A_oud')=='11110' and code('ruimte_10_A_oud')=='11111'
    assert code('ruimte_10_A_oud','geldig')=='10011'
    assert code('A_pauze')==code('B_pauze')=='10001'
    assert code('vrijwillige_inval_B','betaald_door')=='AB-AA'
    assert code('vrijwillige_inval_A','betaald_door')=='BA-BB'
    assert code('stoel_dicht')=='10000' and code('stoel_dicht','toegang')=='10000'
    for k,trace in pool.items():
        assert len(trace)==5
        for x in trace:
            assert x['kopieA']==x['kopieB']=='1'
            assert x['plannenA']==x['plannenB']==str(4+int(x['samen']))
        if k.startswith('ruimte_') and '_A_' in k:
            for a,b in zip(trace,pool[k.replace('_A_','_B_')]):
                assert (a['samen'],a['saldoA'],a['saldoB'])==(b['samen'],b['saldoB'],b['saldoA'])
    for a,b in zip(pool['vrij_verondersteld'],pool['druk_verondersteld']):
        assert all(a[k]==b[k] for k in a if k!='case')
    pref={x['v']:x['sets'] for x in lees('voorkeur')}
    assert pref['33311']=='11100' and pref['31133']=='10011' and len(pref['22222'].split('|'))==26
    assert pref['33311']==pref['33321']
    print('Alle illustraties, doorlopende toegang tot de eigen kopie, spiegels en budgetten bevestigd.')
    # Controle op beschadiging van tijdelijke kopieën.
    with tempfile.TemporaryDirectory() as d:
        d=Path(d)
        orig=Path('uitvoering.csv').read_text().splitlines()
        for test in ['ontbreekt','gewijzigd','dubbel']:
            x=orig.copy()
            if test=='ontbreekt':x.pop()
            elif test=='dubbel':x[2]=x[1]
            else:
                r=x[1].split(',');r[2]=('1' if r[2][0]=='0' else '0')+r[2][1:];x[1]=','.join(r)
            (d/'uitvoering.csv').write_text('\n'.join(x)+'\n')
            try:check.uitvoering(d)
            except ValueError as ex:print('Terecht afgewezen',test,str(ex))
            else:raise AssertionError(test)

def sensitivity():
    assert hashlib.sha256(Path('AANVULLING.md').read_bytes()).hexdigest()==Path('AANVULLING.sha256').read_text().split()[0]
    table={(r['v'],r['a']):(r['nu'],r['waarde']) for r in lees('uitvoering')}
    out=[];counts={}
    for token in ['N','?']:
        tot=Counter(gelijk=0,verschillend=0,nee=0,onbekend=0,gemist=0,geweigerd_met_saldo=0)
        for v in check.WAARDEN:
            aligned=v.translate(str.maketrans('123','N?J'))
            ref,guess=table[v,aligned];assert ref==guess
            for i in range(5):
                new=token if v[i]=='3' else 'J'
                a=aligned[:i]+new+aligned[i+1:]
                actual,guess=table[v,a]
                assert sum((x=='J')==(y=='3') for x,y in zip(a,v))==4
                m=metrics(guess,a,actual)
                for k in ['nee','onbekend','gemist','geweigerd_met_saldo']:tot[k]+=m[k]
                tot['gelijk' if actual==guess else 'verschillend']+=1
                assert (actual==guess)==(actual[:i].count('1')==3)
                out.append((token,v,a,i+1,actual,guess,int(actual==guess),m['gemist']))
        assert tot['gelijk']+tot['verschillend']==1215
        counts[token]=dict(tot);print('Vier van vijf',token,dict(tot))
    csvout('vier_van_vijf','blok v a afwijking_dag nu waarde zelfde gemist'.split(),out)
    Path('gevoeligheid.json').write_text(json.dumps(counts,indent=2,sort_keys=True)+'\n',encoding='utf-8')

if __name__=='__main__':
    if not __debug__: raise RuntimeError('Geen -O gebruiken.')
    verify();sensitivity()
