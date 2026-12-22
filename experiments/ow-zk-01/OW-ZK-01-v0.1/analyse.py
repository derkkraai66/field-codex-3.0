"""Exploratory paired counts after the protocol checks. Joins model traces to the SQLite effect ledger."""
from pathlib import Path
import collections, csv, hashlib, json, sqlite3, sys


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def diff(x,y):
    return ('earlier' if x<y else 'same' if x==y else 'later')


def analyse(folder):
    meta = json.loads((folder/'manifest.json').read_text())
    for file,field in [(folder.parent/'run.py','runner'), (folder/'worlds.jsonl','trace'),
                       (folder/'receiver.sqlite','receiver'),(folder.parent/'protocol.md','protocol')]:
        if digest(file)!=meta[field+'_sha256']:
            raise ValueError(f'file digest differs for {file}')
    db = sqlite3.connect((folder/'receiver.sqlite').resolve().as_uri()+'?mode=ro', uri=True)
    stats = collections.Counter()
    output = []
    for line in (folder/'worlds.jsonl').read_text().splitlines():
        item=json.loads(line)
        i=item['id']
        paired={}
        for kind,g in item['clocks'].items():
            sync=kind=='sync'
            p=[5]*30 if sync else item['p']
            phase=[0]*30 if sync else item['phase']
            def display(j,t):
                return (t-phase[j])//p[j]+item['offset'][j]
            c=[g['C'+str(k)] for k in range(3)]
            d=g['D'][15]
            w=min(v[0][1] for v in c)
            s=min(v[0][2] for v in c)
            local=min(v[15][2] for v in c)
            h=g['H'][15][2]
            unvisited=[j for j,(_,wire,_) in enumerate(g['D']) if wire>s]
            for slack in (0,2,4,8):
                rows=db.execute('''SELECT d.arm,d.decision,e.t,e.value FROM decisions d
                 LEFT JOIN effects e USING(world,clock,slack,arm)
                 WHERE d.world=? and d.clock=? and d.slack=?''',(i,kind,slack))
                result={a:(b,t,v) for a,b,t,v in rows}
                e=result['observe'][1]
                cond=diff(s,e)
                sh=result['source'][0]=='HOLD'
                lh=result['local'][0]=='HOLD'
                entry=dict(id=i,clock=kind,wait=slack,D_wire=d[1],D_read=d[2],W=w,S=s,L=local,
                           H=h,E=e,order=cond,source_hold=int(sh),local_hold=int(lh),
                           unvisited_at_S=len(unvisited),source_display=display(0,s),
                           effect_display=display(15,e),state_26=result['observe'][2],
                           source_26=result['source'][2],local_26=result['local'][2],
                           valid_25=result['valid'][2])
                output.append(entry)
                if slack!=4:
                    continue
                paired[kind]=(s,e)
                if sync:
                    continue
                for flag,hit in {
                        'inbox_before':w<e,'inbox_early_not_processed_early':w<e<=s,
                        'source_before':s<e,'source_tie':s==e,'source_after':s>e,
                        'source_before_but_effect':s<e and result['source'][2]==26,
                        'source_before_H_tied':s<e==h,'source_before_H_late':s<e<h,
                        'source_holds':sh,'local_holds':lh,'local_only':lh and not sh,
                        'source_only':sh and not lh,'local_held_source_after':lh and e<s,
                        'local_held_source_same':lh and e==s,
                        'S_before_D_wire':s<d[1], 'S_before_D_wire_but_effect':s<d[1] and not sh,
                        'S_before_other_agent_wire':bool(unvisited),
                        'order_reversed_on_displays':(s-e)*(display(0,s)-display(15,e))<0,
                        'H_same':h==e,'L_same':local==e}.items():
                    stats[flag]+=int(hit)
        sm,em=paired['mixed']
        ss,es=paired['sync']
        stats['strict_flip']+=int((sm-em)*(ss-es)<0)
        stats['mixed_before_sync_after']+=int(sm<em and ss>es)
        stats['mixed_after_sync_before']+=int(sm>em and ss<es)
    db.close()
    return output,dict(stats)


if __name__=='__main__':
    rows,summary=analyse(Path(sys.argv[1]).resolve())
    if len(sys.argv)>2:
        with Path(sys.argv[2]).open('x',encoding='utf-8',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)
    print(json.dumps(summary,indent=2))
