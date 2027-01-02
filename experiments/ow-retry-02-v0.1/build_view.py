"""Generate a network-free paired reader from the saved simulation, without rerunning it."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def build(data):
    cases={}
    for s in data:
        r=s['reads']
        d={k:s[k] for k in ('scene','mode','labels','rev','control')}
        for name in ('answers','wire','inbox','history','decisions'):
            d[name]=[x for x in r[name] if x['job']=='J']
        d['a']=s['actual']
        cases[s['id']]=d
    data=json.dumps(cases,separators=(',',':'),ensure_ascii=False).replace('<',r'\u003c')
    template=(ROOT/'view.html').read_text(encoding='utf-8')
    assert template.count('__DATA__')==1
    return template.replace('__DATA__',data).encode('utf-8')
if __name__=='__main__':
    data=json.loads((ROOT/'data/runs.json').read_bytes())
    (ROOT/'OW-RETRY-02-Kijkproef-v0.1.html').write_bytes(build(data))
