from pathlib import Path
import csv,json,sqlite3,sys
from contextlib import closing
policies=['READ','WAIT60','GLOBAL','SCOPED']
with open('analysis/observations.csv') as f: rows=list(csv.DictReader(f))
# One record per input history. The four results are precomputed measurements.
dataset={}
for r in rows:
    def val(k):return int(r[k]) if r[k] else None
    d=dataset.setdefault(r['id'],[r['profile'],r['kind'],val('press_ms'),val('accepted_ms'),val('ack_ms'),val('registry_ms'),[]])
    assert len(d[6])==policies.index(r['policy'])
    d[6].append([r['decision'],val('first_nonhold_ms'),val('J_ms'),val('K_ms')])
assert len(dataset)==754
with closing(sqlite3.connect('file:results/receiver.sqlite?immutable=1&mode=ro',uri=True)) as s:
    reads={}
    for c,t,n,ids,complete,wd in s.execute('select * from reads order by c,ms'):
        reads.setdefault(c,[]).append([t,n,json.loads(ids),complete,wd])
    for c in dataset:dataset[c].append(reads[c])
with open('repair/check.csv') as f: extra=list(csv.DictReader(f))
assert len(extra)==24
template=Path('reader.template').read_text()
Path('OW-LM-01-v0.1.html').write_text(template.replace('%%CASES%%',json.dumps(dataset,separators=(',',':'))).replace('%%REPAIR%%',json.dumps(extra,separators=(',',':'))),encoding='utf8')
