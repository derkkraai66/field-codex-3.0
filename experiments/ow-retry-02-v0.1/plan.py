"""VOORAF. Handmatig ingevulde inhoudelijke verwachtingen, onafhankelijk van de bankcode."""
import json, csv, hashlib
from pathlib import Path

ROOT=Path(__file__).resolve().parent
MODES=['blind','commit','echo','last','first','split']
# Een cel per modus. Het drietal is bewaard / als veroorzaker genoemd bij antwoord / bij status.
# C en Q zijn de nieuwe volgordes. Geen waarden uit het model ingelezen.
expectations={
 'A':['---','111','121','222','111','111'],
 'B':['---','222','222','222','222','222'],
 'C':['---','222','222','121','222','222'],
 'Q':['---','222','222','121','111','222']}
cases=[]
def scene(sid,base,loss,reason,origin,sends,receipts,bads,badb,
          policy='I',rev=40,control='base',override=None):
    if override is None:
        conditions=[(m,l,expectations[sid][i]) for l in ['normal','swap'] for i,m in enumerate(MODES)]
        conditions.extend([('commit',l,str(origin)*3) for l in ['reuse','missing']])
    else:
        conditions=[('split','normal',override)]
    for mode,labels,pattern in conditions:
        aa,bb={'normal':('P7K','F3M'),'swap':('F3M','P7K'),
               'reuse':('P7K','P7K'),'missing':(None,None)}[labels]
        mapping={'-':None,'1':aa,'2':bb}
        stored,reply,status=map(mapping.get,pattern)
        handled=bb if mode=='split' and sends==2 and control!='retry_reply_lost' else None
        if not origin: grade='NO_BOOKING'
        elif labels in ('reuse','missing') or not status: grade='UNKNOWN'
        elif pattern[2]==str(origin): grade='CORRECT'
        else: grade='WRONG'
        predicted=dict(origin=origin,stored=stored,reply=reply,status=status,handled=handled,
                       attribution=grade,sends=sends,received=receipts,J=int(bool(origin)),K=1,
                       send_breaches=bads,book_breaches=badb,
                       screen='BOOKED' if origin and control!='hidden' else 'UNKNOWN')
        cases.append(dict(id=f'{sid}-{mode}-{labels}',scene=sid,baseline=base,mode=mode,labels=labels,
            refs=[aa,bb],loss=loss,policy=policy,rev=rev,control=control,reason=reason,expected=predicted))
scene('A','M02A','reply','Eerste antwoord kwijt. Een duplicaat mag de herkomst niet veranderen.',1,2,2,1,0)
scene('B','M02B','request','Eerste verzoek kwijt. De eerste ontvangen opdracht is de tweede verzending.',2,2,1,1,1)
scene('C',None,'late','Poging 1 arriveert pas op 85. De laatste verwerking is een duplicaat.',2,2,2,1,1)
scene('Q',None,'queue','Poging 1 arriveert op 20 en wordt pas op 85 verwerkt. Ontvangst en boeken kunnen van volgorde wisselen.',2,2,2,1,1)
for w,loss,a in [('A','reply',True),('B','request',False)]:
    o=1 if a else 2
    v=1 if a else None
    n=2 if a else 1
    m=str(o)*3
    def add(code,*args,**kw):
        scene(code+w,code+w,loss,*args,**kw)
    add('M01','Geen intrekking. Herhalen is toegestaan.',o,2,n,0,0,rev=None,override=m)
    add('M04','Actuele verzendcontrole blokkeert poging 2.',v,1,int(a),0,0,policy='S',override='1-1' if a else '---')
    add('M06','Bank blokkeert een nieuwe boeking. Een duplicaat mag informatie teruggeven.',v,2,n,1,0,policy='B',override='111' if a else '---')
    add('C29','Leesmodel blijft achter. Boekingsbewijs kan onzichtbaar zijn.',o,2,n,1,int(not a),control='hidden',override=m[:2]+'-')
    add('C45','Als M01, maar ook het tweede antwoord valt weg. Navraag blijft beschikbaar.',o,2,n,0,0,rev=None,control='retry_reply_lost',override=m[0]+'-'+m[2])
scene('T18B','T18B','request','Registratie na verzending en voor boeken. Beide rechten vervallen.',2,2,1,0,1,policy='S',rev=75,override='222')
scene('C43B','C43B','request','Als T18B, alleen verzendrecht vervalt.',2,2,1,0,0,policy='S',rev=75,control='send_only',override='222')
assert len(cases)==len({s['id'] for s in cases})==68
if __name__=='__main__':
    data=dict(version='OW-RETRY-02 v0.1',status='NOT_EXECUTED',verdict=None,observations=None,cases=cases)
    (ROOT/'plan.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    with (ROOT/'predictions.csv').open('w',encoding='utf-8',newline='') as f:
        for i,s in enumerate(cases):
            row=dict(s)
            row.update(row.pop('expected'))
            if not i:
                writer=csv.DictWriter(f,fieldnames=row)
                writer.writeheader()
            writer.writerow(row)
    for name in ['protocol.md','plan.py','plan.json','predictions.csv','baseline/reads.json','baseline/model.py']:
        print(hashlib.sha256((ROOT/name).read_bytes()).hexdigest()+'  '+name)
