#!/usr/bin/env python3
"""E2A Basketball IQ Certifications - EXPERIMENTAL digital certificate (DEMO only).

  python3 -I tools/learn_assess/certificate.py demo --name "Alex Example" --exam EXAM-L1 --out /tmp/cert   # simulated pass
  python3 -I tools/learn_assess/certificate.py verify --record /tmp/cert/record.json [--key-source dev|demo]

Verification design (prototype): code = HMAC-SHA256(key, canonical payload) -> base32, 16 chars (XXXX-XXXX-XXXX-XXXX).
  * key-source "dev"  : a DEV key from $E2A_CERT_DEV_KEY or ~/.config/e2a/cert_dev_key (created on first use, 0600, OUTSIDE the
                        repo, never committed). Verifying needs the same key (the verify page asks for it).
  * key-source "demo" : the public key "E2A-LEARN-DEMO-KEY-NOT-SECRET" used by the offline browser app; anyone can forge it,
                        which is exactly why every certificate says DEMO - NOT VALID.
Production design (not implemented): see docs/e2a-learn/assessments/CERTIFICATES.md (server-side issuance, Ed25519 or HMAC
with a secret held only by the server, public /verify/<cert_id> page, revocation list).
Only fictitious names are allowed in development (FICTIONAL_NAMES, or --fictional to confirm a made-up name).
The certificate describes an INTERNAL E2A evaluation of demonstrated knowledge: never an official title, federation licence
or third-party accreditation. Paying never guarantees a pass: issue() refuses any result that did not pass.
"""
import argparse
import base64
import datetime as dt
import hashlib
import hmac
import io
import json
import os
import secrets
import subprocess
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from learn_assess import lib, exam  # noqa: E402

DEMO_KEY = b'E2A-LEARN-DEMO-KEY-NOT-SECRET'
DEV_KEY_FILE = os.path.expanduser('~/.config/e2a/cert_dev_key')
FICTIONAL_NAMES = ['Alex Example', 'Sam Sample', 'Jordan Demo', 'Casey Placeholder', 'Robin Testcase', 'Taylor Fictional']
DISCLAIMER = ('Internal E2A Basketball evaluation of demonstrated knowledge. Not an official title, federation licence, '
              'coaching qualification or third-party accreditation.')
STATEMENT = {
    'L1': 'reading the game, spacing and off-ball movement, help defense and the basic FIBA rules',
    'L2': 'pick-and-roll and screening actions, attacking zones and pressure, team defense rotations and FIBA game rules',
    'L3': 'advanced reads, coverages and their counters, zone and press systems, and complex FIBA rule situations',
}
FIELDS = ('cert_id', 'name', 'exam', 'level', 'evaluation', 'date', 'pct', 'form_id', 'key_source', 'demo')


def get_key(source):
    if source == 'demo':
        return DEMO_KEY
    k = os.environ.get('E2A_CERT_DEV_KEY')
    if k:
        return k.encode()
    if not os.path.exists(DEV_KEY_FILE):
        os.makedirs(os.path.dirname(DEV_KEY_FILE), exist_ok=True)
        with open(DEV_KEY_FILE, 'w') as f:
            f.write(secrets.token_hex(32))
        os.chmod(DEV_KEY_FILE, 0o600)
    return open(DEV_KEY_FILE).read().strip().encode()


def norm_name(name):
    n = unicodedata.normalize('NFC', ' '.join((name or '').split()))
    if not 1 <= len(n) <= 60:
        raise ValueError('name must be 1-60 characters')
    return n


def canonical(rec):
    """identical in exam.js: fields joined by '|', pct with one decimal"""
    v = dict(rec, pct='%.1f' % float(rec['pct']), demo='1' if rec['demo'] else '0')
    return '|'.join(str(v[k]) for k in FIELDS)


def code_for(rec, key):
    mac = hmac.new(key, canonical(rec).encode('utf-8'), hashlib.sha256).digest()
    b = base64.b32encode(mac).decode()[:16]
    return '-'.join(b[i:i + 4] for i in range(0, 16, 4))


def issue(result, name, key_source='dev', date=None, fictional_ok=False):
    if not result.get('passed'):
        raise ValueError('no certificate: the attempt did not pass (%s)' % '; '.join(result.get('fail_reasons') or result.get('flags') or []))
    name = norm_name(name)
    if name not in FICTIONAL_NAMES and not fictional_ok:
        raise ValueError('development builds only issue certificates to fictitious names (%s) or with --fictional' % ', '.join(FICTIONAL_NAMES))
    ex = exam.blueprint(result['exam'])
    date = date or dt.date.today().isoformat()
    cid = 'E2A-%s-%s' % (ex['level'], hashlib.sha256(('%s|%s|%s' % (result['form_id'], name, date)).encode()).hexdigest()[:8].upper())
    rec = {'cert_id': cid, 'name': name, 'exam': ex['id'], 'level': ex['level'], 'evaluation': ex['name'], 'date': date,
           'pct': float(result['pct']), 'form_id': result['form_id'], 'key_source': key_source, 'demo': True,
           'statement': 'passed the %s, an internal E2A assessment of demonstrated knowledge of %s.' % (ex['name'], STATEMENT[ex['level']]),
           'disclaimer': DISCLAIMER}
    rec['code'] = code_for(rec, get_key(key_source))
    return rec


def verify(rec, key_source=None, code=None):
    try:
        key = get_key(key_source or rec.get('key_source', 'dev'))
        return hmac.compare_digest(code_for(rec, key), (code or rec.get('code', '')).upper())
    except (KeyError, ValueError):
        return False


# ------------------------------------------------------------------------------------------------ rendering
def _b64(path):
    return base64.b64encode(open(path, 'rb').read()).decode()


def logo_b64(width=360):
    """the official 2026 logo file, only resampled (never redrawn) to keep the SVG small"""
    from PIL import Image
    im = Image.open(lib.LOGO).convert('RGBA')
    im = im.resize((width, int(im.height * width / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, 'PNG', optimize=True)
    return base64.b64encode(buf.getvalue()).decode(), im.size


def _e(s):
    return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')


def render_svg(rec):
    W, H = 1123, 794   # A4 landscape at 96 dpi
    lg, (lw, lh) = logo_b64()
    lw2, lh2 = 170, int(170 * lh / lw)
    fonts = ''
    for fam, f in (('Anton', 'anton.woff2'), ('Inter', 'inter.woff2')):
        p = os.path.join(lib.MAIN, 'template', 'public', f)
        if os.path.exists(p):
            fonts += "@font-face{font-family:'%s';src:url(data:font/woff2;base64,%s) format('woff2');}" % (fam, _b64(p))
    lv = lib.LEVELS[rec['level']].upper()
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
         f'<style>{fonts} .a{{font-family:Anton,Impact,sans-serif}} .i{{font-family:Inter,Arial,sans-serif}}</style>',
         f'<rect width="{W}" height="{H}" fill="{lib.NAVY}"/>',
         f'<rect x="22" y="22" width="{W - 44}" height="{H - 44}" fill="none" stroke="{lib.GOLD}" stroke-width="4"/>',
         f'<rect x="34" y="34" width="{W - 68}" height="{H - 68}" fill="none" stroke="{lib.DEEP_GOLD}" stroke-width="1.5"/>',
         f'<image x="{(W - lw2) / 2:.0f}" y="52" width="{lw2}" height="{lh2}" href="data:image/png;base64,{lg}"/>',
         f'<text x="{W / 2}" y="{88 + lh2}" text-anchor="middle" class="i" font-size="15" letter-spacing="4" fill="{lib.GOLD}" font-weight="600">E2A BASKETBALL IQ CERTIFICATIONS · INTERNAL EVALUATION</text>',
         f'<text x="{W / 2}" y="{150 + lh2}" text-anchor="middle" class="a" font-size="58" fill="{lib.WHITE}">BASKETBALL IQ · {lv}</text>',
         f'<text x="{W / 2}" y="{192 + lh2}" text-anchor="middle" class="i" font-size="18" fill="{lib.GOLD}">This certifies that</text>',
         f'<text x="{W / 2}" y="{248 + lh2}" text-anchor="middle" class="a" font-size="50" fill="{lib.WHITE}">{_e(rec["name"])}</text>']
    # statement, wrapped to two lines
    words, lines, cur = rec['statement'].split(), [], ''
    for w in words:
        if len(cur) + len(w) > 92:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + ' ' + w).strip()
    lines.append(cur)
    for n, ln in enumerate(lines):
        o.append(f'<text x="{W / 2}" y="{284 + lh2 + 24 * n}" text-anchor="middle" class="i" font-size="17" fill="{lib.WHITE}">{_e(ln)}</text>')
    y = 360 + lh2
    o.append(f'<text x="{W / 2}" y="{y}" text-anchor="middle" class="i" font-size="16" fill="{lib.WHITE}">Score {rec["pct"]:.1f} %  ·  {rec["date"]}  ·  Certificate ID {rec["cert_id"]}</text>')
    o.append(f'<text x="{W / 2}" y="{y + 32}" text-anchor="middle" class="i" font-size="20" font-weight="700" fill="{lib.GOLD}">Verification code {rec["code"]}</text>')
    o.append(f'<text x="{W / 2}" y="{y + 56}" text-anchor="middle" class="i" font-size="12" fill="#B9C3D6">Verify: E2A Learn Certify prototype → Verify (recomputes the code from the record; {rec["key_source"]} key)</text>')
    o.append(f'<text x="{W / 2}" y="{H - 70}" text-anchor="middle" class="i" font-size="12.5" fill="#C8CEDC">{_e(rec["disclaimer"])}</text>')
    o.append(f'<text x="{W / 2}" y="{H - 48}" text-anchor="middle" class="a" font-size="16" letter-spacing="3" fill="{lib.GOLD}">MORE THAN A GAME</text>')
    if rec.get('demo'):
        o.append(f'<g transform="rotate(-18 {W / 2} {H / 2})" opacity="0.82">'
                 f'<rect x="{W / 2 - 380}" y="{H / 2 - 70}" width="760" height="140" fill="none" stroke="#E5483A" stroke-width="8" rx="10"/>'
                 f'<text x="{W / 2}" y="{H / 2 + 34}" text-anchor="middle" class="a" font-size="96" fill="#E5483A" fill-opacity="0.85">DEMO – NOT VALID</text></g>')
        o.append(f'<text x="{W / 2}" y="{H - 92}" text-anchor="middle" class="i" font-size="12" font-weight="700" fill="#E5483A">DEMO certificate for a fictitious person, produced during development. It certifies nothing.</text>')
    o.append('</svg>')
    return '\n'.join(o)


def render_files(rec, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    svg = os.path.join(out_dir, 'certificate.svg')
    with open(svg, 'w', encoding='utf-8') as f:
        f.write(render_svg(rec))
    png, pdf = os.path.join(out_dir, 'certificate.png'), os.path.join(out_dir, 'certificate.pdf')
    js = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'svg_render.js')
    env = dict(os.environ)
    try:
        env['NODE_PATH'] = subprocess.run(['npm', 'root', '-g'], capture_output=True, text=True).stdout.strip()
        subprocess.run(['node', js, svg, png, pdf, '2'], check=True, env=env, capture_output=True, timeout=120)
    except Exception as e:   # PNG/PDF need Playwright; the SVG is always written
        print('PNG/PDF not rendered:', e, file=sys.stderr)
        return {'svg': svg}
    return {'svg': svg, 'png': png, 'pdf': pdf}


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    d = sub.add_parser('demo')
    d.add_argument('--name', default='Alex Example')
    d.add_argument('--exam', default='EXAM-L1')
    d.add_argument('--seed', default='demo-1')
    d.add_argument('--accuracy', type=float, default=1.0)
    d.add_argument('--key-source', default='dev', choices=['dev', 'demo'])
    d.add_argument('--fictional', action='store_true', help='confirm that --name is a made-up person')
    d.add_argument('--date')
    d.add_argument('--out', required=True)
    v = sub.add_parser('verify')
    v.add_argument('--record', required=True)
    v.add_argument('--key-source', choices=['dev', 'demo'])
    a = ap.parse_args()
    if a.cmd == 'verify':
        rec = json.load(open(a.record))
        ok = verify(rec, a.key_source)
        print('VALID (demo record)' if ok else 'INVALID', rec.get('cert_id'))
        return 0 if ok else 1
    bank = exam.load_bank()
    form = exam.make_form(a.exam, a.seed, bank)
    res = exam.grade(form, exam.simulate(form, bank, a.accuracy, a.seed), seconds=20 * len(form['items']), bank=bank)
    print('%s form %s: %.1f %% -> %s %s' % (a.exam, form['form_id'], res['pct'], 'PASS' if res['passed'] else 'FAIL',
                                           res['fail_reasons'] + res['flags']))
    if not res['passed']:
        return 2
    rec = issue(res, a.name, a.key_source, a.date, a.fictional)
    os.makedirs(a.out, exist_ok=True)
    lib.jdump(os.path.join(a.out, 'record.json'), rec)
    files = render_files(rec, a.out)
    print('certificate', rec['cert_id'], rec['code'], files)
    return 0


if __name__ == '__main__':
    sys.exit(main())
