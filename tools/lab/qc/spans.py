#!/usr/bin/env python3
"""E2A QC time spans (Innovation Lab S2 wave 6, team H qaspan). OPT-IN: without a spans file every tool behaves as before.

Three weaknesses of the wave-4 kind profiles, fixed here:
 (a) MIXED videos (3D plates + 2D board + dark end cards: formats EURO / DETAIL / MIND, MG2Gallery, white-label Vantryx)
     had ONE kind for the whole file, so the 3D floor gate fired on the board / card spans and DESIGNED blacks / blinks
     (transition demos, cut-to-black between brand cards) were scored as ERROR. A spans file declares
       kind_spans : [{"t0", "t1", "kind", "label"}]   kind = a video_profiles kind or 'card' (title / end card)
       designed   : [{"t0", "t1", "checks": ["BLACK_FRAMES", "RT_BLACK", ...] (fnmatch, '*' = every video check), "why"}]
     A video-time finding becomes N/A ONLY for the part of it that lies inside such spans (frame-exact for FLOOR_BAD_FRAMES,
     whose full frame list is re-measured with the production gate's own criterion; interval-based for the others, with a
     1.5-frame tolerance). The part outside stays ERROR. Nothing is deleted: N/A findings keep every field + 'na_reason'.
 (b) PLAY checks analysed the whole play even when the demo shows a few seconds. play_windows declares, per play key,
       [{"p0", "p1", "v0", "v1"}]  play seconds p0..p1 are shown at video seconds v0..v1 (rate = (v1-v0)/(p1-p0))
     Play-time findings that do not touch a window (+- PLAY_PAD s) move to 'outside_shown' (reported, not scored);
     untimed play findings (t0 = t1 = 0 from whole-play validators) are KEPT (conservative) and flagged. Per-minute
     normalisation then uses the SHOWN play seconds. Kept findings get 'video_t0' / 'video_t1'.
 (c) is in video_score.py (engine_isolation): every engine solve is one node process per play.

Derive a spans file from the comps' own props (no guessing): `python3 -I tools/lab/qc/spans.py derive --props P --format
format2|formatreel|demo3d [--key K]` prints JSON for the manifest entry's "spans" field.
SIDECARS (qcfix, wave 7): the builders write the same JSON automatically next to what they make (X.mp4 -> X.spans.json,
X.props.json -> X.spans.json): build_format.py (+ --render), build_format2.py (props_master + every Format2 render),
demo3d/gen_showcase.py (showcase.spans.json), right3d/gen_episode.py (episode.spans.json, --format episode), pipeline render
stage (FormatReel / Format2) and studio/client_flow.py (club render). Play keys are the PLAY IDS (a manifest may remap them).
"""
import argparse
import fnmatch
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import video_profiles as VP  # noqa: E402

PLAY_PAD = 0.1          # s: a play finding within this distance of a shown window counts as shown
FRAME_TOL = 1.5         # frames of slack when deciding that an interval finding lies inside N/A spans
CARD = {'desc': 'title / end card (dark scrim, text, logo)', 'na_checks': dict(VP._FLOOR_CHECKS)}
SPAN_KINDS = tuple(VP.KINDS) + ('card',)
UNTIMED_SOURCES = ('e2a_ball_control.py', 'e2a_ball_rules_ext.py')


# ------------------------------------------------------------------ parsing
def load(spec):
    """spec: dict, a JSON path or None -> normalised dict {kind_spans, designed, play_windows} (or None)."""
    if not spec:
        return None
    d = json.load(open(spec)) if isinstance(spec, str) else spec
    ks = [dict(t0=float(s['t0']), t1=float(s['t1']), kind=s['kind'], label=s.get('label', '')) for s in d.get('kind_spans', [])]
    for s in ks:
        if s['kind'] not in SPAN_KINDS:
            raise ValueError(f"span kind {s['kind']!r}: one of {SPAN_KINDS}")
        if s['t1'] <= s['t0']:
            raise ValueError(f'empty span {s}')
    ds = [dict(t0=float(s['t0']), t1=float(s['t1']), checks=list(s.get('checks') or ['*']), why=s['why']) for s in d.get('designed', [])]
    for s in ds:
        if not s['why']:
            raise ValueError('every designed span needs a "why"')
    pw = {}
    for k, W in (d.get('play_windows') or {}).items():
        pw[k] = []
        for w in W:
            w = dict(p0=float(w['p0']), p1=float(w['p1']), v0=float(w['v0']), v1=float(w['v1']))
            if w['p1'] < w['p0']:          # a rewind shows the same play stretch backwards
                w['p0'], w['p1'] = w['p1'], w['p0']
                w['reversed'] = True
            pw[k].append(w)
    return {'kind_spans': ks, 'designed': ds, 'play_windows': pw, 'source': d.get('source', '')}


def span_na_reason(span, check):
    if span['kind'] == 'card':
        prof = CARD
    else:
        prof = VP.profile(span['kind'])
    r = VP.na_reason(prof, check)
    return f"{span['t0']:.2f}-{span['t1']:.2f} s is {span['kind']} ({span['label'] or prof['desc']}): {r}" if r else None


def na_intervals(sp, check):
    """[(t0, t1, reason)] where `check` does not apply / is designed, for this spans spec."""
    out = []
    for s in sp['kind_spans']:
        r = span_na_reason(s, check)
        if r:
            out.append((s['t0'], s['t1'], 'SPAN ' + r))
    for s in sp['designed']:
        if any(fnmatch.fnmatchcase(check, p) for p in s['checks']):
            out.append((s['t0'], s['t1'], f"DESIGNED {s['t0']:.2f}-{s['t1']:.2f} s: {s['why']}"))
    return out


def _covered(t0, t1, iv, tol):
    """is [t0, t1] inside the union of iv (with tol)? returns (fully, any, reasons)"""
    hit = [x for x in iv if x[0] - tol <= t1 and x[1] + tol >= t0]
    if not hit:
        return False, False, []
    segs = sorted((a - tol, b + tol) for a, b, _ in hit)
    cur = t0
    for a, b in segs:
        if a > cur:
            break
        cur = max(cur, b)
    return cur >= t1, True, sorted({r for *_, r in hit})


# ------------------------------------------------------------------ (a) video-time findings
def rt_black_stretches(note):
    return [(float(a), float(b)) for a, b in re.findall(r"\('([\d.]+)',\s*'([\d.]+)'\)", note or '')]


def classify_video(findings, sp, fps=30.0, floor_frames=None):
    """(keep, na). floor_frames: the FULL bad-frame list of the floor gate (see floor_bad_frames) to split
    FLOOR_BAD_FRAMES frame by frame; without it the finding's own t0..t1 interval is used."""
    if not sp:
        return list(findings), []
    tol = FRAME_TOL / fps
    keep, na = [], []
    for f in findings:
        iv = na_intervals(sp, f['check'])
        untimed = not f.get('t0') and not f.get('t1') and f['check'] != 'RT_BLACK'
        if not iv or untimed:      # whole-video findings (no time) are left to the video's own kind profile
            keep.append(f)
            continue
        if f['check'] == 'FLOOR_BAD_FRAMES' and floor_frames is not None:
            inside = {}
            out = []
            for i in floor_frames:
                t = i / fps
                rs = [r for a, b, r in iv if a - tol <= t <= b + tol]
                if rs:
                    inside.setdefault(rs[0], []).append(i)
                else:
                    out.append(i)
            for r, fr in inside.items():
                na.append(dict(f, value=len(fr), t0=round(fr[0] / fps, 3), t1=round(fr[-1] / fps, 3), na_reason=r,
                               note=f"{len(fr)} dark/tiled frames f{fr[0]}-f{fr[-1]} inside a declared span"))
            for a, b in runs(out):
                keep.append(dict(f, value=b - a + 1, t0=round(a / fps, 3), t1=round(b / fps, 3),
                                 note=f"{b - a + 1} dark/tiled frames f{a}-f{b} OUTSIDE every declared span (full list re-measured)"))
            continue
        if f['check'] == 'RT_BLACK' and not (f.get('t0') or f.get('t1')):
            st = rt_black_stretches(f.get('note'))
            if st:
                cov = [_covered(a, b, iv, tol) for a, b in st]
                left = [s for s, c in zip(st, cov) if not c[0]]
                if not left:
                    na.append(dict(f, na_reason='; '.join(sorted({r for c in cov for r in c[2]}))))
                else:
                    keep.append(dict(f, note=f"{f['note']} [still outside declared spans: {left}]"))
                continue
        full, anyhit, rs = _covered(float(f.get('t0') or 0), float(f.get('t1') or 0), iv, tol)
        if full:
            na.append(dict(f, na_reason='; '.join(rs)))
        elif anyhit:
            keep.append(dict(f, note=f"{f.get('note', '')} [only PARTLY inside a declared span: kept]"))
        else:
            keep.append(f)
    return keep, na


def runs(idx):
    idx = sorted(idx)
    out = []
    for i in idx:
        if out and i == out[-1][1] + 1:
            out[-1][1] = i
        else:
            out.append([i, i])
    return [tuple(x) for x in out]


def floor_bad_frames(mp4):
    """The FULL list of dark / tiled frames with the exact criterion of template/scripts/qc-floor-flicker.py (whose report
    keeps only the first 50 frames, so its t1 is wrong on long runs). Tested against the gate (same count, same first 50)."""
    import numpy as np
    W, H = 270, 480
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', mp4, '-vf', f'scale={W}:{H}:flags=area', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                         capture_output=True, check=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
    g = fr[..., 0] * 0.299 + fr[..., 1] * 0.587 + fr[..., 2] * 0.114
    small = g[:, ::2, ::2]
    hh = small.shape[1]
    p = hh // 5
    r0, r1 = int(hh * 0.31), int(hh * 0.94)
    return [i for i in range(len(fr)) if small[i, r0:r1].mean() < 60 or np.abs(small[i, :p * 4] - small[i, p:p * 5]).mean() < 6]


# ------------------------------------------------------------------ (b) play windows
def shown_seconds(windows):
    """union length of the shown play stretches (seconds of PLAY time)"""
    segs = sorted((w['p0'], w['p1']) for w in windows)
    tot, cur = 0.0, None
    for a, b in segs:
        if cur is None or a > cur[1]:
            if cur:
                tot += cur[1] - cur[0]
            cur = [a, b]
        else:
            cur[1] = max(cur[1], b)
    if cur:
        tot += cur[1] - cur[0]
    return tot


def to_video(t, windows):
    for w in windows:
        if w['p0'] - PLAY_PAD <= t <= w['p1'] + PLAY_PAD:
            if w['p1'] - w['p0'] < 1e-9:
                return round(w['v0'], 3)
            k = (min(max(t, w['p0']), w['p1']) - w['p0']) / (w['p1'] - w['p0'])
            return round(w['v1'] - k * (w['v1'] - w['v0']) if w.get('reversed') else w['v0'] + k * (w['v1'] - w['v0']), 3)
    return None


def restrict_play(findings, windows):
    """(kept, outside). windows: this play's list. Empty / None windows = no restriction (legacy)."""
    if not windows:
        return list(findings), []
    kept, outside = [], []
    for f in findings:
        t0, t1 = f.get('t0'), f.get('t1')
        if (not t0 and not t1) and f.get('source') in UNTIMED_SOURCES or (t0 is None and t1 is None):
            kept.append(dict(f, untimed=True))
            continue
        t0 = float(t0 or 0)
        t1 = float(t1 if t1 is not None else t0)
        if any(w['p0'] - PLAY_PAD <= t1 and w['p1'] + PLAY_PAD >= t0 for w in windows):
            a = to_video(max(t0, min(w['p0'] for w in windows)), windows)
            kept.append(dict(f, video_t0=a, video_t1=to_video(t1, windows)))
        else:
            outside.append(f)
    return kept, outside


# ------------------------------------------------------------------ derive from comp props (no guessing)
def from_format2(props, key):
    """Format2 (EURO / DETAIL / MIND): segs [{t0,t1,plate: still|board|seq, pt0, pt1, dim}], cards [{t0,t1,type}]."""
    ks, pw = [], []
    for s in props['segs']:
        kind = 'silent_2d_prototype' if s['plate'] == 'board' else 'silent_3d_prototype'
        ks.append({'t0': s['t0'], 't1': s['t1'], 'kind': kind, 'label': f"{s['plate']} plate" + (f" dim {s['dim']}" if s.get('dim') else '')})
        if abs(s['pt1'] - s['pt0']) > 1e-6:
            pw.append({'p0': s['pt0'], 'p1': s['pt1'], 'v0': s['t0'], 'v1': s['t1']})
    for c in props.get('cards', []):
        if c['type'] in ('end', 'cinematic'):
            ks.append({'t0': round(c['t0'], 3), 't1': round(c['t1'], 3), 'kind': 'card', 'label': f"{c['type']} card"})
    return {'kind_spans': ks, 'designed': [], 'play_windows': {key: pw}, 'source': 'derived from Format2 props segs + cards'}


def from_formatreel(props, keymap=None):
    """FormatReel (IQ / WRONG-RIGHT / THREE, P10, white-label): plates [{start,end,play,t0,t1}], cards [{start,end}], fx."""
    pw = {}
    keymap = keymap or {}
    for p in props['plates']:
        if abs(p['t1'] - p['t0']) > 1e-6:
            pw.setdefault(keymap.get(p['play'], p['play']), []).append({'p0': p['t0'], 'p1': p['t1'], 'v0': p['start'], 'v1': p['end']})
    c = props.get('compare')
    if c:     # WRONG vs RIGHT: wrong clip from compare.start; right clip after switchAt + hold + rewind (mg2/compare.tsx compareTimeline)
        for side, off in (('wrong', c['start']), ('right', c['start'] + c['switchAt'] + c.get('hold', 0) + c.get('rewind', 0))):
            for p in (c.get(side) or {}).get('plates', []):
                if abs(p['t1'] - p['t0']) > 1e-6:
                    pw.setdefault(keymap.get(p['play'], p['play']), []).append(
                        {'p0': p['t0'], 'p1': p['t1'], 'v0': round(off + p['start'], 3), 'v1': round(min(c['end'], off + p['end']), 3)})
    ks =[{'t0': c['start'], 't1': c['end'], 'kind': 'card', 'label': c.get('kind') or c.get('type') or 'card'} for c in props.get('cards', [])]
    return {'kind_spans': ks, 'designed': [], 'play_windows': pw, 'source': 'derived from FormatReel props plates + cards'}


def from_demo3d(meta, key):
    """gen_showcase meta: shots [{at, remap: [[local, play], ...]}], dur."""
    pw = []
    sh = meta['shots']
    for i, s in enumerate(sh):
        end = sh[i + 1]['at'] if i + 1 < len(sh) else meta['dur']
        r = s['remap']
        for (l0, q0), (l1, q1) in zip(r[:-1], r[1:]):
            if abs(q1 - q0) > 1e-6:
                pw.append({'p0': q0, 'p1': q1, 'v0': s['at'] + l0, 'v1': min(end, s['at'] + l1)})
    return {'kind_spans': [], 'designed': [], 'play_windows': {key: pw}, 'source': 'derived from gen_showcase meta shot remaps'}


def from_episode(meta, keymap=None):
    """right3d gen_episode meta (several plays): plays {letter: id}, shots [{at, play: letter, remap}], dur.
    Windows go under the play id (or keymap[letter] when given); a rewind shot (remap going backwards) is a reversed window."""
    pw = {}
    km = keymap if keymap is not None else dict(meta.get('plays') or {})
    sh = meta['shots']
    for i, s in enumerate(sh):
        end = sh[i + 1]['at'] if i + 1 < len(sh) else meta['dur']
        key = km.get(s['play'], s['play'])
        r = s['remap']
        for (l0, q0), (l1, q1) in zip(r[:-1], r[1:]):
            if abs(q1 - q0) > 1e-6:
                pw.setdefault(key, []).append({'p0': q0, 'p1': q1, 'v0': s['at'] + l0, 'v1': min(end, s['at'] + l1)})
    return {'kind_spans': [], 'designed': [], 'play_windows': pw, 'source': 'derived from gen_episode meta shot remaps (per play)'}


FORMATS = ('format2', 'formatreel', 'demo3d', 'episode')


def derive(props, fmt, key=None, keymap=None):
    """the exact dict `spans.py derive` prints for these props (validated with load())."""
    if fmt == 'format2':
        r = from_format2(props, key or 'P')
    elif fmt == 'demo3d':
        r = from_demo3d(props, key or 'P')
    elif fmt == 'episode':
        r = from_episode(props, keymap or None)
    elif fmt == 'formatreel':
        r = from_formatreel(props, keymap or {})
    else:
        raise ValueError(f'format {fmt!r}: one of {FORMATS}')
    load(r)    # validate
    return r


def dumps(r):
    return json.dumps(r, indent=1) + '\n'


def sidecar_path(target):
    """X.mp4 -> X.spans.json ; X.props.json / X.json -> X.spans.json (next to the render / the props it describes)"""
    base, _ = os.path.splitext(target)
    if base.endswith('.props'):
        base = base[:-len('.props')]
    return base + '.spans.json'


def write_sidecar(target, props, fmt, key=None, keymap=None, quiet=False):
    """always-on QC sidecar (qcfix wave 7): writes sidecar_path(target) with exactly what `spans.py derive` prints for the same
    props / format / key / keymap. `props` = dict or JSON path. Never raises: a sidecar must not break a render (returns None
    and prints a warning instead)."""
    try:
        P = json.load(open(props)) if isinstance(props, str) else props
        out = sidecar_path(target)
        txt = dumps(derive(P, fmt, key, keymap))      # derive first: no empty / partial sidecar on a bad props file
        with open(out, 'w') as f:
            f.write(txt)
        return out
    except Exception as e:     # noqa: BLE001
        if not quiet:
            print(f'[spans] sidecar not written for {target}: {type(e).__name__}: {e}', file=sys.stderr)
        return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    d = sub.add_parser('derive')
    d.add_argument('--props', required=True)
    d.add_argument('--format', required=True, choices=list(FORMATS))
    d.add_argument('--key', help='play key for format2 / demo3d')
    d.add_argument('--keymap', nargs='*', help='formatreel: playId=KEY ; episode: letter=KEY (default: the meta plays ids)')
    d.add_argument('--write', metavar='TARGET', help='also write the sidecar next to TARGET (X.mp4 -> X.spans.json)')
    a = ap.parse_args()
    P = json.load(open(a.props))
    r = derive(P, a.format, a.key, dict(kv.split('=', 1) for kv in (a.keymap or [])))
    print(json.dumps(r, indent=1))
    if a.write:
        with open(sidecar_path(a.write), 'w') as f:
            f.write(dumps(r))


if __name__ == '__main__':
    main()
