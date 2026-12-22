from audit import *
def checkall(seed):
 tr=json.load(gzip.open('data/%d.json.gz'%seed));w=decode(tr['w']);b0=decode(tr['initial']);b=decode(tr['history'][-1][0])
 common=set(range(441))-w-b0-b
 def sizes(occ):
    free=set(range(441))-occ
    groups={}
    while free:
        p=free.pop();q=[p]
        for j in q:
            for k in nei[j]:
                if k in free:free.remove(k);q.append(k)
        shared=common.intersection(q)
        for j in shared:groups[j]=len(shared)-1
    return groups
 n=sizes(w|b0);z=sizes(w|b)
 changes=[z[j]-n[j] for j in common]
 return [seed,len(common),sum(n.values())//2,sum(z.values())//2,sum(changes)//2,sum(x>0 for x in changes),sum(x<0 for x in changes),z[10]-n[10]]
if __name__=='__main__':
 result=[checkall(s) for s in range(20000,20512)]
 with open('perspective.csv','w') as f:
    q=csv.writer(f);q.writerow('seed common pairs_N pairs_D change better worse door_change'.split());q.writerows(result)
 for k in ('H1','net','all'):
    sel=[x for r,x in zip(csv.DictReader(open('results.csv')),result) if k=='all' or int(r[k])>0]
    print(k,len(sel),sum(x[4]>0 for x in sel),sum(x[4]==0 for x in sel),sum(x[4]<0 for x in sel),sum(x[5]>0 and x[6]>0 for x in sel))
 print('20077',result[77])
