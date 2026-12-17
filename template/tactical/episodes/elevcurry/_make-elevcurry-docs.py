#!/usr/bin/env python3
"""E2A Originals EP01: writes the editable maps (music event map, music automation, real-to-3D event map), the white-subtitle SRT
and the final script from the audio spec, the music analysis and the reel props. Nothing here is a listening review.

  python3 tactical/episodes/elevcurry/_make-elevcurry-docs.py --props P.json --analysis analysis.json --meta meta.json --out DIR
"""
import argparse, json, os

D = os.path.dirname(os.path.abspath(__file__))
SPEC = json.load(open(os.path.join(D, 'E2A_Elevator_Audio_Spec.json')))
OFF = SPEC['music']['edit_offset']
r3 = lambda x: round(x, 3)


def srt_time(t):
    ms = int(round(t * 1000))
    return '%02d:%02d:%02d,%03d' % (ms // 3600000, ms // 60000 % 60, ms // 1000 % 60, ms % 1000)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--props', required=True); ap.add_argument('--analysis', required=True); ap.add_argument('--meta', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    ep = json.load(open(a.props))['episode']
    an = json.load(open(a.analysis))
    meta = json.load(open(a.meta))

    # ---------------------------------------------------------------- music automation (editable)
    auto = []
    for p in SPEC['automation']:
        auto.append({'timestamp': r3(p['t']), 'sourceTimestamp': r3(p['t'] + OFF), 'gainDb': p['gainDb'], 'interpolation': 'cosine',
                     'event': p['event'], 'reason': p['reason'], 'voicePriority': p['voicePriority'], 'duckingEnabled': p['duckingEnabled']})
    json.dump({'tool': 'E2A Cinematic Music Director v1 (tools/cinematic/music_director.py)',
               'timeBase': 'timestamp = EDIT_TIMELINE_TIME (reel seconds); sourceTimestamp = SOURCE_AUDIO_TIME = timestamp + %.3f' % OFF,
               'gainDb': 'manual music gain relative to the reference level (refGainDb %.1f); soft voice ducking is applied ON TOP (mix preset)' % SPEC['music']['refGainDb'],
               'chosenMix': 'B', 'mixPresets': SPEC['mixes'], 'ducking': SPEC['duck'], 'dynamicEq': SPEC['eq'], 'points': auto},
              open(os.path.join(a.out, 'E2A_Elevator_Music_Automation.json'), 'w'), indent=1)

    # ---------------------------------------------------------------- music event map
    shots = {s['id']: s['at'] for s in ep['shots']}
    ev = [{'editTime': 0.0, 'sourceTime': r3(OFF), 'event': 'MUSIC_START (leading digital silence removed)', 'use': 'first frame = first sound'}]
    for p in SPEC['automation']:
        if p['event'] and not p['event'].startswith(('HOOK_VOICE', 'STORY_VOICE', 'EXPLAIN', 'VOICE')):
            ev.append({'editTime': r3(p['t']), 'sourceTime': r3(p['t'] + OFF), 'event': p['event'], 'use': p['reason']})
    for s in an['sections']:
        if s['novelty'] > 0.3:
            ev.append({'editTime': s['edit'], 'sourceTime': s['src'], 'event': 'SECTION_CHANGE (novelty %.2f)' % s['novelty'],
                       'use': 'cut placed here' if any(abs(s['edit'] - t) < 0.06 for t in shots.values()) else 'candidate'})
    for x in sorted(an['accents'], key=lambda x: -x['strength'])[:12]:
        ev.append({'editTime': x['edit'], 'sourceTime': x['src'], 'event': 'ACCENT (strength %.2f%s)' % (x['strength'], ', on beat' if x['on_beat'] else ''),
                   'use': 'MADE SHOT (swish)' if abs(x['edit'] - 54.04) < 0.05 else 'candidate'})
    ev.sort(key=lambda e: e['editTime'])
    json.dump({'tool': 'E2A Music Event Mapper v1 (tools/cinematic/music_event_mapper.py): numpy signal analysis, candidates not a listening review',
               'file': 'E2A_Elevator_Audio_Reference.wav (owner upload audio_curry (5).wav), sha256 ' + SPEC['music']['sha256'],
               'sourceDuration': an['duration'], 'musicStartSrc': an['music_start_src'], 'musicEndSrc': an['music_end_src'], 'editOffset': OFF,
               'tempo': an['tempo'], 'barPhase': an['bar_phase'],
               'musicEdits': 'none except the leading silence trim and a 0.3 s fade at 63.9 s (the track decays to silence at edit 63.58)',
               'events': ev, 'shotCuts': shots},
              open(os.path.join(a.out, 'E2A_Elevator_Music_Event_Map.json'), 'w'), indent=1)

    # ---------------------------------------------------------------- real-to-3D event map
    P = ep['plays']['E']['marks']
    names = {'cut': 'Curry plants and bursts', 'gapIn': 'Curry enters the gap', 'through': 'Curry through the doors', 'close0': 'doors start closing',
             'shut': 'doors shut', 'x2stop': 'defender stopped by the doors', 'pass': 'pass released', 'catch': 'catch (shooting window)',
             'release': 'shot release', 'make': 'made three'}
    rows = []
    for s in ep['shots']:
        if s['id'] not in ('v1', 'vs', 'v2', 'vf', 'vx'):
            continue
        rm = s['remap']
        for k, nm in names.items():
            pt = P[k]
            for (x0, p0), (x1, p1) in zip(rm, rm[1:]):
                if p1 > p0 and p0 <= pt <= p1:
                    rows.append({'event': nm, 'playTime3D': pt, 'editTime': r3(s['at'] + x0 + (x1 - x0) * (pt - p0) / (p1 - p0)), 'shot': s['id'],
                                 'realClipTime': None})
                    break
    json.dump({'status': 'REAL CLIP NOT YET OBTAINED: the slots run the 3D broadcast stand-in. Fill realClipTime with the licensed clip timecodes, '
                         'then _compose-elevcurry.sh retimes the clip so each real event lands on its editTime.',
               'slots': meta['realSlots'], 'events': rows},
              open(os.path.join(a.out, 'E2A_Elevator_Real_to_3D_Event_Map.json'), 'w'), indent=1)

    # ---------------------------------------------------------------- SRT (same phrase groups as the burned-in white subtitles)
    w, i, out, n = ep['words'], 0, [], 1
    for g in ep['subtitleGroups']:
        seg = w[i:i + g]; i += g
        out.append('%d\n%s --> %s\n%s\n' % (n, srt_time(seg[0]['start']), srt_time(seg[-1]['end'] + 0.25), ' '.join(x['text'] for x in seg)))
        n += 1
    open(os.path.join(a.out, 'E2A_Warriors_Elevator_Screen_Cinematic_V1_9x16.srt'), 'w').write('\n'.join(out))

    # ---------------------------------------------------------------- final script (as spoken, real STT words)
    lines = ['# E2A Originals EP01 - The Warriors\' Elevator Screen: final script', '',
             'Narrator Nathaniel (ElevenLabs 9rR45HW0vcBmpCbkc4m9, eleven_v4), ONE take, spoken words verified with a real Scribe STT (118/118).',
             'Edit times = reel seconds (voice placed in 13 chunks at natural pauses; the music is never cut).', '']
    i = 0
    for g in ep['subtitleGroups']:
        seg = w[i:i + g]; i += g
        lines.append('- `%6.2f`  %s' % (seg[0]['start'], ' '.join(x['text'] for x in seg)))
    lines += ['', 'No spoken CTA. Visual CTA at 61.4 s: FOLLOW FOR MORE EUROPEAN BASKETBALL.']
    open(os.path.join(a.out, 'E2A_Elevator_Final_Script.md'), 'w').write('\n'.join(lines) + '\n')
    print('ok', a.out)


if __name__ == '__main__':
    main()
