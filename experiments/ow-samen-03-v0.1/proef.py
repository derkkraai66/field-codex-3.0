"""OW-SAMEN-03. Alleen synthetische boekingen."""
from collections import Counter
import csv, json, hashlib
from pathlib import Path
from itertools import product

V=[''.join(p) for p in product('123',repeat=5)]
A=[''.join(p) for p in product('JN?',repeat=5)]
RULES=['nu','waarde','oud','blijven']
DAYS=[''.join(p) for p in product('01',repeat=5) if p.count('1')<=3]

def csvout(name,header,rows):
    with open(name+'.csv','w',encoding='utf-8',newline='') as f:
        wr=csv.writer(f,lineterminator='\n');wr.writerow(header);wr.writerows(rows)

def best(v):
    def score(p):
        return sum((int(x)-2) for x,y in zip(v,p) if y=='1')
    scores={p:score(p) for p in DAYS}
    mx=max(scores.values())
    return mx,{p for p,t in scores.items() if t==mx}

def links(table):
    for lo in V:
        for i,old in enumerate(lo):
            for new in '123':
                if new<=old: continue
                hi=lo[:i]+new+lo[i+1:]
                s=table[lo][1];t=table[hi][1]
                yield (lo,hi,int(not s&t),i+1,old+new,len(s&t),int(s!=t))

def charge(v,a,rule,fund=6):
    log='';ever=False
    for point,reply in zip(v,a):
        if reply=='J':ever=True
        use={'nu':reply=='J','waarde':point=='3','oud':ever,'blijven':True}[rule]
        paid=use and fund>=2
        if paid:fund-=2
        log+='1' if paid else '0'
    return log

def metrics(row,a,ref):
    paid=wrong=miss=0
    m=Counter(boekingen=0,nee=0,onbekend=0,gemist=0,geweigerd_met_saldo=0)
    for bit,x,y in zip(row,a,ref):
        if bit=='1':
            paid+=1;m['boekingen']+=1
            if x!='J':
                wrong+=1;m['nee' if x=='N' else 'onbekend']+=1
        elif x=='J' and paid<3:m['geweigerd_met_saldo']+=1
        elif y=='1' and paid==3 and wrong:miss+=1
    m['gemist']=miss
    m['reeksen_met_foute_boeking']=int(wrong>0)
    m['reeksen_met_verdringing']=int(miss>0)
    m['gelijk_aantal_maar_andere_dagen']=int(row!=ref and row.count('1')==ref.count('1'))
    return m

def witnesses(base):
    out=[]
    def case(name,v='33333',a='JN?JJ',rule='nu',fund=6,swap=False,partA='JJJJJ',partB='JJJJJ',second='NNNNN',close=False):
        people=['B','A'] if swap else ['A','B']
        first,other=people
        bal={first:fund,other:6};open_=True;old=False;result=[]
        for i,(pt,ans) in enumerate(zip(v,a)):
            old=old or ans=='J'
            both=partA[i]+partB[i]=='JJ'
            if close and ans=='N':open_=False
            target={'nu':ans=='J','oud':old,'blijven':True,'waarde':pt=='3'}[rule]
            who='-'
            if open_ and both:
                if target and bal[first]>=2:who=first
                elif second[i]=='J' and bal[other]>=2:who=other
            if who!='-':bal[who]-=2
            active=int(who!='-')
            legal=int((who==first and ans=='J') or (who==other and second[i]=='J')) if active else '-'
            rec=[name,rule,i+1,pt,first,ans,second[i],partA[i],partB[i],int(open_),who,legal,bal['A'],bal['B'],active,*base[active],1,1]
            out.append(rec);result.append(rec[1:])
        return result
    for rule in RULES:
        case('hoog_'+rule,rule=rule);case('dip_'+rule,v='31133',rule=rule)
        case('nieuw_nee_'+rule,v='31133',a='JNNNN',rule=rule)
        case('nieuw_ja_'+rule,v='31133',a='JNNJJ',rule=rule)
        case('stil_'+rule,a='?????',rule=rule); case('laag_'+rule,a='JJJJJ',v='11111',rule=rule)
        case('wel_ja_2_'+rule,a='JJ?JJ',rule=rule);case('stil_2_'+rule,a='J??JJ',rule=rule)
        for f in (6,8,10):
            for mirror in (False,True): case('ruimte_'+str(f)+'_'+('B' if mirror else 'A')+'_'+rule,rule=rule,fund=f,swap=mirror)
    case('A_pauze',partA='JJJNJ');case('B_pauze',partB='JJJNJ')
    case('vrijwillige_inval_B',second='NJNNN');case('vrijwillige_inval_A',second='NJNNN',swap=True)
    case('stoel_dicht',close=True)
    free=case('vrij_verondersteld')
    forced=case('druk_verondersteld')
    assert free==forced
    csvout('getuigen','case rule dag v primaire_betaler bijdrage1 bijdrage2 deelnemenA deelnemenB toegang betaald_door geldig saldoA saldoB samen plannenA plannenB kopieA kopieB'.split(),out)
    return len(out)//5

def run():
    if not __debug__:raise ValueError('Start zonder -O')
    for line in Path('VOORAF.sha256').read_text().splitlines():
        h,f=line.split('  ');assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==h
    with open('bron02.csv') as f:bron=list(csv.DictReader(f))
    assert len(bron)==4 and all(r['world']=='33000' and r['arm']=='P111' for r in bron)
    base={int(r['p'])//10:tuple(int(r[p+'_n8']) for p in 'AB') for r in bron}
    assert base=={0:(4,4),1:(5,5)}
    table={v:best(v) for v in V}
    csvout('voorkeur',['v','best','sets'],((v,b,'|'.join(sorted(s))) for v,(b,s) in table.items()))
    tests=list(links(table));assert len(tests)==1215
    csvout('wissels','low high disjoint day change shared different'.split(),tests)
    stats={k:dict(pairs=sum(a[4]==k for a in tests),no_common=sum(a[2] for a in tests if a[4]==k),different=sum(a[6] for a in tests if a[4]==k)) for k in ['12','13','23']}
    counts={k:Counter() for k in RULES}
    ref={a:charge('11111',a,'nu') for a in A}
    def execute():
        for v in V:
            for a in A:
                logs=[charge(v,a,k) for k in RULES]
                for k,s in zip(RULES,logs):
                    counts[k].update(metrics(s,a,ref[a]))
                yield [v,a]+logs
    csvout('uitvoering',['v','a']+RULES,execute())
    details=witnesses(base)
    totals=dict(waarde=stats,uniek=sum(len(s)==1 for b,s in table.values()),best_mogelijkheden=len(DAYS),regels=counts,tegenproeven=details)
    save=json.dumps(totals,indent=2,sort_keys=True)
    Path('totalen.json').write_text(save+'\n',encoding='utf-8');print(save)
if __name__=='__main__':run()
