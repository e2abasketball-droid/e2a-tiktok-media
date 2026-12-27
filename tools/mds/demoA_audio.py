#!/usr/bin/env python3
"""MDS DEMO A — audio build: E2A-owned music bed + E2A SFX library events + -14 LUFS master.

  python3 -I tools/mds/demoA_audio.py [--work /tmp/demoA_audio]

1. Music: music/e2a_music.py, track drive_a (style 'drive', seed 89, key 5, 126 bpm), --no-sfx semantics (no squeak /
   swish / crowd one-shots). The drive kit only places kick, clap, snare, hats, synth fx; Kit.bounce is never placed.
   No narration: a two-word placeholder timing only defines where the groove starts/stops (vend -> final hit on the end card).
2. SFX: tools/audio/e2a_sound_events.py render (separate stems), times derived from template/src/mds/demos/A/timeline.json.
3. Mix: e2a_sound_events.py mix (music +12 dB because the bed is calibrated for a voice that is absent; amix, one fixed gain to -14 LUFS, limiter -4.0 dB: AAC adds ~1.5 dB of overshoot on this dense bed), then AAC m4a for <Audio>. Mix target -13.7 before the limiter so the AAC master measures about -14.5 LUFS.
"""
import argparse
import json
import os
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
TL = os.path.join(ROOT, 'template/src/mds/demos/A/timeline.json')
OUT = os.path.join(ROOT, 'template/public/mds/demos/A/showreel_mix.m4a')
TRACK = 'drive_a'


def starts(tl):
    s = [0]
    for i in range(1, len(tl['scenes'])):
        s.append(s[-1] + tl['scenes'][i - 1]['dur'] - ((tl['links'][i - 1] or {}).get('dur', 0)))
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--work', default='/tmp/demoA_audio')
    a = ap.parse_args()
    os.makedirs(a.work, exist_ok=True)
    tl = json.load(open(TL))
    fps = tl['fps']
    st = starts(tl)
    idx = {s['id']: i for i, s in enumerate(tl['scenes'])}
    total_f = st[-1] + tl['scenes'][-1]['dur']
    dur = total_f / fps
    sec = lambda f: round(f / fps, 4)
    tin = lambda sid: st[idx[sid]] + (tl['links'][idx[sid] - 1] or {}).get('dur', 0)  # frame the scene is fully in
    tr_mid = lambda sid: st[idx[sid]] + (tl['links'][idx[sid] - 1] or {}).get('dur', 0) // 2  # middle of the incoming transition

    # ---- 1. music
    sys.path.insert(0, os.path.join(ROOT, 'music'))
    import e2a_music as M  # noqa: E402
    M.NO_SFX = True
    end_card = sec(tin('outro'))
    words = [{'text': 'go.', 'start': 0.0, 'end': 0.2}, {'text': 'end.', 'start': end_card - 0.32, 'end': end_card - 0.12}]
    music = os.path.join(a.work, 'music.mp3')
    os.environ['E2A_MIX_OVERRIDE'] = json.dumps({'silenceBeforePayoff': 0.6})
    info = M.make(words, 'tactical', music, duration=dur, track=TRACK, history=None, no_duck=True,
                  drop_at=sec(tin('data-score')), payoff_at=sec(tin('3d-ball')))
    print('music', json.dumps(info))

    # ---- 2. SFX events (silent placeholder voice: the event engine needs a voice file; there is no narration)
    silent = os.path.join(a.work, 'silence.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', f'anullsrc=r=48000:cl=stereo', '-t', f'{dur:.4f}', '-c:a', 'pcm_s16le', silent], check=True)
    wpath = os.path.join(a.work, 'words.json')
    json.dump([], open(wpath, 'w'))
    ev = lambda i, t, sound, visual, typ='GRAPHIC_MOVE', **k: {'id': i, 't': t, 'type': typ, 'sound': sound, 'visual': visual, 'priority': 2, **k}
    events = [
        ev('hook', 0.0, 'impact_hook_sub_b', 'logo hit + title', 'HOOK_IMPACT', priority=1),
        ev('type-wipe', sec(tr_mid('tr-court')), 'whoosh_quick_a', 'tr.type-wipe MOTION crosses'),
        ev('texture-wipe', sec(tr_mid('tr-hardwood')), 'transition_soft_swell', 'tr.texture-wipe hardwood'),
        ev('whip-pan', sec(tr_mid('tr-editorial')), 'whoosh_quick_b', 'tr.whip-pan'),
        ev('scoreboard-flip', sec(tin('data-score')), 'click_double_select', 'tr.scoreboard-flip lands on the scoreboard'),
        ev('map-to-place', sec(tr_mid('map-location')), 'whoosh_deep_a', 'tr.map-to-place zoom to Barcelona', 'TACTICAL_TRANSITION'),
        ev('light-reveal', sec(st[idx['photo-parallax']]), 'reveal_air', 'tr.light-reveal opens the photo', 'SPACE_REVEAL'),
        ev('real-to-3d', sec(tin('3d-ball')), 'riser_short_1s', 'tr.real-to-3d resolves on the 3D ball', 'PASS_REVEAL', anchor='end'),
        ev('court-lines', sec(tr_mid('tactics')), 'whoosh_quick_air', 'tr.court-lines draws the court'),
        ev('passing-lane', sec(st[idx['tactics']] + 104), 'click_tag_on', 'PassingLane overlay appears', 'THREAT_TAG'),
        ev('end-card', sec(tin('outro')), 'impact_reveal_tail', 'tr.logo-reveal -> MORE THAN A GAME end card', 'FINAL_REVEAL', priority=1),
    ]
    cfg = {'version': 'demoA-showreel-v1', 'fps': fps, 'voice': silent, 'words': wpath, 'duration': dur,
           'density': {'max_events': 11, 'max_impacts': 2}, 'events': events}
    epath = os.path.join(a.work, 'events.json')
    json.dump(cfg, open(epath, 'w'), indent=1)
    ev_tool = os.path.join(ROOT, 'tools/audio/e2a_sound_events.py')
    subprocess.run([sys.executable, '-I', ev_tool, 'render', epath, '--out', os.path.join(a.work, 'sfx')], check=True)

    # ---- 3. mix -> -14 LUFS, TP <= -1 dBTP, AAC
    mixwav = os.path.join(a.work, 'mix.wav')
    subprocess.run([sys.executable, '-I', ev_tool, 'mix', '--voice', silent, '--music', music, '--sfx', os.path.join(a.work, 'sfx', 'sfx_sum.wav'),
                    '--out', mixwav, '--lufs', '-13.7', '--limit', '-4.0', '--music-db', '12'], check=True)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mixwav, '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', OUT], check=True)
    print('OUT', OUT, os.path.getsize(OUT))


if __name__ == '__main__':
    main()
