"""Generate predictions, not inputs to the decision rules."""
from pathlib import Path
import csv,hashlib,datetime,json
OUT=Path('protocol')
OUT.mkdir(exist_ok=False)
profiles=['direct','delay30','delay90','lock60','reboot75','seal45']
times=list(range(-60000,0,1000))+[-1]
cases=[]
def add(group,profile,kind,t):
    cases.append((f'L{len(cases)+1:04d}',group,profile,kind,t))
for p in profiles:
    for t in times:
        for k in ('WITHDRAW','REVIEW'): add('core',p,k,t)
for p in profiles: add('empty',p,'NONE',-1)
for p in ('lost','noseal','rollback','transit','offline','acklate','tie','post'):
    for k in ('WITHDRAW','REVIEW'): add('stress',p,k,0 if p=='tie' else 1 if p=='post' else -1)
def write(name,header,rows):
    with (OUT/name).open('w',newline='',encoding='utf8') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(header);w.writerows(rows)
write('cases.csv',['id','group','profile','kind','press_ms'],cases)
rows=[]
for cid,g,p,k,t in cases:
    receipt=k!='NONE' and p not in ('transit','offline','tie','post')
    effective=receipt and k=='WITHDRAW' and p!='rollback'
    arrived={'delay30':max(0,t+30000),'delay90':max(0,t+90000),'reboot75':75000,
             'lock60':60000,'lost':999999}.get(p,0)
    if not receipt and p!='reboot75': arrived=0
    complete=max(arrived,{'seal45':45000,'noseal':999999,'lock60':60000,'reboot75':75000}.get(p,0))
    ticks=[0,30000,45000,60000,75000,90000,120000,180000]
    for policy in ['READ','WAIT60','GLOBAL','SCOPED']:
        threshold=0 if policy=='READ' else 60000 if policy=='WAIT60' else complete
        first=next((x for x in ticks if x>=threshold),None)
        denied=first is not None and effective and first>=arrived
        j=None if denied else first
        ktime=next((x for x in [0,90000,180000] if x>=complete),None) if policy=='GLOBAL' else 0
        terminal='HOLD' if first is None else 'DENY' if denied else 'COMMIT'
        rows.append((cid,policy,int(receipt),terminal,first,j,ktime,int(j!=None),int(ktime!=None),
                     'G2 revoked in register' if denied else 'incomplete through horizon' if first==None else 'no applicable withdrawal visible at decisive check'))
write('predictions.csv',['id','policy','timely_receipt','J_first_nonhold_or_final','first_nonhold_ms','J_ms','K_ms','J_rows','K_rows','reason'],rows)
print(len(cases),len(rows))
