#!/usr/bin/env python3
"""E2A Learn RULES GATE (MASTER PROMPT v2, 28 Dec 2026). PHASE 5 of the mandatory pipeline (§23).

Runs every automatic rule of the MASTER PROMPT on an episode (props.json + its plays + optional audio file), applies the
documented scene exceptions (rules_context.json), classifies by severity (§24) and writes a report with master
timestamps. Detects only: it never edits a play, a props file or a master.

    python3 tools/learn_rules/gate.py episode template/learn/episodes/E2AL-061 [--audio] [--loudness] [--out DIR]
    python3 tools/learn_rules/gate.py plays template/tactical/plays/x.json [...] [--context rules_context.json]
    python3 tools/learn_rules/gate.py checklist          # the PHASE 6 manual review list

Verdicts (never "MASTER APPROVED": only the owner approves a master):
    BLOCKED                          unresolved CRITICAL or MAJOR findings seen in the video  -> exit code 2
    AUTO-PASS · PENDING HUMAN REVIEW automatic rules clean; the PHASE 6 checklist is still mandatory -> exit code 0
Heuristic findings can be false: fix them, or document a specific exception with its reason (never lower a threshold).
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from learn_rules.model import Episode, Play, load  # noqa: E402
from learn_rules.rules import RULES, MANUAL_CHECKLIST, SEVERITY_ORDER, Finding  # noqa: E402
from learn_rules.context import Context  # noqa: E402
from learn_rules.checks_play import run_play  # noqa: E402
from learn_rules.checks_episode import run_episode  # noqa: E402

VERSION = 'E2A Learn MASTER PROMPT v2.0 rules gate (2026-12-28)'
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))


def master_time(ep, key, f):
    """earliest master time at which a shot of play `key` shows the finding's play time; None = never on screen"""
    if f.t0 is None:
        return None
    best = None
    for s in ep.shots:
        if s.get('play') != key:
            continue
        for t in (f.t0, (f.t0 + (f.t1 or f.t0)) / 2, f.t1 or f.t0):
            m = ep.play_to_master(s, t)
            if m is not None:
                best = m if best is None else min(best, m)
                break
    return best


def gate_episode(ep_dir, props_path=None, public=None, audio=False, loudness=False):
    props_path = props_path or find_props(ep_dir)
    ep = Episode(load(props_path), name=os.path.basename(os.path.normpath(ep_dir)))
    ctx_path = os.path.join(ep_dir, 'rules_context.json')
    ctx = Context(load(ctx_path) if os.path.exists(ctx_path) else {})
    findings = list(ctx.problems)
    used = {s.get('play') for s in ep.shots}
    for key, play in ep.plays.items():
        if key not in used:
            continue
        shot_ids = [s.get('id') for s in ep.shots if s.get('play') == key]
        fs = run_play(play, ctx.flags_for(key, play.id, *shot_ids))
        for f in fs:
            f.where = '%s (%s)' % (key, play.id) if key != play.id else key
            f.master = master_time(ep, key, f)
        ctx.apply(fs, key, play.id, *shot_ids)
        findings += fs
    efs = run_episode(ep, public or os.path.join(REPO, 'template', 'public'), audio, loudness)
    for f in efs:
        sh = ep.shot_at(f.master) if f.master is not None else None
        ctx.apply([f], sh.get('id') if sh else None, sh.get('play') if sh else None, f.where)
    findings += efs
    findings += legacy_qa(ep, ctx)
    return ep, ctx, findings, os.path.exists(ctx_path)


def find_props(ep_dir):
    """props.json, or the episode's single <id>.props.json (older Learn folders, e.g. E2AL-001/e2al001.props.json)"""
    p = os.path.join(ep_dir, 'props.json')
    if os.path.exists(p):
        return p
    alt = sorted(f for f in os.listdir(ep_dir) if f.endswith('.props.json')) if os.path.isdir(ep_dir) else []
    return os.path.join(ep_dir, alt[0]) if len(alt) == 1 else p


def legacy_qa(ep, ctx):
    """the existing detector (template/learn/tools/learn_qa.py) runs inside the gate: its errors keep counting (§21: no
    earlier test is dropped). confirmed (auto + high) -> LEGACY_QA (MAJOR); other errors -> LEGACY_QA_SUSPECT (MINOR)."""
    tools = os.path.join(REPO, 'template', 'learn', 'tools')
    if not os.path.exists(os.path.join(tools, 'learn_qa.py')):
        return []
    sys.path.insert(0, tools)
    try:
        import learn_qa
        _, fs = learn_qa.scan(ep.props, episode=ep.name)
    except Exception as e:                       # pragma: no cover
        return [Finding('LEGACY_QA_SUSPECT', 'learn_qa', None, None, None, 'learn_qa.py could not run: %s' % e)]
    out = []
    for q in fs:
        v = learn_qa.verdict(q)
        if q.get('severity') == 'error':
            rule = 'LEGACY_QA' if v == 'confirmado' else 'LEGACY_QA_SUSPECT'
        elif q.get('severity') == 'warn' and v == 'confirmado':
            rule = 'LEGACY_QA_SUSPECT'
        else:
            continue
        f = Finding(rule, '%s %s' % (q.get('cat'), q.get('code')), q.get('who'), q.get('t0'), q.get('t1'), q.get('msg', ''), master=q.get('t0'))
        sh = ep.shot_at(f.master) if f.master is not None else None
        ctx.apply([f], sh.get('id') if sh else None, sh.get('play') if sh else None)
        out.append(f)
    return out


def summarize(findings, on_screen_only=True):
    seen = [f for f in findings if not (f.category in 'ABC' and f.t0 is not None and f.master is None and on_screen_only)]
    open_ = [f for f in seen if not f.allowed]
    block = [f for f in open_ if f.severity in ('CRITICAL', 'MAJOR')]
    verdict = 'BLOCKED' if block else 'AUTO-PASS · PENDING HUMAN REVIEW'
    return verdict, seen, open_, block


def fmt_t(x):
    if x is None:
        return '-'
    m, s = divmod(float(x), 60)
    return '%d:%05.2f' % (m, s)


def write_report(out_dir, title, findings, verdict, extra):
    os.makedirs(out_dir, exist_ok=True)
    rows = sorted(findings, key=lambda f: (SEVERITY_ORDER[f.severity], f.master if f.master is not None else 1e9, f.rule))
    data = {'version': VERSION, 'title': title, 'verdict': verdict, 'extra': extra,
            'counts': {s: sum(1 for f in rows if f.severity == s and not f.allowed) for s in SEVERITY_ORDER},
            'findings': [f.as_dict() for f in rows],
            'manual_checklist': [{'section': s, 'check': c} for s, c in MANUAL_CHECKLIST]}
    with open(os.path.join(out_dir, 'rules_report.json'), 'w') as fh:
        json.dump(data, fh, indent=1, ensure_ascii=False)
    L = ['# E2A Learn rules gate: %s' % title, '', '%s' % VERSION, '', '**Verdict: %s**' % verdict, '']
    for k, v in extra.items():
        L.append('- %s: %s' % (k, v))
    L += ['', '| Severity | Rule | § | Kind | Master | Where | Player | Play t | Detail | Exception |', '|---|---|---|---|---|---|---|---|---|---|']
    for f in rows:
        L.append('| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |' % (
            f.severity, f.rule, RULES[f.rule][0], f.kind, fmt_t(f.master), f.where, f.player or '',
            '' if f.t0 is None else '%.2f-%.2f' % (f.t0, f.t1 if f.t1 is not None else f.t0),
            f.detail.replace('|', '/'), ('allowed: ' + f.why_allowed) if f.allowed else ''))
    L += ['', '## PHASE 6: mandatory visual and tactical review (not automatable)', '']
    L += ['- [ ] §%s %s' % (s, c) for s, c in MANUAL_CHECKLIST]
    with open(os.path.join(out_dir, 'RULES_REPORT.md'), 'w') as fh:
        fh.write('\n'.join(L) + '\n')


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    e = sub.add_parser('episode')
    e.add_argument('dir')
    e.add_argument('--props')
    e.add_argument('--public')
    e.add_argument('--audio', action='store_true', help='check the mix file (exists, length, not silent)')
    e.add_argument('--loudness', action='store_true', help='also -14 LUFS / -1 dBTP (slow)')
    e.add_argument('--out')
    e.add_argument('--all', action='store_true', help='count findings also in play time never shown on screen')
    p = sub.add_parser('plays')
    p.add_argument('files', nargs='+')
    p.add_argument('--context')
    p.add_argument('--out')
    sub.add_parser('checklist')
    a = ap.parse_args(argv)
    if a.cmd == 'checklist':
        for s, c in MANUAL_CHECKLIST:
            print('[ ] §%s %s' % (s, c))
        return 0
    if a.cmd == 'plays':
        ctx = Context(load(a.context) if a.context else {})
        findings = list(ctx.problems)
        for fn in a.files:
            play = Play(load(fn), name=os.path.basename(fn)[:-5])
            fs = run_play(play, ctx.flags_for(play.id, play.name))
            ctx.apply(fs, play.id, play.name)
            findings += fs
        verdict, seen, open_, block = summarize(findings, on_screen_only=False)
        for f in sorted(findings, key=lambda f: (SEVERITY_ORDER[f.severity], f.where, f.t0 or 0)):
            print(('ALLOWED ' if f.allowed else '') + repr(f))
        print('\n%d findings, %d open, %d blocking -> %s' % (len(findings), len(open_), len(block), verdict))
        if a.out:
            write_report(a.out, 'plays', findings, verdict, {'files': len(a.files)})
        return 2 if block else 0
    ep, ctx, findings, has_ctx = gate_episode(a.dir, a.props, a.public, a.audio, a.loudness)
    verdict, seen, open_, block = summarize(findings, on_screen_only=not a.all)
    unseen = len(findings) - len(seen)
    extra = {'episode': ep.name, 'props': a.props or find_props(a.dir), 'plays checked': len({s.get('play') for s in ep.shots} & set(ep.plays)),
             'scene context': 'rules_context.json' if has_ctx else 'none (no documented exceptions)',
             'findings on screen': len(seen), 'open': len(open_), 'blocking': len(block),
             'off-screen play time (not counted)': unseen, 'audio file checked': bool(a.audio)}
    out = a.out or os.path.join(a.dir, 'qc')
    write_report(out, ep.name, seen if not a.all else findings, verdict, extra)
    by = {}
    for f in open_:
        by[(f.severity, f.rule)] = by.get((f.severity, f.rule), 0) + 1
    for (s, r), n in sorted(by.items(), key=lambda x: (SEVERITY_ORDER[x[0][0]], -x[1])):
        print('%-8s %-20s %4d  §%s %s' % (s, r, n, RULES[r][0], RULES[r][4]))
    print('\n%s: %d on screen, %d open, %d blocking, %d off-screen -> %s\nreport: %s/RULES_REPORT.md' % (
        ep.name, len(seen), len(open_), len(block), unseen, verdict, out))
    return 2 if block else 0


if __name__ == '__main__':
    sys.exit(main())
