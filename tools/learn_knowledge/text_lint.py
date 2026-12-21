#!/usr/bin/env python3
"""Script / caption / SRT lints of the E2A Continuous Learning System (V005). DETECTS, NEVER EDITS. Pure text in, findings out.

  K-XREF       SYS-11 (owner 13 Dec): other videos are cited by TITLE, never by number ('In lesson sixteen', 'E2AL-022')
  K-SPELLING   SYS-10: US spelling in script, captions and SRT (defense, offense, recognize...)
  K-ABSOLUTE   owner corrections of 001 (CORRECTION_TRACKER 001-01/02/04): overstated absolutes ('the only', 'cannot')
               need a coach check (info, judge coach)
  K-SRT        SYS-6: cues <= 2 lines x 42 characters, 1.0-7.0 s on screen, no overlap
  K-AI-LABEL   CLAUDE.md rule 9: no AI labels in video text unless the owner requires them
"""
import re

NUMW = r'(one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|' \
       r'eighteen|nineteen|twenty|thirty|forty|fifty|sixty|\d{1,3})'
XREF = re.compile(r'\b(lesson|video|episode|masterclass|class)\s+(number\s+)?' + NUMW + r'\b|\bE2AL-?\d{3}\b', re.I)
UK = {'defence': 'defense', 'defences': 'defenses', 'offence': 'offense', 'offences': 'offenses', 'defensive': None,
      'centre': 'center', 'centres': 'centers', 'colour': 'color', 'colours': 'colors', 'recognise': 'recognize',
      'recognised': 'recognized', 'recognising': 'recognizing', 'memorise': 'memorize', 'organise': 'organize',
      'organised': 'organized', 'realise': 'realize', 'favourite': 'favorite', 'analyse': 'analyze', 'behaviour': 'behavior',
      'neighbour': 'neighbor', 'manoeuvre': 'maneuver', 'practise': 'practice', 'metres': 'meters', 'metre': 'meter',
      'emphasise': 'emphasize', 'prioritise': 'prioritize', 'minimise': 'minimize', 'maximise': 'maximize'}
UK = {k: v for k, v in UK.items() if v}
ABS = re.compile(r"\b(the only (way|rotation|answer|option)|cannot|can't|impossible|always works|never works|guarantee[sd]?|"
                 r"every time|unstoppable|no defense can)\b", re.I)
AI = re.compile(r'\b(AI[- ]generated|generated (by|with) AI|artificial intelligence|made with AI)\b', re.I)


def F(code, sev, conf, judge, t0, t1, who, msg, cat='SUBS'):
    return dict(cat=cat, code=code, severity=sev, confidence=conf, judge=judge, t0=round(t0, 3), t1=round(t1, 3), who=who, msg=msg)


def lint_text(text, t0=0.0, t1=0.0, where='script'):
    out = []
    for m in XREF.finditer(text):
        out.append(F('K-XREF', 'warn', 'high', 'auto', t0, t1, where, f'"{m.group(0)}": cite other videos by TITLE, never by number (SYS-11)'))
    spoken = where == 'narration'
    for w in re.findall(r"[A-Za-z']+", text):
        if w.lower() in UK:
            out.append(F('K-SPELLING', 'info' if spoken else 'warn', 'high', 'auto', t0, t1, where,
                         f'"{w}" -> "{UK[w.lower()]}" (US spelling, SYS-10{"; spoken the same, fix the script/SRT text" if spoken else ""})'))
    for m in ABS.finditer(text):
        out.append(F('K-ABSOLUTE', 'info', 'low', 'coach', t0, t1, where, f'"{m.group(0)}": absolute claim, check it is true in every variant (owner 001 corrections)'))
    for m in AI.finditer(text):
        out.append(F('K-AI-LABEL', 'warn', 'high', 'auto', t0, t1, where, f'"{m.group(0)}": no AI labels in video text unless the owner requires them'))
    return out


def lint_props(props):
    """Captions / points / titles in props.learn + the narration (props.episode.words joined)."""
    out = []
    for x in props.get('learn', []):
        txt = ' '.join(str(x.get(k, '')) for k in ('text', 'sub', 'title', 'label', 'line1', 'line2') if x.get(k))
        if isinstance(x.get('items'), list):
            txt += ' ' + ' '.join(str(i if not isinstance(i, dict) else i.get('text', '')) for i in x['items'])
        if txt.strip():
            out += lint_text(txt, x.get('from', 0), x.get('to', 0), f"learn.{x.get('type')}")
    words = props.get('episode', {}).get('words', [])
    # sentence-level narration lint with times
    sent, t0 = [], None
    for w in words:
        if t0 is None:
            t0 = w.get('start', 0)
        sent.append(w.get('text', ''))
        if re.search(r'[.!?]$', w.get('text', '')):
            out += lint_text(' '.join(sent), t0, w.get('end', t0), 'narration')
            sent, t0 = [], None
    if sent:
        out += lint_text(' '.join(sent), t0 or 0, words[-1].get('end', 0), 'narration')
    return out


def _ts(s):
    h, m, rest = s.strip().split(':')
    sec, ms = rest.replace('.', ',').split(',')
    return int(h) * 3600 + int(m) * 60 + int(sec) + int(ms) / 1000


def parse_srt(text):
    cues = []
    for block in re.split(r'\n\s*\n', text.strip().replace('\r', '')):
        lines = [l for l in block.split('\n') if l.strip()]
        k = next((i for i, l in enumerate(lines) if '-->' in l), None)
        if k is None:
            continue
        a, b = lines[k].split('-->')
        cues.append(dict(start=_ts(a), end=_ts(b.split()[0]), lines=lines[k + 1:]))
    return cues


def lint_srt(text, max_chars=42, max_lines=2, dmin=1.0, dmax=7.0):
    out = []
    cues = parse_srt(text)
    for i, c in enumerate(cues):
        d = c['end'] - c['start']
        if len(c['lines']) > max_lines:
            out.append(F('K-SRT', 'warn', 'high', 'auto', c['start'], c['end'], f'cue {i + 1}', f'{len(c["lines"])} lines (max {max_lines})'))
        for l in c['lines']:
            if len(l) > max_chars:
                out.append(F('K-SRT', 'warn', 'high', 'auto', c['start'], c['end'], f'cue {i + 1}', f'{len(l)} characters in a line (max {max_chars})'))
        if d < dmin - 1e-6 or d > dmax + 1e-6:
            out.append(F('K-SRT', 'warn', 'high', 'auto', c['start'], c['end'], f'cue {i + 1}', f'{d:.2f} s on screen (SYS-6: {dmin}-{dmax} s)'))
        if i and c['start'] < cues[i - 1]['end'] - 1e-6:
            out.append(F('K-SRT', 'warn', 'high', 'auto', c['start'], cues[i - 1]['end'], f'cue {i + 1}', 'overlaps the previous cue'))
        out += [dict(f, who=f'cue {i + 1}') for f in lint_text(' '.join(c['lines']), c['start'], c['end'], 'srt') if f['code'] in ('K-XREF', 'K-SPELLING')]
    return out
