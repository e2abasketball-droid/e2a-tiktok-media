#!/usr/bin/env python3
"""E2A Innovation Lab S2 / learnlab 7.2: auto-graded Basketball IQ assessments + INTERNAL certificate prototype -> one offline HTML.

Flow: content (what the level covers + Learn lessons) -> quiz (randomised form from the AUTO_AGREE item pool, the clip plays
to the freeze frame from the engine dump) -> score -> explanations (feedback + justification per item) -> certificate (PNG
drawn in the browser, verification code = HMAC-SHA256 with a PLACEHOLDER key, stamped DEMO - NOT VALID; the real code must
be issued server-side with E2A_CERT_SECRET, see tools/lab/learnlab/certify.py and docs/innovation-lab/learnlab/CERTIFICATES.md).
Pass rules / retake rules / anti-guessing come from certify.py (single source of truth).

  python3 -I interactive/learnlab-cert/build.py     # -> interactive/learnlab-cert/dist/e2a-iq-certificates.html
"""
import base64
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'tools', 'lab', 'learnlab'))
sys.path.insert(0, os.path.join(REPO, 'tools', 'lab', 'research'))
import certify as CF  # noqa: E402
import decision_sim as DS  # noqa: E402

HZ = 10


def clip(pid, t0, t1):
    play, frames = DS.cached_dump(pid)
    out, step, t = [], 1.0 / HZ, t0
    while t <= t1 + 1e-9:
        f = DS.frame_at(frames, t)
        out.append({'t': round(f['t'], 2), 'P': {k: [round(v[0], 2), round(v[1], 2)] for k, v in f['P'].items()},
                    'B': [round(x, 2) for x in f['B']], 'h': f.get('h')})
        t += step
    return out


def build_data():
    items = CF.load_items()
    pool = []
    for lv in CF.PASS_RULES:
        for it in CF.eligible(items, lv):
            s = it['situation']
            t_end = s['freeze_t']
            t_start = max(0.0, t_end - 6.0)
            pool.append({'id': it['id'], 'kind': it['kind'], 'level': it['level'], 'concept': it['concept'], 'play': s['play'],
                         'difficulty': CF.difficulty(it),
                         'freeze_t': t_end, 'prompt': it['prompt'], 'focus': it['focus'],
                         'options': [{'act': o['act'], 'label': o['label'], 'correct': o['correct'], 'feedback': o['feedback']}
                                     for o in it['options']],
                         'justification': it['justification'], 'visual': it['visual_explanation'],
                         'learn': (it.get('linked_learn') or {}).get('e2al'), 'clip': clip(s['play'], t_start, t_end)})
    fonts = {k: base64.b64encode(open(os.path.join(REPO, 'template', 'public', f'{k}.woff2'), 'rb').read()).decode()
             for k in ('anton', 'inter')}
    logo = base64.b64encode(open(CF.LOGO, 'rb').read()).decode()
    return {'schema': 'e2a.lab.learnlab.cert/v1', 'rules': CF.PASS_RULES, 'titles': CF.TITLES, 'disclaimer': CF.DISCLAIMER,
            'min_s_per_item': CF.MIN_SECONDS_PER_ITEM, 'retake_wait_h': CF.RETAKE_WAIT_HOURS,
            'retake_max_30d': CF.RETAKE_MAX_PER_30_DAYS, 'retake_max_overlap': CF.RETAKE_MAX_OVERLAP,
            'demo_key': CF.PLACEHOLDER_SECRET.decode(), 'pool': pool}, fonts, logo


def build(out=None):
    out = out or os.path.join(HERE, 'dist', 'e2a-iq-certificates.html')
    data, fonts, logo = build_data()
    src = os.path.join(HERE, 'src')
    html = open(os.path.join(src, 'index.html'), encoding='utf-8').read()
    court = open(os.path.join(REPO, 'interactive', 'learnlab-player', 'src', 'court.js')).read()
    rep = {'/*__DATA__*/null': json.dumps(data, separators=(',', ':')).replace('</', '<\\/'),
           '/*__COURT__*/': court, '/*__APP__*/': open(os.path.join(src, 'app.js')).read(),
           '__ANTON__': fonts['anton'], '__INTER__': fonts['inter'], '__LOGO__': logo}
    for k, v in rep.items():
        assert k in html, k
        html = html.replace(k, v.replace('</script', '<\\/script'))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w', encoding='utf-8').write(html)
    by = {lv: sum(p['level'] == lv for p in data['pool']) for lv in CF.PASS_RULES}
    print(out, len(html) // 1024, 'KB, pool', by)
    return out


if __name__ == '__main__':
    build(sys.argv[1] if len(sys.argv) > 1 else None)
