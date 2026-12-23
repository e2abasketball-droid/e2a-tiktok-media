#!/usr/bin/env python3
"""E2A Innovation Lab S2 / bbintel — TEXT TO PLAY: a written description -> Interactive Playbook board (e2a.playbook/v1).

    python3 -I tools/lab/bbintel/text2play.py "3 has the ball up top, passes to 2, cuts to the weak side. 4 sets a screen
        for 2, then two options appear" --out /tmp/t2p.playbook.json [--id lab-s2-foo] [--name "..."] [--explain]
    python3 -I tools/lab/bbintel/text2play.py --file desc.txt --out board.json
    # then the existing pipeline:  python3 -I tools/lab/playbook/pb2v.py /tmp/t2p.playbook.json --out DIR [--render]

Deterministic grammar parser (no LLM, no network). English, plus a Spanish phrase table translated to the same grammar.
Pipeline: normalise -> clauses (subject + verb phrases) -> ACTIONS -> BEATS (sequential; "while/as/at the same time" =
concurrent) -> timed SCHEDULE (movements with human timing, ball events, screens) + an automatic MAN-TO-MAN DEFENCE
(Xn guards On; on-ball 1.1 m, one pass away / help side, trailing a beaten cutter, late closeouts limited by physics,
passing lanes kept clear, ball-screen coverage: drop by default, switch / blitz / hedge / ice / under from the text)
-> board JSON (board frame: +x = coach's right facing the basket, basket at the top; board_to_play mirrors for the 3D).

Options: "Option A: ... Option B: ...", "If X5 drops, ...; if X5 switches, ...", or "then two options appear" after a ball
screen (auto options from the branch engine: drop -> pull-up, switch -> post the mismatch). Branches share the prefix with
`inherits` + `diverge_at` (compiler resolve_branch), so the set is not rebuilt per option.

Errors: T2PError with the offending phrase and a hint (ambiguous subject, pass by a non-holder, unknown spot/verb, ...).
Generic coaching knowledge: every board is REVIEW_REQUIRED (coach).
"""
import argparse
import copy
import json
import math
import re
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'motion'))
if os.path.dirname(os.path.abspath(__file__)) not in sys.path:  # same-folder modules (def_avoid) when loaded by file path
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import feasible as fz  # noqa: E402  (tools/lab/motion/feasible.py: human min time of a curved path)

HOOP = (0.0, 1.575)
XMAX, YMIN, YMAX = 7.2, 0.45, 11.0
OFF = ['O1', 'O2', 'O3', 'O4', 'O5']
DEF = ['X1', 'X2', 'X3', 'X4', 'X5']

# ------------------------------------------------------------------ court-spot vocabulary (board frame, metres)
# sided spots: (x for the RIGHT side, y); the left side is -x.
SIDED = {
    'corner': (6.6, 1.2), 'deep corner': (6.8, 0.9), 'short corner': (4.3, 1.0), 'dunker spot': (3.2, 0.8), 'dunker': (3.2, 0.8),
    'baseline': (4.9, 0.8), 'wing': (5.4, 6.4), '45': (5.4, 6.4), 'slot': (2.7, 8.1), 'guard spot': (2.7, 8.1),
    'elbow': (2.45, 5.8), 'block': (2.25, 2.4), 'low block': (2.25, 2.4), 'low post': (2.3, 2.6), 'mid post': (2.6, 4.0),
    'post': (2.3, 2.6), 'midrange': (3.6, 4.6), 'mid-range': (3.6, 4.6), 'hash': (2.0, 3.6),
}
CENTER = {
    'top of the key': (0.0, 8.6), 'top of the arc': (0.0, 8.6), 'top': (0.0, 8.6), 'point': (0.0, 8.6), 'logo': (0.0, 10.2),
    'nail': (0.0, 5.8), 'free throw line': (0.0, 5.8), 'free-throw line': (0.0, 5.8), 'foul line': (0.0, 5.8),
    'high post': (0.0, 6.0), 'middle of the paint': (0.0, 3.4), 'paint': (0.0, 3.3), 'lane': (0.0, 3.3), 'key': (0.0, 3.6),
    'rim': (0.0, 2.15), 'basket': (0.0, 2.15), 'hoop': (0.0, 2.15), 'restricted area': (0.0, 2.3), 'middle': (0.0, 6.0),
}
SPOT_WORDS = sorted(list(SIDED) + list(CENTER), key=len, reverse=True)
DEFAULT_SPOTS = {'O1': ('top', 0), 'O2': ('wing', 1), 'O3': ('wing', -1), 'O4': ('corner', 1), 'O5': ('corner', -1)}

# ------------------------------------------------------------------ Spanish -> English phrase table (applied in order)
ES = [
    (r'\bsale (?:del|por el) bloqueo\b', 'uses the screen'), (r'\busa el bloqueo\b', 'uses the screen'),
    (r'\bjugador(?:a)?\s+(\d)', r'\1'), (r'\bel\s+(\d)\b', r'\1'), (r'\bla\s+(\d)\b', r'\1'), (r'\bdefensor(?:a)? (?:de|del) (\d)', r'x\1'),
    (r'\btiene el bal[oó]n', 'has the ball'), (r'\bcon el bal[oó]n', 'has the ball'), (r'\bsube el bal[oó]n', 'has the ball'),
    (r'\bse la pasa a(?:l)?\b', 'passes to'), (r'\bpasa(?: el bal[oó]n)? a(?:l)?\b', 'passes to'), (r'\bdobla(?: el bal[oó]n)? a(?:l)?\b', 'passes to'),
    (r'\bentrega en mano a(?:l)?\b', 'hands off to'),
    (r'\bpone un bloqueo directo\b', 'sets a ball screen'), (r'\bbloqueo directo\b', 'ball screen'),
    (r'\bpone un bloqueo indirecto\b', 'sets a down screen'), (r'\bpone un bloqueo\b', 'sets a screen'), (r'\bbloquea\b', 'sets a screen'),
    (r'\bbloqueo ciego\b', 'back screen'), (r'\bbloqueo\b', 'screen'),
    (r'\bpara\b', 'for'), (r'\bsale del bloqueo\b', 'uses the screen'), (r'\busa el bloqueo\b', 'uses the screen'),
    (r'\bcontin[uú]a(?: hacia el aro| al aro)?\b', 'rolls to the rim'), (r'\bse abre\b', 'pops'), (r'\babre\b', 'pops'),
    (r'\bpuerta atr[aá]s\b', 'backdoor cut'), (r'\bcorta\b', 'cuts'), (r'\bse mueve\b', 'moves'), (r'\bsube\b', 'lifts'), (r'\brellena\b', 'fills'),
    (r'\bpenetra\b', 'drives'), (r'\bbota\b', 'dribbles'), (r'\bataca\b', 'attacks'),
    (r'\btira de tres\b', 'shoots a three'), (r'\btira\b', 'shoots'), (r'\blanza\b', 'shoots'), (r'\bhace (?:una )?bandeja\b', 'lays it up'),
    (r'\bbandeja\b', 'layup'), (r'\bfinaliza\b', 'finishes'),
    (r'\blado d[eé]bil\b', 'weak side'), (r'\blado fuerte\b', 'strong side'), (r'\besquina\b', 'corner'), (r'\bala\b', 'wing'),
    (r'\bcodo\b', 'elbow'), (r'\bposte bajo\b', 'block'), (r'\bposte alto\b', 'high post'), (r'\bl[ií]nea de fondo\b', 'baseline'),
    (r'\btiro libre\b', 'free throw line'), (r'\bpintura\b', 'paint'), (r'\bzona\b', 'paint'), (r'\baro\b', 'rim'), (r'\bcanasta\b', 'basket'),
    (r'\barriba del todo\b', 'top'), (r'\barriba\b', 'top'), (r'\ben lo alto\b', 'at the top'), (r'\bcabecera\b', 'top'),
    (r'\bderecha\b', 'right'), (r'\bizquierda\b', 'left'),
    (r'\by aparecen dos opciones\b', 'then two options appear'), (r'\baparecen dos opciones\b', 'two options appear'),
    (r'\bopci[oó]n\b', 'option'), (r'\bsi\b', 'if'), (r'\bcambia(?:n)?\b', 'switches'), (r'\bflota\b', 'drops'), (r'\bhace un 2x1\b', 'blitzes'),
    (r'\bluego\b', 'then'), (r'\bdespu[eé]s\b', 'then'), (r'\bentonces\b', 'then'), (r'\bmientras\b', 'while'),
    (r'\bal\b', 'to the'), (r'\ben el\b', 'at the'), (r'\ben la\b', 'at the'), (r'\bhacia el\b', 'to the'), (r'\bhacia la\b', 'to the'),
    (r'\bdel\b', 'of the'), (r'\by\b', 'and'), (r'\bel\b', 'the'), (r'\bla\b', 'the'),
]
ES_HINT = re.compile(r'\b(tiene|pasa|corta|bloqueo|bloquea|esquina|bal[oó]n|lado d[eé]bil|aparecen|opci[oó]n|tira|bandeja|penetra)\b')

POS_NAMES = [(r'\bpoint guard\b|\bpg\b|\bthe 1\b|\bone\b(?= (?:has|passes|dribbles|drives|uses|cuts))', '1'),
             (r'\bshooting guard\b|\bsg\b|\bthe 2\b', '2'), (r'\bsmall forward\b|\bsf\b|\bthe 3\b', '3'),
             (r'\bpower forward\b|\bpf\b|\bthe 4\b', '4'), (r'\bcent(?:er|re)\b|\bthe big\b|\bthe 5\b', '5')]

COVERAGE_WORDS = {
    'drop': r'drops?|sags?|stays? back|plays? drop', 'switch': r'switch(?:es)?', 'blitz': r'blitz(?:es)?|traps?|doubles?',
    'hedge': r'hedges?(?: and recovers)?|shows?(?: and recovers)?', 'ice': r'ices?|forces? baseline|downs?',
    'under': r'goes under|ducks under', 'help': r'helps?|sinks?|tags?(?: the roll(?:er)?)?', 'stay': r'stays?(?: home| attached)?|follows?',
}


class T2PError(ValueError):
    def __init__(self, msg, phrase=None, hint=None):
        self.msg, self.phrase, self.hint = msg, phrase, hint
        super().__init__(msg + (f' | phrase: "{phrase}"' if phrase else '') + (f' | hint: {hint}' if hint else ''))


def r3(v):
    return round(float(v), 3)


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def unit(v):
    n = math.hypot(v[0], v[1]) or 1e-9
    return (v[0] / n, v[1] / n)


def clamp_pt(p):
    return [r3(max(-XMAX, min(XMAX, p[0]))), r3(max(YMIN, min(YMAX, p[1])))]


def seg_dist(p, a, b):
    ax, ay = b[0] - a[0], b[1] - a[1]
    L2 = ax * ax + ay * ay
    u = 0.0 if L2 < 1e-9 else max(0.0, min(1.0, ((p[0] - a[0]) * ax + (p[1] - a[1]) * ay) / L2))
    return math.hypot(p[0] - a[0] - u * ax, p[1] - a[1] - u * ay)


def smooth(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


# ------------------------------------------------------------------ normalisation and clause split
def normalise(text):
    s = ' ' + text.strip().lower() + ' '
    s = s.replace('’', "'").replace('–', '-').replace('—', '-')
    lang = 'es' if ES_HINT.search(s) else 'en'
    if lang == 'es':
        for pat, rep in ES:
            s = re.sub(pat, rep, s)
    s = re.sub(r'\bplayer\s+(\d)\b', r'\1', s)
    s = re.sub(r'#(\d)\b', r'\1', s)
    s = re.sub(r'\bo([1-5])\b', r'\1', s)
    s = re.sub(r"\b([1-5])'s (?:defender|man|guard)\b", r'x\1', s)
    s = re.sub(r'\bthe defender (?:of|on) ([1-5])\b', r'x\1', s)
    for pat, rep in POS_NAMES:
        s = re.sub(pat, rep, s)
    s = re.sub(r'\b(?:the )?defen[cs]e\b|\bthey\b', 'xall', s)
    s = re.sub(r'\s+', ' ', s)
    return s.strip(), lang


def side_of(x):
    return 1 if x > 0.3 else (-1 if x < -0.3 else 0)


# ------------------------------------------------------------------ actions
class Parser:
    """text -> {'setup': {pid: spot}, 'holder', 'beats': [[action]], 'options': [{'label', 'cond', 'beats'}], 'warnings'}"""

    def __init__(self, text):
        self.raw = text
        self.s, self.lang = normalise(text)
        self.warnings = []
        self.setup, self.holder = {}, None
        self.subject = None
        self.last_screen = None

    # -------------------------------------------------- spots
    def spot(self, phrase, pid=None, ctx=None, required=True):
        """phrase -> [x, y] (board frame). ctx = Scheduler-like object with pos/holder for weak/strong side."""
        p = ' ' + phrase.strip().strip(',.') + ' '
        side = 1 if re.search(r'\bright\b', p) else (-1 if re.search(r'\bleft\b', p) else 0)
        ball_x = 0.0
        if ctx is not None and ctx.get('holder'):
            ball_x = ctx['pos'][ctx['holder']][0]
        cur = ctx['pos'].get(pid) if (ctx is not None and pid) else None
        if re.search(r'\bweak[- ]side\b|\bhelp side\b|\bopposite side\b|\bother side\b|\bopposite\b', p):
            bs = side_of(ball_x)
            if bs == 0:
                bs = side_of(cur[0]) if cur else 1
                bs = bs or 1
                self.warnings.append(f'"{phrase.strip()}": the ball is in the middle, weak side taken as the side away from {pid}\'s start')
                side = -bs if not side else side
            side = side or -bs
        elif re.search(r'\bstrong[- ]side\b|\bball[- ]side\b|\bsame side\b', p):
            side = side or side_of(ball_x) or 1
        for w in SPOT_WORDS:
            if re.search(r'\b' + re.escape(w) + r'\b', p):
                if w in CENTER:
                    x, y = CENTER[w]
                    if w in ('rim', 'basket', 'hoop', 'restricted area') and cur is not None:
                        x = 0.6 * (side or side_of(cur[0]) or 1)
                    elif w in ('paint', 'lane', 'key') and side:
                        x = 1.0 * side
                    return [x, y]
                x, y = SIDED[w]
                if not side:
                    if re.search(r'\bweak|strong|ball|same|opposite|other', p):
                        side = 1
                    elif cur is not None and side_of(cur[0]):
                        side = side_of(cur[0])
                    elif ctx is not None:
                        # free side first (the right if both are free)
                        occ = [q for k, q in ctx['pos'].items() if k.startswith('O') and k != pid]
                        side = 1 if not any(dist(q, (x, y)) < 1.5 for q in occ) else -1
                    else:
                        side = 1
                return [x * side, y]
        if re.search(r'\b(?:weak|strong|ball|help|same|opposite|other)[- ]?side\b|\bopposite\b', p) and side:
            occ = [q for k, q in (ctx['pos'].items() if ctx else []) if k.startswith('O') and k != pid]
            for w in ('wing', 'corner', 'slot'):
                q = (SIDED[w][0] * side, SIDED[w][1])
                if not any(dist(o, q) < 1.6 for o in occ):
                    return list(q)
            return [SIDED['wing'][0] * side, SIDED['wing'][1]]
        if required:
            raise T2PError('unknown court spot', phrase.strip(),
                           'use: top, slot, wing, corner, elbow, block, low/high post, short corner, dunker spot, nail, rim, '
                           'paint, weak side, strong side (+ left/right)')
        return None

    def _quiet_spot(self, phrase):
        n = len(self.warnings)
        try:
            return self.spot(phrase, required=False) is not None
        finally:
            del self.warnings[n:]

    # -------------------------------------------------- tokenising
    def pid(self, tok):
        tok = tok.strip()
        if re.fullmatch(r'[1-5]', tok):
            return 'O' + tok
        if re.fullmatch(r'x[1-5]', tok):
            return 'X' + tok[1]
        return None

    def split_options(self, s):
        """-> (prefix text, [(label, cond, text)])"""
        m = re.search(r'(?:,|\.|;)?\s*(?:and then |then |and )?(?:two|2|three|3) (?:(?:possible|different|offensive|attacking|main|clear) )*options (?:appear|open(?: up)?|come up|arise|are available)\s*[:.]?', s)
        opts_txt, prefix, auto = None, s, False
        if m:
            prefix, opts_txt = s[:m.start()], s[m.end():].strip()
            auto = not opts_txt.strip(' .;')
        mo = re.search(r'\boption (?:a|1)\b\s*[:.)-]?', s)
        if mo and not m:
            prefix, opts_txt = s[:mo.start()], s[mo.start():]
        mi = re.search(r'(?:^|[.;,]\s*|\bthen\s+)if (?:x[1-5]|xall|the defender)\b', s if not m else (opts_txt or ''))
        if mi and not mo and not m:
            prefix, opts_txt = s[:mi.start()], s[mi.start():].lstrip('.;, ')
            if opts_txt.startswith('then '):
                opts_txt = opts_txt[5:]
        if auto:
            return prefix, 'AUTO'
        if not opts_txt:
            return prefix, []
        parts = re.split(r'\boption (?:a|b|c|1|2|3)\b\s*[:.)-]?|\(?\b[abc]\)\s|(?:^|[.;]\s*)(?=if\b)|\bor if\b|\botherwise\b', opts_txt)
        parts = [p.strip(' .;,') for p in parts if p and p.strip(' .;,')]
        out = []
        for k, p in enumerate(parts):
            cond = None
            mc = re.match(r'(?:if )(?P<who>x[1-5]|xall|the defender|the screener\'s defender)\s+(?P<v>[a-z\- ]+?)(?:,|\s+then\b|:)\s*(?P<rest>.*)$', p)
            if mc:
                cov = self.coverage_word(mc.group('v'))
                if not cov:
                    raise T2PError('unknown defensive reaction in the option', p, 'use: drops, switches, blitzes/traps, hedges/shows, '
                                   'ices, goes under, helps/sinks, stays')
                cond = {'who': self.pid(mc.group('who')) if mc.group('who').startswith('x') and mc.group('who') != 'xall' else 'screen',
                        'coverage': cov, 'text': mc.group('who') + ' ' + mc.group('v')}
                p = mc.group('rest')
            out.append((chr(ord('A') + k), cond, p))
        if len(out) < 2:
            raise T2PError('only one option found', opts_txt, 'write "Option A: ... Option B: ..." or "If X5 drops, ... If X5 switches, ..."')
        return prefix, out

    def coverage_word(self, v):
        v = v.strip()
        for cov, pat in COVERAGE_WORDS.items():
            if re.fullmatch(r'(?:' + pat + r')(?: the (?:screen|ball|ball screen|pick|handler|roll(?:er)?))?(?: hard)?', v):
                return cov
        return None

    def clauses(self, s):
        """-> [(concurrent, text)]"""
        s = re.sub(r',?\s*\b(?:and then|after that|then|next|finally)\b,?\s*', ' . ', s)
        out = []
        for sent in re.split(r'[.;!?\n]+', s):
            sent = sent.strip(' ,')
            if not sent:
                continue
            parts = re.split(r',?\s*\b(while|as|at the same time as|meanwhile|simultaneously)\b\s*,?\s*', sent)
            out.append((False, parts[0]))
            for k in range(1, len(parts) - 1, 2):
                if parts[k + 1].strip():
                    out.append((True, parts[k + 1]))
        return [(c, t.strip(' ,')) for c, t in out if t.strip(' ,')]

    def verb_phrases(self, clause):
        """'3 has the ball up top, passes to 2 and cuts to the weak side' -> [(subject, phrase)]"""
        res = []
        for chunk in re.split(r',\s*|\s+and\s+(?=(?:[1-5]|x[1-5]|xall|he|she|then)?\s*[a-z])', clause):
            chunk = chunk.strip()
            if not chunk:
                continue
            m = re.match(r'^(?:then\s+)?(?P<sub>[1-5]|x[1-5]|xall|he|she|him|her)\b\s*(?P<rest>.*)$', chunk)
            if m:
                sub = m.group('sub')
                if sub in ('he', 'she', 'him', 'her'):
                    if not self.subject:
                        raise T2PError('pronoun without a player', chunk, 'name the player first, e.g. "3 passes to 2"')
                    sub_id = self.subject
                else:
                    sub_id = 'XALL' if sub == 'xall' else self.pid(sub)
                rest = m.group('rest').strip()
                if not rest:
                    # "1 and 5" style subjects are not supported
                    raise T2PError('a player without an action', chunk, 'give each player a verb: "5 sets a ball screen for 1"')
                self.subject = sub_id
                res.append((sub_id, rest))
            else:
                if not self.subject:
                    raise T2PError('no player for this action', chunk, 'start the sentence with a player number (1-5) or X1-X5')
                res.append((self.subject, chunk))
        return res

    # -------------------------------------------------- one verb phrase -> action dict
    def action(self, sub, ph, started):
        ph = re.sub(r'^(?:then|also|immediately|quickly)\s+', '', ph).strip()
        raw = ph
        if sub.startswith('X') or sub == 'XALL':
            cov = None
            for c, pat in COVERAGE_WORDS.items():
                if re.match(r'(?:' + pat + r')\b', ph):
                    cov = c
                    break
            if ph.startswith('closes out') or ph.startswith('close out'):
                cov = 'closeout'
            if ph.startswith('goes over') or ph.startswith('chases'):
                cov = 'over'
            if not cov:
                raise T2PError('unknown defensive action', f'{sub} {raw}', 'defenders: drops, switches, blitzes/traps, hedges/shows, ices, '
                               'goes under/over, helps/sinks/tags, closes out, stays')
            return {'type': 'coverage', 'who': sub, 'coverage': cov, 'phrase': raw}
        # initial possession / spot
        m = re.match(r'^(?:has|with|brings|holds|is bringing)(?: up)? the ball(?: up)?(?:\s+(?:at|on|in|from)?\s*(?:the\s+)?(?P<spot>.+))?$', ph)
        if m:
            if self.holder and self.holder != sub and started:
                raise T2PError(f'{sub} cannot "have the ball": {self.holder} has it', raw, 'use a pass: "2 passes to 3"')
            return {'type': 'possess', 'pid': sub, 'spot': m.group('spot')}
        m = re.match(r'^(?:is|starts|stands|sets up|lines up|spots up|waits|sits|begins|positioned)?\s*(?:at|on|in|up)\s+(?:the\s+)?(?P<spot>.+)$', ph)
        if m and not started and self._quiet_spot(m.group('spot')):
            return {'type': 'place', 'pid': sub, 'spot': m.group('spot')}
        if not started and self._quiet_spot(ph) and not re.match(r'^(?:cuts|moves|goes|runs|drives|dribbles|lifts|pops|rolls|slips|flashes|fills|relocates|drifts)', ph):
            return {'type': 'place', 'pid': sub, 'spot': ph}
        # pass / handoff
        m = re.match(r'^(?:hands?|handing)(?: it| the ball)? off to (?P<to>[1-5])\b|^(?:dho|handoff|hand-off)s? (?:to|with) (?P<to2>[1-5])\b', ph)
        if m:
            return {'type': 'handoff', 'from': sub, 'to': 'O' + (m.group('to') or m.group('to2'))}
        m = re.match(r'^(?:passes|pass|swings|reverses|kicks|skips|hits|feeds|dumps|throws|lobs|finds|bounces|whips|pitches|makes (?:a|the) (?:pass|skip pass|pocket pass|entry pass))'
                     r'(?: (?:it|the ball))?(?: (?:out|back|over|ahead|down|inside|across|up))?(?: (?:it|the ball))?(?: (?:to|into))?\s+(?:the\s+)?(?P<to>[1-5])\b(?P<tail>.*)$', ph)
        if m:
            style = 'bounce' if re.search(r'bounce|pocket', ph) else ('overhead' if re.search(r'lob|skip|overhead', ph) else 'chest')
            return {'type': 'pass', 'from': sub, 'to': 'O' + m.group('to'), 'style': style}
        # screens
        m = re.match(r'^(?:sets|set|comes up to set|comes to set|comes up and sets|runs up to set|screens|screen|picks|sets up)'
                     r'(?: (?:a|an|the))?(?: (?P<kind>ball|on-ball|on ball|high|side|down|back|flare|pin-?down|cross|up|wide|elevator|hammer|stagger|ghost|spain|drag|step-up|step up))?'
                     r'(?: (?:screen|pick|ball screen|pick and roll|pick-and-roll))?(?: (?:for|on) (?P<user>[1-5]|x[1-5]))?'
                     r'(?: (?:at|on|near) (?:the )?(?P<spot>.+))?$', ph)
        if m and (re.search(r'screen|pick', ph)):
            kind = (m.group('kind') or '').replace('on ball', 'ball').replace('on-ball', 'ball').replace('pin-down', 'pin_down').replace('pindown', 'pin_down')
            kind = {'high': 'ball', 'side': 'ball', 'drag': 'ball', 'step-up': 'ball', 'step up': 'ball', 'wide': 'down', '': None}.get(kind, kind)
            user = m.group('user')
            if user and user.startswith('x'):
                user = user[1]
            return {'type': 'screen', 'screener': sub, 'user': ('O' + user) if user else None, 'kind': kind, 'spot': m.group('spot'), 'phrase': raw}
        m = re.match(r'^(?:uses|comes off|curls off|goes off|attacks off|runs off|rejects|refuses|splits)(?: the)?(?: ball)? (?:screen|pick|screens)'
                     r'(?: (?:going|to the|toward the|towards the|to his|to her|to))?\s*(?P<dir>left|right|middle|baseline)?(?: (?:side|hand))?'
                     r'(?:,? (?:and )?(?:dribbles |drives |gets |goes |heads |comes )?(?:to|into|toward|towards) (?:the )?(?P<spot>.+))?$', ph)
        if m:
            reject = ph.startswith('reject') or ph.startswith('refuse')
            d = m.group('dir')
            return {'type': 'use_screen', 'pid': sub, 'dir': d, 'spot': m.group('spot'), 'reject': reject, 'phrase': raw}
        m = re.match(r'^(?P<v>rolls|roll|short[- ]rolls|dives|pops|pop|slips|slip|flares|fades|curls|replaces|ghosts)(?: (?:hard|out|back|up|open))?(?: (?:to|into|toward|towards|at) (?:the )?(?P<spot>.+))?$', ph)
        if m:
            v = m.group('v').replace('-', ' ')
            kind = {'rolls': 'roll', 'roll': 'roll', 'short rolls': 'short_roll', 'dives': 'roll', 'pops': 'pop', 'pop': 'pop', 'slips': 'slip',
                    'slip': 'slip', 'flares': 'flare', 'fades': 'fade', 'curls': 'curl', 'replaces': 'move', 'ghosts': 'pop'}[v]
            return {'type': 'screener_move', 'pid': sub, 'kind': kind, 'spot': m.group('spot'), 'phrase': raw}
        # shots (before moves: "goes up for the layup")
        if re.match(r'^(?:shoots|shoot|pulls up|pull up|takes the (?:shot|three|jumper|open shot)|takes a (?:shot|three|jumper)|hits the (?:three|shot|jumper)|knocks down|lets it fly|fires|scores|finishes|'
                    r'lays it (?:up|in)|lays up|layup|goes up|dunks|floater|shoots a .*|catches and shoots|catch and shoot|rises)', ph):
            kind = 'layup' if re.search(r'lay|dunk|finish|floater|goes up', ph) else 'shot'
            return {'type': 'shot', 'pid': sub, 'kind': kind, 'pullup': 'pull' in ph, 'phrase': raw}
        # cuts
        m = re.match(r'^(?:(?P<adj>basket|backdoor|back door|v|l|flash|face|front|baseline|ucla|shallow|zipper|hard|diagonal)[- ]?)?(?:cuts|cut|goes backdoor|flashes|back-cuts|backcuts)'
                     r'(?: (?:hard|back|through|across|up|out|down|over))?(?: (?:to|into|toward|towards|through|across|at|along) (?:the )?(?P<spot>.+))?$', ph)
        if m:
            adj = (m.group('adj') or '')
            spot = m.group('spot')
            if not spot:
                if adj in ('basket', 'backdoor', 'back door', 'front', 'face', 'diagonal') or 'backdoor' in ph or 'back-cut' in ph or 'backcut' in ph:
                    spot = 'rim'
                elif adj == 'flash' or ph.startswith('flashes'):
                    spot = 'high post'
                elif adj == 'shallow':
                    spot = 'slot'
                else:
                    raise T2PError('cut without a destination', raw, 'say where: "cuts to the weak-side corner", "basket cut", "backdoor cut"')
            return {'type': 'move', 'pid': sub, 'kind': 'backdoor' if 'back' in adj or 'backdoor' in ph else 'cut', 'spot': spot, 'phrase': raw}
        # drives / dribbles (holder)
        m = re.match(r'^(?:dribbles|dribble|drives|drive|attacks|attack|penetrates|pushes|takes it|takes (?:his|her) (?:man|defender)|goes|heads)'
                     r'(?P<mods>(?: (?:hard|left|right|middle|baseline|downhill|the ball|it|across|over|out|back|away))*)'
                     r'(?: (?:to|into|toward|towards|at|for) (?:the )?(?P<spot>.+))?$', ph)
        if m and (sub == self.cur_holder or not ph.startswith(('goes', 'heads'))):
            if sub != self.cur_holder:
                raise T2PError(f'{sub} dribbles/drives but does not have the ball (holder: {self.cur_holder})', raw,
                               f'pass to {sub} first, or use "cuts"/"moves" for a player without the ball')
            spot = m.group('spot')
            mods = m.group('mods') or ''
            if not spot:
                if re.search(r'attack|drive|penetrat|downhill', ph):
                    spot = 'rim'
                else:
                    raise T2PError('dribble without a destination', raw, 'say where: "dribbles to the right wing", "drives to the rim"')
            if 'baseline' in mods and 'rim' in spot:
                spot = spot + ' baseline'
            return {'type': 'dribble', 'pid': sub, 'spot': spot, 'mods': mods.strip(), 'phrase': raw}
        # generic moves
        m = re.match(r'^(?:moves|move|lifts|lift|drifts|drift|relocates|fills|fill|rotates|spots up|slides|sprints|runs|jogs|walks|goes|comes|steps|shifts|circles|exits|empties|clears|clears out|heads|rises|gets)'
                     r'(?: (?:up|out|over|back|down|across|away|open))*(?: (?:to|into|in|toward|towards|at|for|on) (?:the )?(?P<spot>.+))?$', ph)
        if m:
            spot = m.group('spot')
            if not spot:
                if re.match(r'^(?:lifts|lift)', ph):
                    spot = 'wing'
                elif re.match(r'^(?:clears|empties|exits)', ph):
                    spot = 'weak side corner'
                else:
                    raise T2PError('movement without a destination', raw, 'say where: "lifts to the wing", "moves to the left corner"')
            kind = ph.split()[0].rstrip('s')
            kind = {'lift': 'lift', 'drift': 'drift', 'relocate': 'relocate', 'sprint': 'sprint', 'jog': 'jog', 'rotate': 'move'}.get(kind, 'move')
            return {'type': 'move', 'pid': sub, 'kind': kind, 'spot': spot, 'phrase': raw}
        m = re.match(r'^replaces (?P<who>[1-5])$', ph)
        if m:
            return {'type': 'move', 'pid': sub, 'kind': 'move', 'replace': 'O' + m.group('who'), 'phrase': raw}
        raise T2PError('could not understand this action', f'{sub} {raw}',
                       'verbs: has the ball, passes to N, dribbles/drives to SPOT, cuts to SPOT, sets a (ball/down/back/flare) screen for N, '
                       'uses the screen (left/right), rolls, pops, slips, lifts/moves to SPOT, shoots, lays it up')

    # -------------------------------------------------- whole text
    def parse(self):
        prefix, opts = self.split_options(self.s)
        self.cur_holder = None
        beats = self.parse_beats(prefix, started=False)
        holder_after = self.cur_holder
        options = []
        if opts == 'AUTO':
            options = 'AUTO'
        else:
            for label, cond, txt in opts:
                self.cur_holder = holder_after
                self.subject = None
                b = self.parse_beats(txt, started=True)
                options.append({'label': label, 'cond': cond, 'beats': b, 'text': txt})
        if not any(a['type'] in ('possess',) for bt in beats for a in bt) and self.holder is None:
            first_pass = next((a for bt in beats for a in bt if a['type'] in ('pass', 'dribble', 'handoff')), None)
            if first_pass is None:
                raise T2PError('nobody has the ball', self.raw[:80], 'say who has it: "1 has the ball at the top"')
        return {'setup': self.setup, 'holder': self.holder, 'beats': beats, 'options': options, 'warnings': self.warnings, 'lang': self.lang}

    def parse_beats(self, text, started):
        beats = []
        for conc, cl in self.clauses(text):
            acts = []
            for sub, ph in self.verb_phrases(cl):
                a = self.action(sub, ph, started or bool(beats))
                if a['type'] == 'possess':
                    if self.holder is None and not started:
                        self.holder = a['pid']
                    self.cur_holder = a['pid']
                    if a.get('spot'):
                        self.setup[a['pid']] = a['spot']
                    continue
                if a['type'] == 'place':
                    self.setup[a['pid']] = a['spot']
                    continue
                if a['type'] in ('pass', 'handoff'):
                    if self.cur_holder is None and not beats and not acts and self.holder is None:
                        self.holder = self.cur_holder = a['from']
                    if a['from'] != self.cur_holder:
                        raise T2PError(f"{a['from']} passes but {self.cur_holder} has the ball", ph,
                                       f"the ball is with {self.cur_holder}: make {self.cur_holder} pass, or give {a['from']} the ball first")
                    if a['to'] == a['from']:
                        raise T2PError('a pass to himself', ph)
                    self.cur_holder = a['to']
                if a['type'] == 'dribble' and self.holder is None and self.cur_holder is None:
                    self.holder = self.cur_holder = a['pid']
                if a['type'] == 'shot' and a['pid'] != self.cur_holder:
                    raise T2PError(f"{a['pid']} shoots but {self.cur_holder} has the ball", ph, f"pass to {a['pid']} first")
                acts.append(a)
            if not acts:
                continue
            # a pass and a move by the passer in one clause ("passes to 2 and cuts") are sequential beats
            groups, cur = [], []
            for a in acts:
                if cur and (any(_actor(b) == _actor(a) for b in cur) or a['type'] == 'shot' or any(b['type'] in ('pass', 'handoff', 'shot') for b in cur)
                            or a['type'] in ('pass', 'handoff') and any(b['type'] in ('move', 'dribble', 'screen', 'use_screen', 'screener_move') for b in cur)):
                    groups.append(cur)
                    cur = []
                cur.append(a)
            groups.append(cur)
            if conc and beats:
                beats[-1].extend(groups[0])
                beats.extend(groups[1:])
            else:
                beats.extend(groups)
        return beats


def _actor(a):
    return a.get('pid') or a.get('from') or a.get('screener') or a.get('who')


# ------------------------------------------------------------------ scheduler (timed board branch) + default man defence
SPEED = {'cut': 3.4, 'backdoor': 3.6, 'move': 2.8, 'lift': 2.8, 'drift': 2.6, 'relocate': 2.8, 'sprint': 4.0, 'jog': 2.2,
         'dribble': 2.6, 'screen_set': 2.4, 'roll': 3.0, 'pop': 2.6, 'slip': 3.2, 'short_roll': 2.6, 'flare': 3.0, 'fade': 2.6, 'curl': 3.2}
ACC = 11.5        # design cap for 6L/T^2 (board_to_play FAIL > 17 tangential, library p90 14.3)
DEF_REACT = 0.15  # defender reaction delay (the read comes first)
PASS_SPEED = 9.0
SQUARE_S = 0.5    # passer stands still before the release (play.ts squares up over the last 0.8 s)
GATHER_S = 0.45   # catch / stop -> shot


def leg_time(L, kind='move'):
    if L < 1e-6:
        return 0.0
    return max(0.6, L / SPEED.get(kind, 2.8), math.sqrt(6 * L / ACC))


class Scheduler:
    """Builds one timed board branch from beats. State: pos, holder, guards; outputs movements, ball, screens, phases."""

    def __init__(self, start, holder, guards=None, t0=0.0, coverage_default='drop', avoid_offense=False):
        self.pos = {k: list(v) for k, v in start.items()}
        self.holder = holder
        self.guards = dict(guards or {f'X{i}': f'O{i}' for i in range(1, 6)})
        self.t = t0
        self.mv = {k: [] for k in self.pos}
        self.busy = {k: t0 for k in self.pos}
        self.ball = []           # e2a.playbook ball events
        self.ball_t = t0         # time up to which the ball timeline is written
        self.screens, self.phases, self.coverages, self.notes = [], [], [], []
        self.marks = {}
        self.last_screen = None
        self.coverage_default = coverage_default
        self.pending_cov = {}
        self.finished = False
        self.shooter = None
        self.answer = None
        self.avoid_offense = avoid_offense   # S2 bbfix: attackers wait / bend around bodies too (False = wave-1 behaviour)
        self.avoid_log = []

    # ---------------------------------------------- primitives
    def ctx(self):
        return {'pos': self.pos, 'holder': self.holder}

    def add_leg(self, pid, kind, pts, t0, dur):
        pts = [clamp_pt(p) for p in pts]
        while pts and dist(pts[-1], self.pos[pid]) < 0.05 and len(pts) == 1:
            return t0
        t0 = max(t0, self.busy[pid])
        if self.mv[pid] and t0 - self.busy[pid] < 0.005:
            t0 = self.mv[pid][-1]['t0'] + self.mv[pid][-1]['dur']  # exactly the previous end (no repeated track time)
        seg = [self.pos[pid]] + pts
        clean = [seg[0]]
        for q in seg[1:]:
            if dist(q, clean[-1]) > 0.08:
                clean.append(q)
        if len(clean) < 2:
            return t0
        L = sum(dist(a, b) for a, b in zip(clean, clean[1:]))
        dur = max(dur, leg_time(L, kind))
        mk = {'cut': 'cut', 'backdoor': 'backdoor', 'dribble': 'dribble', 'screen_set': 'screen_set', 'roll': 'roll', 'short_roll': 'roll',
              'pop': 'pop', 'slip': 'slip', 'flare': 'flare', 'fade': 'fade', 'curl': 'curl', 'lift': 'lift', 'drift': 'drift',
              'relocate': 'relocate', 'sprint': 'sprint', 'jog': 'jog', 'defend': 'defend', 'help': 'help', 'recover': 'recover',
              'closeout': 'closeout', 'switch': 'switch', 'trap': 'trap', 'drop': 'drop', 'hedge': 'hedge', 'rotate': 'rotate',
              'chase': 'chase'}.get(kind, 'move')
        self.mv[pid].append({'kind': mk, 't0': t0 if (self.mv[pid] and t0 == self.mv[pid][-1]['t0'] + self.mv[pid][-1]['dur']) else r3(t0), 'via': [list(map(r3, q)) for q in clean[1:-1]], 'to': list(map(r3, clean[-1])), 'dur': r3(dur)})
        self.pos[pid] = list(clean[-1])
        self.busy[pid] = t0 + dur
        return t0 + dur

    def pos_at(self, pid, t):
        """position of a player at time t from his legs (smoothstep approx of the compiler's eased legs)."""
        cur = self._start[pid]
        for m in self.mv[pid]:
            if t < m['t0']:
                return list(cur)
            seg = [cur] + m['via'] + [m['to']]
            if t <= m['t0'] + m['dur']:
                u = smooth((t - m['t0']) / m['dur'])
                lens = [dist(a, b) for a, b in zip(seg, seg[1:])]
                tot = sum(lens) or 1e-9
                d = u * tot
                for a, b, l in zip(seg, seg[1:], lens):
                    if d <= l + 1e-9:
                        w = d / (l or 1e-9)
                        return [a[0] + (b[0] - a[0]) * w, a[1] + (b[1] - a[1]) * w]
                    d -= l
                return list(seg[-1])
            cur = m['to']
        return list(cur)

    # ---------------------------------------------- S2 bbfix: attacker collision avoidance (wait / bend, feasible timing)
    CLEAR = 0.8       # m centre-to-centre kept by a new leg against every body (test-play 0.5, BODY_OVERLAP 0.6, + margin)

    def _sep(self, pid, ta, tb, step=1 / 30, skip=()):
        """closest approach of pid to any other body over [ta, tb] with everyone's CURRENT legs -> (d, other, t)."""
        worst = (9.0, None, None)
        n = max(1, int(math.ceil((tb - ta) / step)))
        for i in range(n + 1):
            t = ta + (tb - ta) * i / n
            p = self.pos_at(pid, t)
            for o in self.pos:
                if o == pid or o in skip:
                    continue
                q = self.pos_at(o, t)
                d = dist(p, q)
                if d < worst[0]:
                    worst = (d, o, t)
        return worst

    def min_sep(self, t0=None, t1=None, step=1 / 30):
        """closest pair over [t0, t1] (default: from the first leg's start state to the end) -> (d, a, b, t)."""
        t0 = 0.0 if t0 is None else t0
        t1 = max(self.t, self.ball_t) if t1 is None else t1
        ks = sorted(self.pos)
        worst = (9.0, None, None, None)
        n = max(1, int(math.ceil((t1 - t0) / step)))
        for i in range(n + 1):
            t = t0 + (t1 - t0) * i / n
            P = {k: self.pos_at(k, t) for k in ks}
            for ia, a in enumerate(ks):
                for b in ks[ia + 1:]:
                    d = dist(P[a], P[b])
                    if d < worst[0]:
                        worst = (d, a, b, t)
        return worst

    # ---------------------------------------------- S2 bbfix: per-beat repair (whole-beat separation, any pair)
    def _leg_start(self, pid, i):
        return list(self.mv[pid][i - 1]['to']) if i > 0 else list(self._start[pid])

    def _shift_from(self, pid, i, w):
        for m in self.mv[pid][i:]:
            m['t0'] = r3(m['t0'] + w)
        self.busy[pid] += w

    def repair_beat(self, t, t_end, locked=(), deadline=None, clear=0.65, iters=8):
        """after a beat is scheduled: while two bodies come closer than `clear` (model), re-plan the leg of one of them that is
        moving at that moment: wait (players not in a ball event), bend around the other body (feasible.py time), or for a
        defender stop short. A change is kept only if the beat's closest pair improves (no new overlap elsewhere)."""
        if not self.avoid_offense or not getattr(self, '_start', None):
            return
        for _ in range(iters):
            d, a, b, tc = self.min_sep(t, t_end + 0.3, step=1 / 20)
            if d >= clear:
                return
            best = None
            for pid, other in ((a, b), (b, a)):
                idx = [i for i, m in enumerate(self.mv[pid]) if m['t0'] >= t - 1e-6 and m['t0'] - 0.05 <= tc <= m['t0'] + m['dur'] + 0.05]
                if not idx and pid in DEF:
                    # a standing defender steps off the attacker's line (inserted short leg, free time slot only)
                    cand = self._step_off(pid, other, tc, t)
                    if cand:
                        snap = self._snap(pid)
                        for mv_new, pos_new, busy_new in cand:
                            self.mv[pid], self.pos[pid], self.busy[pid] = mv_new, pos_new, busy_new
                            d2 = self.min_sep(t, t_end + 0.3, step=1 / 20)[0]
                            if best is None or d2 > best[0] + 1e-6:
                                best = (d2, pid, copy.deepcopy(self.mv[pid]), list(self.pos[pid]), self.busy[pid], 'step', None)
                        self._restore(pid, snap)
                    continue
                if not idx or self.mv[pid][idx[0]]['kind'] == 'screen_set':
                    continue
                i = idx[0]
                snap = self._snap(pid)
                opts = []
                if pid not in locked:
                    opts += [('wait', w) for w in (0.15, 0.3, 0.5, 0.75, 1.0)]
                q = self.pos_at(other, tc)
                p0 = self.pos_at(pid, tc)
                nrm = unit((p0[0] - q[0], p0[1] - q[1])) if dist(p0, q) > 0.05 else (1.0, 0.0)
                for off in (0.9, 1.2, 1.5):
                    for sg in (1, -1, 0):
                        nn = nrm if sg == 1 else ((-nrm[1], nrm[0]) if sg == -1 else (nrm[1], -nrm[0]))
                        opts.append(('bend', clamp_pt([q[0] + nn[0] * off, q[1] + nn[1] * off])))
                if pid in DEF:
                    opts += [('short', 0.5), ('short', 0.9)]
                for kind, val in opts:
                    self._restore(pid, snap)
                    m = self.mv[pid][i]
                    if kind == 'wait':
                        self._shift_from(pid, i, val)
                    elif kind == 'bend':
                        a0 = self._leg_start(pid, i)
                        pts = [list(v) for v in m['via']] + [list(m['to'])]
                        # insert by projection order along the leg
                        poly = [a0] + pts
                        k = min(range(len(poly) - 1), key=lambda j: seg_dist(val, poly[j], poly[j + 1]))
                        pts.insert(k, val)
                        pl = [a0] + pts
                        if any(self._turn(pl, j) > 100 for j in range(1, len(pl) - 1)):
                            continue
                        nd = max(m['dur'], self.feasible_dur(a0, pts, m['kind']))
                        m['via'] = [list(map(r3, v)) for v in pts[:-1]]
                        if nd > m['dur'] + 1e-6:
                            dd = nd - m['dur']
                            m['dur'] = r3(nd)
                            self._shift_from(pid, i + 1, dd)
                            if i == len(self.mv[pid]) - 1:
                                self.busy[pid] = m['t0'] + m['dur']
                    elif kind == 'short':
                        a0 = self._leg_start(pid, i)
                        tgt = m['to']
                        L = dist(a0, tgt)
                        if L < val + 0.3 or m['via']:
                            continue
                        u = unit((tgt[0] - a0[0], tgt[1] - a0[1]))
                        m['to'] = [r3(tgt[0] - u[0] * val), r3(tgt[1] - u[1] * val)]
                        if i == len(self.mv[pid]) - 1:
                            self.pos[pid] = list(m['to'])
                    last = self.mv[pid][-1]
                    if deadline is not None and pid in locked and last['t0'] + last['dur'] > snap[2] + 1e-6:
                        continue
                    if deadline is not None and pid in DEF and kind == 'wait' and last['t0'] + last['dur'] > deadline:
                        continue
                    d2 = self.min_sep(t, t_end + 0.3, step=1 / 20)[0]
                    if best is None or d2 > best[0] + 1e-6:
                        best = (d2, pid, copy.deepcopy(self.mv[pid]), list(self.pos[pid]), self.busy[pid], kind, val)
                self._restore(pid, snap)
            if best is None or best[0] <= d + 0.02:
                self.avoid_log.append({'repair': 'unresolved', 'pair': [a, b], 't': r3(tc), 'sep': r3(d)})
                return
            _, pid, mv, pos, busy, kind, val = best
            self.mv[pid], self.pos[pid], self.busy[pid] = mv, pos, busy
            self.avoid_log.append({'repair': kind, 'pid': pid, 'pair': [a, b], 't': r3(tc), 'from': r3(d), 'to': r3(best[0])})

    def _step_off(self, pid, other, tc, t_beat):
        """candidate (mv, pos, busy) where a standing defender takes a 0.6-0.9 m step away from `other` before tc."""
        out = []
        legs = self.mv[pid]
        prev_end = max([m['t0'] + m['dur'] for m in legs if m['t0'] + m['dur'] <= tc + 1e-6] + [t_beat])
        nxt = [i for i, m in enumerate(legs) if m['t0'] > tc]
        nxt_t0 = legs[nxt[0]]['t0'] if nxt else None
        p = self.pos_at(pid, tc)
        q = self.pos_at(other, tc)
        q2 = self.pos_at(other, tc + 0.2)
        vel = unit((q2[0] - q[0], q2[1] - q[1])) if dist(q, q2) > 0.02 else unit((p[0] - q[0], p[1] - q[1]))
        n = (-vel[1], vel[0])
        if (p[0] - q[0]) * n[0] + (p[1] - q[1]) * n[1] < 0:
            n = (-n[0], -n[1])
        for dirv in (n, unit((n[0] - vel[0] * 0.5, n[1] - vel[1] * 0.5)), unit((p[0] - q[0] + 1e-6, p[1] - q[1]))):
            for L in (0.6, 0.9):
                tgt = clamp_pt([p[0] + dirv[0] * L, p[1] + dirv[1] * L])
                d = leg_time(dist(p, tgt), 'recover')
                t0 = max(prev_end, tc - d - 0.25)
                if nxt_t0 is not None and t0 + d > nxt_t0 - 1e-3:
                    continue
                leg = {'kind': 'recover', 't0': r3(t0), 'via': [], 'to': list(tgt), 'dur': r3(d)}
                mv = copy.deepcopy(legs)
                k = nxt[0] if nxt else len(mv)
                mv.insert(k, leg)
                pos = list(self.pos[pid]) if nxt else list(tgt)
                busy = max(self.busy[pid], t0 + d)
                out.append((mv, pos, busy))
        return out

    def _snap(self, pid):
        return (copy.deepcopy(self.mv[pid]), list(self.pos[pid]), self.busy[pid])

    def _restore(self, pid, snap):
        self.mv[pid], self.pos[pid], self.busy[pid] = copy.deepcopy(snap[0]), list(snap[1]), snap[2]

    def feasible_dur(self, a, pts, kind):
        """leg duration >= the scheduler's leg_time AND the feasible.py human minimum time of the (curved) path."""
        poly = [a] + [list(p) for p in pts]
        L = sum(dist(p, q) for p, q in zip(poly, poly[1:]))
        d = leg_time(L, kind)
        if len(poly) > 2 and L > 0.3:
            try:
                d = max(d, 1.15 * fz.min_time(fz.make_path(poly[0], poly[-1], via=poly[1:-1])),
                        1.3 * fz.min_time(fz.Path(poly)))  # the engine draws the via as a corner: the polyline's turn caps the speed
            except Exception:  # degenerate geometry: keep the scheduler time
                pass
        return d

    def _bends(self, pid, pts, t_s, dur):
        """via candidates around the closest body on the run (both sides, 2 offsets, turn <= 75 deg)."""
        a = self.pos[pid]
        poly = [a] + [list(p) for p in pts]
        out = []
        L = sum(dist(p, q) for p, q in zip(poly, poly[1:])) or 1e-9
        w, wq, wp, wu = self._closest(pid, poly, t_s, dur)
        if wq is None:
            return out
        dirv = unit((poly[-1][0] - a[0], poly[-1][1] - a[1]))
        n = (-dirv[1], dirv[0])
        acc, k = 0.0, 0
        for k in range(len(poly) - 1):
            acc += dist(poly[k], poly[k + 1])
            if acc >= wu * L:
                break
        for off in (1.05, 1.4):
            for sg in (1, -1):
                if dist(wp, wq) > 0.05 and sg == 1:
                    nn = unit((wp[0] - wq[0], wp[1] - wq[1]))
                else:
                    nn = (n[0] * sg, n[1] * sg)
                v = clamp_pt([wq[0] + nn[0] * off, wq[1] + nn[1] * off])
                if dist(v, a) < 0.4 or dist(v, poly[-1]) < 0.4:
                    continue
                new = [list(p) for p in pts]
                new.insert(k, v)
                pl = [a] + new
                # the new corner turns <= 75 deg; its neighbours' turns are not made sharper than max(75, as written)
                ok = self._turn(pl, k + 1) <= 75
                for j in (k, k + 2):
                    if 0 < j < len(pl) - 1:
                        jo = j if j < k + 1 else j - 1
                        ok = ok and self._turn(pl, j) <= max(100, self._turn(poly, jo) + 1e-6)
                if ok:
                    out.append(new)
                elif len(pts) > 1:
                    # or the bend REPLACES the written via next to it (one corner instead of two)
                    for drop in (k, k + 1):
                        if drop < len(new) - 1 and drop != k:
                            alt = [q for i_, q in enumerate(new) if i_ != drop]
                            if all(self._turn([a] + alt, j) <= 100 for j in range(1, len(alt))):
                                out.append(alt)
        return out

    @staticmethod
    def _turn(pl, j):
        if j <= 0 or j >= len(pl) - 1:
            return 0.0
        p0, p1, p2 = pl[j - 1], pl[j], pl[j + 1]
        a1 = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
        a2 = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
        return math.degrees(abs((a2 - a1 + math.pi) % (2 * math.pi) - math.pi))

    def off_leg(self, pid, kind, pts, t0, dur=0, max_wait=1.0, hold_after=0.4, clear=None):
        """add an attacker's leg that keeps `clear` metres from every body: first as written, then bent around the closest
        body, then waiting (0.15..max_wait s), then bent + waiting; the best one if none is clear (logged). With
        avoid_offense False it is exactly add_leg (wave-1 behaviour)."""
        if not self.avoid_offense:
            return self.add_leg(pid, kind, pts, t0, dur)
        clear = clear or self.CLEAR
        snap = self._snap(pid)
        t_s = max(t0, self.busy[pid])
        base_d = max(dur, self.feasible_dur(self.pos[pid], pts, kind))
        cands = [(0.0, [list(p) for p in pts])]
        tried, best = 0, None
        waits = [0.0, 0.15, 0.3, 0.45, 0.6, 0.8, 1.0]
        waits = [w for w in waits if w <= max_wait + 1e-9]
        bends = self._bends(pid, pts, t_s, base_d)
        order = [(0.0, cands[0][1])] + [(0.0, b) for b in bends] + [(w, cands[0][1]) for w in waits[1:]] + \
                [(w, b) for w in waits[1:] for b in bends]
        for wait, path in order:
            tried += 1
            d_ = max(dur, self.feasible_dur(self.pos[pid], path, kind))
            end = self.add_leg(pid, kind, path, t_s + wait, d_)
            if not self.mv[pid] or end <= t_s + wait:  # nothing written (already there)
                self._restore(pid, snap)
                return self.add_leg(pid, kind, pts, t0, dur)
            leg = self.mv[pid][-1]
            # attackers vs attackers: hard `clear`; vs defenders (scheduled AFTER the offence each beat, and they wait /
            # detour themselves) a softer 0.55 m against where they stand now
            so = self._sep(pid, leg['t0'], leg['t0'] + leg['dur'] + hold_after, skip=DEF)
            sd = self._sep(pid, leg['t0'], leg['t0'] + leg['dur'] + hold_after, skip=OFF)
            self._restore(pid, snap)
            score = min(so[0], sd[0] + clear - 0.55)
            sep = so if so[0] <= sd[0] + clear - 0.55 else sd
            if best is None or score > best[4] + 1e-6:
                best = (sep, wait, path, d_, score)
            if score >= clear:
                break
        sep, wait, path, d_, score = best
        if wait or len(path) != len(pts):
            self.avoid_log.append({'pid': pid, 'kind': kind, 't': r3(t_s), 'wait': r3(wait), 'bent': len(path) != len(pts),
                                   'sep': r3(sep[0]), 'vs': sep[1]})
        if score < clear:
            self.avoid_log.append({'pid': pid, 'kind': kind, 't': r3(t_s), 'unresolved': True, 'sep': r3(sep[0]), 'vs': sep[1],
                                   'at': r3(sep[2] or 0)})
        return self.add_leg(pid, kind, path, t_s + wait, d_)

    def write_ball_until(self, t, kind=None):
        """extend the holder's hold/dribble up to t (kind None = decide from motion)."""
        if t <= self.ball_t + 1e-6:
            return
        if kind is None:
            mov = [m for m in self.mv[self.holder] if m['t0'] < t - 1e-6 and m['t0'] + m['dur'] > self.ball_t + 1e-6]
            kind = 'dribble' if mov else 'hold'
            if mov and mov[0]['t0'] > self.ball_t + 0.05:
                self.write_ball_until(mov[0]['t0'], 'hold')  # stands with the ball until his first dribble
        if (self.ball and self.ball[-1]['type'] == kind and self.ball[-1].get('player') == self.holder and abs(self.ball[-1]['to'] - self.ball_t) < 1e-6
                and self.ball[-1]['from'] >= getattr(self, 'merge_barrier', -1.0) - 1e-9):
            self.ball[-1]['to'] = r3(t)
        else:
            self.ball.append({'type': kind, 'player': self.holder, 'from': r3(self.ball_t), 'to': r3(t)})
        self.ball_t = r3(t)

    # ---------------------------------------------- the beat
    def run_beat(self, acts, parser, name=None):
        if self.finished:
            raise T2PError('an action after the shot', ' / '.join(a.get('phrase', a['type']) for a in acts), 'the play ends with the shot')
        t = self.t
        prev = {k: list(v) for k, v in self.pos.items()}
        ends = [t + 0.0]
        cover = {}
        passes = []
        holder_moves = False
        for a in acts:
            if a['type'] == 'coverage':
                cover[a['who']] = a['coverage']
        for a in acts:
            ty = a['type']
            if ty == 'coverage':
                continue
            if ty == 'move':
                pid = a['pid']
                if a.get('xy'):
                    dest = list(a['xy'])
                elif a.get('replace'):
                    dest = list(self.pos[a['replace']])
                else:
                    dest = parser.spot(a['spot'], pid, self.ctx())
                dest = self.free_spot(dest, pid)
                via = []
                if a['kind'] == 'backdoor' or (a['kind'] == 'cut' and dest[1] < 3.0 and self.pos[pid][1] > 4.5):
                    # a cut to the rim: plant away, then go (V-cut feel): a mid via toward the lane
                    via = [[self.pos[pid][0] * 0.55 + dest[0] * 0.45, max(dest[1], self.pos[pid][1] * 0.5 + dest[1] * 0.5)]]
                elif a['kind'] == 'cut' and side_of(dest[0]) and side_of(self.pos[pid][0]) and side_of(dest[0]) != side_of(self.pos[pid][0]):
                    via = [[0.0, max(2.4, min(self.pos[pid][1], dest[1]) - 0.4)]]  # cut through the lane to the weak side
                if pid == self.holder:
                    holder_moves = True
                ends.append(self.off_leg(pid, a['kind'], via + [dest], t, 0))
            elif ty == 'dribble':
                pid = a['pid']
                dest = list(a['xy']) if a.get('xy') else parser.spot(a['spot'], pid, self.ctx())
                if dist(dest, HOOP) < 1.4:
                    dest = [0.7 * (side_of(self.pos[pid][0]) or 1), 2.3]
                if dist(dest, HOOP) < 2.2:
                    # finish spot of a drive: stop 1.0-1.5 m from the rim (layup gather)
                    u = unit((dest[0] - HOOP[0], dest[1] - HOOP[1]))
                    dest = [HOOP[0] + u[0] * 1.2, max(1.6, HOOP[1] + u[1] * 1.2)]
                dest = self.free_spot(dest, pid)
                holder_moves = True
                ends.append(self.off_leg(pid, 'dribble', [dest], t, 0))
            elif ty == 'screen':
                ends.append(self.do_screen(a, t, parser))
            elif ty == 'use_screen':
                ends.append(self.do_use_screen(a, t, parser, cover))
                holder_moves = holder_moves or a['pid'] == self.holder
            elif ty == 'screener_move':
                ends.append(self.do_screener_move(a, t, parser))
            elif ty in ('pass', 'handoff'):
                passes.append(a)
            elif ty == 'shot':
                pass
        # passes (after the beat's moves that end before them: passer still; receiver arrives by the catch)
        for a in passes:
            frm, to = a['from'], a['to']
            if self.holder != frm:
                raise T2PError(f'{frm} passes but {self.holder} has the ball', a.get('phrase'))
            if a['type'] == 'handoff':
                # receiver runs to 0.8 m from the passer (outside), hand-off on the move
                p = self.pos[frm]
                side = side_of(self.pos[to][0] - p[0]) or 1
                spot = [p[0] + 0.75 * side, p[1] + 0.25]
                rt = self.add_leg(to, 'cut', [spot], t, 0)
                t_rel = max(rt - 0.05, self.busy[frm] + SQUARE_S, t + SQUARE_S)
                t_rel = max(t_rel, self.ball_t)
                self.write_ball_until(t_rel)
                self.ball.append({'type': 'handoff', 'from': frm, 'to': to, 't0': r3(t_rel), 't1': r3(t_rel + 0.25), 'style': 'handoff'})
                self.ball_t = r3(t_rel + 0.25)
                self.holder = to
                ends.append(t_rel + 0.25)
                t = t_rel + 0.25
                continue
            rcv_ready = self.busy[to]
            t_rel = max(t, self.busy[frm]) + SQUARE_S
            # clear the passing lane first: a defender standing on it steps off (toward his man / the basket side)
            lane = (self.pos[frm], self.pos[to])
            for x in DEF:
                if seg_dist(self.pos[x], *lane) < 0.9:
                    tgt = self.avoid(x, self.pos[x], [lane])
                    e = self.add_leg(x, 'recover', [tgt], max(t, self.busy[x]), 0)
                    t_rel = max(t_rel, e + 0.1)
            d = dist(self.pos[frm], self.pos[to])
            # flight <= 0.52 s: play.ts turns a STANDING receiver to the basket while the ball has no holder and squares
            # him back to the passer only from t1 - 0.55 s; a longer flight = a 180-degree snap (qc2 BODY_YAW_RATE)
            fl = max(0.3, min(0.52, d / PASS_SPEED), d / 13.5)  # and <= 13.5 m/s (test-play: 6-14 m/s)
            if d / fl < 6.0:
                # ownerfix S2 w4: a SHORT pass (< 1.8 m, e.g. the blitz pocket pass from the owner sentence, 1.5 m) at the 0.3 s
                # floor is < 6 m/s = test-play FAIL; it flies at 6.5 m/s instead (only passes that failed before change)
                fl = d / 6.5
            if t_rel + fl < rcv_ready + 0.6:
                t_rel = rcv_ready + 0.6 - fl  # the receiver is set and already facing the ball before it arrives
            # release just after a 60 Hz sample (the validators read the frame at round(t0*60): it must still be the
            # passer's squared stance, not the first frame of the flight when play.ts turns him back to the basket)
            t_rel = (math.floor(t_rel * 60) + 0.3) / 60
            self.write_ball_until(t_rel)
            self.ball.append({'type': 'pass', 'from': frm, 'to': to, 't0': r3(t_rel), 't1': r3(t_rel + fl), 'style': a.get('style', 'chest')})
            self.ball_t = r3(t_rel + fl)
            self.holder = to
            self.marks.setdefault('pass1', r3(t_rel))
            ends.append(t_rel + fl + 0.15)
            self.busy[frm] = max(self.busy[frm], t_rel + 0.1)
            self.busy[to] = max(self.busy[to], t_rel + fl)
        shot = next((a for a in acts if a['type'] == 'shot'), None)
        off_end = max(ends + [max(self.busy[k] for k in OFF)])
        if shot:
            pid = shot['pid']
            if pid != self.holder:
                raise T2PError(f'{pid} shoots but {self.holder} has the ball', shot.get('phrase'))
            t0 = max(off_end, self.busy[pid] + GATHER_S, self.ball_t + GATHER_S)
            kind = shot['kind']
            if dist(self.pos[pid], HOOP) < 2.3:
                kind = 'layup'
            three = dist(self.pos[pid], HOOP) > 6.6 or (abs(self.pos[pid][0]) > 6.5 and self.pos[pid][1] < 3.0)
            dur = 0.5 if kind == 'layup' else (1.2 if three else 1.05)
            # defence: contest the shooter with what is left (late closeout); test-play wants a real gap
            # (>= 1.8 m for a jump shot, >= 1.0 m at the rim) unless the shot is marked contested
            dend = self.defend(prev, t, t0, shot_by=pid, gap=(1.2 if kind == 'layup' else 2.05))
            if self._shot_wait:
                t0 = max(t0, self._shot_wait + 0.05)  # the release waits until the contest/recovery positions are reached
            if self.avoid_offense:
                self.repair_beat(t, t0 + dur, locked={pid} | set(OFF), deadline=t0)
            self.write_ball_until(t0)
            ev = {'type': kind, 'player': pid, 't0': r3(t0), 't1': r3(t0 + dur), 'make': True}
            if kind == 'shot':
                ev['three'] = bool(three)
            self.ball.append(ev)
            self.ball_t = r3(t0 + dur)
            self.marks['release'] = r3(t0)
            self.finished = True
            self.shooter = pid
            self.answer = ('layup' if kind == 'layup' else ('three' if three else 'pull-up' if shot.get('pullup') else 'jumper'), pid)
            self.t = t0 + dur + 0.35
            if self.avoid_offense:  # a repaired defender leg may end after the release: the play lasts until he stops
                self.t = max(self.t, max((m['t0'] + m['dur'] for k in self.mv for m in self.mv[k][-1:]), default=0.0) + 0.05)
            if name:
                self.phases.append({'name': name, 'from': t, 'to': self.t})
            return
        # defence for this beat
        self._cov_end = 0.0
        dend = self.defend(prev, t, off_end, passes=passes, cover=cover)
        if self._cov_end and self.last_screen:
            scr = self.last_screen['screener']
            legs = [m for m in self.mv[scr] if m['t0'] >= t - 1e-6]
            if legs and legs[0]['t0'] < self._cov_end - 0.3:
                need = self._cov_end - 0.3 - legs[0]['t0']
                shifts = [need] if not self.avoid_offense else [need, need + 0.3, need + 0.6, need * 0.5, 0.0, need + 1.0]
                snap = self._snap(scr)
                best = None
                for shift in shifts:
                    self._restore(scr, snap)
                    for m in self.mv[scr]:
                        if m['t0'] >= t - 1e-6:
                            m['t0'] = r3(m['t0'] + shift)
                    self.busy[scr] = snap[2] + shift
                    if not self.avoid_offense:
                        break
                    sep = self._sep(scr, t, self.busy[scr] + 0.4)
                    if best is None or sep[0] > best[0] + 1e-6:
                        best = (sep[0], shift)
                    if sep[0] >= self.CLEAR:
                        best = (sep[0], shift)
                        break
                if self.avoid_offense:
                    self._restore(scr, snap)
                    for m in self.mv[scr]:
                        if m['t0'] >= t - 1e-6:
                            m['t0'] = r3(m['t0'] + best[1])
                    self.busy[scr] = snap[2] + best[1]
                    if best[0] < self.CLEAR:
                        self.avoid_log.append({'pid': scr, 'kind': 'screen_hold', 't': r3(t), 'unresolved': True, 'sep': r3(best[0])})
                off_end = max(off_end, self.busy[scr])
        end = max(off_end, dend if dend else 0)
        if self.avoid_offense:
            locked = {self.holder} | {p['from'] for p in passes} | {p['to'] for p in passes} | {a.get('from') for a in acts if a['type'] == 'handoff'}
            self.repair_beat(t, end, locked=locked)
            end = max(end, max(m['t0'] + m['dur'] for k in self.mv for m in self.mv[k][-1:]) if any(self.mv.values()) else end)
        self.write_ball_until(end)
        if name:
            self.phases.append({'name': name, 'from': t, 'to': end})
        self.t = end

    def free_spot(self, dest, pid):
        others = [q for k, q in self.pos.items() if k.startswith('O') and k != pid]
        d = list(dest)
        for _ in range(6):
            clash = [q for q in others if dist(q, d) < 1.3]
            if not clash:
                break
            q = clash[0]
            u = unit((d[0] - q[0], d[1] - q[1])) if dist(q, d) > 0.05 else unit((-d[0] or 1.0, 0.4))
            d = [q[0] + u[0] * 1.4, q[1] + u[1] * 1.4]
            d = clamp_pt(d)
        return d

    # ---------------------------------------------- screens
    def do_screen(self, a, t, parser):
        sc = a['screener']
        user = a['user'] or self.holder
        if user is None:
            raise T2PError('screen for nobody', a['phrase'], 'say for whom: "4 sets a screen for 2"')
        if user == sc:
            raise T2PError('a player screens for himself', a['phrase'])
        kind = a['kind'] or ('ball' if user == self.holder else 'down')
        if a['user'] is None:
            parser.warnings.append(f'"{sc} {a["phrase"]}": no user named, assumed a ball screen for the handler {user}')
        if kind == 'ball' and user != self.holder:
            parser.warnings.append(f'{sc} sets a ball screen for {user}, who does not have the ball: treated as an off-ball screen')
            kind = 'down'
        ud = next((x for x, o in self.guards.items() if o == user), None)
        up = self.pos[user]
        if kind == 'ball':
            # screen beside the on-ball defender, on the side the handler will attack (toward the screener's start)
            D = self.def_spot_on_ball(up)  # the on-ball defender's stance spot (he is pressured up to it during the set)
            s0 = (-side_of(up[0]) if abs(up[0]) > 1.5 else 0) or side_of(self.pos[sc][0] - up[0]) or 1
            self._screen_side = s0
            to_h = unit((HOOP[0] - up[0], HOOP[1] - up[1]))
            perp = (-to_h[1], to_h[0])
            if (perp[0] if abs(perp[0]) > 0.1 else perp[1]) * s0 < 0:
                perp = (-perp[0], -perp[1])
            self._perp, self._to_h = perp, to_h
            S = [D[0] + perp[0] * 0.8 - to_h[0] * 0.15, D[1] + perp[1] * 0.8 - to_h[1] * 0.15]
        else:
            # off-ball screen: screener stands 0.8 m from the user's defender on the side the user will come off
            D = self.pos[ud] if ud else up
            if a.get('spot'):
                S = parser.spot(a['spot'], sc, self.ctx())
            else:
                if kind in ('down', 'pin_down', 'stagger', 'elevator'):
                    away = unit((0.0, 1.0)) if up[1] < 4.5 else unit((0, -1))
                    S = [D[0] + away[0] * 0.85, D[1] + away[1] * 0.85]
                elif kind == 'back':
                    S = [D[0] + (D[0] - HOOP[0]) * 0.0, D[1] + 0.85]  # behind the defender (top side)
                elif kind == 'flare':
                    sgn = side_of(up[0]) or 1
                    S = [D[0] - 0.85 * sgn, D[1] - 0.1]
                else:
                    S = [D[0] + 0.85 * (side_of(self.pos[sc][0] - D[0]) or 1), D[1]]
            self._screen_side = side_of(S[0] - up[0]) or 1
        S = clamp_pt(S)
        t_s = max(t, self.busy[sc])
        via = self.route(sc, self.pos[sc], S, t_s, leg_time(dist(self.pos[sc], S), 'screen_set'))
        if not via:
            # approach from the side away from the defender: last 1 m comes in square to the screen spot
            app = unit((S[0] - D[0], S[1] - D[1]))
            pre = clamp_pt([S[0] + app[0] * 0.9, S[1] + app[1] * 0.9])
            if dist(self.pos[sc], pre) > 1.2 and seg_dist(D, self.pos[sc], S) < 0.9:
                via = [pre]
                if self._turn([self.pos[sc], pre, S], 1) > 100:
                    # bbfix S2: a > 100 deg hook into the screen spot = a body-yaw spike (qc2): come in on the bisector
                    back = unit((self.pos[sc][0] - S[0], self.pos[sc][1] - S[1]))
                    bis = unit((app[0] + back[0], app[1] + back[1]))
                    pre2 = clamp_pt([S[0] + bis[0] * 0.9, S[1] + bis[1] * 0.9])
                    via = [pre2] if self._turn([self.pos[sc], pre2, S], 1) <= 100 and seg_dist(D, pre2, S) >= 0.6 else []
        end = self.off_leg(sc, 'screen_set', via + [S], t, 0, clear=0.7)
        if ud:
            self.screens.append({'screener': sc, 'target': ud, 'user': user, 'from': r3(end + 0.02), 'to': r3(end + 0.6), 'kind': kind})
        self.last_screen = {'screener': sc, 'user': user, 'kind': kind, 'spot': S, 'side': self._screen_side, 't': end, 'target': ud,
                            'perp': getattr(self, '_perp', (self._screen_side, 0.0)), 'to_h': getattr(self, '_to_h', (0.0, -1.0))}
        self._perp = self._to_h = None
        self.marks.setdefault('screen', r3(end))
        return end

    def do_use_screen(self, a, t, parser, cover):
        ls = self.last_screen
        pid = a['pid']
        if not ls or ls['user'] != pid:
            raise T2PError(f'{pid} uses a screen nobody set for him', a['phrase'], f'first: "5 sets a ball screen for {pid[1]}"')
        S, s0 = ls['spot'], ls['side']
        if a['dir'] in ('left', 'right'):
            want = 1 if a['dir'] == 'right' else -1
            if want != s0 and not a['reject']:
                parser.warnings.append(f'{pid} goes {a["dir"]} but the screen is set on the other side: taken as a rejection')
                a['reject'] = True
            s0 = want if a['reject'] is False else s0
        side = -s0 if a['reject'] else s0
        up = self.pos[pid]
        if a.get('xy'):
            dest = list(a['xy'])
        elif a.get('spot'):
            dest = parser.spot(a['spot'], pid, self.ctx())
        elif ls['kind'] == 'ball':
            dest = [side * 2.9, 6.3]
        else:
            dest = [up[0] + (S[0] - up[0]) * 2.0, max(4.5, S[1] + 0.5)] if ls['kind'] in ('down', 'pin_down') else [S[0] + side * 2.0, S[1]]
        dest = self.free_spot(dest, pid)
        if dist(dest, HOOP) < 2.2:
            u = unit((dest[0], dest[1] - HOOP[1]))
            dest = [u[0] * 1.2, HOOP[1] + max(0.1, u[1]) * 1.2]
        pp, th = ls.get('perp') or (side, 0.0), ls.get('to_h') or (0.0, -1.0)
        if a['reject'] or pp is None:
            via = []
        elif ls['kind'] == 'flare' and self.avoid_offense:
            via = []  # bbfix S2: a flare user FADES away from the screener (the wave-1 via ran him around/through it)
        else:
            via = [[S[0] + pp[0] * 1.2 - th[0] * 0.6, S[1] + pp[1] * 1.2 - th[1] * 0.6]]
        kind = 'dribble' if pid == self.holder else ('curl' if 'curl' in a['phrase'] else 'cut')
        t0 = max(t, ls['t'])
        end = self.off_leg(pid, kind, via + [dest], t0, 0)
        self.marks.setdefault('decision', r3(t0))
        cov = None
        for who, c in cover.items():
            if who in ('XALL', ls['target']) or self.guards.get(who) == ls['screener']:
                cov = c
        self.screen_cov = (cov or (self.coverage_default if ls['kind'] == 'ball' else 'trail'), t0)
        return end

    def do_screener_move(self, a, t, parser):
        pid = a['pid']
        ls = self.last_screen
        side = ls['side'] if ls else 1
        if a.get('xy'):
            dest = list(a['xy'])
        elif a.get('spot'):
            dest = parser.spot(a['spot'], pid, self.ctx())
        else:
            k = a['kind']
            if k == 'roll' or k == 'slip':
                dest = [-0.6 * side, 2.7]
            elif k == 'short_roll':
                dest = [-0.3 * side, 5.2]
            elif k in ('pop', 'fade'):
                dest = [-2.9 * side, 7.9] if (ls and ls['kind'] == 'ball') else [self.pos[pid][0] * 1.2, self.pos[pid][1] + 1.5]
            elif k == 'flare':
                dest = [self.pos[pid][0] + 2.2 * (side_of(self.pos[pid][0]) or 1), self.pos[pid][1] + 1.0]
            else:
                dest = [self.pos[pid][0], self.pos[pid][1]]
        dest = self.free_spot(dest, pid)
        t0 = t + (0.65 if (ls and ls['screener'] == pid and a['kind'] in ('roll', 'pop', 'short_roll')) else 0.0)
        if ls and ls['screener'] == pid and a['kind'] == 'slip':
            t0 = t
        via = []
        if a['kind'] in ('roll', 'slip', 'short_roll') and ls:
            S = ls['spot']
            pp, th = ls.get('perp') or (side, 0.0), ls.get('to_h') or (0.0, -1.0)
            v = [S[0] - pp[0] * 0.55 + th[0] * 1.0, S[1] - pp[1] * 0.55 + th[1] * 1.0]
            if dist(v, dest) > 0.8 and dist(self.pos[pid], v) > 0.5:
                via = [v]
        # the screener releases when the handler has cleared him (no walking through the ball handler)
        pts = [self.pos[pid]] + via + [dest]
        L = sum(dist(p, q) for p, q in zip(pts, pts[1:]))
        if self.avoid_offense:
            return self.off_leg(pid, a['kind'], via + [dest], t0, 0)
        for delay in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0):
            w, _, _, _ = self._closest(pid, pts, max(t0, self.busy[pid]) + delay, leg_time(L, a['kind']))
            if w >= 0.8:
                break
        return self.add_leg(pid, a['kind'], via + [dest], t0 + delay, 0)

    # ---------------------------------------------- defence
    def def_spot_on_ball(self, p, d=1.1):
        u = unit((HOOP[0] - p[0], HOOP[1] - p[1]))
        if dist(p, HOOP) < 1.9:
            d = 0.8
        return [p[0] + u[0] * d, p[1] + u[1] * d]

    def def_spot(self, x, man, prev_man):
        mp = self.pos[man]
        bp = self.pos[self.holder]
        if man == self.holder:
            return self.def_spot_on_ball(mp)
        dh = dist(mp, HOOP)
        moved = dist(mp, prev_man)
        if moved > 2.2 and dh < 3.4:
            # beaten cutter: trail 1.1 m behind on his path
            u = unit((prev_man[0] - mp[0], prev_man[1] - mp[1]))
            return [mp[0] + u[0] * 1.1, mp[1] + u[1] * 1.1]
        dball = dist(mp, bp)
        f = 0.28 if dball < 6.5 else 0.48
        s = [mp[0] + (HOOP[0] - mp[0]) * f, mp[1] + (HOOP[1] - mp[1]) * f]
        if dball >= 6.5:  # help side: shade toward the ball line / lane
            s = [s[0] + (bp[0] - s[0]) * 0.12, s[1] + (bp[1] - s[1]) * 0.06]
        if dist(s, mp) < 1.0:
            u = unit((s[0] - mp[0], s[1] - mp[1])) if dist(s, mp) > 0.05 else unit((HOOP[0] - mp[0], HOOP[1] - mp[1] + 0.01))
            s = [mp[0] + u[0] * 1.0, mp[1] + u[1] * 1.0]
        return s

    def defend(self, prev, t, off_end, passes=(), cover=None, shot_by=None, gap=None):
        """move every defender toward its coverage spot over [t + react, off_end] (late if physics says so)."""
        cover = cover or {}
        targets, kinds = {}, {}
        sc_cov = getattr(self, 'screen_cov', None)
        ls = self.last_screen
        for x in DEF:
            man = self.guards[x]
            targets[x] = self.def_spot(x, man, prev[man])
            kinds[x] = 'defend'
        if sc_cov and ls and sc_cov[1] >= t - 1e-6 and sc_cov[1] <= off_end:
            self.apply_screen_coverage(sc_cov[0], targets, kinds)
            self.screen_cov = None
        for x, c in cover.items():
            if x.startswith('X') and c == 'help':
                bp = self.pos[self.holder]
                targets[x] = [bp[0] * 0.5, max(2.2, (bp[1] + HOOP[1]) / 2)]
                kinds[x] = 'help'
        if shot_by:
            x = next((k for k, o in self.guards.items() if o == shot_by), None)
            if x:
                targets[x] = self.def_spot_on_ball(self.pos[shot_by], gap + 0.1)
                kinds[x] = 'closeout'
            sp = self.pos[shot_by]
            for y in DEF:  # nobody closer than the gap at the release (the action created the shot)
                if dist(targets[y], sp) < gap + 0.1:
                    u = unit((targets[y][0] - sp[0], targets[y][1] - sp[1])) if dist(targets[y], sp) > 0.05 else unit((HOOP[0] - sp[0], HOOP[1] - sp[1]))
                    targets[y] = [sp[0] + u[0] * (gap + 0.15), sp[1] + u[1] * (gap + 0.15)]
        # lanes of this beat's passes (and of the next pass at the current spots)
        lanes = [(self.pos_hist(p['from']), self.pos[p['to']]) for p in passes]
        dend = 0.0
        self._shot_wait = 0.0
        for x in DEF:
            tgt = self.avoid(x, targets[x], lanes)
            if shot_by:
                sp = self.pos[shot_by]
                if dist(tgt, sp) < gap:
                    u = unit((tgt[0] - sp[0], tgt[1] - sp[1])) if dist(tgt, sp) > 0.05 else unit((HOOP[0] - sp[0], HOOP[1] - sp[1]))
                    base_a = math.atan2(u[1], u[0])
                    for k_ in (0, 1, -1, 2, -2, 3, -3, 4, -4):
                        a_ = base_a + k_ * math.radians(18)
                        cand = clamp_pt([sp[0] + math.cos(a_) * (gap + 0.1), sp[1] + math.sin(a_) * (gap + 0.1)])
                        if all(dist(cand, q) >= 0.8 for kk, q in self.pos.items() if kk != x):
                            break
                    tgt = cand
            start = self.pos[x]
            if shot_by and kinds[x] != 'closeout' and dist(start, self.pos[shot_by]) >= gap:
                continue  # the shot is quick: only the contest moves
            L = dist(start, tgt)
            if L < 0.35:
                continue
            t0 = t + DEF_REACT
            if passes and self.ball and self.ball[-1]['type'] == 'pass':
                t0 = max(t0, self.ball[-1]['t1'] - 0.05)  # react to the pass: move once the ball is caught (lane stays clear)
            avail = max(0.35, off_end - t0)
            Lmax = min(ACC * avail * avail / 6.0, avail * 6.0 / 1.5)
            if L > Lmax and not kinds[x] in ('switch', 'trap') and not shot_by:
                u = unit((tgt[0] - start[0], tgt[1] - start[1]))
                tgt = [start[0] + u[0] * Lmax, start[1] + u[1] * Lmax]
                tgt = self.avoid(x, tgt, lanes)
            via = self._def_via.pop(x, []) if hasattr(self, '_def_via') else []
            if dist(start, tgt) < 0.2:
                continue
            natural = kinds[x] in ('switch', 'trap', 'hedge', 'drop', 'chase')
            t0 = max(t0, self.busy[x])
            d_try = leg_time(dist(start, tgt), kinds[x]) if natural else max(avail, leg_time(dist(start, tgt), kinds[x]))
            if not via:
                # wait for the lane to clear (a defender waits rather than running through a body), else one gentle via
                for delay in (0.0, 0.2, 0.4, 0.6, 0.9, 1.2, 1.6):
                    w, _, _, _ = self._closest(x, [start, tgt], t0 + delay, d_try)
                    if w >= 0.75:
                        t0 += delay
                        break
                else:
                    via = self.route(x, start, tgt, t0, d_try)
            else:
                for delay in (0.0, 0.2, 0.4, 0.6):
                    w, _, _, _ = self._closest(x, [start] + via + [tgt], t0 + delay, d_try)
                    if w >= 0.75:
                        t0 += delay
                        break
            if via and natural:
                # over / around the screen: stop at the via (hung on the screen), then go (no jerk at a sharp corner)
                for v_ in via:
                    dl = leg_time(dist(self.pos[x], v_), kinds[x])
                    for delay in (0.0, 0.2, 0.4, 0.6, 0.9):
                        w, _, _, _ = self._closest(x, [self.pos[x], v_], t0 + delay, dl)
                        if w >= 0.75:
                            break
                    t0 = self.add_leg(x, kinds[x], [v_], t0 + delay, 0)
                via = []
                d2_ = leg_time(dist(self.pos[x], tgt), kinds[x])
                for delay in (0.0, 0.2, 0.4, 0.6, 0.9, 1.2):
                    w, _, _, _ = self._closest(x, [self.pos[x], tgt], t0 + delay, d2_)
                    if w >= 0.75:
                        t0 += delay
                        break
            e = self.add_leg(x, kinds[x], via + [tgt], t0, 0 if natural else avail)
            dend = max(dend, e)
            if shot_by and dist(tgt, self.pos[shot_by]) < gap + 1.0:
                self._shot_wait = max(self._shot_wait, e)
            if natural:
                self._cov_end = max(getattr(self, '_cov_end', 0.0), e)
        return dend

    def _poly_at(self, pts, u):
        lens = [dist(p, q) for p, q in zip(pts, pts[1:])]
        tot = sum(lens) or 1e-9
        d = smooth(u) * tot
        for p, q, l in zip(pts, pts[1:], lens):
            if d <= l + 1e-9:
                w = d / (l or 1e-9)
                return [p[0] + (q[0] - p[0]) * w, p[1] + (q[1] - p[1]) * w]
            d -= l
        return list(pts[-1])

    def _closest(self, x, pts, t0, dur):
        worst, wq, wp, wu = 9.0, None, None, None
        for k in range(1, 30):
            u = k / 30
            p = self._poly_at(pts, u)
            for o in self.pos:
                if o == x:
                    continue
                q = self.pos_at(o, t0 + dur * u)
                d = dist(p, q)
                if d < worst:
                    worst, wq, wp, wu = d, q, p, u
        return worst, wq, wp, wu

    def route(self, x, a, b, t0, dur, clear=0.75):
        """via points around bodies when the run a->b would pass within `clear` of another player (moving or not)."""
        via = []
        for _ in range(1):
            pts = [a] + via + [b]
            L = sum(dist(p, q) for p, q in zip(pts, pts[1:]))
            d_ = max(dur, leg_time(L))
            worst, wq, wp, wu = self._closest(x, pts, t0, d_)
            if worst >= clear or wq is None:
                return via
            n = unit((wp[0] - wq[0], wp[1] - wq[1])) if dist(wp, wq) > 0.05 else unit((-(b[1] - a[1]), b[0] - a[0]))
            v = clamp_pt([wq[0] + n[0] * (clear + 0.35), wq[1] + n[1] * (clear + 0.35)])
            a1 = math.atan2(v[1] - a[1], v[0] - a[0])
            a2 = math.atan2(b[1] - v[1], b[0] - v[0])
            if abs((a2 - a1 + math.pi) % (2 * math.pi) - math.pi) > math.radians(55):
                return via  # a sharp detour would be a jerk: accept the closest approach instead
            # insert in path order
            k = 0
            acc = [0.0]
            for p, q in zip(pts, pts[1:]):
                acc.append(acc[-1] + dist(p, q))
            target = wu * acc[-1]
            while k < len(via) and acc[k + 1] < target:
                k += 1
            via.insert(k, v)
        return via

    def pos_hist(self, pid):
        return self.pos[pid]

    def avoid(self, x, tgt, lanes):
        p = list(tgt)
        for a, b in lanes:
            d = seg_dist(p, a, b)
            if d < 0.9:
                ab = unit((b[0] - a[0], b[1] - a[1]))
                n = (-ab[1], ab[0])
                # push toward the basket side of the lane
                if (HOOP[0] - p[0]) * n[0] + (HOOP[1] - p[1]) * n[1] < 0:
                    n = (-n[0], -n[1])
                p = [p[0] + n[0] * (0.95 - d), p[1] + n[1] * (0.95 - d)]
        # no body overlap with anyone's end spot
        for _ in range(4):
            clash = [q for k, q in self.pos.items() if k != x and dist(q, p) < 0.75]
            if not clash:
                break
            q = clash[0]
            u = unit((p[0] - q[0], p[1] - q[1])) if dist(p, q) > 0.05 else (0.0, -1.0)
            p = [q[0] + u[0] * 0.8, q[1] + u[1] * 0.8]
        return clamp_pt(p)

    def apply_screen_coverage(self, cov, targets, kinds):
        ls = self.last_screen
        sc, user, tx = ls['screener'], ls['user'], ls['target']
        sx = next((k for k, o in self.guards.items() if o == sc), None)
        hp, sp = self.pos[user], self.pos[sc]
        S, side = ls['spot'], ls['side']
        self._def_via = {}
        self.coverages_used = getattr(self, 'coverages_used', [])
        self.coverages_used.append(cov)
        if ls['kind'] != 'ball':
            if tx:  # trail the cutter over the screen
                self._def_via[tx] = [[S[0], S[1] + 0.9]]
                kinds[tx] = 'chase'
            return
        if cov == 'drop':
            if tx:
                th, pp = ls.get('to_h') or (0.0, -1.0), ls.get('perp') or (side, 0.0)
                self._def_via[tx] = [[S[0] - th[0] * 1.2 + pp[0] * 0.2, S[1] - th[1] * 1.2 + pp[1] * 0.2]]
                u = unit((hp[0] - S[0], hp[1] - S[1]))
                targets[tx] = [hp[0] - u[0] * 2.1, hp[1] - u[1] * 2.1 + 0.4]
                kinds[tx] = 'chase'
            if sx:
                u = unit((HOOP[0] - hp[0], HOOP[1] - hp[1]))
                targets[sx] = [hp[0] + u[0] * 2.6, max(2.6, hp[1] + u[1] * 2.6)]
                kinds[sx] = 'drop'
            self.coverages.append({'type': 'drop', 'defender': sx, 'vs': sc})
        elif cov == 'switch':
            if sx and tx:
                th, pp = ls.get('to_h') or (0.0, -1.0), ls.get('perp') or (side, 0.0)
                self._def_via[sx] = [[S[0] + pp[0] * 0.9 + th[0] * 0.3, S[1] + pp[1] * 0.9 + th[1] * 0.3]]
                self.guards[sx], self.guards[tx] = user, sc
                targets[sx] = self.def_spot_on_ball(hp)
                kinds[sx] = 'switch'
                kinds[tx] = 'switch'
                # the small (old on-ball defender) on the roller: top side, the roller seals him
                # the roller seals him: the small sits beside the roller, off the post-entry lane, on the middle side
                d = unit((sp[0] - hp[0], sp[1] - hp[1]))
                n = (-d[1], d[0])
                if n[0] * (0 - sp[0]) < 0 or (abs(sp[0]) < 0.3 and n[1] > 0):
                    n = (-n[0], -n[1])
                targets[tx] = [sp[0] + n[0] * 0.95 - d[0] * 0.15, sp[1] + n[1] * 0.95 - d[1] * 0.15]
                self.coverages.append({'type': 'switch', 'defender': sx, 'vs': user})
                self.coverages.append({'type': 'switch', 'defender': tx, 'vs': sc})
        elif cov in ('blitz', 'hedge'):
            if sx and tx:
                th, pp = ls.get('to_h') or (0.0, -1.0), ls.get('perp') or (side, 0.0)
                self._def_via[tx] = [[S[0] - th[0] * 1.15 + pp[0] * 0.4, S[1] - th[1] * 1.15 + pp[1] * 0.4]]
                rp = self.pos[sc]
                d = unit((rp[0] - hp[0], rp[1] - hp[1]))
                ang = math.radians(58)
                for k, (xx, sg) in enumerate(((tx, -1), (sx, 1))):
                    c, s_ = math.cos(ang * sg), math.sin(ang * sg)
                    v = (d[0] * c - d[1] * s_, d[0] * s_ + d[1] * c)
                    targets[xx] = [hp[0] + v[0] * 1.05, hp[1] + v[1] * 1.05]
                    kinds[xx] = 'trap'
                self.coverages.append({'type': 'blitz' if cov == 'blitz' else 'hedge', 'defender': sx, 'vs': user})
        elif cov == 'ice':
            if tx:
                targets[tx] = [hp[0] + side * 0.9, hp[1] - 0.6]
            if sx:
                targets[sx] = [hp[0] - side * 0.4, max(2.6, hp[1] - 2.2)]
                kinds[sx] = 'drop'
            self.coverages.append({'type': 'ice', 'defender': tx, 'vs': user})
        elif cov == 'under':
            if tx:
                self._def_via[tx] = [[S[0] - 0.1 * side, S[1] - 0.95]]
                targets[tx] = self.def_spot_on_ball(hp, 1.6)
            self.coverages.append({'type': 'under', 'defender': tx, 'vs': user})


# ------------------------------------------------------------------ text -> board
def initial_spots(parsed, parser):
    start = {}
    ctx = {'pos': {}, 'holder': None}
    for pid, sp in parsed['setup'].items():
        start[pid] = parser.spot(sp, pid, ctx)
        ctx['pos'][pid] = start[pid]
    mentioned = set(start)
    # a ball screener without a spot starts at the elbow on the side away from the other players (4-out 1-in feel)
    first_scr = next((a for bt in parsed['beats'] for a in bt if a['type'] == 'screen'), None)
    place_scr = bool(first_scr and first_scr['screener'] not in start and (first_scr['kind'] in (None, 'ball')))
    for pid in OFF:
        if pid in start or (place_scr and pid == first_scr['screener']):
            continue
        cands = [DEFAULT_SPOTS[pid]] + [(w, s) for w in ('top', 'wing', 'corner', 'slot') for s in ((0,) if w == 'top' else (1, -1))]
        for w, s in cands:
            p = list(CENTER[w]) if w in CENTER else [SIDED[w][0] * s, SIDED[w][1]]
            if all(dist(p, q) > 2.2 for q in start.values()):
                start[pid] = p
                break
        ctx['pos'][pid] = start[pid]
    if place_scr:
        # who has the ball when the screen comes (passes before it move the ball): bbfix S2
        hid = parsed['holder'] or 'O1'
        for bt in parsed['beats']:
            if any(a is first_scr for a in bt):
                break
            for a in bt:
                if a['type'] in ('pass', 'handoff'):
                    hid = a['to']
        if first_scr.get('user') and first_scr['user'] != hid:
            hid = first_scr['user']
        h = start.get(hid)
        if h is None and hid in DEFAULT_SPOTS:
            w, sg = DEFAULT_SPOTS[hid]
            h = list(CENTER[w]) if w in CENTER else [SIDED[w][0] * sg, SIDED[w][1]]
        h = h or [0, 8.6]
        if hid != (parsed['holder'] or 'O1') and abs(h[0]) > 1.5:
            # side ball screen after a pass: the screener comes from the elbow on the SAME side (no walk across the top)
            sgn = 1 if h[0] > 0 else -1
        else:
            sgn = -1 if h[0] > 1.0 else 1
        cand = [2.45 * sgn, 5.6]
        if any(dist(cand, q) < 1.6 for q in start.values()):
            cand = [2.45 * -sgn, 5.6]
        start[first_scr['screener']] = cand
    for pid in OFF:
        if pid in start:
            continue
        cands = [DEFAULT_SPOTS[pid]] + [(w, s) for w in ('top', 'wing', 'corner', 'slot') for s in ((0,) if w == 'top' else (1, -1))]
        for w, s in cands:
            p = list(CENTER[w]) if w in CENTER else [SIDED[w][0] * s, SIDED[w][1]]
            if all(dist(p, q) > 2.2 for q in start.values()):
                start[pid] = p
                break
        ctx['pos'][pid] = start[pid]
    unplaced = [p for p in OFF if p not in mentioned]
    if unplaced:
        parser.warnings.append('default spots (not in the text): ' + ', '.join(f'{p} {start[p]}' for p in unplaced))
    for a in OFF:
        for b in OFF:
            if a < b and dist(start[a], start[b]) < 1.0:
                raise T2PError(f'{a} and {b} start on the same spot', f'{start[a]}', 'give them different spots')
    return start


def default_defence_start(start, holder):
    sch = Scheduler({**start, **{x: [0, 0] for x in DEF}}, holder)
    out = {}
    for x in DEF:
        man = 'O' + x[1]
        out[x] = clamp_pt(sch.def_spot(x, man, start[man]))
    return out


def schedule(parsed, parser, start, holder, beats, t0=0.0, sch=None, coverage_default='drop', avoid_offense=False):
    if sch is None:
        sch = Scheduler(start, holder, coverage_default=coverage_default, avoid_offense=avoid_offense)
        sch._start = {k: list(v) for k, v in start.items()}
        sch.t = 0.0
    parser.cur_holder = sch.holder
    for k, bt in enumerate(beats):
        name = describe_beat(bt)
        sch.run_beat(bt, parser, name)
    return sch


def describe_beat(bt):
    words = []
    for a in bt:
        ty = a['type']
        if ty == 'pass':
            words.append(f"{a['from']}→{a['to']}")
        elif ty == 'handoff':
            words.append(f"DHO {a['from']}→{a['to']}")
        elif ty == 'screen':
            words.append(f"{a['screener']} screen")
        elif ty == 'use_screen':
            words.append(f"{a['pid']} off screen")
        elif ty == 'shot':
            words.append(f"{a['pid']} {a['kind']}")
        elif ty == 'coverage':
            words.append(f"{a['who']} {a['coverage']}")
        else:
            words.append(f"{_actor(a)} {a.get('kind', ty)}")
    return ', '.join(words)[:60] or 'beat'


def snap_contiguous(legs, tol=0.0015):
    """ownerfix S2 w4: a leg that starts within `tol` of the previous leg's end (after r3 rounding in a repair / shift)
    starts EXACTLY at prev t0 + prev dur (the float the compiler computes). Otherwise compiler.build_track writes a
    standing waypoint with the same 3-decimal time as the last point (duplicate track time, e.g. BLITZ X2 from the owner
    sentence) or refuses a leg that starts 0.0005 s before the previous one ends. Returns a new list (legs untouched)."""
    out = []
    prev_end = None
    for m in legs:
        if prev_end is not None and 't0' in m and 'dur' in m and m['t0'] != prev_end and abs(m['t0'] - prev_end) < tol:
            m = dict(m, t0=prev_end)
        out.append(m)
        if 't0' in m and 'dur' in m:
            prev_end = m['t0'] + m['dur']
        elif m.get('kind') == 'hold' and 't1' in m:
            prev_end = m['t1']
        elif m.get('points'):
            prev_end = m['points'][-1][0]
    return out


def branch_dict(sch, bid, label, read, duration=None, inherits=None, diverge_at=None, only_after=None):
    dur = r3(duration if duration is not None else max(sch.t, sch.ball_t + 0.3))
    # close the ball timeline to the end
    if not sch.finished:
        sch.write_ball_until(dur)
    phases = []
    last = 0.0 if only_after is None else only_after
    for k, ph in enumerate(sch.phases):
        a, z = r3(max(ph['from'], last)), r3(min(ph['to'], dur))
        if only_after is not None and ph['from'] < only_after - 1e-6:
            continue
        if z - a > 0.05:
            phases.append({'id': f'{bid.lower()}{k + 1}', 'name': ph['name'], 'from': a, 'to': z})
            last = z
    mv = {}
    for pid, legs in sch.mv.items():
        keep = [m for m in legs if only_after is None or m['t0'] >= only_after - 1e-6]
        if keep or only_after is None:
            mv[pid] = snap_contiguous(keep)
    def _t0(e):
        return e['from'] if e['type'] in ('hold', 'dribble') else e['t0']
    ball = [e for e in sch.ball if only_after is None or _t0(e) >= only_after - 1e-6]
    b = {'id': bid, 'label': label, 'duration': dur,
         'roles': {}, 'guards': {f'X{i}': f'O{i}' for i in range(1, 6)},
         'movements': mv, 'ball': ball, 'screens': [s for s in sch.screens if only_after is None or s['from'] >= only_after - 1e-6],
         'cues': {f'X{i}': [{'type': 'stance', 'from': 0 if only_after is None else r3(only_after), 'to': dur, 'face': f'O{i}'}] for i in range(1, 6)},
         'phases': phases, 'marks': {k: v for k, v in {**sch.marks, 'end': dur}.items() if v <= dur and (only_after is None or v >= only_after - 1e-6 or k == 'start')},
         'claims': [], 'camera': [{'t': 0, 'preset': 'overview'}], 'engine': {'squareUp': True, 'shotReady': True}}
    if only_after is None:
        b['start'] = {k: v for k, v in sch._start.items()}
        b['marks'].setdefault('start', 0)
    if read:
        b['read'] = read
    if sch.coverages:
        b['coverages'] = [c for c in sch.coverages if c.get('defender')]
    if inherits:
        b['inherits'] = inherits
        b['diverge_at'] = r3(diverge_at)
    return b


def roles_for(start, holder, screens):
    r = {}
    for p in OFF:
        r[p] = 'Ball handler' if p == holder else 'Offense'
    for s in screens:
        r[s['screener']] = 'Screener'
    for i in range(1, 6):
        r[f'X{i}'] = f'On O{i}'
    return r


SEP_OK = 0.45  # m: model (smoothstep) separation under which the scheduler is re-run with attacker avoidance (engine overlap 0.5 / 0.6)


def _sep_d(sch, t0=None):
    return sch.min_sep(t0)[0] if getattr(sch, '_start', None) else 9.0


def text_to_board(text, play_id=None, name=None, coverage_default='drop', auto_coverages=('drop', 'switch'), avoid_offense='auto',
                  avoid_defense='auto'):
    """avoid_offense: False = wave-1 scheduler (only defenders wait / detour); True = attackers wait / bend too (S2 bbfix);
    'auto' (default) = wave-1 first and, only if two bodies come closer than SEP_OK in the model, the avoiding scheduler
    (keeps every board that already validated byte-identical).
    avoid_defense (ownerfix S2 w4): def_avoid.py re-plans defender legs on the ENGINE path; 'auto' = only if a defender pair
    comes closer than def_avoid.TRIGGER (same byte-identical guarantee), True / False."""
    def build(avoid):
        parser = Parser(text)
        parsed = parser.parse()
        start_o = initial_spots(parsed, parser)
        holder = parsed['holder'] or parser.cur_holder or 'O1'
        if not parsed['holder']:
            parser.warnings.append(f'ball holder not stated: {holder}')
        start = {**start_o, **default_defence_start(start_o, holder)}
        sch = schedule(parsed, parser, start, holder, parsed['beats'], coverage_default=coverage_default, avoid_offense=avoid)
        return parser, parsed, start_o, holder, start, sch
    parser, parsed, start_o, holder, start, sch = build(avoid_offense is True)
    if avoid_offense == 'auto' and _sep_d(sch) < SEP_OK:
        alt = build(True)
        if _sep_d(alt[5]) > _sep_d(sch):
            parser, parsed, start_o, holder, start, sch = alt
            parser.warnings.append('attacker collision avoidance used (wave-1 schedule had bodies < %.2f m)' % SEP_OK)
    pid = play_id or ('lab-t2p-' + re.sub(r'[^a-z0-9]+', '-', (name or text).lower()).strip('-')[:40])
    branches = []
    T = r3(sch.t)
    opts = parsed['options']
    if opts == 'AUTO':
        if not sch.last_screen or sch.last_screen['kind'] != 'ball':
            raise T2PError('"two options appear" but there is no ball screen to read', text[:80],
                           'describe the options: "Option A: ... Option B: ..." or "If X5 drops, ...; if X5 switches, ..."')
        import branches as brmod  # noqa: E402  (same folder)
        pb = assemble(pid, name or text[:60], [branch_dict(sch, 'BASE', 'shared set', None)], start, holder, sch, text, parser)
        pb, info = brmod.derive(pb, list(auto_coverages), avoid_offense=avoid_offense, avoid_defense=avoid_defense)
        parser.warnings.extend(info.get('warnings', []))
        pb['source']['parse_warnings'] = parser.warnings
        return pb
    if not opts:
        b = branch_dict(sch, 'A', parsed_label(parsed), None)
        branches.append(b)
    else:
        base_state = copy.deepcopy(sch)
        for k, o in enumerate(opts):
            s2 = copy.deepcopy(base_state)
            s2.write_ball_until(T, 'hold')
            s2.merge_barrier = T
            beats = copy.deepcopy(o['beats'])
            if o['cond'] and o['cond']['coverage']:
                who = o['cond']['who']
                cov_act = {'type': 'coverage', 'who': who if who != 'screen' else 'XALL', 'coverage': o['cond']['coverage'], 'phrase': o['cond']['text']}
                if beats:
                    beats[0] = [cov_act] + beats[0]
                if s2.last_screen and getattr(s2, 'screen_cov', None) is None:
                    s2.screen_cov = (o['cond']['coverage'], s2.t)
            parser.cur_holder = s2.holder
            s2_0 = copy.deepcopy(s2)
            for bt in beats:
                s2.run_beat(bt, parser, describe_beat(bt))
            if avoid_offense == 'auto' and not s2.avoid_offense and _sep_d(s2, T) < SEP_OK:
                s3 = s2_0
                s3.avoid_offense = True
                parser.cur_holder = s3.holder
                for bt in beats:
                    s3.run_beat(bt, parser, describe_beat(bt))
                if _sep_d(s3, T) > _sep_d(s2, T):
                    s2 = s3
            read = {'by': 'defense' if o['cond'] else 'offense',
                    'cue': (o['cond']['text'].upper().replace('X', 'X', 1) if o['cond'] else f'option {o["label"]}'),
                    'answer': o['text'][:120]}
            if k == 0:
                b = branch_dict(s2, o['label'], f"Option {o['label']}: {o['text'][:50]}", read)
            else:
                b = branch_dict(s2, o['label'], f"Option {o['label']}: {o['text'][:50]}", read, inherits=opts[0]['label'], diverge_at=T, only_after=T)
                # players that do not move after T in this option must still drop the default option's later legs
                for p in OFF + DEF:
                    if p not in b['movements']:
                        b['movements'][p] = []
            branches.append(b)
            sch_last = s2
    pb = assemble(pid, name or text[:60], branches, start, holder, sch, text, parser)
    if avoid_defense:
        import def_avoid as da  # noqa: E402  (same folder)
        pb2, dinfo = da.avoid_defense(pb, avoid_defense)
        if dinfo['used']:
            pb = pb2
            pb['source']['parse_warnings'].append('defender path avoidance used (engine path)')
    return pb


def parsed_label(parsed):
    return 'from text'


def assemble(pid, name, branches, start, holder, sch, text, parser):
    roles = roles_for(start, holder, sch.screens)
    for b in branches:
        b['roles'] = roles
    pb = {'schema': 'e2a.playbook/v1', 'id': pid, 'name': name[:80], 'status': 'REVIEW_REQUIRED (coach)',
          'review_notes': ['generated by tools/lab/bbintel/text2play.py from a written description (deterministic parser); '
                           'generic coaching knowledge, not live-verified'],
          'source': {'kind': 'text2play', 'version': 1, 'text': text, 'parse_warnings': parser.warnings, 'lang': parser.lang},
          'court': {'type': 'half', 'units': 'm', 'frame': 'engine', 'coach_x_sign': 1}, 'format': '5v5', 'defense': 'man',
          'players': [{'id': p, 'team': p[0]} for p in OFF + DEF], 'default_branch': branches[0]['id'], 'branches': branches}
    if getattr(sch, 'avoid_offense', False):  # only when used (wave-1 boards stay byte-identical)
        ms = sch.min_sep() if getattr(sch, '_start', None) else (9.0, None, None, None)
        pb['source']['collision'] = {'avoid_offense': True, 'model_min_sep': [r3(ms[0]), ms[1], ms[2], r3(ms[3] or 0)],
                                     'log': [e for e in sch.avoid_log if e.get('unresolved') or e.get('repair') == 'unresolved'][:12]}
    return pb


def explain(pb):
    lines = [f"{pb['id']}: {pb['name']}"]
    for b in pb['branches']:
        lines.append(f"  branch {b['id']} ({b.get('label', '')}) {b['duration']} s" + (f" inherits {b['inherits']} at {b['diverge_at']} s" if b.get('inherits') else ''))
        for e in b['ball']:
            if e['type'] in ('hold', 'dribble'):
                lines.append(f"     {e['from']:5.2f}-{e['to']:5.2f}  {e['type']:8s} {e['player']}")
            elif e['type'] in ('pass', 'handoff'):
                lines.append(f"     {e['t0']:5.2f}-{e['t1']:5.2f}  {e['type']:8s} {e['from']} -> {e['to']}")
            else:
                lines.append(f"     {e['t0']:5.2f}-{e['t1']:5.2f}  {e['type']:8s} {e['player']}")
        for s in b.get('screens', []):
            lines.append(f"     screen {s['screener']} on {s['target']} for {s['user']} ({s['kind']}) {s['from']}-{s['to']}")
        for c in b.get('coverages', []):
            lines.append(f"     coverage {c['type']} by {c['defender']}")
    for w in pb['source'].get('parse_warnings', []):
        lines.append('  WARN ' + w)
    return '\n'.join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('text', nargs='?')
    ap.add_argument('--file')
    ap.add_argument('--out', required=True)
    ap.add_argument('--id')
    ap.add_argument('--name')
    ap.add_argument('--coverage', default='drop', help='default ball-screen coverage (drop|switch|blitz|hedge|ice|under)')
    ap.add_argument('--explain', action='store_true')
    a = ap.parse_args(argv)
    text = open(a.file).read() if a.file else a.text
    if not text:
        ap.error('give the description as an argument or --file')
    try:
        pb = text_to_board(text, a.id, a.name, coverage_default=a.coverage)
    except T2PError as e:
        print(f'TEXT2PLAY ERROR: {e.msg}' + (f'\n  phrase: "{e.phrase}"' if e.phrase else '') + (f'\n  hint:   {e.hint}' if e.hint else ''), file=sys.stderr)
        return 2
    sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', '..', 'playbook'))
    from schema import validate_playbook  # noqa: E402
    errs = validate_playbook(pb)
    json.dump(pb, open(a.out, 'w'), indent=1)
    print(f'wrote {a.out} ({len(pb["branches"])} branch(es))')
    if a.explain:
        print(explain(pb))
    if errs:
        print('SCHEMA ERRORS:\n  ' + '\n  '.join(errs[:20]), file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    import os
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    sys.exit(main())
