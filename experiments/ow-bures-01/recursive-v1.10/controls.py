#!/usr/bin/env python3
"""Exercise the audit on altered copies of the traces in memory."""
import argparse,runpy
from pathlib import Path
here=Path(__file__).resolve().parent
ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('directory',type=Path,nargs='?',default=here/'evidence')
d=ap.parse_args().directory
a=runpy.run_path(str(here/'audit.py'))
get=lambda f:a['content'](d,f)
a['audit'](d)
print('Unmodified evidence passed.')
log=get('recursive.log')
loaded=set(get('loaded-both.log').split('Loaded library files:')[1].split('\n\n')[0].split())
a['checked_log'](log,loaded)
def reject(label,fn,*args):
    try: fn(*args)
    except ValueError as ex: print('Rejected '+label+' ('+str(ex)+')')
    else: raise SystemExit('Failed control: '+label)
def alter(label,find,replacement):
    if find not in log: raise SystemExit('Unmatched control '+label)
    reject(label,a['checked_log'],log.replace(find,replacement,1),loaded)
alter('missing PRINT target','Checking library: X2T_PRINT\n','')
alter('missing external library','Checking library: Interval.Tactic\n','')
alter('equal-size library substitution','Checking library: X2T_TARGET\n','Checking library: WrongTarget\n')
alter('duplicate library','Checking library: GATE_BURES2a_S1\n','Checking library: X2T_TARGET\n')
alter('missing sign proof trace','  checking cst:X2T_S1_STEP_SIGN.X2T_sign\n','')
alter('missing success marker','Modules were successfully checked','incomplete')
alter('changed context flag','positivity is assumed: <none>','positivity is assumed: unexpected')
for k in a['GATES']:
    text=get('build/GATE_'+k+'_S1.log')
    reject('extra '+k+' assumption',a['check_gate'],text+'Unexpected : Prop\n',k)
print('ALL_9_NEGATIVE_CONTROLS_PASSED')
