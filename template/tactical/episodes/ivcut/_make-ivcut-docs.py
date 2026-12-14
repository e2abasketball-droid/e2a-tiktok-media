#!/usr/bin/env python3
"""E2A Originals EP02 (The Iverson Cut): writes the editable maps and text deliverables from the audio spec, the music analysis,
the plate map and the cinematic props. Signal analysis only: nothing here is a listening review.

  python3 tactical/episodes/ivcut/_make-ivcut-docs.py --props P.json --analysis A.json --meta plates-meta.json --gain gain_curve_B.json --out DIR
Outputs: E2A_Iverson_Music_Event_Map.json, E2A_Iverson_Music_Automation_Map.json, E2A_Iverson_Cut_Subtitles.srt,
E2A_Iverson_Cut_Final_Script.txt
"""
import argparse, json, os

D = os.path.dirname(os.path.abspath(__file__))
SPEC = json.load(open(os.path.join(D, 'E2A_Iverson_Audio_Spec.json')))
OFF = SPEC['music']['edit_offset']
r3 = lambda x: round(x, 3)

# scene of the edit at a given time (matches _gen-ivcut-cinematic.py + plates-meta)
SCENES = [(0.0, 'HOOK: archive photo / history book / hero reveal (opening A/B/C)'), (6.2, 'TITLE: 3D trail becomes THE IVERSON CUT'),
          (8.45, 'WHO: Finals 2001 photo'), (9.65, 'WHO: MVP 2001 photo + LEAGUE MVP'), (12.2, 'WHO: Philadelphia centre court (Commons)'),
          (15.2, 'WHO: push-in + player isolation (Commons)'), (20.6, '3D s1: before the ball, sell step'), (22.6, '3D c1: two screens, one cut'),
          (25.1, '3D c2: oblique, cut across the top'), (30.4, '3D c3: reception window, THE IVERSON CUT'), (34.8, '3D v1: second hook, even smarter'),
          (37.6, '3D v2: cutter decoys'), (41.45, '3D v3: screener opens up / other cuts'), (46.2, '3D v4: interior finish (graphics off)'),
          (48.4, '3D v5: recap'), (51.1, 'REAL GAME CLIP SLOT (3D stand-in)'), (55.04, 'LEGACY: hero outro, HE LEFT US A PLAY, CTA')]
FUNC = {'MUSIC_START': 'first frame = first sound', 'HOOK': 'hook line over present music', 'TITLE': 'title hit', 'BREATH': 'breathing room after a key line',
        'TACTICAL': 'music down for explanation', 'FINISH': 'payoff, music forward', 'LAST': 'last line, music under voice', 'RESOLUTION': 'music resolves'}


def scene_at(t):
    s = SCENES[0][1]
    for t0, n in SCENES:
        if t >= t0:
            s = n
    return s


def srt_time(t):
    ms = int(round(t * 1000))
    return '%02d:%02d:%02d,%03d' % (ms // 3600000, ms // 60000 % 60, ms // 1000 % 60, ms % 1000)


def main():
    ap = argparse.ArgumentParser()
    for k in ('props', 'analysis', 'meta', 'gain', 'out'):
        ap.add_argument('--' + k, required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    props, an, meta, gain = (json.load(open(x)) for x in (a.props, a.analysis, a.meta, a.gain))
    rate = gain['rate_hz']
    hits = [(x['from'], ' / '.join(x['lines'])) for x in props.get('titles', [])] + [(x['from'], x['text']) for x in props.get('emph', [])]
    hits += [(x['draw'][0], 'cut trajectory starts drawing') for x in props.get('trails', [])]
    for sg in props['segs']:
        if sg['type'] == 'hero':
            hits += [(v, 'hero ' + k) for k, v in sg['at'].items()]
    lvl = lambda t: gain['gain_db'][max(0, min(len(gain['gain_db']) - 1, int(round(t * rate))))]
    cuts = sorted({round(s['from'], 2) for s in props['segs']} | {round(m['edit'][0], 2) for m in meta['map']})   # + camera cuts inside the 3D plate

    # ---------------------------------------------------------------- automation map (editable; mix B chosen)
    pts = [{'reelTime': r3(p['t']), 'originalTime': r3(p['t'] + OFF), 'manualGainDb': p['gainDb'], 'interpolation': 'cosine', 'event': p['event'],
            'reason': p['reason'], 'voicePriority': p['voicePriority'], 'duckingEnabled': p['duckingEnabled'], 'scene': scene_at(p['t'])} for p in SPEC['automation']]
    json.dump({'tool': 'E2A Cinematic Music Director v1 (tools/cinematic/music_director.py)',
               'timeBase': 'reelTime = edit seconds; originalTime = seconds in the owner WAV = reelTime + %.2f' % OFF,
               'gain': 'manualGainDb relative to refGainDb %.1f; soft ducking under the voice is added on top (mix preset)' % SPEC['music']['refGainDb'],
               'chosenMix': 'B', 'mixPresets': SPEC['mixes'], 'ducking': SPEC['duck'], 'dynamicEq': SPEC['eq'], 'master': SPEC['master'],
               'musicEdits': 'leading 2.42 s of the WAV skipped (silence/intro tail), %.1f s fade at the end (the track stops abruptly); no stretch, no loop, no other song' % SPEC['music']['fadeOut'],
               'points': pts, 'effectiveGainCurve': {'file': 'gain_curve_B.json in the editable project', 'rateHz': rate}},
              open(os.path.join(a.out, 'E2A_Iverson_Music_Automation_Map.json'), 'w'), indent=1)

    # ---------------------------------------------------------------- music event map (owner columns)
    ev = []
    def add(t, typ, inten, func, conf):
        ev.append({'originalTimestamp': r3(t + OFF), 'reelTimestamp': r3(t), 'type': typ, 'intensity': inten, 'editorialFunction': func,
                   'scene': scene_at(t), 'musicLevelDb': lvl(t), 'confidence': conf})
    add(0.0, 'MUSIC_START', 'medium', 'first image + first sound together', 'high')
    for x in sorted(an['accents'], key=lambda x: -x['strength'])[:15]:
        if x['edit'] < 0 or x['edit'] > props['duration']:
            continue
        near = [c for c in cuts if abs(c - x['edit']) < 0.08]
        hit = [h for h in hits if abs(h[0] - x['edit']) < 0.1]
        f = 'cut on accent (%.2f)' % near[0] if near else ('typography hit: %s' % hit[0][1] if hit else 'accent left to the music (voice carries the moment)')
        if abs(x['edit'] - 47.32) < 0.08:
            f = 'PAYOFF: ball in the basket on the accent (3D finish)'
        add(x['edit'], 'ACCENT' + (' on beat' if x['on_beat'] else ''), 'high' if x['strength'] > 1.6 else 'medium', f, 'medium')
    for s in an['sections']:
        if 0 <= s['edit'] <= props['duration']:
            near = [c for c in cuts if abs(c - s['edit']) < 0.3]
            add(s['edit'], 'SECTION_CHANGE (novelty %.2f)' % s['novelty'], 'high' if s['novelty'] > 0.5 else 'medium',
                'scene change at %.2f' % near[0] if near else 'section inside a scene', 'medium' if s['novelty'] > 0.4 else 'low')
    for p in SPEC['automation']:
        key = next((k for k in FUNC if k in p['event']), None)
        if key and key not in ('MUSIC_START',):
            add(p['t'], 'AUTOMATION ' + p['event'], 'n/a', p['reason'], 'high (authored)')
    ev.sort(key=lambda e: e['reelTimestamp'])
    json.dump({'tool': 'E2A Music Event Mapper v1 (tools/cinematic/music_event_mapper.py): numpy signal analysis. Candidates, NOT a listening review.',
               'file': 'E2A_Iverson_Cut_Music.wav (owner upload), 66.408 s, 44.1 kHz stereo 16-bit, sha256 ' + SPEC['music']['sha256'],
               'editOffset': OFF, 'tempo': an['tempo'], 'barPhase': an.get('bar_phase'),
               'notes': ['tempo ~70 BPM with low beat confidence (ibi std 0.12 s): cuts are placed on detected accents/sections, not on a bar grid',
                         'quietest stretch reel 35.6-40.6 s used for the second hook and the decoy explanation; recovery from 41.6 s',
                         'strongest accent reel 55.04 s = cut to the hero outro (legacy); music lifts at 57.05 and resolves after the last line'],
               'events': ev, 'cuts': cuts},
              open(os.path.join(a.out, 'E2A_Iverson_Music_Event_Map.json'), 'w'), indent=1)

    # ---------------------------------------------------------------- SRT (all phrase groups, including those shown as typography)
    import importlib.util
    spec = importlib.util.spec_from_file_location('cine', os.path.join(D, '_gen-ivcut-cinematic.py'))
    cine = importlib.util.module_from_spec(spec); spec.loader.exec_module(cine)
    allsubs = cine.subs([])
    with open(os.path.join(a.out, 'E2A_Iverson_Cut_Subtitles.srt'), 'w') as f:
        for i, s in enumerate(allsubs, 1):
            f.write('%d\n%s --> %s\n%s\n\n' % (i, srt_time(max(0, s['from'])), srt_time(s['to']), s['text']))

    # ---------------------------------------------------------------- final script with real timings
    with open(os.path.join(a.out, 'E2A_Iverson_Cut_Final_Script.txt'), 'w') as f:
        f.write('E2A ORIGINALS EP02 - THE IVERSON CUT - FINAL SCRIPT (owner text, unchanged; one Nathaniel take)\n')
        f.write('Times = reel seconds of each phrase in the master (take time + chunk offset).\n\n')
        for s in allsubs:
            f.write('%6.2f - %6.2f  %s\n' % (s['from'] + 0.06, s['to'], s['text']))
    print('docs ->', a.out)


if __name__ == '__main__':
    main()
