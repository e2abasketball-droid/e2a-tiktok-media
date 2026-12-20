#!/usr/bin/env python3
"""E2A INNOVATION LAB - how many qc2 ACCEL errors a pure re-timing (same path, same start/arrival) clears (in memory only,
no file written). The rest need a choreography change: an earlier start, a later arrival, a shorter or wider path.

  python3 -I tools/lab/motion/retime_probe.py      # catalogue + playfix v2, markdown rows
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import feasible as F, lint_play as LP
ids=LP.catalog_ids()
tot0=tot1=0
for pid in ids:
    P=json.load(open(LP.resolve(pid))); r0=LP.lint_dict(P)
    e0=sum(f['check']=='ACCEL(qc2)' for f in r0['findings'])
    if not e0: continue
    done=set(); notes=[]
    for f in r0['findings']:
        if f['check']!='ACCEL(qc2)' or not f['run']: continue
        k=(f['player'],tuple(f['run']))
        if k in done: continue
        done.add(k)
        ok=False
        for L in (F.LIMITS,F.QC_SAFE):
            new,pl=F.retime_run(P['tracks'][f['player']],sum(f['run'])/2,L=L,who=f['player'])
            if pl.feasible: P['tracks'][f['player']]=new; ok=True; break
        if not ok: notes.append(f"{f['player']}@{f['run'][0]:.2f} needs {pl.lead_needed:.2f}s")
    r1=LP.lint_dict(P); e1=sum(f['check']=='ACCEL(qc2)' for f in r1['findings'])
    tot0+=e0; tot1+=e1
    print(f'| {pid} | {e0} | {e1} | {"; ".join(notes) or "-"} |')
print('total',tot0,'->',tot1)
