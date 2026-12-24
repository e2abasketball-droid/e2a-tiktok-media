#!/usr/bin/env python3
"""E2A LAB — Narration Director (no API call, no credits).

Turns a plain English script + a direction template into
  1. the ONE-paragraph eleven_v4 prompt for Nathaniel (Audio System V2: <= 2 tags, <= 12 words per tag, no '...',
     no [pause], no line breaks, <= 1 CAPS word per sentence), byte-identical to what tools/narrator.py builds from the
     emitted script.json (checked at run time when tools/narrator.py is importable);
  2. a direction sheet: phase, intensity, pace target, natural pause after each sentence, emphasis word, warnings,
     estimated duration at the template pace (a short take means a longer script, never padding).

  python3 tools/lab/audio/direct_script.py SCRIPT.txt --style curiosity_suspense --script-json script.json
  python3 tools/lab/audio/direct_script.py SCRIPT.txt --style all --out-dir DIR      # the owner's 5 styles + char estimate
  python3 tools/lab/audio/direct_script.py SCRIPT.txt --template tactical_breakdown \
        [--target-s 35] [--emphasis read,low] [--turn-at 5] [--json out.json] [--md sheet.md] [--script-json script.json]

SCRIPT: .txt (plain prose) or .json ({"lines": [[phase, text], ...]} or {"text": "..."}).
Templates: tools/lab/audio/direction_templates.json (coaching, tactical_breakdown, sports_documentary, basketball_iq,
storytelling, motivational, historical, educational_lesson).
"""
import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
TEMPLATES = os.path.join(HERE, 'direction_templates.json')

STOP = set("""a an the and or but so of to in on at for with by from as is are was were be been it its this that these those
you your yours he she they them we us our i me my his her their there here what which who whom how why when where if then than
do does did not no yes just very can can't don't won't will would should could have has had into out up down over under""".split())
# basketball words that are good stress candidates when the template asks for the read / role / action
KEY_TERMS = set("""read help recover rotate rotation closeout close tag low weak corner wing pass shot shooter
screen roll pop switch drop hedge ice zone open feet footwork stance space spacing cut backdoor decision answer wrong right
early late first never always every nobody work trust defence defense offence offense stop""".split())


def load_templates(path=TEMPLATES):
    return json.load(open(path))


def split_sentences(text):
    text = re.sub(r'\s+', ' ', text.replace('\u2026', '...')).strip()
    text = re.sub(r'\s*\.{2,}\s*(?=[a-z])', ', ', text)   # ellipses are forbidden in continuous takes: mid-phrase -> comma
    text = re.sub(r'\.{2,}', '.', text)                  # ... end of phrase -> full stop
    text = re.sub(r'\[(?:pause|break)[^\]]*\]', ' ', text, flags=re.I)
    parts = re.findall(r'[^.?!]+[.?!]+["\u201d\']?|[^.?!]+$', text)
    return [p.strip() for p in parts if p.strip()]


def read_script(path):
    raw = open(path, encoding='utf-8').read()
    if path.endswith('.json'):
        d = json.loads(raw)
        if 'lines' in d:
            return ' '.join(t for _, t in d['lines'])
        return d['text']
    return raw


def hook_span(sents, max_words):
    """Multi-sentence hooks ("One defender. Two shooters. What's your move?") stay in the hook phase: extend through the
    first question within the first 4 sentences while the hook stays <= 2x the template's max words."""
    acc = 0
    for i, s in enumerate(sents[:4]):
        acc += len(words_of(s))
        if acc > 2 * max_words:
            break
        if s.rstrip('"\u201d\'').endswith('?') and i < len(sents) - 2:
            return i + 1
    return 1


def assign_phases(n, plan, hook_n=1):
    if hook_n > 1 and n - hook_n >= 2:
        rest = assign_phases(n - hook_n + 1, plan)
        return [plan[0][0]] * hook_n + rest[1:]
    return _assign(n, plan)


def _assign(n, plan):
    """First sentence = hook, last = close (when n >= 3); the rest distributed by the plan's proportions in order."""
    names = [p for p, _ in plan]
    if n == 1:
        return [names[0]]
    if n == 2:
        return [names[0], names[-1]]
    mid = [(p, w) for p, w in plan if p not in (names[0], names[-1])]
    tot = sum(w for _, w in mid) or 1.0
    out, acc = [], 0.0
    k = n - 2
    bounds = []
    for p, w in mid:
        acc += w / tot
        bounds.append((p, acc))
    for i in range(k):
        x = (i + 0.5) / k
        out.append(next(p for p, b in bounds if x <= b + 1e-9))
    return [names[0]] + out + [names[-1]]


def intensity_at(curve, x):
    for (x0, y0), (x1, y1) in zip(curve, curve[1:]):
        if x0 <= x <= x1:
            return round(y0 + (y1 - y0) * (x - x0) / max(x1 - x0, 1e-9), 1)
    return float(curve[-1][1])


def words_of(s):
    return re.findall(r"[A-Za-z][A-Za-z'\-]*", s)


def pick_emphasis(sentence, explicit):
    ws = words_of(sentence)
    if any(w.isupper() and len(w) > 1 for w in ws):
        return None                                   # author already stressed a word
    for w in ws:
        if w.lower() in explicit:
            return w
    cands = [w for w in ws if w.lower() in KEY_TERMS and w.lower() not in STOP]
    return cands[-1] if cands else None               # English stress tends to fall late in the phrase


def apply_caps(sentence, word):
    return re.sub(r'\b%s\b' % re.escape(word), word.upper(), sentence, count=1)


def pause_after(sentence, T):
    end = sentence.rstrip('"\u201d\'')[-1:]
    if end == '!':
        end = '.'
    p = T['eleven_v4_constraints']['pause_targets_s']
    if end == '?':
        return 'question', p['question']
    return 'full_stop', p['full_stop']


def direct(text, template_id, templates=None, target_s=None, emphasis=None, turn_at=None):
    T = templates or load_templates()
    if template_id not in T['templates']:
        raise KeyError(f"unknown template {template_id!r}; use one of {sorted(T['templates'])}")
    tp = T['templates'][template_id]
    C = T['eleven_v4_constraints']
    sents = split_sentences(text)
    if not sents:
        raise ValueError('empty script')
    n = len(sents)
    phases = assign_phases(n, tp['phase_plan'], hook_span(sents, tp['hook']['max_words']))
    tphase = tp['eleven_v4']['turn_phase']
    cues = tp['emotional_turns'][0]['cue_words']
    names = [p_ for p_, _ in tp['phase_plan']]
    if tphase not in phases[1:-1] and n >= 4 and tphase in names:
        # the turn phase always exists (it carries the 2nd tag): the cue sentence closest to the template's turn position,
        # then the phases before / after it are re-spread so the arc stays in template order
        pos = sum(w for p_, w in tp['phase_plan'][:names.index(tphase)]) + 0.5 * dict(tp['phase_plan'])[tphase]
        mid = [i for i in range(1, n - 1) if phases[i] != 'hook']
        if mid:
            tgt = pos * (n - 1)
            cue = [i for i in mid if any(re.search(r'\b%s\b' % re.escape(c), sents[i].lower()) for c in cues)]
            ti0 = min(cue or mid, key=lambda i: abs(i - tgt))
            k = names.index(tphase)
            before = [x for x in names[1:k]] or [tphase]
            after = [x for x in names[k + 1:-1]] or [names[-1]]
            hb = [i for i in mid if i < ti0]
            ha = [i for i in mid if i > ti0]
            for grp, nm in ((hb, before), (ha, after)):
                for j, i in enumerate(grp):
                    phases[i] = nm[min(len(nm) - 1, j * len(nm) // max(len(grp), 1))]
            phases[ti0] = tphase
    centre, acc = {}, 0.0
    for p_, w_ in tp['phase_plan']:
        centre[p_] = acc + w_ / 2
        acc += w_
    explicit = {w.lower() for w in (emphasis or [])}
    warns = []

    # emphasis: <= 1 CAPS word per sentence, <= template max per script; never on the hook unless explicit
    budget = tp['emphasis']['max_caps_per_script']
    caps_used = sum(1 for s in sents for w in words_of(s) if w.isupper() and len(w) > 1)
    out_sents, emph = [], []
    rank = {'reveal': 0, 'lesson': 1, 'pre-reveal': 2, 'explanation': 3}
    has_explicit = lambda i: any(w.lower() in explicit for w in words_of(sents[i]))
    order = sorted(range(n), key=lambda i: (0 if has_explicit(i) else 1, rank.get(phases[i], 9), i))   # explicit words first
    chosen = {}
    for i in order:
        if caps_used >= budget:
            break
        if phases[i] == 'hook' and not explicit:
            continue
        w = pick_emphasis(sents[i], explicit)
        if w:
            chosen[i] = w
            caps_used += 1
    for i, s in enumerate(sents):
        caps = [w for w in words_of(s) if w.isupper() and len(w) > 1]
        if len(caps) > C['caps_per_sentence']:
            warns.append(f'sentence {i + 1}: {len(caps)} CAPS words (max {C["caps_per_sentence"]}); keep one')
        if i in chosen:
            s = apply_caps(s, chosen[i])
        out_sents.append(s)
        emph.append(chosen.get(i) or (caps[0] if caps else None))

    # turn sentence (the single forced second tag)
    if turn_at is not None:
        ti = int(turn_at) - 1
        if not 0 < ti < n:
            raise ValueError(f'--turn-at must be 2..{n}')
    else:
        idx = [i for i in range(1, n) if phases[i] == tphase]
        cue = [i for i in idx if any(re.search(r'\b%s\b' % re.escape(c), sents[i].lower()) for c in cues)]
        ti = (cue or idx or [None])[0]
    open_tag, turn_tag = tp['eleven_v4']['open_tag'], tp['eleven_v4']['turn_tag']
    for t in (open_tag, turn_tag):
        if len(t.split()) > C['max_tag_words']:
            raise ValueError(f'tag too long: {t!r}')

    lines = []
    for i, s in enumerate(out_sents):
        if i == 0:
            lines.append([f'tag:{open_tag}', s])
        elif i == ti:
            lines.append([f'tag!{turn_tag}', s])
        else:
            lines.append([phases[i], s])
    paragraph = ' '.join(f'[{t[4:]}] {s}' if t.startswith('tag') else s for t, s in lines)

    # direction sheet
    wpm_lo, wpm_hi = tp['pace']['wpm']
    wcount = [len(words_of(s)) for s in out_sents]
    total_w = sum(wcount)
    sheet = []
    for i, s in enumerate(out_sents):
        # intensity: template curve at the phase centre, nudged by position inside a repeated phase
        same = [j for j in range(n) if phases[j] == phases[i]]
        x = centre.get(phases[i], i / max(n - 1, 1)) + (0.04 * (same.index(i) - (len(same) - 1) / 2) if len(same) > 1 else 0)
        x = min(max(x, 0.0), 1.0)
        kind, rng = pause_after(s, T)
        sheet.append({'n': i + 1, 'phase': phases[i], 'intensity': intensity_at(tp['intensity_curve'], x),
                      'words': wcount[i], 'emphasis': emph[i], 'pause_after': {'how': kind, 's': rng} if i < n - 1 else None,
                      'tag': open_tag if i == 0 else (turn_tag if i == ti else None), 'text': s})
        for part in re.split(r'[,;:]', s):
            if len(words_of(part)) > 18:
                warns.append(f'sentence {i + 1}: {len(words_of(part))} words without a comma (breath risk; split or add a comma)')
    hw = sum(wcount[i] for i in range(n) if phases[i] == 'hook') if phases[0] == 'hook' else wcount[0]
    if hw > 2 * tp['hook']['max_words'] or (hw > tp['hook']['max_words'] and phases[1:2] != ['hook']):
        warns.append(f'hook has {hw} words (template max {tp["hook"]["max_words"]}); tighten it')
    est = (total_w / wpm_hi * 60, total_w / wpm_lo * 60)
    pause_total = sum((r['pause_after']['s'][0] + r['pause_after']['s'][1]) / 2 for r in sheet if r['pause_after'])
    est = (round(est[0] + pause_total * 0.5, 1), round(est[1] + pause_total, 1))
    if target_s:
        if est[1] < target_s * 0.9:
            warns.append(f'estimated {est[0]}-{est[1]} s < target {target_s} s: write MORE script (never pad with silence)')
        elif est[0] > target_s * 1.1:
            warns.append(f'estimated {est[0]}-{est[1]} s > target {target_s} s: cut words')
    if ti is None:
        warns.append(f'no sentence in phase {tp["eleven_v4"]["turn_phase"]!r} for the turn tag; only the opening tag is used')

    # hard checks (Audio System V2)
    checks = {
        'tags': paragraph.count('['),
        'tags_ok': paragraph.count('[') <= C['max_tags'],
        'tag_words_ok': all(len(t.split()) <= C['max_tag_words'] for t in re.findall(r'\[([^\]]*)\]', paragraph)),
        'no_forbidden': not any(x in paragraph for x in ('...', '\n', '[pause', '<break')),
        'caps_ok': all(sum(1 for w in words_of(s) if w.isupper() and len(w) > 1) <= C['caps_per_sentence'] for s in out_sents),
    }
    checks['narrator_py_match'] = narrator_match(lines, paragraph)
    return {'template': template_id, 'label': tp['label'], 'narrator': T['narrator'], 'prompt': paragraph,
            'script_json': {'flow': 'continuous', 'lines': lines}, 'sheet': sheet, 'words': total_w,
            'pace_wpm': tp['pace']['wpm'], 'estimated_s': est, 'hook': tp['hook'], 'close': tp['close'],
            'turn_sentence': (ti + 1) if ti is not None else None, 'checks': checks, 'warnings': warns,
            'note': 'Direction only. Generate ONE take via tools/narrator.py params (owner approval for credits), then '
                    'e2a_script_integrity.py with real STT and e2a_narration_validator.py. No pauses are inserted afterwards.'}


def narrator_match(lines, paragraph):
    """True/False when tools/narrator.py is importable and builds the same prompt; None when it is not available."""
    sys.path.insert(0, os.path.join(ROOT, 'tools'))
    try:
        import narrator  # noqa: WPS433
    except Exception:
        return None
    try:
        return narrator.build_prompt(lines, 'continuous') == paragraph
    except SystemExit:
        return False


def to_md(r):
    L = [f"# Narration direction — {r['label']}", '',
         f"Narrator: {r['narrator']['voice_name']} (`{r['narrator']['voice_id']}`, {r['narrator']['model_id']}, 1 take, voice settings not set)",
         f"Pace {r['pace_wpm'][0]}-{r['pace_wpm'][1]} wpm · {r['words']} words · estimated {r['estimated_s'][0]}-{r['estimated_s'][1]} s",
         f"Hook power {r['hook']['power']}/5 (max {r['hook']['max_words']} words) · close: {r['close']['type']}", '',
         '## Prompt (paste as-is; one paragraph)', '', '```', r['prompt'], '```', '',
         '## Sheet', '', '| # | Phase | Int. | Words | Stress | Pause after | Tag | Text |', '|---|---|---|---|---|---|---|---|']
    for s in r['sheet']:
        pa = f"{s['pause_after']['how']} {s['pause_after']['s'][0]}-{s['pause_after']['s'][1]} s" if s['pause_after'] else 'end'
        L.append(f"| {s['n']} | {s['phase']} | {s['intensity']} | {s['words']} | {s['emphasis'] or ''} | {pa} | {s['tag'] or ''} | {s['text']} |")
    L += ['', '## Checks', '', '```', json.dumps(r['checks']), '```']
    if r['warnings']:
        L += ['', '## Warnings', ''] + [f'- {w}' for w in r['warnings']]
    L += ['', r['note']]
    return '\n'.join(L) + '\n'


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('script')
    ap.add_argument('--template', help='one of the 8 base templates')
    ap.add_argument('--style', help='one of the owner 5 styles (tactical_authority, curiosity_suspense, documentary_storytelling, '
                                    'high_energy_social, educational_clarity) or "all" (needs --out-dir)')
    ap.add_argument('--out-dir', help='with --style all: one folder with 5 directed versions + estimate table')
    ap.add_argument('--target-s', type=float)
    ap.add_argument('--emphasis', default='')
    ap.add_argument('--turn-at', type=int)
    ap.add_argument('--json'); ap.add_argument('--md'); ap.add_argument('--script-json')
    a = ap.parse_args(argv)
    if not (a.template or a.style):
        ap.error('give --template or --style')
    emph = [w for w in a.emphasis.split(',') if w]
    if a.style:
        import narration_styles as NS
        if a.style == 'all':
            if not a.out_dir:
                ap.error('--style all needs --out-dir')
            rows = NS.direct_all(read_script(a.script), a.out_dir, target_s=a.target_s, emphasis=emph)
            print(open(os.path.join(a.out_dir, 'ESTIMATE.md')).read())
            return 0 if all(r['ok'] for r in rows) else 1
        r = NS.direct_style(read_script(a.script), a.style, target_s=a.target_s, emphasis=emph, turn_at=a.turn_at)
    else:
        r = direct(read_script(a.script), a.template, target_s=a.target_s, emphasis=emph, turn_at=a.turn_at)
    if a.json:
        json.dump(r, open(a.json, 'w'), indent=1, ensure_ascii=False)
    if a.md:
        open(a.md, 'w').write(to_md(r) if not a.style else NS.style_md(r))
    if a.script_json:
        json.dump(r['script_json'], open(a.script_json, 'w'), indent=1, ensure_ascii=False)
    print(r['prompt'])
    for w in r['warnings']:
        print('WARN', w, file=sys.stderr)
    ok = all(v for k, v in r['checks'].items() if k != 'tags' and v is not None)
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
