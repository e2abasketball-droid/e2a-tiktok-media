#!/usr/bin/env python3
"""E2A LAB — the owner's 5 narration styles on top of direct_script.py (no API call, no credits).

Styles (direction_templates.json "styles"): tactical_authority, curiosity_suspense, documentary_storytelling,
high_energy_social, educational_clarity. Each style controls intensity, pace (target WPM), emphasis (CAPS budget), pauses
(punctuation -> natural gap targets), tension / surprise / mystery / energy (0-5 descriptors that pick the tags and the
arc), emotional shifts (the single turn tag) and sentence endings ('.', '?', '!' policy).

What the rewrite may change (deterministic, never adds content words):
  - sentences longer than the style's max words are split at ', and' / ', but' / ', so' / ', then' / ' and then '
    (pace + breath), else at the comma nearest the middle;
  - comma splices before a pronoun ('..., he decides') become two sentences (a beat) except in documentary (flow);
  - '!' policy: removed in calm styles; high_energy_social may add ONE '!' to a short statement hook (<= 8 words);
  - ellipses / [pause] / line breaks removed (Audio System V2);
  - <= 1 CAPS word per sentence within the style's budget (direct_script emphasis picker).
Everything else is direction (tags + sheet). The emitted script.json is checked with tools/narrator.py build_prompt
(<= 2 tags, <= 12 words per tag, no '...') and narrator.check(voice_id, model_id) on the Nathaniel standard.

Per-phrase direction: eleven_v4 restarts the delivery at every tag (Triple Impact V2 lesson), so only the opening tag and
one turn tag are emitted; each phrase's intended delivery is in the sheet ('delivery'). An EXPERIMENT prompt with a tag on
every delivery change is also produced for A/B only: it FAILS narrator.py (more than 2 tags) and must not be generated
without an explicit owner decision.
"""
import copy
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import direct_script as DS  # noqa: E402

ROOT = DS.ROOT
STYLES = ['tactical_authority', 'curiosity_suspense', 'documentary_storytelling', 'high_energy_social', 'educational_clarity']
SPLIT_AT = [r',\s+and then\s+', r',\s+and\s+', r',\s+but\s+', r',\s+so\s+', r',\s+then\s+', r'\s+and then\s+']


def style_templates(style, T=None):
    """A templates dict in which `style` is a normal direct_script template (base template + style overrides)."""
    T = copy.deepcopy(T or DS.load_templates())
    if style not in T['styles']:
        raise KeyError(f'unknown style {style!r}; use one of {STYLES}')
    S = T['styles'][style]
    tp = copy.deepcopy(T['templates'][S['base_template']])
    tp['label'] = S['label']
    tp['pace'] = {'wpm': S['wpm'], 'note': S['controls']['pace']}
    tp['emphasis'] = dict(tp['emphasis'], max_caps_per_script=S['max_caps'])
    tp['intensity_curve'] = S['intensity_curve']
    tp['eleven_v4'] = {'open_tag': S['tags']['open'], 'turn_tag': S['tags']['turn'], 'turn_phase': S['tags']['turn_phase']}
    if S['tags']['turn_phase'] not in [p for p, _ in tp['phase_plan']]:
        raise ValueError(f'{style}: turn phase not in the base template arc')
    T['templates'][style] = tp
    T['eleven_v4_constraints']['pause_targets_s'] = S['pause_targets_s']
    return T, S


def _cap_first(s):
    return s[:1].upper() + s[1:] if s else s


def split_long(sentence, max_words):
    """Split at a conjunction after a comma (or the middle comma) while a piece is longer than max_words."""
    if len(DS.words_of(sentence)) <= max_words:
        return [sentence]
    end = sentence.rstrip()[-1] if sentence.rstrip()[-1:] in '.?!' else '.'
    body = sentence.rstrip().rstrip('.?!')
    for pat in SPLIT_AT:
        m = re.search(pat, body, flags=re.I)
        if m and len(DS.words_of(body[:m.start()])) >= 3 and len(DS.words_of(body[m.end():])) >= 3:
            conj = m.group(0).strip(', ').split()[-1]
            keep_conj = conj.lower() in ('but', 'so', 'then')
            a = body[:m.start()].strip() + '.'
            b = (conj + ' ' if keep_conj else '') + body[m.end():].strip() + end
            return split_long(a, max_words) + split_long(_cap_first(b), max_words)
    commas = [m.start() for m in re.finditer(',', body)]
    if commas:
        mid = len(body) / 2
        c = min(commas, key=lambda i: abs(i - mid))
        a, b = body[:c].strip() + '.', body[c + 1:].strip() + end
        if len(DS.words_of(a)) >= 3 and len(DS.words_of(b)) >= 3:
            return split_long(a, max_words) + split_long(_cap_first(b), max_words)
    return [sentence]


def rewrite(text, S):
    """Punctuation / sentence-length rewrite for a style. Returns (text, changes)."""
    changes = []
    sents = DS.split_sentences(text)
    out = []
    for s in sents:
        parts = split_long(s, S['max_words_per_sentence'])
        if len(parts) > 1:
            changes.append(f'split ({len(DS.words_of(s))} words > {S["max_words_per_sentence"]}): {s!r} -> {parts}')
        out += parts
    if S.get('comma_splice') == 'split':     # "Watch the low man, he decides everything." -> two beats
        res = []
        for s in out:
            m = re.search(r',\s+(he|she|they|it|that|this|we|you)\s+', s)
            if m and len(DS.words_of(s[:m.start()])) >= 2 and len(DS.words_of(s[m.end():])) >= 1:
                a, b = s[:m.start()] + '.', _cap_first(s[m.start() + 1:].strip())
                changes.append(f'comma splice -> full stop (beat before the payoff): {s!r} -> {[a, b]}')
                res += [a, b]
            else:
                res.append(s)
        out = res
    pol = S['exclaim']
    allowed = {'none': 0, 'reveal_only': 1, 'hook_and_reveal': 2}[pol]
    used = 0
    for i, s in enumerate(out):
        if s.endswith('!'):
            ok = used < allowed and not (pol == 'reveal_only' and i == 0)
            if ok:
                used += 1
            else:
                out[i] = s[:-1] + '.'
                changes.append(f"'!' -> '.' ({pol}): {s!r}")
    if pol == 'hook_and_reveal' and out and out[0].endswith('.') and len(DS.words_of(out[0])) <= 8 and used < allowed:
        out[0] = out[0][:-1] + '!'
        changes.append(f"hook statement gets '!' (high-energy hook): {out[0]!r}")
    nq = sum(1 for s in out if s.endswith('?'))
    warn = []
    if nq > S['max_questions']:
        warn.append(f'{nq} questions > style max {S["max_questions"]}: keep the strongest one (not rewritten: meaning)')
    return ' '.join(out), changes, warn


def direct_style(text, style, target_s=None, emphasis=None, turn_at=None, T=None):
    T2, S = style_templates(style, T)
    new, changes, warn = rewrite(text, S)
    if turn_at is None:     # the emotional shift goes on the first sentence (not the hook) carrying a style cue word
        ss = DS.split_sentences(new)
        hit = [i for i in range(1, len(ss)) if any(re.search(r'\b%s\b' % re.escape(c), ss[i].lower()) for c in S['turn_cues'])]
        turn_at = hit[0] + 1 if hit else None
    r = DS.direct(new, style, templates=T2, target_s=target_s, emphasis=emphasis, turn_at=turn_at)
    pd = S['tags']['phrase_delivery']
    for row in r['sheet']:
        row['delivery'] = pd.get(row['phase'], S['controls']['pace'])
    # per-phrase EXPERIMENT prompt (A/B only, fails narrator.py on purpose when > 2 tags)
    exp, last = [], None
    for row in r['sheet']:
        d = row['delivery']
        exp.append((f'[{d}] ' if d != last else '') + row['text'])
        last = d
    r['prompt_per_phrase_EXPERIMENT'] = ' '.join(exp)
    r['experiment_tags'] = r['prompt_per_phrase_EXPERIMENT'].count('[')
    r['style'] = style
    r['controls'] = S['controls']
    r['data_basis'] = S['data_basis']
    r['rewrite_changes'] = changes
    r['warnings'] = warn + r['warnings']
    r['source_text'] = text
    words = r['words']
    r['wpm_target'] = S['wpm']
    r['chars'] = char_count(r['prompt'])
    r['checks']['narrator_check'] = narrator_check(r['narrator'])
    r['checks']['caps_budget_ok'] = sum(1 for s in r['sheet'] for w in DS.words_of(s['text']) if w.isupper() and len(w) > 1) <= S['max_caps']
    r['checks']['max_words_ok'] = all(s['words'] <= S['max_words_per_sentence'] for s in r['sheet'])
    r['ok'] = all(v for k, v in r['checks'].items() if k != 'tags' and v is not None)
    r['estimated_s_at_target'] = [round(words / S['wpm'][1] * 60, 1), round(words / S['wpm'][0] * 60, 1)]
    return r


def char_count(prompt):
    tags = re.findall(r'\[[^\]]*\]\s?', prompt)
    tag_chars = sum(len(t) for t in tags)
    return {'total': len(prompt), 'tags': tag_chars, 'spoken': len(prompt) - tag_chars}


def narrator_check(narr):
    sys.path.insert(0, os.path.join(ROOT, 'tools'))
    try:
        import narrator
    except Exception:
        return None
    ok, _ = narrator.check(narr['voice_id'], narr['model_id'])
    return ok


def style_md(r):
    L = [f"# Narration direction — {r['label']} (`{r['style']}`)", '',
         f"Narrator: {r['narrator']['voice_name']} (`{r['narrator']['voice_id']}`, {r['narrator']['model_id']}, 1 take, voice settings not set)",
         f"Target {r['wpm_target'][0]}-{r['wpm_target'][1]} wpm · {r['words']} words · ~{r['estimated_s_at_target'][0]}-{r['estimated_s_at_target'][1]} s of speech"
         f" · prompt {r['chars']['total']} chars ({r['chars']['tags']} in tags)", '',
         '## Controls', ''] + [f"- {k}: {v}" for k, v in r['controls'].items()] + [
         '', f"Data basis: {r['data_basis']['measured']} (takes: {', '.join(r['data_basis']['takes'])})", '',
         '## Prompt for creative_generate_speech (one paragraph, paste as-is)', '', '```', r['prompt'], '```', '',
         '## Per-phrase sheet', '', '| # | Phase | Int. | Words | Stress | Delivery (carried by text) | Gap after | Tag | Text |',
         '|---|---|---|---|---|---|---|---|---|']
    for s in r['sheet']:
        pa = f"{s['pause_after']['how']} {s['pause_after']['s'][0]}-{s['pause_after']['s'][1]} s" if s['pause_after'] else 'end'
        L.append(f"| {s['n']} | {s['phase']} | {s['intensity']} | {s['words']} | {s['emphasis'] or ''} | {s['delivery']} | {pa} | {s['tag'] or ''} | {s['text']} |")
    L += ['', '## Rewrite applied', ''] + ([f'- {c}' for c in r['rewrite_changes']] or ['- none'])
    L += ['', '## Checks (narrator.py build_prompt + check)', '', '```', json.dumps(r['checks']), '```']
    if r['warnings']:
        L += ['', '## Warnings', ''] + [f'- {w}' for w in r['warnings']]
    L += ['', f"EXPERIMENT only (fails narrator.py: {r['experiment_tags']} tags > 2; never generate without an owner decision):", '',
          '```', r['prompt_per_phrase_EXPERIMENT'], '```', '', r['note']]
    return '\n'.join(L) + '\n'


def direct_all(text, out_dir, target_s=None, emphasis=None):
    os.makedirs(out_dir, exist_ok=True)
    rows = []
    for st in STYLES:
        r = direct_style(text, st, target_s=target_s, emphasis=emphasis)
        json.dump(r, open(os.path.join(out_dir, f'{st}.json'), 'w'), indent=1, ensure_ascii=False)
        json.dump(r['script_json'], open(os.path.join(out_dir, f'{st}.script.json'), 'w'), indent=1, ensure_ascii=False)
        open(os.path.join(out_dir, f'{st}.md'), 'w').write(style_md(r))
        rows.append(r)
    L = ['# 5 directed versions — character estimate (no API call)', '',
         f'Source ({len(DS.words_of(text))} words): "{text.strip()}"', '',
         '| Style | Words | Target WPM | Est. speech s | Prompt chars | Tag chars | Spoken chars | Tags | narrator.py | Prompt |',
         '|---|---|---|---|---|---|---|---|---|---|']
    for r in rows:
        c = r['chars']
        L.append(f"| {r['style']} | {r['words']} | {r['wpm_target'][0]}-{r['wpm_target'][1]} | {r['estimated_s_at_target'][0]}-{r['estimated_s_at_target'][1]} | "
                 f"{c['total']} | {c['tags']} | {c['spoken']} | {r['checks']['tags']} | {'PASS' if r['ok'] else 'FAIL'} | `{r['prompt']}` |")
    tot = sum(r['chars']['total'] for r in rows)
    L += ['', f'Total for all 5: {tot} characters. Credit cost is NOT computed here: run creative_generate_speech with '
              'estimate_only=true first (CLAUDE.md rule 8; v4 tags add cost). Nothing was generated.']
    open(os.path.join(out_dir, 'ESTIMATE.md'), 'w').write('\n'.join(L) + '\n')
    return rows
