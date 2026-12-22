import csv,statistics as st
d={(int(r['seed']),r['mode'],int(r['shock']),int(r['window'])):r for r in csv.DictReader(open('results.csv'))}
for k in ('share','participation','total'):
    z=[]
    for s in range(100,160):
        def gap(m,w):return float(d[s,m,1,w][k])-float(d[s,m,0,w][k])
        assert d[s,'G',0,0][k]==d[s,'F',0,0][k]
        z.append(gap('F',3)-gap('G',3))
    print(k,'F minus G, gepaard verschil van verschillen',st.mean(z),sum(x>0 for x in z))
