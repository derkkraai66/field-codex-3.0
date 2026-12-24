#!/usr/bin/env python3
"""Check consistency of the captured Rocq evidence, without running a prover."""
from pathlib import Path
import argparse, datetime, hashlib, json, lzma, re, zipfile

HERE=Path(__file__).resolve().parent
ROOT_HASH="19eaf732c0bc296e40463830f60fd2db69d45382b6e13f23d244ef74b05c5b10"
OWN_HASH="a78886e263ca1a33a7f29f1a187f931cacaf2864777f2062f2bdcc39fd8b3af3"
# The two SHA-256 values for sorted Print Assumptions names in run_v110.sh.
GATES={'X2T':(55,'e29aa6b397ce76ec96fea0639295dee6de3252569cc6e0ae180dd66e5776252a'),
       'BURES2a':(4,'7e68761f8a994132242ecac23fd511ae57361f402182e94f85ab36b7937d240f')}
CONSTANTS=['X2T_S1_STEP_SIGN.X2T_sign','X2T_S1_STEP_GLUE.X2T_linear',
           'X2T_S1_STEP_GLUE.X2T_unstable','X2T_S1_CAPSTONE.X2T_all',
           'BURES2a_S1_STEP_FAMILY.BURES2a_family','BURES2a_S1_STEP_LIMIT.BURES2a_limit',
           'BURES2a_S1_CAPSTONE.BURES2a_all']
def require(ok,why):
    if not ok: raise ValueError(why)
def digest(b): return hashlib.sha256(b).hexdigest()
def names(items): return ''.join(k+'\n' for k in sorted(items))
def unique(items,what):
    require(len(items)==len(set(items)),what+' duplicates')
    return set(items)
def content(d,file):
    path=d/file
    if path.is_file(): return path.read_text()
    if (d/(file+'.xz')).is_file(): return lzma.decompress((d/(file+'.xz')).read_bytes()).decode()
    if file.startswith('build/'):
        with zipfile.ZipFile(d/'build.zip') as archive: return archive.read(file).decode()
    raise ValueError('missing '+file)
def checked_log(t,loaded):
    require(t.count('\nModules were successfully checked\n')==1,'success marker')
    body,context=t.split('\nModules were successfully checked\n')
    require(context.count('CONTEXT SUMMARY')==1,'context')
    require(not re.search(r'^(?:Fatal |User )?(?:Error|Anomaly):',t,re.M),'checker error')
    interned=unique(re.findall(r'^\[intern (.*?\.vo) \.\.\.$',body,re.M),'interned')
    checked=unique(re.findall(r'^Checking library: (\S+)$',body,re.M),'checked')
    mods=set(re.findall(r'^  checking module: (\S+)$',body,re.M))
    require(len(interned)==len(checked),'object count')
    require(checked==loaded,'loaded and checked differ '+str(sorted(loaded^checked)[:4]))
    require(checked<=mods,'missing module trace')
    for key in CONSTANTS:
        require(('  checking cst:'+key+'\n') in body,'missing constant '+key)
    for flag in ['Theory: Set is predicative','Theory: Rewrite rules are not allowed',
                 'Constants/Inductives relying on type-in-type: <none>',
                 'Constants/Inductives relying on unsafe (co)fixpoints: <none>',
                 'Inductives whose positivity is assumed: <none>']:
        require(context.splitlines().count('* '+flag)==1,'context '+flag)
    require(context.count('* Axioms:\n')==1,'axiom header')
    axioms=unique(context.split('* Axioms:\n')[1].split('\n* ')[0].split(),'axioms')
    require(axioms and all(re.fullmatch(r"[\w.']+",a) for a in axioms),'axiom list')
    return checked,axioms,context.strip()+'\n'
def check_gate(t,key):
    require(t.count('Axioms:\n')==1 and 'Error:' not in t,'gate '+key)
    lines=t.split('Axioms:\n')[1].splitlines()
    raw=[s.split(' :',1)[0] for s in lines if s and not s[0].isspace()]
    norm=unique([s.replace('Uint63Axioms.','Uint63.') for s in raw],key)
    require((len(norm),digest(names(norm).encode()))==GATES[key],'assumption names '+key)
    return norm
def total(d,first,last):
    a,b=[datetime.datetime.fromisoformat((d/name).read_text().strip()) for name in (first,last)]
    require(a<=b,'time order')
    return int((b-a).total_seconds())
def verify_manifest(d):
    manifest=d/'SHA256SUMS.txt'
    if not manifest.is_file(): return
    entries=[s.split('  ',1) for s in manifest.read_text().splitlines()]
    require(unique([f for h,f in entries],'manifest')==
            {p.relative_to(d).as_posix() for p in d.rglob('*') if p.is_file() and p!=manifest},
            'manifest inventory')
    for h,f in entries:
        require(digest((d/f).read_bytes())==h,'file hash '+f)
def audit(d,output=None):
    verify_manifest(d)
    get=lambda file: content(d,file)
    roots=(HERE/'roots.txt').read_text()
    require(digest(roots.encode())==ROOT_HASH,'targets')
    roots=roots.splitlines()
    require(json.loads(get('commands.json'))['checker']==['rocqchk','-Q','.','','-o',*roots],
            'checker arguments')
    require(get('exit-code.txt').strip()=='0','checker exit')
    graph=json.loads(get('dependencies.json'))
    own=set(graph)
    require(len(own)==84 and digest(names(own).encode())==OWN_HASH,'project closure')
    completed=set()
    for line in get('build.tsv').splitlines():
        utc,m,rc=line.split('\t')
        require(m not in completed and rc=='0' and set(graph[m])<=completed,'build order '+m)
        completed.add(m)
    require(completed==own,'build coverage')
    for f,suffix in [('objects.sha256','.vo'),('sources.sha256','.v')]:
        entries=get(f).splitlines()
        require(all(re.fullmatch('[a-f0-9]{64}  [A-Za-z0-9_]+'+re.escape(suffix),s) for s in entries),f)
        require(unique([Path(s[66:]).stem for s in entries],f)==own,f+' coverage')
        if (d/'work').is_dir():
            for line in entries: require(digest((d/'work'/line[66:]).read_bytes())==line[:64],line[66:])
    groups={}
    report=['Recursive replay of the twelve v1.10 additions',get('versions.txt').strip()]
    for group in ['X2T','BURES2a','both']:
        selected={m for m in roots if group=='both' or group in m}
        while True:
            new=selected.union(*(graph[m] for m in selected))
            if new==selected: break
            selected=new
        inv=get('loaded-'+group+'.log')
        require('Error:' not in inv and inv.count('Loaded library files:')==1,'inventory '+group)
        loaded=unique(re.findall(r'^  (\S+)$',inv.split('Loaded library files:')[1],re.M),group)
        require(loaded&own==selected,'static/dynamic project mismatch '+group)
        require(len(selected)=={'both':84,'X2T':78,'BURES2a':43}[group],'project size '+group)
        groups[group]=loaded
        report.append(f'{group:8} {len(selected):3} project + {len(loaded-own):3} external = {len(loaded):3} loaded')
    require(groups['both']==groups['X2T']|groups['BURES2a'],'combined inventory')
    log=get('recursive.log')
    checked,axioms,context=checked_log(log,groups['both'])
    report.extend([f'Checked exactly the {len(checked)} libraries loaded by the 12 roots, no duplicates.',
                   'The 84 project modules include 12 roots and 72 older project dependencies.',
                   'All seven named proof constants appear in the checker trace.',
                   f'Context summary has {len(axioms)} axiom names across all libraries.',
                   'No type-in-type, unsafe (co)fixpoints or assumed positivity reported.'])
    data={'project.txt':names(own),'external.txt':names(checked-own),'context.txt':context,
          'context-names.txt':names(axioms)}
    markers={'Checking library: '+m for m in roots}
    markers.update('  checking cst:'+m for m in CONSTANTS)
    markers.update({'Checking library: Interval.Tactic',
                    '  checking cst:Interval.Tactic.IntervalTactic.Private.PT2.get_threshold',
                    'Modules were successfully checked','CONTEXT SUMMARY'})
    data['selected-trace.txt']='Lines from the uncompressed recursive.log, numbered from 1\n'+''.join(
        f'{index:7d}  {line}\n' for index,line in enumerate(log.splitlines(),1) if line in markers)
    for key in GATES:
        norm=check_gate(get('build/GATE_'+key+'_S1.log'),key)
        data[key+'-names.txt']=names(norm)
        report.append(f'{key} matches {len(norm)} published assumption names after namespace normalization.')
    report.extend([f'Build time in seconds {total(d,"build-start.utc","build-end.utc")}',
                   f'Checker time in seconds {total(d,"start.utc","end.utc")}',
                   'Checker exit 0. Modules were successfully checked.',
                   'SHA-256 of uncompressed checker log '+digest((d/'recursive.log').read_bytes() if (d/'recursive.log').exists() else lzma.decompress((d/'recursive.log.xz').read_bytes())),
                   'EVIDENCE_AUDIT_PASSED (no proof checker run by this audit)'])
    data['audit.txt']='\n'.join(report)+'\n'
    if output:
        output.mkdir(exist_ok=True)
        for f,v in data.items(): (output/f).write_text(v)
    for f,v in data.items():
        if (d/f).exists(): require(get(f)==v,'stale derived file '+f)
    return data['audit.txt']
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('directory',type=Path,nargs='?',default=HERE/'evidence')
    ap.add_argument('--export',type=Path)
    args=ap.parse_args()
    print(audit(args.directory,args.export),end='')
