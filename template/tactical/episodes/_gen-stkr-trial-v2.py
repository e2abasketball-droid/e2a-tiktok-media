#!/usr/bin/env python3
"""Stack PnR Remastered V2 TRIAL (very different version, owner 9 Dec 18:03Z): same take, 0 credits.
Hook B ("Want to punish help defence? Run this pick-and-roll.") with its own pictures replaces hook A, then the V2 body from the
rewind onwards (shifted), 'game' arena instead of cinema, no ceiling discs. The file is then passed through scripts/trial-variant.sh.
  python3 tactical/episodes/_gen-stkr-trial-v2.py --out props.json [--voice stkr/v2/trial-mix.final.wav]"""
import argparse, importlib.util, json, os
H = os.path.dirname(os.path.abspath(__file__))


def load(name, fn):
    s = importlib.util.spec_from_file_location(name, os.path.join(H, fn)); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


V2 = load('stkr_v2', '_gen-stkr-reel-v2.py'); V1 = V2.V1
r3 = lambda x: round(x, 3)
VOICE_CUT = 4.95          # main take: after "you choose." (ends 4.829), before "That's" (5.109)


def build(voice):
    words = json.load(open(V1.WORDS)); hw = json.load(open(os.path.join(H, 'stkr', 'stkr-hookb.words.json')))
    props, meta = V2.build(words, voice)
    ep = props['episode']; shots = ep['shots']; cuts = meta['cuts']
    assert shots[0]['id'] == 'hook' and shots[1]['id'] == 'rw0'
    cam_dec = shots[0]['camera'][0]['rig']; cam_set = shots[2]['camera'][0]['rig']
    hk = V1.hook_alt('B', hw, cam_dec, cam_set, shots)[0][0]
    d_h = hk['remap'][-1][0]
    off = r3(d_h - cuts['rw0'])                 # every V2 shot after the hook moves by this
    for s in shots[1:]:
        s['at'] = r3(s['at'] + off)
    ep['shots'] = [hk] + shots[1:]
    n_hook = sum(V1.GROUPS['hook'])
    body = [dict(w, start=r3(w['start'] + off), end=r3(w['end'] + off)) for w in words[n_hook:]]
    ep['words'] = [dict(w) for w in hw] + body
    ep['subtitleGroups'] = [len(hw)] + ep['subtitleGroups'][len(V1.GROUPS['hook']):]
    ep['subtitleHide'] = [[0.0, r3(cuts['stack'] + off)]] + [[r3(a + off), r3(b + off)] for a, b in ep['subtitleHide'][1:]]
    ep['keywords'] = ep['keywords'][2:]
    ep['id'] += '-trial'; ep['title'] += ' TRIAL'; ep['env'] = 'game'
    for p in ep['plays'].values():
        p['noCeiling'] = True
    dur = r3(meta['duration'] + off)
    return props, {'duration': dur, 'offset': off, 'hook_end': d_h, 'voice_cut': VOICE_CUT, 'voice_at': r3(VOICE_CUT + off),
                   'drop_at': r3(cuts['r1'] + off), 'payoff_at': r3([w['start'] for w in words if w['text'] == 'One'][0] + off)}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); ap.add_argument('--voice', default='stkr/v2/trial-mix.final.wav')
    a = ap.parse_args()
    props, meta = build(a.voice)
    assert meta['voice_at'] >= meta['hook_end'] - 0.2, meta
    json.dump(props, open(a.out, 'w')); print(json.dumps(meta))
