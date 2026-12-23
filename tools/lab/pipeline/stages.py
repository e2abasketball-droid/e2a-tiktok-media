"""pipeline10 stages. Each stage function takes the run context and returns
{'status': PASS|WARN|SKIPPED, 'reason', 'summary', 'outputs': {key: abs path}} or raises run.StageFail(reason, details).
Every stage REUSES an existing Lab tool; this file only chains them and records what happened."""
import copy
import json
import os
import re
import shutil
import subprocess
import sys
import time

from common import REPO, STAGES, StageFail, git_head, sha256_file

LAB = os.path.join(REPO, 'tools', 'lab')
TEMPLATE = os.path.join(REPO, 'template')
PLAYS = os.path.join(TEMPLATE, 'tactical', 'plays')
SITUATIONS = os.path.join(LAB, 'bbintel', 'situations.json')
for p in ('bbintel', 'playbook', 'ball', 'motion', 'audio', 'formats', 'qc', 'studio', 'research'):
    sys.path.insert(0, os.path.join(LAB, p))
sys.path.insert(0, os.path.join(REPO, 'tools', 'playbook'))
sys.path.insert(0, LAB)
PY = sys.executable

DEFAULT_STYLE = {'iq': 'curiosity_suspense', 'wrongright': 'educational_clarity', 'three': 'tactical_authority',
                 'mind': 'curiosity_suspense', 'detail': 'documentary_storytelling', 'euro': 'documentary_storytelling',
                 'reel': 'tactical_authority'}
# planned length of each format (s) = the builders' own budgets (build_format: 12-25 s, build_format2: 12-25 s, pb2v: <= 6 s)
TARGET_S = {'iq': 22, 'wrongright': 18, 'three': 23, 'mind': 18,'detail': 20, 'euro': 20, 'reel': 6}
RENDERER = {'iq': '2d', 'wrongright': '2d', 'three': '2d', 'mind': 'vi3d', 'detail': 'vi3d', 'euro': 'vi3d', 'reel': 'vi3d'}
# ElevenLabs credits per character: ASSUMPTION (not read from any invoice); the owner rule is to quote with estimate_only first
CREDITS_PER_CHAR = 1.0
PNR_FAMILY = ['lab-s2-pnr-drop', 'lab-s2-pnr-switch', 'lab-s2-pnr-blitz', 'lab-s2-pnr-hedge', 'lab-s2-pnr-ice']
# qc2 ERROR checks that are NOT applicable to a format, with the documented reason (they are kept, reclassified EXPECTED)
EXPECTED_QC = {
    '2d': {'FLOOR_BAD_FRAMES': 'qc2 wood-floor detector fires on the navy 2D board (docs/innovation-lab/formats/README.md, known limits)'},
    'all': {'RT_AUDIO': 'silent Lab candidate by design (no voice generated: Lab rule)',
            'RT_NO_AUDIO': 'silent Lab candidate by design (no voice generated: Lab rule)'},
}


def slug(s):
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')


def wjson(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(obj, open(path, 'w'), indent=1, default=str)
    return path


def sh(cmd, cwd=REPO, timeout=1800):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)
    return r.returncode, r.stdout, r.stderr


def play_ids_dir(ctx):
    return os.path.join(ctx.d('play'), 'plays')


def local_play_path(ctx, pid):
    p = os.path.join(play_ids_dir(ctx), pid + '.json')
    return p if os.path.exists(p) else os.path.join(PLAYS, pid + '.json')


# ================================================================================================ 1 idea
def load_situations():
    return json.load(open(SITUATIONS))['situations']


def find_situation(idea):
    key = slug(idea.removeprefix('situation:').removeprefix('sit:'))
    sits = load_situations()
    exact = [s for s in sits if slug(s['name']) == key]
    if exact:
        return exact[0]
    part = [s for s in sits if slug(s['name']).startswith(key + '-')]
    return part[0] if len(part) == 1 else None


def situation_pool(s):
    pool = [p['id'] for p in s.get('new_plays', []) if p.get('installed') and os.path.exists(os.path.join(PLAYS, p['id'] + '.json'))]
    pool += [p for p in s.get('canonical_play_ids', []) if os.path.exists(os.path.join(PLAYS, p + '.json'))]
    return list(dict.fromkeys(pool))


def pick_wrongright(pool):
    """first wrong|bad play of the pool + its right|good twin (same stem). The twin with the SAME tail wins (formatskin:
    lab-lm-wrong-v4 pairs with lab-lm-right-v4, never with an older lab-lm-right-v3 listed before it)."""
    for w in pool:
        m = re.search(r'(wrong|bad)', w)
        if not m:
            continue
        stem, tail = w[:m.start()], w[m.end():]
        twins = [r for r in pool if r != w and r.startswith(stem) and re.search(r'(right|good)', r[len(stem):])]
        if twins:
            same = [r for r in twins if r[len(stem):][re.search(r'(right|good)', r[len(stem):]).end():] == tail]
            return [w, (same or twins)[0]]
    return None


def resolve_idea(idea, fmt):
    """-> dict(kind, plays | text, ...). Raises StageFail when the idea cannot feed this format."""
    idea = idea.strip()
    if idea.startswith('play:') or idea.startswith('plays:'):
        ids = [x.strip() for x in idea.split(':', 1)[1].split(',') if x.strip()]
        miss = [i for i in ids if not os.path.exists(os.path.join(PLAYS, i + '.json'))]
        if miss:
            raise StageFail(f'unknown play id(s): {", ".join(miss)}')
        return {'kind': 'play', 'plays': ids, 'label': ', '.join(ids)}
    if os.path.exists(os.path.join(PLAYS, idea + '.json')):
        return {'kind': 'play', 'plays': [idea], 'label': idea}
    s = find_situation(idea)
    if s:
        pool = situation_pool(s)
        texts = [p['text'] for p in s.get('new_plays', []) if p.get('text')]
        base = {'kind': 'situation', 'situation': s['name'], 'situation_id': slug(s['name']), 'pool': pool,
                'objective': s.get('objective'), 'reads': s.get('reads'), 'common_errors': s.get('common_errors'),
                'status': s.get('status'), 'label': s['name']}
        if fmt == 'three':
            fam = [p for p in pool if p in PNR_FAMILY]
            if fam or any(k in slug(s['name']) for k in ('drop', 'switch', 'blitz', 'hedge', 'ice')):
                own = fam[:1]
                rest = [p for p in ('lab-s2-pnr-drop', 'lab-s2-pnr-switch', 'lab-s2-pnr-blitz') if p not in own]
                return {**base, 'plays': (own + rest)[:3], 'why': 'PnR coverage family (branches.py, shared prefix)'}
            if texts:
                return {**base, 'kind': 'text', 'text': texts[0], 'why': 'situation source text -> branches.py coverages'}
            raise StageFail(f'format three needs 3 branch plays sharing one decision; situation {s["name"]!r} has none '
                            '(give a coach sentence with a ball screen instead)')
        if fmt == 'wrongright':
            pair = pick_wrongright(pool)
            if not pair:
                raise StageFail(f'format wrongright needs a wrong/right (bad/good) pair; situation {s["name"]!r} pool {pool} has none')
            return {**base, 'plays': pair, 'why': 'wrong/right pair from the situation pool'}
        if fmt == 'reel':
            if texts:
                return {**base, 'kind': 'text', 'text': texts[0], 'why': 'pb2v needs a board: situation source text -> text2play'}
            raise StageFail(f'format reel (pb2v) needs a board; situation {s["name"]!r} has no source text (give a coach sentence)')
        if not pool:
            raise StageFail(f'situation {s["name"]!r} has no installed play ({s.get("status")})')
        return {**base, 'plays': pool[:1], 'why': 'first validated play of the situation'}
    if len(idea.split()) < 4:
        raise StageFail(f'idea {idea!r} is neither a play id, a situation id ({", ".join(slug(x["name"]) for x in load_situations()[:6])}...) '
                        'nor a coach sentence (>= 4 words)')
    if fmt == 'wrongright':
        raise StageFail('format wrongright needs two coached executions (wrong + right): use play:WRONG,RIGHT or a situation with a pair')
    return {'kind': 'text', 'text': idea, 'label': idea[:60]}


def st_idea(ctx):
    a = ctx.args
    r = resolve_idea(a.idea, a.format)
    r.update(format=a.format, idea=a.idea)
    p = wjson(os.path.join(ctx.d('idea'), 'idea.json'), r)
    return {'status': 'PASS', 'reason': f'{r["kind"]}: {r.get("why", r["label"])}', 'summary': r, 'outputs': {'idea': p}}


# ================================================================================================ 2 play
def st_play(ctx):
    import board_to_play as b2p
    idea = json.load(open(ctx.out('idea', 'idea')))
    fmt = ctx.args.format
    pdir = play_ids_dir(ctx)
    os.makedirs(pdir, exist_ok=True)
    outputs, plays, info = {}, [], {}
    if idea['kind'] in ('play', 'situation'):
        for pid in idea['plays']:
            src = os.path.join(PLAYS, pid + '.json')
            dst = os.path.join(pdir, pid + '.json')
            shutil.copyfile(src, dst)                      # a COPY: the canonical file is never written
            plays.append(pid)
            outputs['play:' + pid] = dst
        info['source'] = 'canonical plays (copied, read-only)'
    else:
        import text2play as t2p
        import branches as br
        pid = 'p10-' + slug(idea['text'])[:28].strip('-')
        try:
            pb = t2p.text_to_board(idea['text'], pid, idea.get('situation') or idea['text'][:60])
        except t2p.T2PError as e:
            raise StageFail(f'text2play could not parse the idea: {e}')
        info['text2play_warnings'] = pb.get('source', {}).get('warnings') or pb.get('warnings') or []
        if fmt == 'three':
            try:
                fam, finfo = br.derive(pb, ['drop', 'switch', 'blitz'])
            except Exception as e:
                raise StageFail(f'branches.py could not derive drop/switch/blitz from the idea (needs a ball screen): {e}')
            fam['id'] = pid
            pb = fam
            info['branches'] = {k: v for k, v in (finfo or {}).items() if isinstance(v, (int, float, str, list))}
        board = wjson(os.path.join(ctx.d('play'), pid + '.playbook.json'), pb)
        outputs['board'] = board
        rep = b2p.convert(pb, pdir, run_engine=False, install=False, view_match=True)
        info['convert'] = {'schema_errors': rep['schema_errors'][:5],
                           'branches': [{k: b.get(k) for k in ('branch', 'id', 'ok', 'compile_error', 'structure_errors', 'duration')} for b in rep['branches']]}
        if rep['schema_errors']:
            raise StageFail(f'board schema: {rep["schema_errors"][:3]}', info)
        bad = [b for b in rep['branches'] if not b.get('ok')]
        if bad:
            raise StageFail('board_to_play compile/structure: ' + '; '.join(
                f'{b.get("branch")}: {b.get("compile_error") or b.get("structure_errors")}' for b in bad)[:600], info)
        brs = rep['branches']
        if fmt not in ('three', 'reel'):
            dflt = pb.get('default_branch')
            brs = [b for b in brs if b['branch'] == dflt] or brs[:1]
        for b in brs:
            plays.append(b['id'])
            outputs['play:' + b['id']] = b['path']
    if getattr(ctx.args, 'turn_budget', False):
        info['turn_budget'] = apply_turn_budget([outputs['play:' + p] for p in plays])
    if fmt == 'three' and len(plays) != 3:
        raise StageFail(f'format three needs 3 plays, got {len(plays)}: {plays}')
    if fmt == 'wrongright' and len(plays) != 2:
        raise StageFail(f'format wrongright needs 2 plays (wrong, right), got {len(plays)}')
    info['plays'] = plays
    info['sha256'] = {p: sha256_file(local_play_path(ctx, p))[:16] for p in plays}
    outputs['plays'] = wjson(os.path.join(ctx.d('play'), 'plays.json'), {'plays': plays, 'kind': idea['kind']})
    return {'status': 'PASS', 'reason': f'{len(plays)} play(s): {", ".join(plays)}', 'summary': info, 'outputs': outputs}


def apply_turn_budget(paths):
    """opt-in (--turn-budget, ownerfix S2 w4; same as pb2v --turn-budget): tools/lab/motion/turn_budget.py pivot ramps
    (qc2 BODY_YAW_RATE) + catchV2 on legacy held-ball shots (BALL_PALM_GAP) on the PIPELINE-LOCAL play files (the canonical
    files are never written). catchV2 changes the sampler: when one play needs it, every play gets it (shared prefix)."""
    import turn_budget as TB
    Ps = [json.load(open(p)) for p in paths]
    cv2 = any(TB.palm_fix(copy.deepcopy(P))[0] for P in Ps)
    out = {}
    for path, P in zip(paths, Ps):
        _, palm = TB.palm_fix(P)
        if cv2 and not P.get('catchV2'):
            P['catchV2'] = True
            palm = 'catchV2 set to match the other plays (same sampler for the shared prefix)'
        P1, log, before, after, _ = TB.fix_play(P)
        wjson(path, P1)
        out[P1['id']] = {'version': TB.VERSION, 'palm': palm, 'yaw_err_before': len(before), 'yaw_err_after': len(after),
                         'ramps': len(log)}
    return out


# ================================================================================================ 3 gates
def gate_play(path, work, fix_screens=False):
    """all existing play gates on one play file; blocking = would stop a production; advisory = Lab heuristics."""
    import board_to_play as b2p
    import ball_state as bs
    import lint_play as LP
    import states as ST
    P = json.load(open(path))
    pid = P['id']
    g = {'play': pid, 'blocking': [], 'advisory': [], 'checks': {}}
    st = b2p.check_tracks(P) + b2p.check_ball(P)
    g['checks']['structure'] = st[:5]
    g['blocking'] += [f'STRUCTURE {e}' for e in st[:5]]
    dump = os.path.join(work, pid + '.dump60.json')
    try:
        D = b2p.dump_frames(path, dump)
    except RuntimeError as e:
        g['blocking'].append(f'ENGINE_DUMP {e}')
        return g
    hl = b2p.human_limits(D)
    g['checks']['human_limits_fail'] = sorted(k for k, v in hl.items() if v['level'] == 'FAIL')
    g['blocking'] += [f'HUMAN_LIMITS {k}' for k in g['checks']['human_limits_fail']]
    tp = b2p.test_play(path)
    g['checks']['test_play'] = tp['summary']
    if tp['rc']:
        g['blocking'] += [f'TEST_PLAY {f}' for f in (tp['fails'] or ['rc != 0'])[:4]]
    su = b2p.ball_suite(path, os.path.join(work, pid + '.suite.md'))
    g['checks']['ball_suite'] = su['row']
    if su['rc']:
        g['blocking'].append(f'BALL_SUITE {su["row"]}')
    r = bs.run(P, D, None)
    g['checks']['ball_state_v2'] = {'fail': len(r['fail']), 'warn': len(r['warn'])}
    g['blocking'] += [f'BALL_STATE_V2 {json.dumps(x, default=str)[:160]}' for x in r['fail'][:3]]
    li = LP.lint_dict(P)
    g['checks']['lint_play'] = {'errors': li['errors'], 'warns': li['warns']}
    for f in li['findings']:
        if f['cls'] == 'ERROR':
            g['blocking'].append(f'FEASIBLE/LINT {f["check"]} {f["player"]} {f["t0"]}-{f["t1"]} s: {f["fix"]}'[:220])
    sa = ST.analyse(P)
    g['checks']['states'] = {'errors': sa['errors'], 'warns': sa['warns']}
    g['advisory'] += [f'STATES {x["code"]} {x["player"]} {x["t0"]} s: {x["info"]}' for x in sa['findings'] if x['level'] == 'ERROR'][:6]
    rc, out, err = sh([PY, '-I', os.path.join(LAB, 'qc', 'qc2.py'), '--play', path, '--dump', dump, '--no-skeleton',
                       '--out', os.path.join(work, 'qc2_' + pid)])
    try:
        q = json.load(open(os.path.join(work, 'qc2_' + pid, 'qc2.json')))
        qerr = [f for f in q['findings'] if f['cls'] == 'ERROR']
    except Exception:
        q, qerr = None, [{'check': 'QC2_CRASH', 'who': None, 't0': None, 'msg': (err or out)[-200:]}]
    g['checks']['qc2_motion'] = {'rc': rc, 'counts': q['counts'] if q else None}
    g['blocking'] += [f'QC2 {f["check"]} {f.get("player") or f.get("who") or ""} {f.get("t0")}-{f.get("t1")} s: value {f.get("value")} > limit '
                      f'{f.get("limit")} ({f.get("note") or f.get("msg") or ""})'[:200] for f in qerr[:4]]
    # ownerfix S2 w4: basketball rules / context checks (bb_checks.py: THREE_SECONDS, MOVING_SCREEN, OUT_OF_BOUNDS ...) at the
    # GATES too, on EVERY play (fail early: they used to run only in the qc stage, on the first play, after the render).
    # ERROR (proven by the data + a FIBA number) blocks; HEURISTIC / HUMAN are advisory.
    try:
        import bb_checks as BB
        bbf, _ = BB.run_all(P, D)
        g['checks']['bb_checks'] = {c: sum(1 for f in bbf if f['cls'] == c) for c in ('ERROR', 'HEURISTIC', 'HUMAN')}
        g['blocking'] += [f'BB_CHECKS {f["check"]} {f.get("player") or ""} {f.get("t0")}-{f.get("t1")} s: {f.get("note")}'[:220]
                          for f in bbf if f['cls'] == 'ERROR'][:4]
        g['advisory'] += [f'BB_CHECKS {f["check"]} {f.get("player") or ""} {f.get("t0")} s: {f.get("note")}'[:200]
                          for f in bbf if f['cls'] == 'HEURISTIC'][:6]
    except Exception as e:  # a crash of the checker is blocking, never a silent pass
        g['checks']['bb_checks'] = {'crash': f'{type(e).__name__}: {e}'[:200]}
        g['blocking'].append(f'BB_CHECKS_CRASH {type(e).__name__}: {e}'[:200])
    if os.path.exists(dump):
        os.remove(dump)
    return g


def parse_waivers(items):
    """--waive 'CHECK=reason' (CHECK = a substring of the blocking finding, e.g. 'TEST_PLAY' or 'QC2 BODY_YAW_RATE O4').
    A waiver without a reason is refused: every waiver is a recorded human decision, never silent."""
    out = []
    for it in items or []:
        m, _, r = it.partition('=')
        if not m.strip() or len(r.strip()) < 8:
            raise StageFail(f'--waive {it!r}: needs CHECK=reason (reason >= 8 chars)')
        out.append({'match': m.strip(), 'reason': r.strip()})
    return out


def st_gates(ctx):
    plays = json.load(open(ctx.out('play', 'plays')))['plays']
    work = ctx.d('gates')
    res, fixed = [], {}
    for pid in plays:
        path = local_play_path(ctx, pid)
        g = gate_play(path, work)
        if ctx.args.fix_screens and any(a.startswith('STATES SCREEN_NOT_SET') for a in g['advisory']):
            import screen_set_fix as SSF
            P2, log = SSF.fix_play(json.load(open(path)))
            if any(x['ok'] for x in log):
                P2['id'] = pid + '-ss'
                p2 = wjson(os.path.join(play_ids_dir(ctx), P2['id'] + '.json'), P2)
                g2 = gate_play(p2, work)
                g2['fixed_from'] = pid
                g2['screen_set_fix'] = log
                fixed[pid] = P2['id']
                g = g2
        res.append(g)
    if fixed:   # downstream uses the re-timed copies (pipeline-local ids, canonical files untouched)
        plays = [fixed.get(p, p) for p in plays]
        wjson(ctx.out('play', 'plays'), {**json.load(open(ctx.out('play', 'plays'))), 'plays': plays, 'screen_set_fix': fixed})
    rep = wjson(os.path.join(work, 'gates.json'), {'plays': res, 'used_plays': plays})
    md = ['| play | test-play | ball suite | ball_state V2 fail | lint ERR | qc2 | blocking | advisory |', '|---|---|---|---|---|---|---|---|']
    for g in res:
        c = g['checks']
        md.append(f'| {g["play"]} | {c.get("test_play")} | {c.get("ball_suite", "").strip("| ").replace("|", "/")} | '
                  f'{(c.get("ball_state_v2") or {}).get("fail")} | {(c.get("lint_play") or {}).get("errors")} | '
                  f'{(c.get("qc2_motion") or {}).get("counts")} | {len(g["blocking"])} | {len(g["advisory"])} |')
    for g in res:
        for b in g['blocking']:
            md.append(f'- BLOCKING {g["play"]}: {b}')
        for b in g['advisory']:
            md.append(f'- advisory {g["play"]}: {b}')
    mdp = os.path.join(work, 'GATES.md')
    open(mdp, 'w').write('\n'.join(md) + '\n')
    waivers = parse_waivers(getattr(ctx.args, 'waive', None))
    waived = []
    for g in res:
        keep = []
        for b in g['blocking']:
            w = next((w for w in waivers if w['match'] in f'{g["play"]}: {b}'), None)
            if w:
                waived.append({'play': g['play'], 'finding': b, 'match': w['match'], 'reason': w['reason']})
            else:
                keep.append(b)
        g['blocking'] = keep
    if waived:
        wjson(rep, {'plays': res, 'used_plays': plays, 'waived': waived})
        with open(mdp, 'a') as f:
            f.write(''.join(f'- WAIVED {x["play"]}: {x["finding"]} (reason: {x["reason"]})\n' for x in waived))
    blocking = [(g['play'], b) for g in res for b in g['blocking']]
    summ = {'plays': [{'play': g['play'], 'blocking': len(g['blocking']), 'advisory': len(g['advisory']), **g['checks']} for g in res],
            'used_plays': plays, 'screen_set_fix': fixed, 'waived': waived}
    if blocking:
        raise StageFail(f'{len(blocking)} blocking finding(s): ' + '; '.join(f'{p}: {b}' for p, b in blocking[:3])[:700],
                        {**summ, 'blocking': [f'{p}: {b}' for p, b in blocking]})
    adv = sum(len(g['advisory']) for g in res)
    return {'status': 'WARN' if (adv or waived) else 'PASS',
            'reason': f'{len(res)} play(s) pass every blocking gate; {adv} advisory finding(s)' + (f'; {len(waived)} WAIVED by --waive' if waived else ''),
            'summary': summ, 'outputs': {'gates': rep, 'gates_md': mdp}}


# ================================================================================================ 4 script
def nm(pid):
    return {'O1': '1', 'O2': '2', 'O3': '3', 'O4': '4', 'O5': '5'}.get(pid, pid)


def draft_lines(fmt, idea, plays_json):
    """editorial lines (on-screen) + narration draft. Deterministic templates, English, short sentences: a DRAFT for coach review."""
    import build_format as bf
    titles = [p.get('title', p['id']) for p in plays_json]
    lines = {}
    setup = None
    if fmt == 'three' and idea['kind'] != 'text':
        setup = titles[0].split('—')[0].strip()
    elif idea['kind'] == 'text':
        first = re.split(r'(?<=[.;])\s+', idea['text'].strip())[0].rstrip('.;')
        setup = first[:80] + '.'
    elif idea.get('objective'):
        setup = idea['objective'].split(';')[0][:80].rstrip('.') + '.'
    if fmt == 'three':
        outs = [bf.outcome_text(t) for t in titles]
        lines.update(hook='SAME SCREEN. THREE COVERAGES.', question='WHICH COVERAGE WOULD YOU CALL?',
                     lesson='Every coverage gives something up.',
                     setup=setup or '1 has the ball at the top. 5 sets the ball screen.')
        narr = [lines['hook'].capitalize().replace('. three', '. Three'), lines['setup']]
        say = {'PULL-UP JUMPER': 'take the pull-up jumper', 'POST FINISH ON THE SWITCH': 'post up the mismatch',
               'KICK-OUT THREE': 'kick it out for the three', 'ROLL TO THE RIM': 'hit the roller'}
        narr.append('Watch the big defender at the screen.')
        for cov, desc, res in outs:
            narr.append(f'If they {cov.lower()}, {say.get(res, "the answer is " + res.lower())}.')
        narr += [lines['lesson'], 'Which coverage would you call?']
    elif fmt == 'iq':
        lines.update(hook='WHAT WOULD YOU DO?', question='WOULD YOU HAVE SEEN IT?', lesson='Read the defence, then decide.',
                     setup=setup or 'Watch the defence.')
        narr = ['What would you do here?', lines['setup'], 'Three options. You have three seconds.',
                'Two of them look open. Only one is the right read.', 'The defence tells you where the ball goes.',
                lines['lesson'], 'Would you have seen it?']
    elif fmt == 'wrongright':
        lines.update(hook=None, question='WHICH ONE ARE YOU?', lesson=(idea.get('reads') or 'Read first, then move.').split(';')[0][:80],
                     setup=setup or 'Same play. Same moment. Two decisions.')
        narr = ['Same play. Same moment. Two decisions.', 'First, the wrong one.', 'One defender moves too early, and a shooter is open.',
                'Now the right one.', 'He reads the pass, and closes out on time.', lines['lesson'] + '.', 'Which one are you?']
    else:   # mind / detail / euro / reel: the builders write their own on-screen text; this is the narration draft
        base = setup or titles[0]
        reads = (idea.get('reads') or '').split(';')[0]
        narr = [{'mind': 'Step inside the ball handler’s mind.', 'detail': 'Most people miss this detail.',
                 'euro': 'This is how European teams space the floor.', 'reel': 'Watch this action.'}[fmt], base]
        if reads:
            narr.append(reads.replace('->', 'then').strip().capitalize() + '.')
        narr += ['Watch the defender who decides.', 'The answer comes from the defence.', 'Would you make the right read?']
        lines.update(hook=None, question=None, lesson=None, setup=base)
    text = ' '.join(s.strip() for s in narr if s)
    text = re.sub(r'\s+', ' ', text).replace('..', '.')
    return lines, text


def st_script(ctx):
    import narration_styles as NS
    import cost_estimator as CE
    a = ctx.args
    fmt = a.format
    style = a.style or DEFAULT_STYLE[fmt]
    idea = json.load(open(ctx.out('idea', 'idea')))
    used = json.load(open(ctx.out('play', 'plays')))['plays']
    pj = [json.load(open(local_play_path(ctx, p))) for p in used]
    lines, text = draft_lines(fmt, idea, pj)
    d = ctx.d('script')
    r = NS.direct_style(text, style, target_s=TARGET_S[fmt])
    open(os.path.join(d, 'script_DRAFT.txt'), 'w').write(text + '\n')
    sj = wjson(os.path.join(d, 'script.json'), r['script_json'])
    open(os.path.join(d, 'prompt_DRAFT.txt'), 'w').write(r['prompt'] + '\n')
    open(os.path.join(d, 'direction_sheet.md'), 'w').write(NS.style_md(r))
    chars = r['chars']
    voice = {'status': 'ESTIMATE ONLY - NOT GENERATED (no ElevenLabs call)', 'voice': 'Nathaniel 9rR45HW0vcBmpCbkc4m9 eleven_v4 (CLAUDE.md rule 1)',
             'takes': 1, 'chars_total': chars['total'], 'chars_spoken': chars['spoken'], 'chars_tags': chars['tags'],
             'credits_estimate': round(chars['total'] * CREDITS_PER_CHAR),
             'credits_basis': f'ASSUMPTION {CREDITS_PER_CHAR} credit/char on the full prompt incl. tags; quote with estimate_only before any generation (rule 8)',
             'trial_version_extra_credits': 0, 'trial_basis': 'the trial reel reuses the same take (rule 3)',
             'estimated_s_at_style_pace': r['estimated_s_at_target'], 'target_s': TARGET_S[fmt]}
    job = {'name': f'pipeline10 {fmt}', 'deliverables': [{'type': 'motion_graphics' if RENDERER[fmt] == '2d' else 'tactical_animation',
                                                          'duration_s': TARGET_S[fmt], 'count': 1, 'renderer': RENDERER[fmt]}],
           'customisation': 'none', 'revisions': 1, 'versions': 1, 'narration': True}
    try:
        E = CE.estimate(job, json.load(open(CE.DEFAULT_CONFIG)), CE.load_measured())
        cost = {'totals': E['totals'], 'disclaimer': E['disclaimer']}
    except SystemExit as e:
        cost = {'error': f'cost_estimator refused: {e}'}
    except Exception as e:
        cost = {'error': f'cost_estimator: {type(e).__name__}: {e}'}
    est = wjson(os.path.join(d, 'estimate.json'), {'voice': voice, 'production_cost': cost})
    ed = wjson(os.path.join(d, 'editorial.json'), {**lines, 'style': style, 'narration_draft': text})
    checks = {k: v for k, v in r['checks'].items()}
    warn = list(r['warnings'])
    hi = (r.get('estimated_s_at_target') or [0, 0])[1]
    if hi and hi < 0.75 * TARGET_S[fmt] and not any('target' in w for w in warn):
        warn.append(f'narration ~{hi} s at the style pace vs a {TARGET_S[fmt]} s format: the take will leave long music-only gaps '
                    '(write more script; never pad with silence)')
    if not checks.get('narrator_check', True) or not checks.get('narrator_py_match', True):
        raise StageFail('narration prompt fails the Nathaniel / narrator.py standard', {'checks': checks})
    summ = {'style': style, 'words': r['words'], 'checks': checks, 'warnings': warn, 'voice': voice,
            'cost_totals': cost.get('totals'), 'hook': lines.get('hook'), 'question': lines.get('question')}
    return {'status': 'WARN' if (warn or not r['ok']) else 'PASS',
            'reason': f'{style}: {r["words"]} words, {chars["total"]} chars (~{voice["credits_estimate"]} credits ASSUMPTION, NOT generated)'
                      + (f'; {len(warn)} warning(s)' if warn else ''),
            'summary': summ, 'outputs': {'script_txt': os.path.join(d, 'script_DRAFT.txt'), 'script_json': sj,
                                         'prompt': os.path.join(d, 'prompt_DRAFT.txt'), 'sheet': os.path.join(d, 'direction_sheet.md'),
                                         'estimate': est, 'editorial': ed}}


# ================================================================================================ 5 edit
def patch_bf(ctx):
    """make build_format read pipeline-local plays (text2play output) first; canonical files are only read."""
    import build_format as bf
    orig_load = bf.load_play

    def load_play(pid):
        p = os.path.join(play_ids_dir(ctx), pid + '.json')
        return json.load(open(p)) if os.path.exists(p) else orig_load(pid)

    def dump(pid, hz=bf.FPS):
        path = local_play_path(ctx, pid)
        cache = os.path.join(ctx.d('edit'), 'dumps')
        os.makedirs(cache, exist_ok=True)
        out = os.path.join(cache, f'{pid}.{hz}.{sha256_file(path)[:10]}.json')
        if not os.path.exists(out):
            subprocess.run(['node', '--experimental-strip-types', 'scripts/dump-play-frames.mts', path, out, str(hz)],
                           cwd=TEMPLATE, check=True, capture_output=True)
        return json.load(open(out))['frames']
    bf.load_play, bf.dump = load_play, dump
    return bf


def iq_time(ctx, bf, pid):
    P = bf.load_play(pid)
    fr = bf.dump(pid)
    m = P.get('marks', {})
    cands = [m[k] - 0.4 for k in ('release', 'rollPass', 'pass1') if isinstance(m.get(k), (int, float))] + \
            [m[k] for k in ('decision',) if isinstance(m.get(k), (int, float))]
    for t in cands:
        f = bf.frame_at(fr, t)
        if f.get('h') and not f.get('fl'):
            return round(f['t'], 3)
    for f in reversed(fr):
        if f.get('h') and not f.get('fl') and f['t'] < P['duration'] - 1.0:
            return round(f['t'], 3)
    raise StageFail(f'iq: no moment with a ball holder in {pid}')


def write_srt(captions, path, note):
    def ts(x):
        ms = int(round(x * 1000))
        return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'
    L = []
    for i, c in enumerate(sorted(captions, key=lambda c: c['start']), 1):
        L += [str(i), f'{ts(c["start"])} --> {ts(c["end"])}', c['text'], '']
    open(path, 'w').write('\n'.join(L))
    open(path + '.NOTE.txt', 'w').write(note + '\n')
    return path


def st_edit(ctx):
    a = ctx.args
    fmt = a.format
    d = ctx.d('edit')
    used = json.load(open(ctx.out('play', 'plays')))['plays']
    ed = json.load(open(ctx.out('script', 'editorial')))
    if fmt in ('iq', 'wrongright', 'three'):
        bf = patch_bf(ctx)
        eid = f'p10-{fmt}-{slug(used[0])[:30]}'
        if fmt == 'three':
            p = bf.build_three(used, hook=ed['hook'], setup=ed['setup'], question=ed['question'], eid=eid, lesson=ed['lesson'])
        elif fmt == 'iq':
            t = iq_time(ctx, bf, used[0])
            p = bf.build_iq(used[0], t, hook=ed['hook'], setup=ed['setup'], question=ed['question'], lesson=ed['lesson'], eid=eid)
        else:
            p = bf.build_wrongright(used[0], used[1], setup=ed['setup'], question=ed['question'], eid=eid, lesson=ed['lesson'])
        errs = bf.check_rules(p)
        p['meta']['rule_errors'] = errs
        p['meta']['pipeline10'] = {'version': ctx.version, 'idea': a.idea}
        props = wjson(os.path.join(d, 'props.json'), p)
        srt = write_srt(p['captions'], os.path.join(d, 'onscreen_text.srt'),
                        'On-screen text timings from the FormatReel plan. NOT synced to a voice (no take exists).')
        plan = {'format': fmt, 'composition': 'FormatReel (template/src/lab/formats/entry.tsx)', 'duration_s': p['duration'],
                'frames': int(round(p['duration'] * p['fps'])), 'plates': len(p['plates']), 'overlays': len(p['overlays']),
                'overlay_peak': bf.overlay_peak(p['overlays']), 'titles': [t.get('text') for t in p['titles']],
                'rule_errors': errs, 'meta': {k: v for k, v in p['meta'].items() if k not in ('ranking',)}}
        planp = wjson(os.path.join(d, 'edit_plan.json'), plan)
        if errs:
            raise StageFail('owner-rule check (build_format.check_rules): ' + '; '.join(errs), plan)
        return {'status': 'PASS', 'reason': f'FormatReel {p["duration"]} s, {plan["frames"]} frames, overlay peak {plan["overlay_peak"]}',
                'summary': plan, 'outputs': {'props': props, 'edit_plan': planp, 'srt': srt}}
    if fmt in ('mind', 'detail', 'euro'):
        import build_format2 as bf2
        path = local_play_path(ctx, used[0])
        play = json.load(open(path))
        F = bf2.facts(fmt, path)
        wjson(os.path.join(d, 'facts.json'), F)
        plan = bf2.build_plan(fmt, play, F)
        errs = bf2.check_plan(plan)
        props = wjson(os.path.join(d, 'props.json'), bf2.props_of(plan))
        planp = wjson(os.path.join(d, 'edit_plan.json'), {'format': fmt, 'composition': 'Format2 (template/src/lab/formats2/entry.tsx)',
                                                           'duration_s': plan['duration'], 'segments': len(plan['segs']),
                                                           'overlays': len(plan['overlays']), 'plan_errors': errs, 'play': play['id']})
        srtp = os.path.join(d, 'onscreen_text.srt')
        bf2.write_srt(plan, srtp)
        if errs:
            raise StageFail('build_format2.check_plan: ' + '; '.join(map(str, errs))[:600], {'plan_errors': errs})
        return {'status': 'PASS', 'reason': f'Format2 {plan["duration"]} s, {len(plan["segs"])} segments (3D plates needed at render)',
                'summary': json.load(open(planp)), 'outputs': {'props': props, 'edit_plan': planp, 'srt': srtp}}
    # reel = pb2v (board -> plays -> reads -> cut planner -> factory, no render here)
    board = ctx.out('play', 'board')
    if not board:
        raise StageFail('reel needs a board (text idea)')
    pdir = os.path.join(d, 'pb2v')
    rc, out, err = sh([PY, '-I', os.path.join(LAB, 'playbook', 'pb2v.py'), board, '--out', pdir], timeout=1200)
    rep_p = os.path.join(pdir, 'PB2V_REPORT.json')
    rep = json.load(open(rep_p)) if os.path.exists(rep_p) else {}
    summ = {'pb2v_rc': rc, 'verdict': rep.get('verdict'), 'phases': rep.get('phases'), 'tail': (out + err)[-800:]}
    if rc:
        raise StageFail(f'pb2v rc {rc}: verdict {rep.get("verdict")}', summ)
    outs = {'pb2v_report': rep_p}
    if os.path.exists(os.path.join(pdir, 'edit_plan.json')):
        outs['edit_plan'] = os.path.join(pdir, 'edit_plan.json')
    return {'status': 'PASS', 'reason': f'pb2v phases 1-5 (factory without render): {rep.get("verdict")}', 'summary': summ, 'outputs': outs}


# ================================================================================================ 6 render
def st_render(ctx):
    a = ctx.args
    fmt = a.format
    if not a.render:
        return {'status': 'SKIPPED', 'reason': 'not requested (--render)', 'summary': {}, 'outputs': {}}
    d = ctx.d('render')
    mp4 = os.path.join(d, f'E2A_P10_{fmt}_{ctx.version}.mp4')
    t0 = time.time()
    if fmt in ('iq', 'wrongright', 'three'):
        import build_format as bf
        rc = bf.render(ctx.out('edit', 'props'), mp4)       # flock /tmp/lab/render.lock, concurrency 2, muted
        if rc or not os.path.exists(mp4):
            raise StageFail(f'FormatReel render rc {rc}')
    elif fmt in ('mind', 'detail', 'euro'):
        import build_format2 as bf2
        used = json.load(open(ctx.out('play', 'plays')))['plays']
        path = local_play_path(ctx, used[0])
        play = json.load(open(path))
        plan = bf2.build_plan(fmt, play, json.load(open(os.path.join(ctx.d('edit'), 'facts.json'))))
        pub = bf2.render_plates(plan, d)
        paths = bf2.render_composite(plan, d, pub, os.path.basename(mp4)[:-4])
        src = paths.get('master') if isinstance(paths, dict) else None
        if not src or not os.path.exists(src):
            raise StageFail(f'Format2 render produced no master: {paths}')
        shutil.move(src, mp4)
    else:
        board = ctx.out('play', 'board')
        pdir = os.path.join(d, 'pb2v')
        rc, out, err = sh([PY, '-I', os.path.join(LAB, 'playbook', 'pb2v.py'), board, '--out', pdir, '--render'], timeout=3600)
        cands = []
        for r_, _, fs in os.walk(pdir):
            cands += [os.path.join(r_, f) for f in fs if f.endswith('.mp4')]
        if rc or not cands:
            raise StageFail(f'pb2v --render rc {rc}', {'tail': (out + err)[-800:]})
        shutil.copyfile(max(cands, key=os.path.getsize), mp4)
    sec = round(time.time() - t0, 1)
    from_probe = probe(mp4)
    outs = {'mp4': mp4}
    sp = render_spans(ctx, fmt, mp4)
    if sp:
        outs['spans'] = sp
    return {'status': 'PASS', 'reason': f'{from_probe.get("duration")} s {from_probe.get("width")}x{from_probe.get("height")} in {sec} s (incl. lock wait)',
            'summary': {**from_probe, 'render_s_incl_lock': sec}, 'outputs': outs, 'timings': {'render_s': sec}}


def render_spans(ctx, fmt, mp4):
    """QC spans sidecar next to the render (X.mp4 -> X.spans.json), same JSON as `spans.py derive` (qcfix wave 7). FormatReel: from the
    edit props; Format2: build_format2.render_composite already wrote it for the master (same file name as the mp4); reel (pb2v): none
    (its factory candidate has no FormatReel / Format2 props) -> None."""
    sys.path.insert(0, os.path.join(LAB, 'qc'))
    import spans as SP
    if fmt in ('iq', 'wrongright', 'three'):
        return SP.write_sidecar(mp4, ctx.out('edit', 'props'), 'formatreel')
    sp = SP.sidecar_path(mp4)
    return sp if os.path.exists(sp) else None


def probe(mp4):
    rc, out, _ = sh(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,width,height,nb_frames,r_frame_rate:format=duration',
                     '-of', 'json', mp4])
    try:
        j = json.loads(out)
        v = next(s for s in j['streams'] if s['codec_type'] == 'video')
        return {'duration': round(float(j['format']['duration']), 2), 'width': v['width'], 'height': v['height'],
                'frames': int(v.get('nb_frames') or 0), 'fps': v.get('r_frame_rate'),
                'audio_streams': sum(1 for s in j['streams'] if s['codec_type'] == 'audio')}
    except Exception:
        return {}


# ================================================================================================ 7 qc
def st_qc(ctx):
    a = ctx.args
    fmt = a.format
    d = ctx.d('qc')
    used = json.load(open(ctx.out('play', 'plays')))['plays']
    mp4 = ctx.out('render', 'mp4')
    srt = ctx.out('edit', 'srt')
    p0 = local_play_path(ctx, used[0])
    q_out, s_out = os.path.join(d, 'qc2'), os.path.join(d, 'score')
    os.makedirs(s_out, exist_ok=True)
    cmd = [PY, '-I', os.path.join(LAB, 'qc', 'qc2.py'), '--play', p0, '--bb', '--no-skeleton', '--out', q_out, '--name', f'p10 {fmt} {ctx.version}']
    if mp4:
        cmd += ['--mp4', mp4, '--visual-qa', '--audio-hook']
        if srt:
            cmd += ['--srt', srt]
        dur = ctx.summary('edit').get('duration_s')
        if dur:
            cmd += ['--duration-range', str(max(1.0, dur - 1.0)), str(dur + 1.0)]
    rc, out, err = sh(cmd, timeout=1800)
    try:
        q = json.load(open(os.path.join(q_out, 'qc2.json')))
    except Exception:
        raise StageFail(f'qc2 crashed rc {rc}: {(err or out)[-400:]}')
    expected = dict(EXPECTED_QC['all'])
    if RENDERER[fmt] == '2d':
        expected.update(EXPECTED_QC['2d'])
    errs = [f for f in q['findings'] if f['cls'] == 'ERROR']
    waivers = parse_waivers(getattr(a, 'waive', None))
    key = lambda f: f'{used[0]}: QC2 {f["check"]} {f.get("player") or f.get("who") or ""} {f.get("t0")}'
    waived = [{'finding': key(f), 'reason': next(w['reason'] for w in waivers if w['match'] in key(f))}
              for f in errs if f['check'] not in expected and any(w['match'] in key(f) for w in waivers)]
    real = [f for f in errs if f['check'] not in expected and not any(w['match'] in key(f) for w in waivers)]
    exp = [{'check': f['check'], 'why_expected': expected[f['check']]} for f in errs if f['check'] in expected]
    vs = [PY, '-I', os.path.join(LAB, 'qc', 'video_score.py'), '--name', f'p10 {fmt} {ctx.version}', '--out', s_out,
          '--plays'] + [f'{chr(65 + i)}={local_play_path(ctx, p)}' for i, p in enumerate(used)]
    if mp4:
        vs += ['--mp4', mp4] + (['--srt', srt] if srt else [])
        vqj = os.path.join(q_out, 'visual_qa.json')
        if os.path.exists(vqj):
            vs += ['--vq-json', vqj]
    rc2, out2, err2 = sh(vs, timeout=1800)
    try:
        S = json.load(open(os.path.join(s_out, 'video_score.json')))
        score = {'points': S['points'], 'covered_weight': S['covered_weight'], 'score_over_covered': S['score_over_covered'],
                 'subscores': {k: v['score'] for k, v in S['subscores'].items()}}
    except Exception:
        score = {'error': f'video_score rc {rc2}: {(err2 or out2)[-300:]}'}
    summ = {'qc2_counts': q['counts'], 'qc2_verdict': q['verdict'], 'errors_real': [f'{f["check"]} {f.get("player") or f.get("who") or ""} {f.get("t0")}: {f.get("value")} > {f.get("limit")} {f.get("note") or ""}' for f in real][:12],
            'errors_expected': exp, 'errors_waived': waived, 'video_score': score, 'video_checked': bool(mp4)}
    outs = {'qc2_json': os.path.join(q_out, 'qc2.json'), 'qc2_md': os.path.join(q_out, 'qc2.md'),
            'score_json': os.path.join(s_out, 'video_score.json'), 'score_md': os.path.join(s_out, 'video_score.md')}
    wjson(os.path.join(d, 'qc_summary.json'), summ)
    outs['qc_summary'] = os.path.join(d, 'qc_summary.json')
    if real:
        raise StageFail(f'qc2: {len(real)} ERROR(s): ' + ', '.join(summ['errors_real'][:5]), summ)
    return {'status': 'PASS' if mp4 else 'WARN',
 'reason': (f'qc2 0 real ERROR ({len(exp)} expected, {len(waived)} waived), {q["counts"].get("HEURISTIC", 0)} heuristic; video_score '
                       f'{score.get("points")} / {score.get("covered_weight")}') + ('' if mp4 else ' (data only: no video rendered)'),
            'summary': summ, 'outputs': outs}


# ================================================================================================ 8 package
def st_package(ctx, stop_reason):
    import common as R
    a = ctx.args
    d = ctx.d('package')
    recs = {s: ctx.records.get(s) or ctx.load(s) or {'status': 'NOT_RUN'} for s in STAGES[:-1]}
    failed = [s for s in STAGES[:-1] if recs[s].get('status') == 'FAILED']
    if failed:
        verdict = f'FAILED at {failed[0]}'
    elif stop_reason:
        verdict = f'INCOMPLETE ({stop_reason})'
    elif recs['render'].get('status') == 'PASS':
        verdict = 'CANDIDATE (rendered)'
    else:
        verdict = 'CANDIDATE (plan only, not rendered)'
    # copy the human-facing files into the package
    copies = {}
    for st, key, name in [('render', 'mp4', None), ('script', 'script_txt', 'script_DRAFT.txt'), ('script', 'prompt', 'prompt_DRAFT.txt'),
                          ('script', 'sheet', 'direction_sheet.md'), ('script', 'estimate', 'estimate.json'),
                          ('edit', 'srt', 'onscreen_text.srt'), ('edit', 'edit_plan', 'edit_plan.json'), ('gates', 'gates_md', 'GATES.md'),
                          ('qc', 'qc2_md', 'qc2.md'), ('qc', 'score_md', 'video_score.md')]:
        r = recs.get(st) or {}
        o = (r.get('outputs') or {}).get(key)
        if o and r.get('status') in R.DONE:
            src = os.path.join(ctx.vdir, o['path'])
            dst = os.path.join(d, name or os.path.basename(src))
            shutil.copyfile(src, dst)
            copies[key] = dst
    scores = {}
    qs = recs['qc'].get('summary') or {}
    vs = qs.get('video_score') or {}
    if isinstance(vs.get('points'), (int, float)):
        scores['video_score_points'] = vs['points']
        scores['video_score_covered_weight'] = vs['covered_weight']
        scores['video_score_over_covered'] = vs['score_over_covered']
        for k, v in (vs.get('subscores') or {}).items():
            if v is not None:
                scores['sub_' + k] = v
    rp = recs['render'].get('summary') or {}
    if rp.get('audio_streams') == 0 and 'sub_narration_mix' in scores:
        scores['sub_narration_mix'] = 'N/A (silent candidate: no audio stream, video_score found nothing to penalise)'
    for k, v in (qs.get('qc2_counts') or {}).items():
        scores['qc2_' + k] = v
    gs = recs['gates'].get('summary') or {}
    if gs.get('plays'):
        scores['gates_blocking'] = sum(p['blocking'] for p in gs['plays'])
        scores['gates_advisory'] = sum(p['advisory'] for p in gs['plays'])
    es = recs['edit'].get('summary') or {}
    if es.get('duration_s'):
        scores['planned_duration_s'] = es['duration_s']
    vo = (recs['script'].get('summary') or {}).get('voice') or {}
    if vo:
        scores['voice_chars'] = vo['chars_total']
        scores['voice_credits_estimate'] = vo['credits_estimate']
    human = checklist(a, recs, verdict)
    man = {'schema': R.SCHEMA, 'version': ctx.version, 'idea': a.idea, 'format': a.format, 'verdict': verdict,
           'generated': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'git_head': git_head(),
           'never': ['publish', 'schedule', 'Metricool', 'ElevenLabs / paid generation'],
           'stages': {s: {k: recs[s].get(k) for k in ('status', 'reason', 'seconds', 'fingerprint', 'outputs', 'tools', 'params', 'summary', 'resumed')}
                      for s in STAGES[:-1]},
           'scores': scores, 'human_approval_pending': human,
           'package_files': {k: os.path.relpath(v, ctx.vdir) for k, v in copies.items()}}
    mp = wjson(os.path.join(ctx.vdir, 'manifest.json'), man)
    shutil.copyfile(mp, os.path.join(d, 'manifest.json'))
    readme = entrega_md(man, recs, copies, ctx)
    open(os.path.join(d, 'README.md'), 'w').write(readme)
    open(os.path.join(ctx.vdir, 'README.md'), 'w').write(readme)
    ck = '\n'.join(['# Checklist de aprobación HUMANA (pipeline10 ' + ctx.version + ')', '',
                    'Nada de esto lo hace el pipeline. Marca cada punto solo cuando lo haya hecho una persona.', ''] +
                   [f'- [ ] **{h["who"]}**: {h["what"]}' + (f' ({h["why"]})' if h.get('why') else '') for h in human]) + '\n'
    open(os.path.join(d, 'CHECKLIST_HUMANO.md'), 'w').write(ck)
    return {'status': 'PASS', 'reason': verdict, 'summary': {'verdict': verdict, 'scores': scores},
            'outputs': {'manifest': mp, 'readme': os.path.join(d, 'README.md'), 'checklist': os.path.join(d, 'CHECKLIST_HUMANO.md')}}


def checklist(a, recs, verdict):
    vo = (recs['script'].get('summary') or {}).get('voice') or {}
    h = [{'who': 'Entrenador', 'what': 'revisar la táctica, las lecturas y el texto en pantalla (REVIEW_REQUIRED coach)',
          'why': 'los modelos de decisión y las jugadas son heurísticas del Lab'},
         {'who': 'Propietario', 'what': 'aprobar el guion en inglés (script_DRAFT.txt / prompt_DRAFT.txt) y el estilo de narración'},
         {'who': 'Propietario', 'what': f'aprobar créditos y generar UNA toma de voz Nathaniel (estimación {vo.get("credits_estimate", "?")} créditos, '
                                         'SUPUESTO: pedir antes estimate_only)', 'why': 'el pipeline nunca llama a ElevenLabs'},
         {'who': 'Producción', 'what': 'Scribe/STT de la toma real, subtítulos blancos sincronizados, mezcla −14 LUFS, diseño sonoro (reglas 8, 10, 12, 13)'},
         {'who': 'Producción', 'what': 'render final con voz + versión trial (misma toma, regla 3) + portada'},
         {'who': 'Propietario', 'what': 'orden explícita de publicación en el hilo actual (Metricool): el pipeline nunca publica ni programa'}]
    for w in (recs['gates'].get('summary') or {}).get('waived') or []:
        h.insert(0, {'who': 'Entrenador / propietario', 'what': f'confirmar la excepción {w["match"]} en {w["play"]}', 'why': w['reason']})
    if recs['render'].get('status') != 'PASS':
        h.insert(1, {'who': 'Producción', 'what': 'render del candidato (no se renderizó en esta versión)'})
    if verdict.startswith('FAILED'):
        h.insert(0, {'who': 'Producción', 'what': 'corregir el fallo indicado en el manifiesto y relanzar (--resume)'})
    return h


ES_STATUS = {'PASS': 'OK', 'WARN': 'OK con avisos', 'SKIPPED': 'omitida', 'FAILED': 'FALLIDA', 'NOT_RUN': 'no ejecutada'}


def entrega_md(man, recs, copies, ctx):
    L = [f'# ENTREGA pipeline10 · {man["version"]} · {man["format"]}', '',
         f'**Veredicto: {man["verdict"]}**. Esto es un CANDIDATO de Lab, no un vídeo aprobado ni publicado. '
         'El pipeline no publica, no programa, no usa Metricool ni ElevenLabs.', '',
         f'- Idea: `{man["idea"]}`', f'- Formato: `{man["format"]}`', f'- Commit del código: `{man["git_head"]}`',
         f'- Generado: {man["generated"]}', '', '## Etapas', '', '| etapa | estado | s | motivo |', '|---|---|---|---|']
    for s, r in man['stages'].items():
        L.append(f'| {s} | {ES_STATUS.get(r.get("status"), r.get("status"))} | {r.get("seconds", "")} | {(r.get("reason") or "").replace("|", "/")[:180]} |')
    L += ['', '## Puntuaciones (de checks reales; las partes sin señal automática no tienen número)', '']
    for k, v in man['scores'].items():
        L.append(f'- {k}: {v}')
    if man['format'] and recs['script'].get('summary'):
        vo = recs['script']['summary'].get('voice', {})
        L += ['', '## Voz (solo estimación)', '',
              f'- {vo.get("chars_total")} caracteres ({vo.get("chars_spoken")} hablados + {vo.get("chars_tags")} de etiquetas); '
              f'~{vo.get("credits_estimate")} créditos (SUPUESTO {CREDITS_PER_CHAR} crédito/carácter). NO generada.',
              f'- Duración estimada al ritmo del estilo: {vo.get("estimated_s_at_style_pace")} s (objetivo {vo.get("target_s")} s).']
        if recs['script']['summary'].get('warnings'):
            L += [f'- Aviso: {w}' for w in recs['script']['summary']['warnings']]
    L += ['', '## Archivos del paquete', '']
    for k, v in copies.items():
        L.append(f'- `{os.path.basename(v)}` ({k})')
    L += ['- `manifest.json` (entradas, salidas con sha256, estado, tiempos y versiones de herramientas por etapa)',
          '- `CHECKLIST_HUMANO.md` (lo que falta y debe hacer una persona)', '',
          '## Pendiente de aprobación HUMANA', '']
    L += [f'- **{h["who"]}**: {h["what"]}' for h in man['human_approval_pending']]
    L += ['', '## Cómo reanudar o comparar', '',
          f'```\npython3 -I tools/lab/pipeline/run.py --idea "{man["idea"]}" --format {man["format"]} --out {ctx.root} --resume [--render]\n' +
          (f'python3 -I tools/lab/pipeline/run.py compare {ctx.root}/v{int(man["version"][1:]) - 1:03d} {ctx.root}/{man["version"]}\n'
           if man['version'] != 'v001' else '') + f'python3 -I tools/lab/pipeline/run.py status {ctx.root}\n```', '']
    return '\n'.join(L)


# ================================================================================================ registry
def _p(*keys):
    return lambda a: {k: getattr(a, k) for k in keys}


STAGE_SPECS = {
    # stages.py itself is hashed only into the package record: hashing it into every stage would re-run (and re-render) everything
    # after any edit of this file; the reused tools' own files are what change a stage's result.
    'idea': {'fn': st_idea, 'params': _p('idea', 'format'), 'tools': ['tools/lab/bbintel/situations.json']},
    'play': {'fn': st_play, 'params': lambda a: {'format': a.format, 'turn_budget': bool(getattr(a, 'turn_budget', False))},
             'tools': ['tools/lab/bbintel/text2play.py', 'tools/lab/bbintel/branches.py', 'tools/lab/bbintel/def_avoid.py',
                       'tools/lab/playbook/board_to_play.py', 'tools/lab/motion/turn_budget.py']},
    'gates': {'fn': st_gates, 'params': _p('fix_screens', 'waive'), 'tools': ['tools/lab/playbook/board_to_play.py', 'tools/lab/run_ball_suite.py',
                                                                      'tools/lab/ball/ball_state.py', 'tools/lab/motion/lint_play.py',
                                                                      'tools/lab/motion/feasible.py', 'tools/lab/motion/states.py',
                                                                      'tools/lab/motion/screen_set_fix.py', 'tools/lab/qc/qc2.py',
                                                                      'tools/lab/qc/bb_checks.py', 'template/scripts/test-play.mts']},
    'script': {'fn': st_script, 'params': _p('style', 'format'), 'tools': ['tools/lab/audio/narration_styles.py', 'tools/lab/audio/direct_script.py',
                                                                           'tools/lab/audio/direction_templates.json', 'tools/lab/studio/cost_estimator.py',
                                                                           'tools/lab/studio/cost_assumptions.json']},
    'edit': {'fn': st_edit, 'params': _p('format'), 'tools': ['tools/lab/formats/build_format.py', 'tools/lab/formats/build_format2.py',
                                                              'tools/lab/playbook/pb2v.py', 'tools/lab/research/decision_sim.py']},
    'render': {'fn': st_render, 'params': _p('render'), 'tools': ['template/src/lab/formats/FormatReel.tsx', 'template/src/lab/formats2/Format2.tsx']},
    'qc': {'fn': st_qc, 'params': _p('format', 'waive'), 'tools': ['tools/lab/qc/qc2.py', 'tools/lab/qc/video_score.py', 'tools/lab/qc/visual_qa.py',
                                                          'tools/lab/qc/audio_hook.py', 'tools/lab/qc/bb_checks.py']},
    'package': {'fn': st_package, 'params': _p('idea', 'format'), 'tools': ['tools/lab/pipeline/stages.py', 'tools/lab/pipeline/run.py']},
}
