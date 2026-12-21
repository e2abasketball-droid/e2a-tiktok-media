#!/usr/bin/env python3
"""Build the offline single-file E2A Learn Certify app -> interactive/learn-certify/dist/e2a-learn-certify.html

  python3 -I interactive/learn-certify/build.py

Embeds: docs/e2a-learn/assessments/bank.json (+ media SVGs, + 10 Hz clips for animation / error-spot items, + families),
exams.json, lesson titles (registry), Anton/Inter fonts and the 2026 logo (from the main checkout, resampled, never redrawn).
"""
import base64
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'tools'))
from learn_assess import lib, exam, certificate  # noqa: E402

KEEP = ('id', 'level', 'concepts', 'competency', 'difficulty', 'lessons', 'lesson_refs', 'type', 'stem', 'context', 'options',
        'explanation', 'source', 'review', 'family')


def build_data():
    bank = lib.jload(lib.BANK)
    exam.add_families(bank['questions'])
    exams = lib.jload(lib.EXAMS)
    svg, clips = {}, {}
    qs = []
    for q in bank['questions']:
        m = q['media']
        rel = m.get('svg') or (m.get('ref') if m.get('kind') == 'svg' else None)
        if rel:
            svg[q['id']] = open(os.path.join(lib.OUT_DIR, rel), encoding='utf-8').read()
        if q['type'] in ('animation', 'error_spot') and m.get('play'):
            t1 = m['t']
            t0 = max(m.get('t_start', 0.0), t1 - 6.0)
            fr = lib.clip(m['play'], t0, t1, hz=10)
            hide = set(m.get('hide', []))
            for f in fr:
                f['P'] = {k: [round(v[0], 1), round(v[1], 1)] for k, v in f['P'].items() if k not in hide}
                f['B'] = [round(f['B'][0], 1), round(f['B'][1], 1)]
                f.pop('h', None)
                f.pop('t', None)
            clips[q['id']] = fr
        qq = {k: q[k] for k in KEEP if k in q}
        qq['options'] = [{k: o[k] for k in ('id', 'text', 'correct', 'why', 'position') if k in o} for o in q['options']]
        qs.append(qq)
    lessons = {e['id']: e['title'] for e in lib.jload(lib.REGISTRY)}
    logo, _ = certificate.logo_b64(360)
    data = {'bank': {'schema': bank['schema'], 'competencies': bank['competencies'], 'questions': qs}, 'exams': exams, 'svg': svg,
            'clips': clips, 'lessons': lessons, 'logo': logo, 'statements': certificate.STATEMENT,
            'cert_disclaimer': certificate.DISCLAIMER}
    return data


def build(out=None):
    out = out or os.path.join(HERE, 'dist', 'e2a-learn-certify.html')
    data = build_data()
    src = os.path.join(HERE, 'src')
    html = open(os.path.join(src, 'index.html'), encoding='utf-8').read()
    fonts = {k: base64.b64encode(open(os.path.join(lib.MAIN, 'template', 'public', k + '.woff2'), 'rb').read()).decode()
             for k in ('anton', 'inter')}
    rep = {'/*__DATA__*/null': json.dumps(data, separators=(',', ':'), ensure_ascii=False).replace('</', '<\\/'),
           '/*__CORE__*/': open(os.path.join(src, 'core.js'), encoding='utf-8').read(),
           '/*__COURT__*/': open(os.path.join(src, 'court.js'), encoding='utf-8').read(),
           '/*__APP__*/': open(os.path.join(src, 'app.js'), encoding='utf-8').read(),
           '__ANTON__': fonts['anton'], '__INTER__': fonts['inter'], '__LOGO__': data['logo']}
    for k, v in rep.items():
        assert k in html, k
        html = html.replace(k, v.replace('</script', '<\\/script'))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'w', encoding='utf-8') as f:
        f.write(html)
    print('%s: %d KB, %d questions, %d svg, %d clips' % (out, len(html.encode()) // 1024, len(data['bank']['questions']), len(data['svg']), len(data['clips'])))
    return out


if __name__ == '__main__':
    build(sys.argv[1] if len(sys.argv) > 1 else None)
