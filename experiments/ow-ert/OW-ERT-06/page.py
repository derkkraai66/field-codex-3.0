from audit import *
from pathlib import Path
out={}
for r,p in zip(csv.DictReader(open('results.csv')),csv.DictReader(open('perspective.csv'))):
 s=int(r['seed']);d=json.load(gzip.open('data/%d.json.gz'%s))
 out[s]=[d['w'],d['initial'],d['history'][-1][:2],d['strict'],[int(r[k]) for k in ['N','F','D','G','L','U','strict']],[int(p[k]) for k in ['better','worse','change']]]
Path('OW-ERT-06.html').write_text(Path('template.html').read_text().replace('DATAHERE',json.dumps(out,separators=(',',':'))))
