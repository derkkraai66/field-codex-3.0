"""Recompute the live race directly from messages, process identities, intervals and SQLite."""
from collections import Counter
import json
import hashlib
from pathlib import Path
import random
import sqlite3
import sys

CASES = dict(early=(3,100,0,False,26),late=(100,5,0,False,26),
             protected=(3,100,0,True,26),slow_forward=(3,60,100,True,26),
             valid=(3,100,0,True,25))
OFFSETS = dict(source=9000, reviewer=-2300, relay=3000, receiver=-6000)
ROLES = dict(source=['order','ask','return','forward'], reviewer=['review','answer'],
             relay=['relay_in','relay_out'],receiver=['receive_order','receive_update','decision'])


def require(ok, label):
    if not ok:
        raise ValueError(label)


def verify(folder):
    meta = json.loads((folder/'manifest.json').read_text())
    for file,key in [('measure.py','runner'),('protocol.md','protocol')]:
        require(hashlib.sha256((Path(__file__).parent/file).read_bytes()).hexdigest()==
                meta[key+'_sha256'], file)
    require(json.loads((folder/'complete.json').read_text())['trials']==50,'completion')
    require(meta['offset_ms']==OFFSETS and meta['poll_ms']==
            dict(source=2,reviewer=3,relay=5,receiver=7),'clocks')
    require(set(meta['actors'])==set(ROLES) and
            len(set(meta['actors'].values())|{meta['observer']})==5,'processes')
    rng=random.Random(1738)
    expected=[name for _ in range(10) for name in rng.sample(list(CASES),5)]
    require(meta['schedule']==expected and
            {k:tuple(v) for k,v in meta['design'].items()}==CASES,'schedule')
    db=sqlite3.connect((folder/'effects.sqlite').resolve().as_uri()+'?mode=ro',uri=True)
    require(db.execute('pragma integrity_check').fetchall()==[('ok',)],'database integrity')
    rows=db.execute('select job,value from effects order by job').fetchall()
    db.close()
    records=[json.loads(line) for line in (folder/'events.jsonl').read_text().splitlines()]
    require(len(records)==50,'denominator')
    seen=[]
    stats={name:Counter() for name in CASES}
    last=0
    print('job   order_of_return   conservative_margin_ms   receiver_decision   effect')
    for i,(name,record) in enumerate(zip(expected,records),1):
        job=f'{i:02}-{name}'
        check_ms,wait,extra,guard,value=CASES[name]
        require(record['job']==job and record['design']==name,job)
        ev={e['action']:e for e in record['events']}
        witness=record['witness']
        require(len(ev)==len(record['events']) and
                last<witness['lo_ns']<=witness['hi_ns'],job)
        required={a:role for role,actions in ROLES.items() for a in actions}
        if 'commit' in ev:
            required['commit']='receiver'
        require(set(ev)==set(required),job+' event set')
        for action,role in required.items():
            e=ev[action]
            require(e['actor']==role and e['pid']==meta['actors'][role] and
                    last<e['lo_ns']<=e['hi_ns']<witness['lo_ns'] and
                    e['display_ms']==e['hi_ns']//1000000+OFFSETS[role],job+' '+action)
        last=witness['hi_ns']
        for left,right in [('order','ask'),('ask','return'),('review','answer'),
                           ('relay_in','relay_out'),('return','forward'),('receive_order','decision')]:
            require(ev[left]['hi_ns']<=ev[right]['lo_ns'],job+' in-process order')
        for left,right in [('order','receive_order'),('ask','review'),('answer','relay_in'),
                           ('relay_out','return'),('forward','receive_update')]:
            require(ev[left]['value']==ev[right]['value'] and
                    ev[left]['lo_ns']<=ev[right]['hi_ns'],job+' message link')
        require(ev['order']['value']==[job,17,8,value,wait,guard] and
                ev['ask']['value']==[job,17,8,value,check_ms],job+' input')
        for action in ('answer','relay_in','relay_out','return','forward','receive_update'):
            require(ev[action]['value']==[job,17+8,value!=17+8],job+' answer')
        for left,right,gap in [('review','answer',check_ms),('return','forward',extra),
                               ('receive_order','decision',wait)]:
            require(ev[right]['lo_ns']-ev[left]['hi_ns']>=gap*1000000,job+' delay')
        arrived=ev['receive_update']['hi_ns']<=ev['decision']['lo_ns']
        should_hold=guard and value!=25 and arrived
        require(ev['decision']['value']==('HOLD' if should_hold else 'ALLOW') and
                ('commit' not in ev)==should_hold,job+' policy')
        require(witness['rows']==([] if should_hold else [[value]]),job+' readback')
        margin='-'
        if should_hold:
            verdict='PREVENTED'
        else:
            c,r=ev['commit'],ev['return']
            require(c['value']==value and c['lo_ns']>=ev['decision']['hi_ns'],job+' commit')
            seen.append((job,value))
            if value==25:
                verdict='NO_CORRECTION'
            elif r['hi_ns']<c['lo_ns']:
                verdict='BEFORE'
                margin=(c['lo_ns']-r['hi_ns'])//1000/1000
                stats[name]['reversed_display']+=int(r['display_ms']>c['display_ms'])
            elif c['hi_ns']<r['lo_ns']:
                verdict='AFTER'
                margin=(r['lo_ns']-c['hi_ns'])//1000/1000
            else:
                verdict='UNKNOWN'
        stats[name][verdict]+=1
        stats[name]['update_before_decision']+=int(arrived)
        print(job,verdict,margin,ev['decision']['value'],witness['rows'])
    require(rows==seen,'final effect ledger')
    print('Trials',len(records),'effects',len(rows))
    for name in CASES:
        print(name,dict(stats[name]))


if __name__=='__main__':
    verify(Path(sys.argv[1]))
