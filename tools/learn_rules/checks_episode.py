"""Episode-level checks (MASTER PROMPT v2 §21 C numbers, D visual, E audio) on props.json. Detect only.

Times reported in MASTER seconds (shot.at + local time of the shot remap).
"""
import json
import math
import os
import re
import subprocess

from .model import RIM, dist, frange
from .rules import Finding

STOP = set('a an the and or of to in on at for with your you we is are it its this that how what when why who into from by be as not no do does vs v'.split())
TEXT_KINDS_IGNORED = ('bug', 'progress', 'legend', 'legend2', 'diagram')
NV_RE = re.compile(r'\b(\d)\s*(?:V|VS|ON|-ON-|V\.|AGAINST)\s*(\d)\b', re.I)


def norm(w):
    return re.sub(r'[^a-z0-9]', '', w.lower())


def content_tokens(text):
    return [t for t in (norm(x) for x in re.split(r'[\s\-/·:,.!?]+', text or '')) if t and t not in STOP]


def tok_match(a, b):
    if a == b:
        return True
    n = min(len(a), len(b), 5)
    return n >= 4 and a[:n] == b[:n]


# ---------------------------------------------------------------- D. VISUAL
def check_overlays(ep):
    out = []
    for s in ep.shots:
        play = ep.play_of(s)
        at, end = ep.shot_span(s)
        L = end - at
        ids = set(play.tracks) if play else None
        for ov in (s.get('ov3') or []) + (s.get('screen') or []):
            names = [ov.get(k) for k in ('player', 'src', 'dst', 'a', 'b', 'target') if isinstance(ov.get(k), str)]
            for k in ('players', 'group'):
                if isinstance(ov.get(k), list):
                    names += [x for x in ov[k] if isinstance(x, str)]
            if ids is not None:
                for n in names:
                    if re.fullmatch(r'[OX]\d', n) and n not in ids:
                        out.append(Finding('OV_UNKNOWN_PLAYER', s.get('id', '?'), n, at + ov.get('from', 0), at + ov.get('to', 0),
                                           '%s names %s, not in play %s' % (ov.get('type'), n, play.id), master=at + ov.get('from', 0)))
            f, t = ov.get('from'), ov.get('to')
            if isinstance(f, (int, float)) and isinstance(t, (int, float)) and (f < -0.05 or t > L + 0.1):
                out.append(Finding('OV_OUTSIDE_SHOT', s.get('id', '?'), ov.get('player'), at + f, at + t,
                                   '%s window %.2f-%.2f outside the shot (0-%.2f)' % (ov.get('type'), f, t, L), master=at + f))
            if play and ov.get('type') == 'passDash' and isinstance(f, (int, float)) and ov.get('src') in play.tracks:
                tp = ep.local_to_play(s, max(0.0, f))
                src, p0 = ov['src'], ov.get('t0', 0)
                has = play.holder(tp) == src or any(e.get('from') == src and e['t0'] - 0.3 <= tp <= e['t1'] for e in play.events('pass'))
                later_pass = p0 > tp + 0.05
                if not has and later_pass:
                    out.append(Finding('OV_PREMATURE', s.get('id', '?'), src, at + f, at + f,
                                       'pass line %s->%s drawn at play %.2f, %s gets the ball later' % (src, ov.get('dst'), tp, src), master=at + f))
    return out


def check_texts(ep):
    out = []
    texts = [x for x in ep.text_items() if x[3] not in TEXT_KINDS_IGNORED]
    # overload: > 3 text items at once (a panel with its lines = one item; chapter + its tag = one item)
    boxes = [(float(i.get('from', 0)), float(i.get('to', 0)), i.get('type'), str(i.get('title') or i.get('heading') or i.get('text') or i.get('label') or ''))
             for i in ep.items if i.get('type') not in TEXT_KINDS_IGNORED + ('tag', 'intro', 'outro')]
    for s in ep.shots:
        at = float(s.get('at', 0))
        for sc in s.get('screen') or []:
            if sc.get('text'):
                boxes.append((at + sc.get('from', 0), at + sc.get('to', 0), 'pin', sc['text']))
    last = -1e9
    for t in sorted(set(b[0] for b in boxes)):
        on = [b for b in boxes if b[0] <= t + 0.01 < b[1]]
        if len(on) > 3 and t > last + 2:
            out.append(Finding('TEXT_OVERLOAD', 'texts', None, t, t, '%d text items on screen: %s' % (len(on), ' | '.join(sorted('%s:%s' % (b[2], b[3][:20]) for b in on))), master=t))
            last = t
    # MISTAKE -> correction shown in video
    verdicts = sorted([it for it in ep.items if it.get('type') == 'verdict'], key=lambda i: i.get('from', 0))
    for i, v in enumerate(verdicts):
        title = (v.get('title') or v.get('text') or '').upper()
        if 'MISTAKE' not in title:
            continue
        nxt = verdicts[i + 1] if i + 1 < len(verdicts) else None
        nt = (nxt.get('title') or nxt.get('text') or '').upper() if nxt else ''
        if not nxt or 'MISTAKE' in nt or 'ANSWER' in nt or nxt.get('from', 0) - v.get('from', 0) > 40:
            out.append(Finding('MISTAKE_NO_SOLUTION', 'verdict', None, v.get('from'), v.get('to'), '%s has no correction right after it' % title, master=v.get('from')))
            continue
        moving = any(_shot_moves(ep, s, nxt.get('from', 0), nxt.get('to', 0)) for s in ep.shots)
        if not moving:
            out.append(Finding('MISTAKE_NO_SOLUTION', 'verdict', None, nxt.get('from'), nxt.get('to'), 'the correction of %s is a still / text only (no play runs)' % title, master=nxt.get('from')))
    for t0, t1, text, kind in texts:
        if re.search(r'\bFIXED\b', text):
            out.append(Finding('FIXED_WORD', kind or 'text', None, t0, t1, '"%s": use "The correction", "The right rotation", "Here\'s the adjustment"...' % text[:40], master=t0))
    nfix = sum(1 for w in ep.words if norm(w.get('text', '')) == 'fixed')
    if nfix >= 3:
        out.append(Finding('FIXED_WORD', 'narration', None, None, None, '"fixed" spoken %d times: vary the wording (§17)' % nfix))
    # highlights that fire without their words being spoken (word-match sync, §20)
    for it in ep.items:
        if it.get('type') not in ('point', 'summary'):
            continue
        prev_at = None
        for x in it.get('items') or []:
            if not isinstance(x, dict) or 'at' not in x or not x.get('text'):
                continue
            staggered = prev_at is not None and x['at'] - prev_at < 0.7     # a list that builds by itself, not a word cue
            prev_at = x['at']
            if staggered:
                continue
            toks = content_tokens(x['text'])
            if not toks:
                continue
            spoken = [norm(w.get('text', '')) for w in ep.words_in(x['at'] - 2.0, x['at'] + 2.5)]
            if spoken and not any(tok_match(a, b) for a in toks for b in spoken):
                out.append(Finding('TRIGGER_DUP', it.get('type'), None, x['at'], x['at'],
                                   '"%s" lights up while the voice says "%s"' % (x['text'][:30], ' '.join(w.get('text', '') for w in ep.words_in(x['at'] - 0.6, x['at'] + 0.9))[:50]), master=x['at']))
    return out


def _shot_moves(ep, s, t0, t1):
    at, end = ep.shot_span(s)
    if end < t0 or at > t1:
        return False
    rm = s.get('remap') or []
    for a, b in zip(rm, rm[1:]):
        m0, m1 = at + a[0], at + b[0]
        if m1 >= t0 and m0 <= t1 and abs(b[1] - a[1]) > 0.2:
            return True
    return False


# ---------------------------------------------------------------- C. numbers labels
def _counts(play, t):
    """three readings of 'the players involved' at play time t: ahead of the ball (toward the rim), within 6 m of the
    ball, inside a 4 m corridor ball -> rim. A label is accepted if any reading matches it."""
    bp = play.ball_pos(t)
    if bp is None:
        return []
    from .model import seg_point_dist
    lim = dist(bp, RIM) + 1.0
    ahead = (sum(1 for x in play.O if dist(play.p(x, t), RIM) <= lim), sum(1 for x in play.X if dist(play.p(x, t), RIM) <= lim))
    near = (sum(1 for x in play.O if dist(play.p(x, t), bp) <= 6.0), sum(1 for x in play.X if dist(play.p(x, t), bp) <= 6.0))
    lane = (sum(1 for x in play.O if seg_point_dist(play.p(x, t), bp, RIM)[0] <= 4.0),
            sum(1 for x in play.X if seg_point_dist(play.p(x, t), bp, RIM)[0] <= 4.0))
    return [ahead, near, lane]


def check_numbers(ep):
    out = []
    for t0, t1, text, kind in ep.text_items():
        m = NV_RE.search(text or '')
        if not m:
            continue
        want = (int(m.group(1)), int(m.group(2)))
        seen, ok = [], False
        for t in frange(t0, max(t0, min(t1, t0 + 6.0)), 0.2):
            s = ep.shot_at(t)
            play = ep.play_of(s) if s else None
            if not play:
                continue
            got = _counts(play, ep.local_to_play(s, t - float(s.get('at', 0))))
            if not got:
                continue
            seen.append(got[0])
            if want in got:
                ok = True
                break
        if seen and not ok:
            out.append(Finding('NUMBERS_LABEL', kind or 'text', None, t0, t1, '"%s" on screen, players at or ahead of the ball: %s' % (text[:30], sorted(set(seen))[:3]), master=t0))
    return out


# ---------------------------------------------------------------- E. AUDIO
def check_chapters(ep):
    out = []
    for it in ep.items:
        if it.get('type') != 'chapter':
            continue
        t0 = float(it.get('from', 0))
        title = it.get('title') if isinstance(it.get('title'), str) else ' '.join(it.get('title') or [])
        toks = content_tokens(title)
        if toks:
            spoken = [norm(w.get('text', '')) for w in ep.words_in(t0 - 0.6, t0 + 3.2)]
            hit = sum(1 for a in toks if any(tok_match(a, b) for b in spoken))
            if hit < max(1, math.ceil(0.5 * len(toks))):
                first = ' '.join(w.get('text', '') for w in ep.words_in(t0 - 0.6, t0 + 3.2)[:6])
                out.append(Finding('CHAPTER_NO_VOICE', 'chapter %s' % it.get('n', '?'), None, t0, it.get('to'),
                                   'card "%s", the voice says "%s"' % (title, first or '(silence)'), master=t0))
        # first action after the card
        first_move = None
        for s in ep.shots:
            at, end = ep.shot_span(s)
            if end <= t0:
                continue
            rm = s.get('remap') or []
            for a, b in zip(rm, rm[1:]):
                if at + b[0] > t0 and abs(b[1] - a[1]) > 0.05:
                    m = max(t0, at + a[0])
                    first_move = m if first_move is None else min(first_move, m)
                    break
        if first_move is not None and first_move - t0 < 0.8:
            out.append(Finding('CHAPTER_HOLD', 'chapter %s' % it.get('n', '?'), None, t0, first_move,
                               'the play moves %.2f s after the card (>= 0.8 s)' % (first_move - t0), master=t0))
    return out


def check_voice(ep):
    out = []
    ws = [w for w in ep.words if 'start' in w]
    quiet = [(i.get('from', 0), i.get('to', 0)) for i in ep.items if i.get('type') in ('verdict', 'diagram', 'outro', 'intro', 'pause')]
    for a, b in zip(ws, ws[1:]):
        gap = b['start'] - a.get('end', a['start'])
        if gap > 6.0 and not any(q0 <= a.get('end', 0) + 0.5 and b['start'] - 0.5 <= q1 for q0, q1 in quiet):
            out.append(Finding('VOICE_GAP', 'narration', None, a.get('end'), b['start'], '%.1f s without a word after "%s"' % (gap, a.get('text')), master=a.get('end')))
        if norm(a.get('text', '')) and norm(a.get('text', '')) == norm(b.get('text', '')) and gap < 0.35 and norm(a['text']) not in ('no', 'go', 'very', 'ha'):
            out.append(Finding('DUP_WORD', 'narration', None, a['start'], b.get('end'), '"%s %s"' % (a['text'], b['text']), master=a['start']))
    # outro: E2A Learn. More than a game. Voice never before the logo.
    outro = next((i for i in ep.items if i.get('type') == 'outro'), None)
    close = [w for w in ws if norm(w.get('text', '')) in ('e2a', 'learn', 'more', 'than', 'game') and w['start'] > (ep.end - 20 if ep.end else 0)]
    if not outro:
        out.append(Finding('OUTRO_MISSING', 'outro', None, None, None, 'no outro item (E2A Learn standard end card)'))
    else:
        o0 = float(outro.get('from', 0))
        tail = [w for w in close if w['start'] >= o0 - 1.5]
        if not tail:
            out.append(Finding('OUTRO_MISSING', 'outro', None, o0, outro.get('to'), 'closing line "E2A Learn. More than a game." not found in the words', master=o0))
        elif tail[0]['start'] < o0 - 0.02:
            out.append(Finding('OUTRO_EARLY', 'outro', None, tail[0]['start'], o0, 'voice starts %.2f s before the logo card' % (o0 - tail[0]['start']), master=tail[0]['start']))
    return out


def _ff(cmd):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        return r.stdout + r.stderr
    except Exception as e:                    # pragma: no cover
        return str(e)


OUTRO_REF = os.path.join('learn', 'outro', 'e2a-learn-outro-ref.wav')
OUTRO_SHA = '06ba799869b340dbf913f79e9fd947b0362c352a1b400e1a73392a1962ad191c'


def check_outro_ref(public_dir):
    """§19: one approved closing line (E2AL-001, owner rule 20 Dec), centralised, never regenerated"""
    import hashlib
    p = os.path.join(public_dir, OUTRO_REF)
    if not os.path.exists(p):
        return [Finding('OUTRO_REF', 'outro', None, None, None, 'missing %s (dependency: copy in /mnt/project-files/E2A_LEARN/OUTRO_ESTANDAR/)' % p)]
    h = hashlib.sha256(open(p, 'rb').read()).hexdigest()
    if h != OUTRO_SHA:
        return [Finding('OUTRO_REF', 'outro', None, None, None, 'reference outro changed: sha256 %s, approved %s' % (h[:12], OUTRO_SHA[:12]))]
    return []


def check_audio_file(ep, public_dir, loudness=False):
    out = check_outro_ref(public_dir)
    v = ep.ep.get('voice')
    if not v:
        return out + [Finding('AUDIO_FILE', 'voice', None, None, None, 'episode.voice is not set')]
    path = v if os.path.isabs(v) else os.path.join(public_dir, v)
    if not os.path.exists(path):
        return out + [Finding('AUDIO_FILE', 'voice', None, None, None, 'missing file %s' % path)]
    info = _ff(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'json', path])
    try:
        dur = float(json.loads(info[info.index('{'):])['format']['duration'])
    except Exception:
        dur = None
    if dur is not None and ep.end and dur < ep.end - float(ep.ep.get('tail', 0) or 0) - 0.5:
        out.append(Finding('AUDIO_FILE', 'voice', None, dur, ep.end, 'mix lasts %.2f s, the edit %.2f s' % (dur, ep.end)))
    vol = _ff(['ffmpeg', '-nostats', '-i', path, '-af', 'volumedetect', '-f', 'null', '-'])
    m = re.search(r'mean_volume:\s*(-?[\d.]+)', vol)
    if m and float(m.group(1)) < -50:
        out.append(Finding('AUDIO_FILE', 'voice', None, None, None, 'mix is silent (mean %s dB)' % m.group(1)))
    if loudness:
        r = _ff(['ffmpeg', '-nostats', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'])
        mi = re.findall(r'I:\s*(-?[\d.]+) LUFS', r)
        mp = re.findall(r'Peak:\s*(-?[\d.]+) dBFS', r)
        if mi:
            I = float(mi[-1])
            P = float(mp[-1]) if mp else -99
            if abs(I + 14) > 1.0 or P > -1.0:
                out.append(Finding('AUDIO_LOUDNESS', 'voice', None, None, None, 'integrated %.1f LUFS, true peak %.1f dBTP (target -14 +-1, <= -1)' % (I, P)))
    return out


def run_episode(ep, public_dir=None, audio=False, loudness=False):
    out = check_overlays(ep) + check_texts(ep) + check_numbers(ep) + check_chapters(ep) + check_voice(ep)
    if audio and public_dir:
        out += check_audio_file(ep, public_dir, loudness)
    return out
