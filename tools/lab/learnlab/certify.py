#!/usr/bin/env python3
"""E2A Innovation Lab S2 / learnlab 7.2: auto-graded assessments + INTERNAL certificates (reference implementation).

"E2A Basketball IQ - Foundation / Intermediate / Advanced" are INTERNAL E2A learning certificates. They are NOT official,
federation, FIBA or coaching-licence qualifications, and every certificate says so.

Pipeline (no manual grading anywhere):
  make_form(level, seed)  -> a randomised form: items drawn from the level pool (only AUTO_AGREE items: anything flagged
                             for coach review is excluded until a coach clears it), option order shuffled per form,
                             no repeat of more than RETAKE_MAX_OVERLAP of the previous form's items on a retake
  grade(form, answers)    -> score, pass/fail per PASS_RULES, per-item explanation (the item's feedback), anti-guessing
                             checks (time per item, all-same-letter pattern)
  issue(result, name)     -> certificate record + verification code = HMAC-SHA256(secret, canonical record), base32
  render_png / render_pdf -> the certificate image (Pillow; brand logo template/public/brand/e2a-logo-2026.png)
  verify(record, code)    -> True / False (constant-time compare)
The secret is read from the environment variable E2A_CERT_SECRET (never in the repo). Without it, a PLACEHOLDER key is used
and the certificate is stamped "DEMO - NOT VALID", so a demo can never pass for a real certificate.

  python3 -I tools/lab/learnlab/certify.py demo --name "Alex Example" --level foundation --out /tmp/cert   # simulated run
  python3 -I tools/lab/learnlab/certify.py verify --record /tmp/cert/record.json
"""
import argparse
import base64
import datetime as dt
import hashlib
import hmac
import json
import os
import random
import re
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
ITEMS = os.path.join(HERE, 'items.json')
LOGO = os.path.join(REPO, 'template', 'public', 'brand', 'e2a-logo-2026.png')
FONT_DIR = '/usr/share/fonts/opentype/inter'
PLACEHOLDER_SECRET = b'PLACEHOLDER-NOT-A-SECRET'   # demo only; real issuing needs E2A_CERT_SECRET on the server
ENV_SECRET = 'E2A_CERT_SECRET'
NAVY, GOLD, DEEP_GOLD, WHITE = (11, 28, 61), (201, 162, 77), (169, 132, 47), (255, 255, 255)
DISCLAIMER = ('Internal E2A Basketball learning certificate. Not an official, federation, FIBA or coaching-licence '
              'qualification.')
TITLES = {'foundation': 'E2A Basketball IQ - Foundation', 'intermediate': 'E2A Basketball IQ - Intermediate',
          'advanced': 'E2A Basketball IQ - Advanced'}
# pass rules (owner decision pending; documented in docs/innovation-lab/learnlab/CERTIFICATES.md)
PASS_RULES = {
    'foundation': {'n_items': 8, 'pool_levels': ['foundation'], 'min_own_level': 8, 'pass_pct': 80},
    'intermediate': {'n_items': 10, 'pool_levels': ['intermediate', 'foundation'], 'min_own_level': 7, 'pass_pct': 75,
                     'requires': 'foundation'},
    'advanced': {'n_items': 10, 'pool_levels': ['advanced', 'intermediate'], 'min_own_level': 5, 'pass_pct': 70,
                 'requires': 'intermediate'},
}
MIN_SECONDS_PER_ITEM = 4.0      # faster than this on average = not certifiable (guessing / bot)
RETAKE_WAIT_HOURS = 24
RETAKE_MAX_PER_30_DAYS = 3
RETAKE_MAX_OVERLAP = 0.5        # a retake form shares at most half of its items with the previous form (when the pool allows)


# learn5 (S2 w5): difficulty score used to balance every form (half from the easier, half from the harder part of the pool)
KIND_DIFFICULTY = {'coverage': 0.30, 'who_open': 0.35, 'coach_eye': 0.40, 'read': 0.45, 'wrong_right': 0.50,
                   'who_left': 0.55, 'def_read': 0.65}
LEVEL_OFFSET = {'foundation': 0.0, 'intermediate': 0.1, 'advanced': 0.2}
MIN_POOL_RATIO = 1.5            # eligible items (own + allowed levels) >= 1.5 x the form size, own level >= 1.5 x min_own


def difficulty(item):
    """deterministic difficulty in [0, 1] from item data only: kind, number of options, level, and (reads) a close
    decision_sim margin. A proxy until real answer statistics exist (then replace with the observed error rate)."""
    d = KIND_DIFFICULTY.get(item['kind'], 0.5) + 0.1 * (len(item['options']) - 3) + LEVEL_OFFSET[item['level']]
    ds = (item.get('checks') or {}).get('decision_sim') or {}
    if item['kind'] == 'read' and ds.get('margin') is not None and ds['margin'] < 0.1:
        d += 0.1
    return round(min(1.0, d), 3)


def pool_report(items=None):
    """per certificate: eligible own-level and total pool vs the form size (a retake needs a pool well above the form)"""
    items = items if items is not None else load_items()
    out = {}
    for lv, rule in PASS_RULES.items():
        own = eligible(items, lv)
        tot = own + [i for l2 in rule['pool_levels'][1:] for i in eligible(items, l2)]
        out[lv] = {'own': len(own), 'pool': len(tot), 'n_items': rule['n_items'], 'min_own': rule['min_own_level'],
                   'ok': len(tot) >= MIN_POOL_RATIO * rule['n_items'] and len(own) >= MIN_POOL_RATIO * rule['min_own_level'],
                   'kinds': sorted({i['kind'] for i in tot}),
                   'mean_difficulty': round(sum(map(difficulty, tot)) / max(1, len(tot)), 3)}
    return out


def load_items(path=ITEMS):
    return json.load(open(path))['items']


def eligible(items, level):
    return [i for i in items if i['level'] == level and i['status'] == 'AUTO_AGREE' and 'REVIEW_REQUIRED' in i['review']]


def make_form(level, seed, items=None, previous=None):
    """deterministic for (level, seed): items drawn from the pool, options shuffled. previous = item ids of the last form."""
    items = items if items is not None else load_items()
    rule = PASS_RULES[level]
    rng = random.Random(f'{level}:{seed}')
    own = eligible(items, level)
    rest = [i for lv in rule['pool_levels'][1:] for i in eligible(items, lv)]
    prev = set(previous or [])

    def balanced(pool):
        # difficulty balance: split at the median difficulty, shuffle each half, interleave hard/easy
        srt = sorted(pool, key=lambda i: (difficulty(i), i['id']))
        easy, hard = srt[:len(srt) // 2], srt[len(srt) // 2:]
        rng.shuffle(easy); rng.shuffle(hard)
        out = []
        for n in range(max(len(easy), len(hard))):
            out += [x[n] for x in (hard, easy) if n < len(x)]
        return out

    def draw(pool, k):
        fresh = balanced([i for i in pool if i['id'] not in prev])
        old = balanced([i for i in pool if i['id'] in prev])
        max_old = int(rule['n_items'] * RETAKE_MAX_OVERLAP) if prev else k
        pick = fresh[:k]
        pick += old[:min(max_old, k - len(pick))]
        return pick
    k_own = min(len(own), max(rule['min_own_level'], rule['n_items'] - len(rest)))
    chosen = draw(own, k_own)
    chosen += draw(rest, rule['n_items'] - len(chosen))
    if len(chosen) < rule['n_items'] or sum(i['level'] == level for i in chosen) < min(rule['min_own_level'], len(own)):
        raise ValueError(f'pool too small for a {level} form: {len(own)} own-level + {len(rest)} other eligible items')
    rng.shuffle(chosen)
    form_items = []
    for it in chosen:
        opts = [dict(o) for o in it['options']]
        rng.shuffle(opts)
        form_items.append({'item_id': it['id'], 'level': it['level'], 'prompt': it['prompt'],
                           'options': [{'key': chr(65 + n), 'act': o['act'], 'label': o['label']} for n, o in enumerate(opts)]})
    fid = hashlib.sha256(f'form|{level}|{seed}|{",".join(i["item_id"] for i in form_items)}'.encode()).hexdigest()[:12]
    return {'form_id': fid, 'level': level, 'seed': seed, 'items': form_items, 'rule': rule}


def grade(form, answers, seconds=None, items=None):
    """answers: {item_id: option key (A..D)}; seconds: total time. Returns the graded result with explanations."""
    items = {i['id']: i for i in (items if items is not None else load_items())}
    rows, correct = [], 0
    for fi in form['items']:
        it = items[fi['item_id']]
        key = answers.get(fi['item_id'])
        opt = next((o for o in fi['options'] if o['key'] == key), None)
        ok = bool(opt) and opt['act'] == it['answer_act']
        correct += ok
        right = next(o for o in fi['options'] if o['act'] == it['answer_act'])
        chosen_fb = next((o['feedback'] for o in it['options'] if opt and o['act'] == opt['act']), 'No answer.')
        rows.append({'item_id': it['id'], 'chosen': key, 'correct_key': right['key'], 'ok': ok, 'your_feedback': chosen_fb,
                     'explanation': it['justification'], 'visual': it['visual_explanation'],
                     'learn': (it.get('linked_learn') or {}).get('e2al')})
    n = len(form['items'])
    pct = round(100.0 * correct / n, 1) if n else 0.0
    flags = []
    if seconds is not None and n and seconds / n < MIN_SECONDS_PER_ITEM:
        flags.append('TOO_FAST')
    keys = [answers.get(fi['item_id']) for fi in form['items']]
    if n >= 6 and len(set(keys)) == 1:
        flags.append('SAME_KEY_PATTERN')
    passed = pct >= form['rule']['pass_pct'] and not flags
    return {'form_id': form['form_id'], 'level': form['level'], 'n': n, 'correct': correct, 'pct': pct,
            'pass_pct': form['rule']['pass_pct'], 'passed': passed, 'flags': flags, 'rows': rows}


def can_retake(history, now):
    """history: list of ISO datetimes of previous attempts at this level. Returns (allowed, reason)."""
    ts = sorted(dt.datetime.fromisoformat(h) for h in history)
    if ts and now - ts[-1] < dt.timedelta(hours=RETAKE_WAIT_HOURS):
        return False, f'wait {RETAKE_WAIT_HOURS} h between attempts'
    recent = [t for t in ts if now - t < dt.timedelta(days=30)]
    if len(recent) >= RETAKE_MAX_PER_30_DAYS:
        return False, f'max {RETAKE_MAX_PER_30_DAYS} attempts per 30 days'
    return True, 'ok'


def secret():
    s = os.environ.get(ENV_SECRET)
    return (s.encode(), False) if s else (PLACEHOLDER_SECRET, True)


def norm_name(name):
    n = unicodedata.normalize('NFC', ' '.join(name.split()))
    if not n or len(n) > 80:
        raise ValueError('name must be 1-80 characters')
    return n


def canonical(rec):
    # pct always as a float string ('100.0', '87.5'): the browser prototype formats it the same way (JSON may carry 100)
    v = dict(rec, pct=float(rec['pct']))
    return '|'.join(str(v[k]) for k in ('cert_id', 'name', 'level', 'date', 'pct', 'form_id'))


def code_for(rec, key):
    mac = hmac.new(key, canonical(rec).encode('utf-8'), hashlib.sha256).digest()
    b = base64.b32encode(mac).decode()[:12]
    return f'{b[:4]}-{b[4:8]}-{b[8:12]}'


def issue(result, name, date=None, cert_id=None):
    if not result['passed']:
        raise ValueError('no certificate: the attempt did not pass')
    key, demo = secret()
    date = date or dt.date.today().isoformat()
    cid = cert_id or hashlib.sha256(f"{result['form_id']}|{name}|{date}".encode()).hexdigest()[:10].upper()
    rec = {'cert_id': cid, 'name': norm_name(name), 'level': result['level'], 'title': TITLES[result['level']],
           'date': date, 'pct': result['pct'], 'form_id': result['form_id'], 'demo': demo, 'disclaimer': DISCLAIMER}
    rec['code'] = code_for(rec, key)
    return rec


def verify(rec, code=None):
    key, demo = secret()
    if rec.get('demo') != demo:
        return False
    return hmac.compare_digest(code_for(rec, key), (code or rec.get('code', '')).upper())


def _font(name, size):
    from PIL import ImageFont
    p = os.path.join(FONT_DIR, name)
    try:
        return ImageFont.truetype(p, size)
    except OSError:
        return ImageFont.truetype('DejaVuSans-Bold.ttf', size)


def render_png(rec, path, w=1754, h=1240):
    """A4 landscape at 150 dpi. Display font: Inter Black (Anton is only available as woff2 here; the web page uses Anton)."""
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (w, h), NAVY)
    d = ImageDraw.Draw(im)
    d.rectangle([28, 28, w - 28, h - 28], outline=GOLD, width=6)
    d.rectangle([44, 44, w - 44, h - 44], outline=DEEP_GOLD, width=2)
    logo = Image.open(LOGO).convert('RGBA')
    lh = 250; logo = logo.resize((int(logo.width * lh / logo.height), lh))
    im.paste(logo, ((w - logo.width) // 2, 90), logo)

    def center(txt, y, font, fill):
        tw = d.textlength(txt, font=font)
        d.text(((w - tw) / 2, y), txt, font=font, fill=fill)
    center('CERTIFICATE OF ACHIEVEMENT', 380, _font('Inter-SemiBold.otf', 34), GOLD)
    center(rec['title'].upper(), 440, _font('Inter-Black.otf', 70), WHITE)
    center('awarded to', 565, _font('Inter-Regular.otf', 32), GOLD)
    center(rec['name'], 615, _font('Inter-Bold.otf', 78), WHITE)
    center(f"Score {rec['pct']} %  ·  {rec['date']}  ·  Certificate {rec['cert_id']}", 745, _font('Inter-Regular.otf', 32), WHITE)
    center(f"Verification code  {rec['code']}", 805, _font('Inter-Bold.otf', 38), GOLD)
    center(DISCLAIMER, 1070, _font('Inter-Regular.otf', 24), (200, 206, 220))
    center('MORE THAN A GAME', 1120, _font('Inter-SemiBold.otf', 26), GOLD)
    if rec.get('demo'):
        f = _font('Inter-Black.otf', 120)
        layer = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(layer).text((w * 0.14, h * 0.42), 'DEMO - NOT VALID', font=f, fill=(220, 60, 60, 110))
        im = Image.alpha_composite(im.convert('RGBA'), layer.rotate(14, center=(w / 2, h / 2))).convert('RGB')
    im.save(path, quality=92)
    return path


def render_pdf(rec, png_path, pdf_path):
    from PIL import Image
    Image.open(png_path).convert('RGB').save(pdf_path, 'PDF', resolution=150.0)
    return pdf_path


def simulate_answers(form, items, accuracy, seed):
    """a simulated learner (for the demo and the tests): correct with probability `accuracy`"""
    rng = random.Random(seed)
    by = {i['id']: i for i in items}
    out = {}
    for fi in form['items']:
        right = next(o['key'] for o in fi['options'] if o['act'] == by[fi['item_id']]['answer_act'])
        wrong = [o['key'] for o in fi['options'] if o['key'] != right]
        out[fi['item_id']] = right if rng.random() < accuracy else rng.choice(wrong)
    return out


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    d = sub.add_parser('demo'); d.add_argument('--name', required=True); d.add_argument('--level', default='foundation')
    d.add_argument('--seed', default='demo-1'); d.add_argument('--accuracy', type=float, default=1.0); d.add_argument('--out', required=True)
    v = sub.add_parser('verify'); v.add_argument('--record', required=True); v.add_argument('--code')
    a = ap.parse_args()
    if a.cmd == 'verify':
        rec = json.load(open(a.record))
        ok = verify(rec, a.code)
        print('VALID' if ok else 'INVALID', rec.get('cert_id'), '(demo key)' if rec.get('demo') else '')
        return 0 if ok else 1
    items = load_items()
    form = make_form(a.level, a.seed, items)
    ans = simulate_answers(form, items, a.accuracy, a.seed)
    res = grade(form, ans, seconds=len(form['items']) * 15, items=items)
    os.makedirs(a.out, exist_ok=True)
    json.dump({'form': form, 'result': res}, open(os.path.join(a.out, 'attempt.json'), 'w'), indent=1)
    print(f"form {form['form_id']} ({a.level}, {res['n']} items): {res['correct']}/{res['n']} = {res['pct']} % "
          f"(pass {res['pass_pct']} %) -> {'PASS' if res['passed'] else 'FAIL'} {res['flags'] or ''}")
    if not res['passed']:
        return 2
    rec = issue(res, a.name)
    json.dump(rec, open(os.path.join(a.out, 'record.json'), 'w'), indent=1)
    png = render_png(rec, os.path.join(a.out, 'certificate.png'))
    render_pdf(rec, png, os.path.join(a.out, 'certificate.pdf'))
    print(f"certificate {rec['cert_id']} code {rec['code']} {'(DEMO key: NOT VALID)' if rec['demo'] else ''} -> {a.out}")
    return 0


if __name__ == '__main__':
    sys.exit(main())
