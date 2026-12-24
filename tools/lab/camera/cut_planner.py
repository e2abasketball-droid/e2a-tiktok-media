#!/usr/bin/env python3
"""E2A Lab cine2: CUT PLANNER. Play + ball events (+ optional narration word timings) -> shot list with cuts, solved cameras.

Owner rules it encodes (06-cameras.md, Point Guard V3 "2 camera families using full 9:16", Visual Standard v1):
  * only the two APPROVED families: `elevated` (wide/high tactical, basket up) and `player` (tight player-height oblique);
    `--experiments` adds the experimental families of smart_camera.FAMILIES, flagged in the output;
  * cuts only ON EVENTS (catch, screen set, shot gather), never during a pass or shot flight (the angle is held from the release
    until after the catch: 06-cameras "keep the same angle until release + 6 frames");
  * minimum shot length (default 1.2 s); consecutive shots change family (no jump cuts);
  * 180-degree rule: across every cut the screen direction of the action line (passer->receiver, else handler->rim) and of the
    court x axis keeps its sign; a candidate yaw that breaks it is rejected;
  * narration never contradicts the picture: a word that names an action ("screen", "pass", "shoot"...) makes the actor of the
    nearest such event a REQUIRED subject of the shot that is on screen while the word is spoken (verified 0 % out of frame).
Each shot camera is solved by smart_camera.solve (v1, or v2 size-aware with --size-target), restricted to the shot's family.

Output JSON:
  shots          Tactical3D episode shots (id, name, at, play 'A', remap, camera, ov3/screen/sfx empty) for a multi-shot episode
  keys           the same cut sequence flattened into ONE shot's camera keys (zero-length 'hold' segment at each cut), for
                 tools/lab/gen_brand3d_props.py --camera-json (use the same --play/--t0/--t1/--dur)
  plan, events, checks (constraint report), reports (per-shot verifier)

  python3 -I tools/lab/camera/cut_planner.py --play horns-rp-a-help --t0 2.2 --t1 10.3 --dur 8.6 [--words words.json]
      [--aspect 9:16|16:9] [--size-target 0.08] [--min-shot 1.2] [--title-until 3.9] --out plan.json
"""
import argparse, json, math, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import smart_camera as sc  # noqa: E402

FLIGHT_TYPES = ('pass', 'shot', 'layup')
CATCH_HOLD = 0.1      # cut this long after the catch (ball secured, 3 frames)
GATHER_LEAD = 0.5     # cut this long before a shot release (gather -> tight shot)
KEYWORDS = {           # narration word -> event kind whose actor must be on screen while it is spoken
    'screen': 'screen', 'screens': 'screen', 'screener': 'screen', 'pick': 'screen',
    'pass': 'pass', 'passes': 'pass', 'kick': 'pass', 'kicks': 'pass', 'skip': 'pass', 'swing': 'pass', 'feed': 'pass',
    'shoot': 'shot', 'shoots': 'shot', 'shot': 'shot', 'three': 'shot', 'layup': 'shot', 'finish': 'shot', 'finishes': 'shot',
    'rim': 'rim', 'basket': 'rim',
}


# --------------------------------------------------------------------------------------------- events
def play_events(play, t0, t1):
    """ball/screen events inside [t0, t1] in play time: release, catch, shot, screen; plus flight intervals"""
    ev, flights = [], []
    for a in play.get('ball', []):
        ty = a.get('type')
        if ty == 'pass' and a['t1'] >= t0 and a['t0'] <= t1:
            ev.append({'t': a['t0'], 'kind': 'release', 'actor': a['from'], 'target': a['to']})
            ev.append({'t': a['t1'], 'kind': 'catch', 'actor': a['to'], 'source': a['from']})
            flights.append((a['t0'], a['t1'], 'pass', a['from'], a['to']))
        elif ty in ('shot', 'layup') and a['t1'] >= t0 and a['t0'] <= t1:
            ev.append({'t': a['t0'], 'kind': 'shot', 'actor': a['player']})
            flights.append((a['t0'], a['t1'], ty, a['player'], 'rim'))
    for pid, acts in sorted((play.get('actions') or {}).items()):
        for a in acts:
            if a.get('type') == 'screen' and t0 <= a.get('from', -1) <= t1:
                ev.append({'t': a['from'], 'kind': 'screen', 'actor': pid, 'until': a.get('to', a['from'])})
    for s in play.get('screens') or []:
        if 'at' in s and t0 <= s['at'] <= t1:
            for x in s.get('screeners', []):
                if x:
                    ev.append({'t': s['at'], 'kind': 'screen', 'actor': x, 'until': s['at'] + 0.5})
    ev.sort(key=lambda e: (e['t'], e['kind'], e['actor']))
    return ev, sorted(flights)


class Clock:
    """linear (or piecewise) remap local <-> play time"""
    def __init__(self, remap):
        self.rm = remap

    def pt(self, lt):
        return sc.remap_pt(self.rm, lt)

    def lt(self, pt):
        rm = self.rm
        if pt <= rm[0][1]:
            return rm[0][0]
        for (a, pa), (b, pb) in zip(rm, rm[1:]):
            if pa <= pt <= pb:
                return a + (b - a) * (pt - pa) / max(1e-9, pb - pa)
        return rm[-1][0]


def in_flight(lt, flights_l, margin=0.0):
    """True if local time lt is strictly inside a flight (release, catch+margin)"""
    return any(a < lt < b + margin for a, b, *_ in flights_l)


# --------------------------------------------------------------------------------------------- VI-aware subjects (Wave E integ3)
VI_DEFAULT_LAYERS = ['roles', 'closeout', 'rotations', 'advantage', 'pnr']
VI_PAD = 0.3          # s: a referenced defender is required this long before his layer fades in and after it fades out
VI_MERGE_GAP = 0.3    # s: two windows of one defender closer than this are merged (no in/out flapping of the subject list)


def vi_refs(play_path, layers, budget=None, hz=30, cache_dir='/tmp/lab/camera'):
    """defender -> [[t0, t1], ...] (play time) while any requested VI layer references him, exactly as VI3D draws it
    (template/scripts/lab/vi-refs.mts runs the same analytics.ts / analytics2.ts timelines, incl. the optional layer budget)"""
    os.makedirs(cache_dir, exist_ok=True)
    st = os.stat(play_path)
    tag = '-'.join(layers) + (f'.b{budget}' if budget is not None else '')
    out = os.path.join(cache_dir, f"{os.path.basename(play_path)[:-5]}.{hz}.{int(st.st_mtime)}.{tag}.virefs.json")
    if not os.path.exists(out):
        cmd = ['node', '--experimental-strip-types', 'scripts/lab/vi-refs.mts', play_path, out, '--layers', ','.join(layers), '--hz', str(hz)]
        if budget is not None:
            cmd += ['--budget', str(budget)]
        subprocess.run(cmd, cwd=os.path.join(sc.ROOT, 'template'), check=True, capture_output=True)
    return json.load(open(out))


def vi_windows(refs_any, pad=VI_PAD, gap=VI_MERGE_GAP, t_max=None):
    """padded, merged windows per defender (deterministic order)"""
    res = {}
    for d in sorted(refs_any):
        ws = sorted([max(0.0, a - pad), (b + pad) if t_max is None else min(t_max, b + pad)] for a, b in refs_any[d])
        m = []
        for w in ws:
            if m and w[0] <= m[-1][1] + gap:
                m[-1][1] = max(m[-1][1], w[1])
            else:
                m.append(list(w))
        res[d] = [[round(a, 3), round(b, 3)] for a, b in m]
    return res


def vi_subject_specs(windows, pa, pb):
    """windowed smart_camera subject specs ('X4@2.1-3.4', play time) for the windows overlapping the shot's play range [pa, pb]"""
    out = []
    for d in sorted(windows):
        for a, b in windows[d]:
            lo, hi = max(a, pa), min(b, pb)
            if hi > lo + 1e-6:
                out.append(f'{d}@{lo:.3f}-{hi:.3f}')
    return out


# --------------------------------------------------------------------------------------------- planning
def candidate_cuts(ev, clock, flights_l, dur, min_shot, words=None):
    cands = []
    for e in ev:
        lt = clock.lt(e['t'])
        if e['kind'] == 'catch':
            cands.append((lt + CATCH_HOLD, 'catch ' + e['actor']))
        elif e['kind'] == 'screen':
            cands.append((lt, 'screen ' + e['actor']))
        elif e['kind'] == 'shot':
            cands.append((lt - GATHER_LEAD, 'gather ' + e['actor']))
    out = []
    for lt, why in cands:
        if words:  # snap to the nearest word start within 0.25 s if that keeps the cut out of any flight
            ws = [w['start'] for w in words if abs(w['start'] - lt) <= 0.25 and not in_flight(w['start'], flights_l, CATCH_HOLD)]
            if ws:
                lt = min(ws, key=lambda x: (abs(x - lt), x))
        if in_flight(lt, flights_l, CATCH_HOLD - 1e-6) or lt < min_shot - 1e-9 or lt > dur - min_shot + 1e-9:
            continue
        out.append((round(lt, 3), why))
    out = sorted(dict(out).items())
    return out


def beat_family(a, b, ev_l, flights_l):
    """family of the beat [a, b): a pass flight or a screen -> elevated (both ends / the screen must read); a shot -> player"""
    has_pass = any(a <= fa < b for fa, fb, ty, *_ in flights_l if ty == 'pass')
    has_screen = any(a <= e['lt'] < b for e in ev_l if e['kind'] == 'screen')
    has_shot = any(a <= e['lt'] + GATHER_LEAD + 1e-6 and e['lt'] < b + 1e-6 for e in ev_l if e['kind'] == 'shot')
    if has_pass or has_screen:
        return 'elevated', 'pass' if has_pass else 'screen'
    if has_shot:
        return 'player', 'shot'
    return 'elevated', 'setup'


def plan_beats(cuts, dur, ev_l, flights_l, min_shot):
    bounds = [0.0] + [c for c, _ in cuts] + [dur]
    whys = ['start'] + [w for _, w in cuts]
    beats = [{'a': bounds[i], 'b': bounds[i + 1], 'cut': whys[i]} for i in range(len(bounds) - 1)]
    for bt in beats:
        bt['family'], bt['reason'] = beat_family(bt['a'], bt['b'], ev_l, flights_l)
    changed = True
    while changed:
        changed = False
        # merge consecutive beats of the same family (a cut between two framings of one family = jump cut)
        for i in range(len(beats) - 1):
            if beats[i]['family'] == beats[i + 1]['family']:
                beats[i]['b'] = beats[i + 1]['b']; beats[i]['reason'] += '+' + beats[i + 1]['reason']
                del beats[i + 1]; changed = True; break
        if changed:
            continue
        # merge a too-short beat into a neighbour (the previous one, or the next for the first beat)
        for i, bt in enumerate(beats):
            if bt['b'] - bt['a'] < min_shot - 1e-9 and len(beats) > 1:
                j = i - 1 if i > 0 else i + 1
                lo, hi = min(i, j), max(i, j)
                keep = beats[lo] if beats[lo]['reason'].startswith('pass') or beats[lo]['family'] == 'elevated' else beats[hi]
                fam, why = keep['family'], keep['reason']
                beats[lo] = {'a': beats[lo]['a'], 'b': beats[hi]['b'], 'cut': beats[lo]['cut'], 'family': fam,
                             'reason': why + '(merged)'}
                del beats[hi]; changed = True; break
    return beats


def shot_subjects(bt, ev_l, flights_l, words_l, play, rim_optional=False):
    """required subjects of one shot: ball + handler, everyone a pass/shot inside the shot involves, the screeners whose screen is
    set in the shot, the rim for a shot; + actors named by the narration while this shot is on screen.
    rim_optional (Wave D integ2, opt-in): in a tight `player` beat the rim of a shot flight is NOT required (the camera may
    frame the shooter tighter; the rim may leave the frame). A rim named by the narration stays required (narration_ok)."""
    subj = ['ball', 'handler']
    links = []
    drop_rim = rim_optional and bt.get('family') == 'player'
    for fa, fb, ty, src, dst in flights_l:
        if fa < bt['b'] and fb > bt['a']:
            subj += [src] + ([dst] if dst != 'rim' else ([] if drop_rim else ['rim']))
    for e in ev_l:
        if e['kind'] == 'screen' and bt['a'] <= e['lt'] < bt['b']:
            subj.append(e['actor'])
    for w in words_l or []:
        mid = (w['start'] + w['end']) / 2
        if not (bt['a'] <= mid < bt['b']):
            continue
        kind = KEYWORDS.get(re.sub(r'[^a-z]', '', w['text'].lower()))
        if not kind:
            continue
        if kind == 'rim':
            subj.append('rim'); links.append({'word': w['text'], 't': w['start'], 'actor': 'rim'}); continue
        evk = {'screen': ('screen',), 'pass': ('release', 'catch'), 'shot': ('shot',)}[kind]
        near = [e for e in ev_l if e['kind'] in evk]
        if near:
            e = min(near, key=lambda e: (abs(e['lt'] - mid), e['lt']))
            ids = [e['actor']] + ([e['target']] if e.get('target') else [])
            subj += ids
            links.append({'word': w['text'], 't': w['start'], 'actor': ','.join(ids)})
    return list(dict.fromkeys(subj)), links


def screen_dir(cam, p, q, aspect):
    a, b = sc.project(cam, p, aspect), sc.project(cam, q, aspect)
    return b[0] - a[0]


def direction_ok(camA, camB, line, aspect, thr=0.05):
    """180-degree rule across a cut: the action line and the court x axis keep their screen-x direction"""
    out = {}
    for name, (p, q) in (('action', line), ('court_x', ((0.0, 7.0, 0.0), (3.0, 7.0, 0.0)))):
        da, db = screen_dir(camA, p, q, aspect), screen_dir(camB, p, q, aspect)
        out[name] = True if (abs(da) < thr or abs(db) < thr) else (da > 0) == (db > 0)
    return all(out.values()), out


def action_line(trk, play, pt, flights):
    """passer -> receiver of the pass nearest to pt, else handler -> rim"""
    if flights:
        fa, fb, ty, src, dst = min(flights, key=lambda f: (min(abs(f[0] - pt), abs(f[1] - pt)), f[0]))
        if ty == 'pass' and abs(fa - pt) < 2.0:
            p, q = trk.pos(src, pt), trk.pos(dst, pt)
            return (p[0], p[1], 1.0), (q[0], q[1], 1.0)
    h = trk.holder(pt, keep=10.0) or 'O1'
    p = trk.pos(h, pt)
    return (p[0], p[1], 1.0), sc.RIM


def sub_remap(remap, a, b):
    """the part [a, b] of a (piecewise linear) remap, shifted to start at 0"""
    pts = [[a, sc.remap_pt(remap, a)]] + [[l, p] for l, p in remap if a < l < b] + [[b, sc.remap_pt(remap, b)]]
    return [[round(l - a, 4), round(p, 4)] for l, p in pts]


def plan(play, t0, t1, dur=None, words=None, aspect='9:16', min_shot=1.2, size_target=None, title_until=0.0, experiments=False,
         fps=30, solve_cameras=True, remap=None, rim_optional=False, vi_subjects=None):
    """remap (optional): piecewise-linear [[lt, pt], ...] (e.g. a slow-motion shot); default linear t0..t1 over dur.
    rim_optional (opt-in, default False = unchanged): the rim is not a required subject of the tight `player` shots.
    vi_subjects (Wave E integ3, opt-in, default None = unchanged): the defenders that the active Visual Intelligence layers reference
    (low man, split, closeout defender, rotating defender, PnR defenders...) become REQUIRED subjects while their layer is on screen
    (+- VI_PAD). Value: True (VI_DEFAULT_LAYERS), a list of layers, or {'layers': [...], 'budget': 2} (the same budget as shot.vi)."""
    pj, ppath = sc.load_play(play)
    trk = sc.Track(sc.dump_frames(ppath)); trk.play = pj
    if remap:
        t0, t1, dur = remap[0][1], remap[-1][1], remap[-1][0]
    dur = dur or (t1 - t0)
    clock = Clock(remap or [[0.0, t0], [dur, t1]])
    ev, flights = play_events(pj, t0, t1)
    ev_l = [{**e, 'lt': round(clock.lt(e['t']), 3)} for e in ev]
    flights_l = [(clock.lt(a), clock.lt(b), ty, s, d) for a, b, ty, s, d in flights]
    words_l = [w for w in (words or []) if w.get('text')]
    vi_cfg, vi_win = None, {}
    if vi_subjects:
        vi_cfg = ({'layers': list(VI_DEFAULT_LAYERS)} if vi_subjects is True else {'layers': list(vi_subjects)} if isinstance(vi_subjects, (list, tuple))
                  else {'layers': list(vi_subjects.get('layers') or VI_DEFAULT_LAYERS), **({'budget': vi_subjects['budget']} if vi_subjects.get('budget') is not None else {})})
        vi_win = vi_windows(vi_refs(ppath, vi_cfg['layers'], vi_cfg.get('budget'), fps)['any'], t_max=pj.get('duration'))
    cuts = candidate_cuts(ev, clock, flights_l, dur, min_shot, words_l)
    beats = plan_beats(cuts, dur, ev_l, flights_l, min_shot)
    shots, reports, links_all, dir_checks = [], [], [], []
    prev_end_cam = None
    for i, bt in enumerate(beats):
        subj, links = shot_subjects(bt, ev_l, flights_l, words_l, pj, rim_optional)
        if vi_win:
            subj = subj + vi_subject_specs(vi_win, clock.pt(bt['a']), clock.pt(bt['b']))
        links_all += [{**l, 'shot': f's{i}'} for l in links]
        fam = bt['family']
        fams = [fam] + ([f for f, v in sc.FAMILIES.items() if not v['approved'] and experiments])
        a, b = bt['a'], bt['b']
        sd = round(b - a, 3)
        sremap = sub_remap(clock.rm, a, b)
        rec = {'id': f's{i}', 'at': round(a, 3), 'dur': sd, 'family': fam, 'reason': bt['reason'], 'cut_on': bt['cut'],
               'subjects': subj, 'remap': sremap}
        if solve_cameras:
            tu = max(0.0, title_until - a)
            yaws_all = sorted({y for f in fams for y in sc.FAMILIES[f]['yaws']}, key=lambda y: (abs(y), y))
            tried, res = [], None
            for attempt in range(len(yaws_all)):
                allowed = [y for y in yaws_all if y not in tried]
                r = sc.solve(play, sremap[0][1], sremap[-1][1], sd, aspect, 'kickout', subj, fams, title_until=tu,
                             size_target=size_target, yaws=allowed, fps=fps, remap=sremap)
                if prev_end_cam is None:
                    res = r; break
                start_cam = sc.cam_at(pj, r['keys'], 0.0, sremap[0][1])
                line = action_line(trk, pj, sremap[0][1], flights)
                ok, detail = direction_ok(prev_end_cam, start_cam, line, sc.ASPECTS[aspect])
                if ok or not allowed:
                    res = r; dir_checks.append({'cut': f's{i-1}->s{i}', 'at': round(a, 3), 'ok': ok, **detail,
                                                'yaw_before': prev_end_cam['yaw'], 'yaw_after': start_cam['yaw']}); break
                tried.append(r['chosen']['yaw'])
                res = r
            rec.update({'camera': res['keys'], 'chosen': res['chosen']})
            reports.append({'id': rec['id'], **res['report']})
            prev_end_cam = sc.cam_at(pj, res['keys'], sd, sremap[-1][1])
        shots.append(rec)
    out = {'play': pj['id'], 't0': t0, 't1': t1, 'dur': dur, 'remap': clock.rm, 'aspect': aspect, 'mode': 'v2' if size_target else 'v1',
           'size_target': size_target, 'min_shot': min_shot, 'events': ev_l,
           'flights': [{'from': round(a, 3), 'to': round(b, 3), 'type': ty, 'src': s, 'dst': d} for a, b, ty, s, d in flights_l],
           'candidate_cuts': cuts, 'plan': shots, 'narration_links': links_all, 'direction_checks': dir_checks, 'reports': reports}
    if rim_optional:
        out['rim_optional'] = True          # key only when the opt-in is on: default output unchanged
    if vi_cfg:
        out['vi_subjects'] = {**vi_cfg, 'windows': vi_win, 'pad': VI_PAD}   # key only when the opt-in is on
    if solve_cameras:
        out['shots'] = episode_shots(shots)
        out['keys'] = flatten_keys(shots, fps)
    out['checks'] = check_plan(out, fps)
    return out


# --------------------------------------------------------------------------------------------- outputs + checks
def episode_shots(shots):
    return [{'id': s['id'], 'name': f"cut planner: {s['family']} ({s['reason']})", 'at': s['at'], 'play': 'A', 'remap': s['remap'],
             'camera': s['camera'], 'ov3': [], 'screen': [], 'sfx': []} for s in shots]


def flatten_keys(shots, fps=30):
    """one shot's camera keys reproducing the cut sequence: shot k keys shifted by its start; its first key sits AT the cut, at the
    same time as the previous shot's last key, with ease 'hold'. camera3d.ts camera3At takes the first segment with
    a.at <= lt <= b.at: at lt == cut the zero-length hold segment shows the previous rig, any lt > cut is inside shot k -> clean cut,
    each shot's own interpolation unchanged."""
    out = []
    for i, s in enumerate(shots):
        for j, k in enumerate(s['camera']):
            kk = json.loads(json.dumps(k))
            kk['at'] = round(s['at'] + k['at'], 4)
            if i > 0 and j == 0:
                kk['ease'] = 'hold'
            elif i == 0 and j == 0:
                kk.pop('ease', None)
            out.append(kk)
    # the last key of a shot must sit at its end so that the hold segment shows that rig until the cut
    return out


def check_plan(p, fps=30):
    shots = p['plan']
    fl = [(f['from'], f['to']) for f in p['flights']]
    cuts = [s['at'] for s in shots[1:]]
    res = {
        'min_shot_ok': all(s['dur'] >= p['min_shot'] - 1e-6 for s in shots) if len(shots) > 1 else True,
        'no_cut_in_flight': all(not (a < c < b + CATCH_HOLD - 1e-6) for c in cuts for a, b in fl),
        'families_approved': all(sc.FAMILIES[s.get('chosen', {}).get('family', s['family'])]['approved'] for s in shots),
        'alternating_families': all(x['family'] != y['family'] for x, y in zip(shots, shots[1:])),
        'covers_range': abs(shots[0]['at']) < 1e-9 and abs(shots[-1]['at'] + shots[-1]['dur'] - p['dur']) < 1e-6,
        'screen_direction_ok': all(d['ok'] for d in p['direction_checks']),
    }
    if p['reports']:
        res['subjects_in_frame'] = all(r['pct_out_frame'] == 0 for r in p['reports'])
        res['subjects_in_safe'] = all((r['pct_core_out_safe'] if p['mode'] == 'v2' else r['pct_out_safe']) == 0 for r in p['reports'])
        # narration never contradicts the picture: each named actor is a subject of the shot on screen at the word
        res['narration_ok'] = all(any(a in next(s for s in shots if s['id'] == l['shot'])['subjects'] for a in l['actor'].split(','))
                                  for l in p['narration_links']) and res['subjects_in_frame']
    res['pass'] = all(res.values())
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--play', required=True); ap.add_argument('--t0', type=float, required=True); ap.add_argument('--t1', type=float, required=True)
    ap.add_argument('--dur', type=float); ap.add_argument('--words', help='narration words JSON [{text,start,end}] in shot-local seconds')
    ap.add_argument('--aspect', default='9:16', choices=list(sc.ASPECTS)); ap.add_argument('--min-shot', type=float, default=1.2)
    ap.add_argument('--size-target', type=float); ap.add_argument('--title-until', type=float, default=0.0)
    ap.add_argument('--experiments', action='store_true'); ap.add_argument('--out', required=True)
    ap.add_argument('--rim-optional', action='store_true', help='tight player shots do not require the rim (default: required)')
    ap.add_argument('--vi-subjects', nargs='?', const=','.join(VI_DEFAULT_LAYERS), default=None, metavar='LAYERS',
                    help='frame the defenders the active VI layers reference (default layers: %(const)s); default off')
    ap.add_argument('--vi-budget', type=int, help='with --vi-subjects: the shot.vi layer budget (only budgeted layers count)')
    a = ap.parse_args()
    vis = ({'layers': a.vi_subjects.split(','), 'budget': a.vi_budget} if a.vi_subjects else None)
    words = json.load(open(a.words)) if a.words else None
    p = plan(a.play, a.t0, a.t1, a.dur, words, a.aspect, a.min_shot, a.size_target, a.title_until, a.experiments,
             rim_optional=a.rim_optional, vi_subjects=vis)
    json.dump(p, open(a.out, 'w'), indent=1)
    for s in p['plan']:
        c = s.get('chosen', {})
        print(f"{s['id']} at {s['at']:5.2f} dur {s['dur']:4.2f} {s['family']:8s} cut_on={s['cut_on']:12s} subjects={','.join(s['subjects'])} "
              f"yaw={c.get('yaw')} pitch={c.get('pitch')} fov={c.get('fov')}")
    print('checks', json.dumps(p['checks']))
    sys.exit(0 if p['checks']['pass'] else 1)


if __name__ == '__main__':
    main()
