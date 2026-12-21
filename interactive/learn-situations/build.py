#!/usr/bin/env python3
"""E2A Learn V005 - Basketball IQ Interactive: build the offline single-file player + the exam-item export.

    python3 interactive/learn-situations/build.py            # -> dist/e2a-learn-situations.html + exam_items.json
Reads situations.json (contract 4) and the branch plays (template/tactical/plays/learn-sit-*.json), samples every play
with the engine's own sample() (tools/learn_situations/dump_frames.mts, 20 fps) and inlines data + logo in one HTML.
Refuses to build if tools/learn_situations/sit_validate.py fails (run it first; --skip-validate for UI work only)."""
import base64
import io
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
PLAYS = os.path.join(REPO, 'template', 'tactical', 'plays')
LOGO_CANDIDATES = [os.path.join(REPO, 'template', 'public', 'brand', 'e2a-logo-2026.png'),
                   '/home/user/e2a-tiktok-media/template/public/brand/e2a-logo-2026.png']
LEVELS = {'L1': 'Foundation', 'L2': 'Intermediate', 'L3': 'Advanced'}
FPS = 20


def logo_data():
    for f in LOGO_CANDIDATES:
        if os.path.exists(f):
            try:
                from PIL import Image
                im = Image.open(f)
                im.thumbnail((160, 160))
                buf = io.BytesIO()
                im.save(buf, 'PNG', optimize=True)
                return 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()
            except ImportError:
                return 'data:image/png;base64,' + base64.b64encode(open(f, 'rb').read()).decode()
    return ''


def exam_items(doc):
    """contract 3 (e2a.learn.qbank/v1) question items, type 'animation', media {kind: situation, ref: id}"""
    out = []
    for s in doc['situations']:
        diff = {'L1': 2, 'L2': 3, 'L3': 4}[s['level']]
        out.append({
            'id': f'SIT-{s["id"]}', 'level': s['level'], 'concepts': s['concepts'], 'competency': None,
            'difficulty': diff, 'lessons': sorted({l['lesson'] for l in s['lessons']}), 'type': 'animation',
            'stem': s['prompt'], 'context': f'{s["title"]} (you are {s["role"]}). The play stops at {s["pause_t"]} s.',
            'media': {'kind': 'situation', 'ref': s['id'], 'player': 'interactive/learn-situations/dist/e2a-learn-situations.html',
                      'play': s['play'], 'pause_t': s['pause_t']},
            'options': [{'id': c['id'], 'text': c['label'], 'correct': c['quality'] == 'best', 'quality': c['quality'],
                         'why': c['why'], 'outcome_play': c['outcome_play']} for c in s['choices']],
            'explanation': next(c['why'] for c in s['choices'] if c['quality'] == 'best'),
            'source': '; '.join(f'{l["lesson"]} @ {int(l["t"] // 60)}:{int(l["t"] % 60):02d} "{l["quote"]}"' for l in s['lessons'][:3]),
            'review': 'COACH_REVIEW',
            'scoring': {'best': 1.0, 'good': 0.6, 'poor': 0.0, 'note': '"good" options earn partial credit; exams that need a single key use correct=true (the best option)'}})
    return {'schema': 'e2a.learn.qbank/v1', 'generated_by': 'interactive/learn-situations/build.py', 'status': 'COACH_REVIEW',
            'questions': out}


def main(argv):
    doc = json.load(open(os.path.join(HERE, 'situations.json')))
    if '--skip-validate' not in argv:
        r = subprocess.run([sys.executable, os.path.join(REPO, 'tools', 'learn_situations', 'sit_validate.py')], capture_output=True, text=True)
        print(r.stdout.strip().splitlines()[-1])
        if r.returncode:
            print(r.stdout)
            sys.exit('validator FAIL: build refused')
    ids = sorted({s['play'] for s in doc['situations']} | {c['outcome_play'] for s in doc['situations'] for c in s['choices']})
    tmp = '/tmp/learn_sit_frames.json'
    subprocess.run(['node', '--experimental-strip-types', os.path.join(REPO, 'tools', 'learn_situations', 'dump_frames.mts'), tmp, str(FPS),
                    *[os.path.join(PLAYS, i + '.json') for i in ids]], check=True, capture_output=True)
    frames = json.load(open(tmp))
    for s in doc['situations']:
        s['level_name'] = LEVELS[s['level']]
    data = {'situations': doc['situations'], 'frames': frames, 'note': doc.get('note'), 'version': doc.get('version')}
    html = open(os.path.join(HERE, 'src', 'index.html')).read()
    html = html.replace('__LOGO__', logo_data()).replace('__DATA__', json.dumps(data, separators=(',', ':')))
    os.makedirs(os.path.join(HERE, 'dist'), exist_ok=True)
    out = os.path.join(HERE, 'dist', 'e2a-learn-situations.html')
    open(out, 'w').write(html)
    json.dump(exam_items(doc), open(os.path.join(HERE, 'exam_items.json'), 'w'), indent=2, ensure_ascii=False)
    print(f'{out}: {len(html) / 1e6:.2f} MB, {len(doc["situations"])} situations, {len(ids)} plays; exam_items.json: {len(doc["situations"])} items')


if __name__ == '__main__':
    main(sys.argv[1:])
