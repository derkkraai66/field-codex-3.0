#!/usr/bin/env python3
"""Read the library inventory independently from the new compiled modules."""
from pathlib import Path
import argparse, os, subprocess as sp
ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('out',type=Path)
d=ap.parse_args().out.resolve()
for k in ('ROCQPATH','COQPATH'): os.environ.pop(k,None)
os.environ['LC_ALL']='C'
names=Path(__file__).with_name('roots.txt').read_text().splitlines()
if not (d/'build-end.utc').is_file(): raise SystemExit('Build incomplete')
for key,group in [('both',names),('X2T',[n for n in names if 'X2T' in n]),
                  ('BURES2a',[n for n in names if 'BURES2a' in n])]:
    query='Require '+' '.join(group)+'.\nPrint Libraries.\n'
    cmd=['rocq','repl','-quiet','-q','-Q','.','']
    text=sp.check_output(cmd,input=query,cwd=d/'work',stderr=sp.STDOUT,text=True)
    if 'Error:' in text or text.count('Loaded library files:')!=1:
        raise SystemExit('Could not read libraries for '+key+'\n'+text[:500])
    (d/('loaded-'+key+'.log')).write_text(text)
    print(key,'loaded',len([s for s in text.splitlines() if s.startswith('  ')]))
