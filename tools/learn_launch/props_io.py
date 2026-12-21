"""Props + master access for the CURRENT (20 Dec) master versions.

Props source priority: /tmp/learnreg/props_latest/NNN.json (inventory agent, when it exists) -> /tmp/v005launch/props/NNN.json
(extracted by `python3 -m tools.learn_launch.props_io fetch` from the episode's latest-commit branch listed in
/tmp/v005/latest_commit_branch.txt). props_cur (19 Dec) is NOT used: it predates the 20 Dec versions.
"""
import glob
import json
import os
import re
import subprocess
import sys

REPO_MAIN = '/home/user/e2a-tiktok-media'
LEARN = '/mnt/project-files/E2A_LEARN/'
CACHE = '/tmp/v005launch/props'
LATEST = '/tmp/learnreg/props_latest'
BRANCH_MAP = '/tmp/v005/latest_commit_branch.txt'


def ep_dir(n):
    d = glob.glob(os.path.join(LEARN, 'E2AL-%03d_*/' % n))
    return d[0] if d else None


def current_version_dir(n):
    d = ep_dir(n)
    if not d:
        return None
    vs = [v for v in os.listdir(d) if re.fullmatch(r'V\d+', v)]
    if not vs:
        return None
    v = max(vs, key=lambda s: int(s[1:]))
    return os.path.join(d, v)


def master_source(n):
    """ffmpeg input for the current master: a single MP4 or a concat: of its byte-split parts. None if not in the folder."""
    vd = current_version_dir(n)
    if not vd:
        return None, None
    files = sorted(os.listdir(vd))
    mp4 = [f for f in files if f.endswith('.mp4')]
    if mp4:
        return os.path.join(vd, mp4[0]), os.path.basename(vd)
    parts = [f for f in files if re.search(r'\.mp4\.part\d+$', f)]
    if parts:
        parts.sort(key=lambda f: int(re.search(r'part(\d+)$', f).group(1)))
        return 'concat:' + '|'.join(os.path.join(vd, p) for p in parts), os.path.basename(vd)
    return None, os.path.basename(vd)


def load_props(n):
    for p in (os.path.join(LATEST, '%03d.json' % n), os.path.join(CACHE, '%03d.json' % n)):
        if os.path.exists(p):
            d = json.load(open(p))
            return d.get('episode', d), p
    raise FileNotFoundError('no current props for %03d (run fetch)' % n)


def load_learn(n):
    """the master's own 2D overlays (cards, captions, names, diagrams) with from/to in master seconds; [] if unknown"""
    for p in (os.path.join(LATEST, '%03d.json' % n), os.path.join(CACHE, '%03d.json' % n)):
        if os.path.exists(p):
            d = json.load(open(p))
            if isinstance(d.get('learn'), list):
                return d['learn']
    return []


def fetch(nums):
    os.makedirs(CACHE, exist_ok=True)
    bm = dict(l.split()[:2] for l in open(BRANCH_MAP) if l.strip())
    for n in nums:
        b = bm['E2AL-%03d' % n]
        path = 'template/learn/episodes/E2AL-%03d/e2al%03d.props.json' % (n, n)
        out = subprocess.run(['git', '-C', REPO_MAIN, 'show', '%s:%s' % (b, path)], capture_output=True)
        if out.returncode:
            print('MISSING', n, b)
            continue
        open(os.path.join(CACHE, '%03d.json' % n), 'wb').write(out.stdout)
        print('ok', n, b)


def chapters(ep):
    """chapter number -> {start, end, shots}; chapter = numeric prefix of shot ids ('03-pass' -> 3)."""
    ch = {}
    shots = sorted(ep['shots'], key=lambda s: s['at'])
    for i, s in enumerate(shots):
        m = re.match(r'(\d+)', s['id'])
        k = int(m.group(1)) if m else -1
        end = shots[i + 1]['at'] if i + 1 < len(shots) else None
        c = ch.setdefault(k, {'start': s['at'], 'end': end, 'shots': []})
        c['end'] = end
        c['shots'].append(s['id'])
    return ch


def sentences(words):
    out, cur = [], []
    for w in words:
        if w['text'].startswith('[') and w['text'].endswith(']'):
            continue
        cur.append(w)
        if re.search(r'[.?!]["\')]*$', w['text']):
            out.append({'start': cur[0]['start'], 'end': cur[-1]['end'], 'text': ' '.join(x['text'] for x in cur)})
            cur = []
    if cur:
        out.append({'start': cur[0]['start'], 'end': cur[-1]['end'], 'text': ' '.join(x['text'] for x in cur)})
    return out


def dump(n):
    ep, src = load_props(n)
    print('# %s (%s)' % (ep.get('title'), src))
    ch = chapters(ep)
    sents = sentences(ep['words'])
    for k in sorted(ch):
        c = ch[k]
        e = c['end'] or 1e9
        print('\n## ch %d  %.2f-%s  shots=%s' % (k, c['start'], '%.2f' % c['end'] if c['end'] else 'end', ','.join(c['shots'])))
        for s in sents:
            if c['start'] - 0.01 <= s['start'] < e:
                print('  [%.2f-%.2f] %s' % (s['start'], s['end'], s['text']))


if __name__ == '__main__':
    if sys.argv[1] == 'fetch':
        fetch([int(x) for x in sys.argv[2:]])
    elif sys.argv[1] == 'dump':
        dump(int(sys.argv[2]))
