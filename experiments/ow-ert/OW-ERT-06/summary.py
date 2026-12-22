import csv,statistics
r=[{k:int(v) for k,v in x.items()} for x in csv.DictReader(open('results.csv'))]
for k in r[0]:
 a=[x[k] for x in r]
 print(k,'pos zero neg sum mean median min max',sum(v>0 for v in a),a.count(0),sum(v<0 for v in a),sum(a),round(statistics.mean(a),3),statistics.median(a),min(a),max(a))
for case in [lambda x:x['H1'] and x['H2'],lambda x:x['H1'],lambda x:x['H2'],lambda x:x['continuousStrict'],lambda x:x['H1'] and x['H2'] and x['continuousStrict'],lambda x:x['H1'] and x['balance60']>0]:
 s=[x for x in r if case(x)]
 print(len(s),s[0] if s else '-')
