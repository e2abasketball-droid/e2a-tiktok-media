"""Self-contained concept segment detector over the E2A Learn masters.

A reel candidate is NOT an arbitrary cut: it is a run of consecutive shots inside ONE chapter that (a) carries one named
concept (the chapter title / name card), (b) shows at least one real play with ball events and (c) contains a READ
(a contrast good -> counter / mistake -> fix, or "if / when / but" decision language, or a red COUNTER badge).

Score (0-100) = weighted features, every one computed from the props (no manual input):
  read      decision language + counter/correct badges + good/bad play pairs          (0-30)
  play      ball events (passes, shots) of the plays used + distinct plays               (0-20)
  visual    tactical overlays / name card / captions available to reuse                  (0-15)
  fit       master narration length vs the reel budget (12-60 s ideal)                   (0-15)
  standalone penalty for back references ("as we saw", "remember", "chapter") and for
            list chapters (intro, summary, takeaways, common mistakes with > 8 shots)     (0-20, subtractive from 20)
"""
import re

from . import masters as M

READ_WORDS = {'if', 'when', 'but', 'read', 'reads', 'open', 'opens', 'help', 'helps', 'late', 'early', 'counter', 'punish',
              'instead', 'answer', 'decide', 'decides', 'decision', 'gives', 'give', 'up', 'rotate', 'rotates', 'closes',
              'free', 'space', 'mismatch', 'switch', 'switches', 'cut', 'cuts', 'skip', 'attack', 'attacks', 'weakness', 'price'}
BACKREF = re.compile(r"\b(as we saw|remember|we saw|earlier|previous|chapter (one|two|three|four|five|six|seven|eight|nine|ten|eleven)|"
                     r"in this (video|masterclass|lesson)|later)\b", re.I)
LIST_CHAPTERS = re.compile(r'\b(intro|introduction|summary|takeaways?|key takeaways|final|conclusion|overview)\b', re.I)
MULTI_CHAPTERS = re.compile(r'\b(situations|possessions|scenarios|variations)\b', re.I)
MISTAKE_CHAPTER = re.compile(r'\bmistakes?\b', re.I)
BAD_PLAY = re.compile(r'(^m-|-bad$|bad|late|wrong|notag|split|over$|nocall|mixed|early$)')
STOP = set('the a an and of to in on at for with is it his her their its this that be by as from or vs versus how what why'.split())


def _feature_read(words, items, plays):
    toks = M.norm_words(M.text_of(words))
    dec = sum(1 for t in toks if t in READ_WORDS)
    dens = dec / max(1, len(toks))
    badges = [x for x in items if x['type'] == 'badge']
    counter = sum(1 for b in badges if b.get('tone') == 'red' or 'COUNTER' in b.get('text', '') or 'RISK' in b.get('text', ''))
    correct = sum(1 for b in badges if 'CORRECT' in b.get('text', '') or 'RIGHT' in b.get('text', ''))
    bad = [p for p in plays if BAD_PLAY.search(p)]
    good = [p for p in plays if not BAD_PLAY.search(p)]
    pair = 1 if bad and good else 0
    s = min(12.0, dens * 120) + min(8.0, 4.0 * counter) + min(4.0, 2.0 * correct) + 6.0 * pair
    return round(min(30.0, s), 2), {'decision_density': round(dens, 3), 'counter_badges': counter, 'correct_badges': correct,
                                    'contrast_pair': bool(pair)}


def _feature_play(props, plays):
    ev = {'pass': 0, 'shot': 0}
    for p in plays:
        e = M.play_events(props['episode']['plays'].get(p, {}))
        ev['pass'] += e['pass']
        ev['shot'] += e['shot']
    s = min(8.0, 2.0 * ev['pass']) + min(6.0, 3.0 * ev['shot']) + min(6.0, 2.0 * len(plays))
    return round(min(20.0, s), 2), ev


def _feature_visual(shots, items):
    tac = sum(len(M.tactical_overlays(s)) for s in shots)
    names = sum(1 for x in items if x['type'] == 'name')
    caps = sum(1 for x in items if x['type'] in ('caption', 'verdict'))
    s = min(7.0, tac * 0.7) + 4.0 * min(1, names) + min(4.0, caps)
    return round(min(15.0, s), 2), {'tactical_overlays': tac, 'name_cards': names, 'captions': caps}


def _feature_fit(dur):
    if 18 <= dur <= 50:
        return 15.0
    if 12 <= dur <= 60:
        return 12.0
    if dur < 12:
        return round(max(0.0, 15.0 * (dur - 5) / 7), 2)
    return round(max(0.0, 15.0 - (dur - 60) * 0.4), 2)


def _standalone(text, chapter_title, n_shots, plays=(), avg_shot=10.0):
    pen = 0.0
    # ONE idea: a window that strings many different plays together is a list, not a concept
    pen += 3.0 * max(0, len(plays) - 3)
    if MISTAKE_CHAPTER.search(chapter_title):
        pen += 4.0 * max(0, len(plays) - 2)
    if avg_shot < 3.5:
        pen += 4.0
    refs = BACKREF.findall(re.sub(r'^\s*chapter \w+\.', '', text, flags=re.I))
    pen += 5.0 * len(refs)
    if LIST_CHAPTERS.search(chapter_title):
        pen += 12.0
    if MULTI_CHAPTERS.search(chapter_title):
        pen += 6.0
    if MISTAKE_CHAPTER.search(chapter_title) and n_shots > 8:
        pen += 10.0
    return round(max(0.0, 20.0 - pen), 2), len(refs)


def concept_key(ep_title, chapter_title, plays):
    toks = [t for t in M.norm_words(ep_title.split(' - ', 1)[-1] + ' ' + chapter_title) if t not in STOP and not t.isdigit()]
    fam = sorted({re.split(r'[-_]', p)[0] for p in plays})
    return sorted(set(toks)), fam


def score_window(props, ep, chapter, shots):
    W = props['episode']['words']
    t0, t1 = shots[0]['at'], M.shot_end(shots[-1])
    words = M.words_in(W, t0, t1)
    # strip the spoken chapter announcement ("Chapter two. Drop coverage.") from the reel text
    txt = M.text_of(words)
    items = M.learn_items(props, t0 - 0.3, t1)
    plays = list(dict.fromkeys(s['play'] for s in shots))
    dur = (words[-1]['end'] - words[0]['start']) if words else 0.0
    f_read, d_read = _feature_read(words, items, plays)
    f_play, d_play = _feature_play(props, plays)
    f_vis, d_vis = _feature_visual(shots, items)
    f_fit = _feature_fit(dur)
    f_alone, nref = _standalone(txt, chapter['title'], len(shots), plays, (t1 - t0) / len(shots))
    total = round(f_read + f_play + f_vis + f_fit + f_alone, 2)
    toks, fam = concept_key(props['episode'].get('title', ''), chapter['title'], plays)
    return {
        'episode': ep, 'chapter': chapter['n'], 'chapter_title': chapter['title'], 'from': round(t0, 3), 'to': round(t1, 3),
        'narration_s': round(dur, 2), 'words': len(words), 'shots': [s['id'] for s in shots], 'plays': plays,
        'score': total, 'features': {'read': f_read, 'play': f_play, 'visual': f_vis, 'fit': f_fit, 'standalone': f_alone},
        'detail': {**d_read, **d_play, **d_vis, 'back_refs': nref},
        'captions': [x.get('text') for x in items if x['type'] in ('caption', 'name', 'badge')][:8],
        'text': txt, 'concept_tokens': toks, 'play_family': fam,
    }


def detect_episode(props, ep, min_shots=1, max_shots=6, min_dur=10.0, max_dur=75.0):
    """all candidate windows (consecutive shots inside one chapter) with their scores"""
    out = []
    for ch in M.chapters(props):
        shots = M.shots_in(props, ch['from'], ch['to'])
        for i in range(len(shots)):
            for j in range(i + min_shots, min(len(shots), i + max_shots) + 1):
                win = shots[i:j]
                d = M.shot_end(win[-1]) - win[0]['at']
                if d < min_dur:
                    continue
                if d > max_dur:
                    break
                out.append(score_window(props, ep, ch, win))
    return out


def best_per_chapter(cands):
    best = {}
    for c in cands:
        k = (c['episode'], c['chapter'])
        if k not in best or c['score'] > best[k]['score']:
            best[k] = c
    return list(best.values())


def jaccard(a, b):
    a, b = set(a), set(b)
    return len(a & b) / max(1, len(a | b))


def is_duplicate(a, b, sim=0.5):
    """same concept: concept tokens overlap >= sim, or the same play family set with some token overlap
    (e.g. corner coverage of two zones built from the same play generator)"""
    j = jaccard(a['concept_tokens'], b['concept_tokens'])
    return j >= sim or (a['play_family'] == b['play_family'] and j >= 0.15)


def select(cands, n=20, per_episode=1, sim=0.5):
    """concept selection: best window per chapter, then greedy by score with dedupe
    (same concept tokens across episodes, Jaccard >= sim) and a per-episode cap"""
    pool = sorted(best_per_chapter(cands), key=lambda c: -c['score'])
    chosen, per = [], {}
    for c in pool:
        if per.get(c['episode'], 0) >= per_episode:
            continue
        if any(is_duplicate(c, o, sim) for o in chosen):
            continue
        chosen.append(c)
        per[c['episode']] = per.get(c['episode'], 0) + 1
        if len(chosen) >= n:
            break
    return chosen


def detect_all(eps=range(1, 61), props_dir=None, **kw):
    allc = []
    for n in eps:
        try:
            p = M.load(n, props_dir)
        except OSError:
            continue
        allc += detect_episode(p, M.ep_id(n), **kw)
    return allc
