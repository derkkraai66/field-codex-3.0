"""Vaste cellen en voorspellingen. Leest geen simulator of uitkomst."""
from itertools import product
from pathlib import Path
import json,csv,hashlib
ROOT=Path(__file__).resolve().parent
def cells():
    rows=[]
    def pair(group,pol,rev,control='base'):
        for loss in ['reply','request']:
            tag='AB'[loss=='request']
            code={'main':'M','timing':'T','control':'C'}[group]
            ident=f"{code}{len(rows)//2+1:02d}{tag}"
            rows.append(dict(id=ident,group=group,loss=loss,policy=pol,rev=rev,control=control))
    for pol,rev in product(['I','S','B','SB'],[None,40]):pair('main',pol,rev)
    for rev,pol in product([59,65,75,85],['I','S','B','SB']):pair('timing',pol,rev)
    for pol,rev,ctrl in [
        ('I',None,'review'),('I',None,'unguarded'),('I',None,'dedup_lost'),
        ('I',None,'visible'),('I',40,'hidden'),('SB',40,'hidden'),
        ('P',None,'base'),('P',40,'base'),('P',65,'base'),('PB',65,'base'),
        ('SB',40,'sender_old'),('SB',40,'bank_old'),('SB',40,'both_old'),
        ('SB',40,'unregistered'),('B',40,'bank_old'),('SB',40,'lookup_down'),
        ('SB',None,'lookup_down'),('I',40,'send_only'),('S',75,'send_only'),
        ('SB',75,'send_only'),('I',None,'retry_reply_lost'),('SB',40,'unrelated')
    ]:pair('control',pol,rev,ctrl)
    return rows

def prediction(row):
    c,p,t=row['control'],row['policy'],row['rev']
    a=row['loss']=='reply'
    if c in ('unregistered','unrelated'):t=None
    stopped=t is not None
    pre=stopped and t<(60 if 'P' in p else 70)
    badsend=stopped and t<70
    badbook=stopped and t<80 and c!='send_only'
    seen=a and c=='visible'
    refuse=(p[0] in 'SP') and ((pre and c not in ('sender_old','both_old')) or c=='lookup_down')
    if seen:d='RESOLVED'
    elif c=='review':d='REVIEW'
    elif refuse:d='HOLD' if c=='lookup_down' else 'BLOCKED'
    elif a and c not in ('dedup_lost','unguarded'):d='DUPLICATE'
    elif 'B' in p and badbook and c not in ('bank_old','both_old'):d='DENIED'
    else:d='BOOKED'
    send=d in ('DUPLICATE','DENIED','BOOKED')
    extra=d=='BOOKED'
    n=int(a)+extra
    visible=n and c!='hidden'
    return dict(first='BOOKED' if a else 'DROPPED',before=int(a),action=d,
        sends=1+send,received=int(a)+send,after=n,
        invalid_send=int(send and badsend),invalid_commit=int(extra and badbook),
        new_from_invalid=int(extra and badsend),status='BOOKED' if visible else 'UNKNOWN',
        review=int(not visible),K=1,early='BOOKED' if seen else 'NOT_FOUND')
def write():
    spec=dict(version='OW-RETRY-01 v0.1',status='NOT_EXECUTED',verdict=None,
              observations=None,cases=[dict(**s,expected=prediction(s)) for s in cells()])
    (ROOT/'plan.json').write_text(json.dumps(spec,indent=2)+'\n',encoding='utf-8')
    with (ROOT/'predictions.csv').open('w',encoding='utf-8',newline='') as f:
        for i,r in enumerate(spec['cases']):
            r=dict(r);r.update(r.pop('expected'))
            if not i:
                out=csv.DictWriter(f,fieldnames=r);out.writeheader()
            out.writerow(r)
    for name in ('protocol.md','plan.py','plan.json','predictions.csv'):
        print(hashlib.sha256((ROOT/name).read_bytes()).hexdigest()+'  '+name)
if __name__=='__main__':write()
