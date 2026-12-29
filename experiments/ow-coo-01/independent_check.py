"""Independent, deterministic callback observer. No real UI or external effects.
Expectations below written before running this harness. Original code is imported unchanged."""
import json, random
from copy import deepcopy
from pathlib import Path
import dots_kaartspel as c

def fixture(n=8,pos=2,log=None,last=None):
    return {'zaad':'audit','ronde':1,'volgorde':list(range(n)),'positie':pos,
            'laatst':list(range(max(0,pos-2),pos)) if last is None else list(last),
            'log':{1:[0,1]} if log is None else deepcopy(log)}

class Witness:
    def __init__(self,state):
        self.disk=deepcopy(state); self.trace=[]; self.shows=[]
    def run(self,actor,week,opened,crash=None):
        def show(cards):
            self.trace.append({'event':'SHOW_ATTEMPT','week':week,'cards':list(cards)})
            if crash=='before_show': raise c.Uitval
            self.shows.append((week,list(cards)))
            self.trace.append({'event':'DISPLAY_CALLBACK','week':week,'cards':list(cards)})
            if crash=='after_show': raise c.Uitval
        def save(state):
            self.trace.append({'event':'SAVE_ATTEMPT','week':week,'position':state['positie'],'round':state['ronde']})
            if crash=='before_save': raise c.Uitval
            self.disk=deepcopy(state)
            self.trace.append({'event':'SAVE_COMMIT','week':week,'position':state['positie'],'round':state['ronde'],'log':deepcopy(state['log'])})
            if crash=='after_save': raise c.Uitval
        try: actor(deepcopy(self.disk),week,frozenset(opened),show,save)
        except c.Uitval: self.trace.append({'event':'CRASH','week':week,'window':crash})
    def view(self):return {'shows':self.shows,'durable':self.disk,'events':self.trace}

results=[]
def record(id,kind,criterion,expected,actual,ok,w):
    results.append(dict(id=id,kind=kind,criterion=criterion,expected=expected,observed=actual,verdict='PASS' if ok else 'FAIL',evidence=w.view() if isinstance(w,Witness) else w))
def show_at(w,k):return [a for week,a in w.shows if week==k]

# Controls: a PASS here means the deliberately broken version was detected.
w=Witness(fixture(4)); w.run(c.m_eerst_opslaan,2,range(4),'before_show')
record('N01','negative_control','advance durable cursor with no display is detected','position=4, no display',{'pos':w.disk['positie'],'shows':w.shows},w.disk['positie']==4 and not w.shows,w)
w=Witness(fixture(10));w.run(c.m_inhalen,4,range(10))
n=sum(map(len,show_at(w,4)));record('N02','negative_control','catch-up exceeds weekly card limit','>2',n,n>2,w)
w=Witness(fixture(3));w.run(c.m_mengen,2,range(3))
record('N03','negative_control','two cards when old round has one remaining, with round change','round=2, display length 2',{'round':w.disk['ronde'],'show':w.shows},w.disk['ronde']==2 and len(w.shows[0][1])==2,w)
random.seed(123)
w=Witness(c.nieuw_spel('fixture'));w.run(c.m_los_toeval,1,range(60),'after_show');w.run(c.m_los_toeval,1,range(60))
a=show_at(w,1);record('N04','negative_control','repeat same slot after crash changes pair','two different draws',a,len(a)==2 and a[0]!=a[1],w)
w=Witness(fixture(3));w.run(c.m_meteen,2,range(4))
a=show_at(w,2);record('N05','negative_control','new question enters existing round','ID 3 shown while round=1',{'shows':a,'round':w.disk['ronde']},3 in a[0] and w.disk['ronde']==1,w)
matches={'original':0,'mutant':0}; ex={}
for seed in range(100):
    for name,actor in [('original',c.speel),('mutant',c.m_geen_wissel)]:
        f=fixture(60,pos=60,log={1:[58,59]},last=[58,59]);f['zaad']=str(seed)
        w=Witness(f);w.run(actor,2,range(60))
        if set(w.shows[0][1]) & {58,59}:
            matches[name]+=1;ex.setdefault(name,w.view())
record('N06','negative_control','overlap across round boundary despite alternatives','mutant overlap>0; original=0',matches,matches['mutant']>0 and matches['original']==0,ex)
w=Witness(fixture(8));w.run(c.m_steeds_opnieuw,1,range(8))
a=show_at(w,1);record('N07','negative_control','repeat previously committed slot changes pair','not [0,1]',a,a!=[[0,1]],w)
old,new={'original':0,'mutant':0},{'original':0,'mutant':0}
for seed in range(100):
    for name,actor in [('original',c.speel),('mutant',c.m_oudste_eerst)]:
        w=Witness(c.nieuw_spel(str(seed)));w.run(actor,1,range(60))
        old[name]+=sum(v<20 for v in w.shows[0][1]);new[name]+=sum(v>=40 for v in w.shows[0][1])
record('N08','negative_control','systematic oldest-first bias','mutant 200 oldest, 0 youngest',{'old':old,'young':new},old['mutant']==200 and new['mutant']==0,{'seeds':list(range(100))})

# Actual implementation: assess stated criteria independently, not stronger exactly-once perception.
w=Witness(fixture());w.run(c.speel,2,range(8),'after_show');w.run(c.speel,2,range(8))
a=show_at(w,2);record('C01','original','same-slot retry after display-before-save crash preserves same cards','[[2,3],[2,3]], durable position=4',{'shows':a,'position':w.disk['positie']},a==[[2,3],[2,3]] and w.disk['positie']==4,w)
record('C02','stronger_claim','exactly one display callback per slot (not Claude rule 5)','one display callback',len(a),len(a)==1,w)
w=Witness(fixture());w.run(c.speel,2,range(8),'after_show');w.run(c.speel,2,{0,1,3,4,5,6,7})
a=show_at(w,2);record('C03','original','same week always same cards, even when one displayed question closes prior to retry: no replacement with new ID','second draw subset of first',a,len(a)==2 and set(a[1])<=set(a[0]),w)
w=Witness(fixture());w.run(c.speel,2,range(8),'after_show');w.run(c.speel,4,range(8))
a=show_at(w,2)+show_at(w,4);record('C04','stronger_claim','no duplicate display across different weekslots after crash without same-week retry (stronger than rule 5)','disjoint pairs',a,len(a)==2 and not set(a[0])&set(a[1]),w)
w=Witness(fixture());w.run(c.speel,2,range(8));w.run(c.speel,2,{0,1,3,4,5,6,7})
a=show_at(w,2);record('C05','original','committed slot retry after closure only removes closed cards, no replacements','[[2,3],[3]]',a,a==[[2,3],[3]],w)
w=Witness(fixture());w.run(c.speel,2,range(8),'before_show');w.run(c.speel,2,range(8))
a=show_at(w,2);record('C06','original','crash before display does not skip questions','[[2,3]]',a,a==[[2,3]],w)
w=Witness(fixture());w.run(c.speel,2,range(8),'after_save');w.run(c.speel,2,range(8))
a=show_at(w,2);record('C07','original','crash after durable save: replay same cards, no extra cursor advancement','[[2,3],[2,3]], position=4',{'shows':a,'position':w.disk['positie']},a==[[2,3],[2,3]] and w.disk['positie']==4,w)
# Exact odd case and skipped slot.
w=Witness(fixture(5));w.run(c.speel,4,range(5));w.run(c.speel,6,range(5))
a=w.shows;record('C08','original','missed weeks no catch-up; odd round final singleton, no mixing',[[4,[2,3]],[6,[4]]],a,a==[(4,[2,3]),(6,[4])],w)
Path('independent-results.json').write_text(json.dumps(results,indent=2,ensure_ascii=False)+'\n')
for r in results:print(r['id'],r['kind'],r['verdict'],r['observed'])
