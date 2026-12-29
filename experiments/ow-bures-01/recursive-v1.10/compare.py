#!/usr/bin/env python3
"""Compare the names in two recorded Rocq checks, using the original v1.10 archive."""
from pathlib import Path
import argparse,hashlib,lzma,re,zipfile
ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('archive',type=Path)
ap.add_argument('directory',type=Path,nargs='?',default=Path(__file__).with_name('evidence'))
a=ap.parse_args()
def sha(b): return hashlib.sha256(b).hexdigest()
if sha(a.archive.read_bytes())!='c6db6977c479983b9735ae12a12d01867ddfa972da2c60a19fd149a030fbefbd':
    raise SystemExit('wrong upstream archive')
with zipfile.ZipFile(a.archive) as z:
    root='Dimension_Threshold_Proof_v1.10_CANDIDATE_r3c/'
    base=root+'recursive_check/rocq92_v19/'
    old={k:set(z.read(base+f).decode().splitlines()) for k,f in [
        ('external','rec_other_libraries.txt'),('context','rec_axioms_raw.txt')]}
    pins=(a.directory/'sources.sha256').read_text().splitlines()
    if len(pins)!=84: raise SystemExit('unexpected source count')
    for item in pins:
        h,f=item.split('  ')
        if sha(z.read(root+'coq_v110/'+f))!=h: raise SystemExit('source mismatch '+f)
    print('All 84 source hashes match the v1.10 release.')
d=a.directory
t=(d/'recursive.log').read_text() if (d/'recursive.log').exists() else lzma.decompress((d/'recursive.log.xz').read_bytes()).decode()
project={s[66:-2] for s in pins}
new={'external':set(re.findall(r'^Checking library: (\S+)$',t,re.M))-project,
     'context':set(t.split('* Axioms:\n')[1].split('\n* ')[0].split())}
for k in ['external','context']:
    print(k,'names | v1.9 full',len(old[k]),'| v1.10 twelve roots',len(new[k]))
    print('Added',sorted(new[k]-old[k]))
    print('Absent',sorted(old[k]-new[k]))
print('The comparison covers names only. Package versions and the selected project roots differ.')
