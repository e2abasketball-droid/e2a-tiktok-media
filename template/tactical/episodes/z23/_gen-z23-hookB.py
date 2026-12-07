"""HOOK B TEST preview (4-5 s): 'Think you know the 2-3 zone? Watch all five defenders.' over the fast skip reversals of the
main play (same master camera, structure + active ring). Same Nathaniel take (line 9), zero credits. Not part of the master.
  python3 tactical/episodes/z23/_gen-z23-hookB.py --out /tmp/z23/props-hookB.json [--voice z23/hookB.mix.wav]
"""
import argparse, importlib.util, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('z23reel', os.path.join(HERE, '..', '_gen-z23-reel.py'))
R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)

ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); ap.add_argument('--voice', default='z23/hookB.mix.wav')
a = ap.parse_args()
words = json.load(open(os.path.join(HERE, 'z23.hookB.words.json')))
d = R.r3(words[-1]['end'] + 0.45)
MC = {'type': 'orbit', **R.master_cam(None)}
ev = R.EV[6]                       # O3 -> O2 skip: start of the fast reversals
p0 = ev['release'] - 0.25
rm = [[0, p0], [d, p0 + d * 1.05]]
t_watch = [w['start'] for w in words if w['text'].lower().startswith('watch')][0]
shot = {'id': 'hookB', 'name': 'HOOK B TEST: think you know the 2-3 zone? fast reversals', 'at': 0.0, 'play': 'main',
        'remap': [[R.r3(x), R.r3(y)] for x, y in rm], 'camera': [R.key(0, MC), R.key(d, MC)],
        'ov3': [R.links(0.0, d), R.aring(0.0, d)] + [R.pdash(e, 0.0, d) for e in R.EV[6:9]],
        'screen': [R.title(['THINK YOU KNOW', 'THE 2-3 ZONE?'], [1], 0.0, t_watch - 0.05, noOut=True),
                   R.lab('WATCH ALL FIVE', t_watch - 0.05, d, 64, 'gold', 1120)], 'sfx': []}
for w in words:
    w['text'] = w['text'].replace('two-three', '2-3')
q = [i for i, w in enumerate(words) if w['text'].endswith('?')][0] + 1
groups = [q // 2, q - q // 2, len(words) - q]
ep = {'id': 'e2a-z23-hookB-test', 'title': 'HOOK B TEST', 'fps': 30, 'voice': a.voice, 'tail': 0.45, 'autoSfx': False, 'pinV2': True,
      'env': 'cinema', 'athleteRenderer': 'v33', 'words': words, 'subtitleGroups': groups, 'subtitleBlock': True, 'subtitleCommas': True,
      'subtitleY': R.SUB_Y, 'subtitleSize': 46, 'keywords': ['know', 'five'], 'gradeBottom': 0.12, 'shots': [shot],
      'plays': {'main': R.PL['main']}}
json.dump({'episode': ep}, open(a.out, 'w'))
print(json.dumps({'duration': d, 'remap': rm}))
