from check import *
pull={(int(r['seed']),int(r['n'])):r['maphex'] for r in csv.DictReader(open('pull.csv'))}
D={}
for seed in range(300,380):
    s,t=json.load(gzip.open('runs/%s.json.gz'%seed))
    D[seed]={0:[format(sum(1<<j for j in s),'0144x')]*4}
    for n in (30,60,61,70,100,109,110,150,200):
        D[seed][n]=[t[m][n-1][2] for m in 'PBM']+[pull[seed,n]]
Path('OW-ERT-03.html').write_text(Path('template.html').read_text().replace('DATAHERE',json.dumps(D,separators=(',',':'))))
