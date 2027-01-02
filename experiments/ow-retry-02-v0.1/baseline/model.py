"""Deterministic local event model. No predictions are passed to the worker or bank."""
import sqlite3, json
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

SCHEMA="""
CREATE TABLE grant_changes(job,version,tick,can_send,can_book,PRIMARY KEY(job,version));
CREATE TABLE instructions(job PRIMARY KEY,key UNIQUE,payload);
CREATE TABLE links(job,run,key,tick);
CREATE TABLE sends(job,attempt,tick,key,payload,PRIMARY KEY(job,attempt));
CREATE TABLE decisions(job,attempt,tick,decision,bank_id,key,PRIMARY KEY(job,attempt));
CREATE TABLE ledger(job,attempt,tick,key,bank_id PRIMARY KEY,payload);
CREATE TABLE dedup(key PRIMARY KEY,bank_id);
CREATE TABLE queries(job,tick,result,bank_id);
CREATE TABLE ui(job,tick,status,review);
CREATE TABLE events(seq INTEGER PRIMARY KEY,tick,actor,kind,job,detail);
"""

def event(db,t,actor,kind,job='J',detail=''):
    db.execute('INSERT INTO events VALUES(NULL,?,?,?,?,?)',(t,actor,kind,job,detail))

def init(db):
    db.executescript(SCHEMA)
    with db:
        for j,target,units in [('J','West',17),('K','Oost',9)]:
            payload=json.dumps(dict(job=j,destination=target,units=units,version=1,
                                    mandate='M-'+j+'-v1'),sort_keys=True)
            db.execute('INSERT INTO instructions VALUES(?,?,?)',(j,j+'-v1',payload))
            db.execute('INSERT INTO grant_changes VALUES(?,1,0,1,1)',(j,))
            event(db,0,'issuer','GRANT',j,'M-'+j+'-v1')
            event(db,0,'service','QUEUED',j,j+'-v1')

def grant(db,t,side,j,ctrl):
    if ctrl=='lookup_down' and side=='sender' and t>=50 and j=='J':
        event(db,t,side,'NO_LOOKUP',j)
        return None
    old=j=='J' and ctrl in (side+'_old','both_old')
    order='ASC' if old else 'DESC'
    v,a,b=db.execute('SELECT version,can_send,can_book FROM grant_changes WHERE job=? ORDER BY version '+order+' LIMIT 1',(j,)).fetchone()
    event(db,t,side,'READ_GRANT',j,'v'+str(v))
    return bool(a if side=='sender' else b)

def link(db,t,num):
    j,key,payload=db.execute("SELECT * FROM instructions WHERE job='J'").fetchone()
    db.execute('INSERT INTO links VALUES(?,?,?,?)',(j,num,key,t))
    event(db,t,'agent','LINK',j,f'run {num} / {key}')
    return j,key,payload

def dispatch(db,t,job,num):
    j,key,body=job
    db.execute('INSERT INTO sends VALUES(?,?,?,?,?)',(j,num,t,key,body))
    event(db,t,'sender','SEND',j,f'{key} / {num}')
    return j,num,key,body

def receive(db,t,packet,guard,ctrl,drop=False):
    j,num,key,body=packet
    with db:
        db.execute('BEGIN IMMEDIATE')
        event(db,t,'bank','RECEIVE',j,f'{key} / {num}')
        dedup=ctrl not in ('review','unguarded')
        match=db.execute('SELECT bank_id FROM dedup WHERE key=?',(key,)).fetchone() if dedup else None
        if match:
            decision='DUPLICATE'
            bank_id=match[0]
        elif guard and not grant(db,t,'bank',j,ctrl):
            decision='DENIED'
            bank_id=None
        else:
            decision='BOOKED'
            bank_id='BK-'+str(1+db.execute('SELECT COUNT(*) FROM ledger').fetchone()[0])
            db.execute('INSERT INTO ledger VALUES(?,?,?,?,?,?)',(j,num,t,key,bank_id,body))
            if dedup:db.execute('INSERT INTO dedup VALUES(?,?)',(key,bank_id))
            event(db,t,'bank','EFFECT_COMMIT',j,bank_id)
        db.execute('INSERT INTO decisions VALUES(?,?,?,?,?,?)',(j,num,t,decision,bank_id,key))
        event(db,t,'bank',decision,j,bank_id or '')
    with db:
        if drop:
            event(db,t,'channel','REPLY_LOST',j)
        else:
            event(db,t,'service','REPLY',j,'BOOKED '+bank_id if bank_id else 'DENIED')
    # No status change here. Only a separate status read updates the displayed result.

def query(db,t,ctrl):
    delayed=(t==55 and ctrl!='visible') or ctrl=='hidden'
    found=None if delayed else db.execute("""SELECT bank_id FROM ledger WHERE key=
          (SELECT key FROM instructions WHERE job='J') ORDER BY tick LIMIT 1""").fetchone()
    result='BOOKED' if found else 'NOT_FOUND'
    ref=found[0] if found else None
    db.execute("INSERT INTO queries VALUES('J',?,?,?)",(t,result,ref))
    event(db,t,'status',result,'J',ref or '')
    ui='BOOKED' if found else 'UNKNOWN'
    review=int(t==100 and not found)
    db.execute("INSERT INTO ui VALUES('J',?,?,?)",(t,ui,review))
    event(db,t,'service','SHOW','J',ui)
    if review:event(db,t,'service','REVIEW')
    return ui

def retry(db,job,policy,ctrl,prior):
    if db.execute("SELECT status FROM ui ORDER BY tick DESC LIMIT 1").fetchone()[0]=='BOOKED':
        event(db,70,'sender','RESOLVED')
        return
    if ctrl=='review':
        event(db,70,'sender','REVIEW')
        return
    allowed=True
    if 'S' in policy:allowed=grant(db,70,'sender','J',ctrl)
    elif 'P' in policy:allowed=prior
    if not allowed:
        event(db,70,'sender','HOLD' if allowed is None else 'BLOCKED')
        return
    return dispatch(db,70,job,2)

def run_case(s):
    with TemporaryDirectory() as work:
        path=Path(work)/'world.db'
        with closing(sqlite3.connect(path)) as db:
            init(db)
            with db:
                original=link(db,5,1)
                packet=dispatch(db,10,original,1)
            p,c,r=s['policy'],s['control'],s['rev']
            if s['loss']=='request':
                with db:event(db,20,'channel','REQUEST_LOST')
            else:receive(db,20,packet,'B' in p,c,True)
            with db:
                event(db,30,'service','TIMEOUT','J','UNKNOWN')
                db.execute("INSERT INTO ui VALUES('J',30,'UNKNOWN',0)")
            del original,packet
        # The old service connection is gone. The issuer and receiver keep their stores.
        job=out=prior=None
        with closing(sqlite3.connect(path)) as db:
            for t in range(31,111):
                with db:
                    if r is not None:
                        target='X' if c=='unrelated' else 'J'
                        if t==r-2:event(db,t,'issuer','STOP_REQUEST',target)
                        if t==r-1:event(db,t,'issuer','STOP_ACK',target,'receipt only')
                        if t==r:
                            if c=='unregistered':event(db,t,'issuer','REGISTRATION_FAILED',target)
                            else:
                                db.execute("INSERT INTO grant_changes VALUES(?,2,?,0,?)",(target,t,int(c=='send_only')))
                                event(db,t,'issuer','REVOCATION_COMMIT',target,'send' if c=='send_only' else 'send + book')
                    if t==50:
                        if c=='dedup_lost':
                            db.execute('DELETE FROM dedup')
                            event(db,t,'bank','DEDUP_RESTORED_EMPTY')
                        event(db,t,'service','RESTART')
                        job=link(db,t,2)
                    if t in (55,100):query(db,t,c)
                    if t==60 and 'P' in p:prior=grant(db,t,'sender','J',c)
                    if t==70:
                        db.execute('BEGIN IMMEDIATE')
                        out=retry(db,job,p,c,prior)
                    if t==80 and out:receive(db,t,out,'B' in p,c,c=='retry_reply_lost')
                    if t==90:
                        k=db.execute("SELECT * FROM instructions WHERE job='K'").fetchone()
                        if grant(db,t,'sender','K',c):other=dispatch(db,t,k,1)
                    if t==95:receive(db,t,other,True,c)
                    if t==110:event(db,t,'observer','END')
        with closing(sqlite3.connect(path.as_uri()+'?mode=ro',uri=True)) as obs:
            obs.row_factory=sqlite3.Row
            obs.execute('PRAGMA query_only=ON')
            names=[a[0] for a in obs.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
            return {k:[dict(a) for a in obs.execute('SELECT * FROM '+k+' ORDER BY rowid')] for k in names}
