#!/usr/bin/env python3
"""Iverson Cut V2: write E2A_Iverson_V2_Music_Event_Map.json + E2A_Iverson_V2_Music_Automation.json from
the music analysis (tools/cinematic/music_event_mapper.py output), the V2 audio spec and the music-director report.

  python3 tactical/episodes/ivcut/_make-ivcut-v2-audio-docs.py ANALYSIS.json MIXDIR OUTDIR
SOURCE_AUDIO_TIME = EDIT_TIMELINE_TIME + edit_offset (2.38 s of leading silence removed, nothing else cut or stretched).
Accents are onset-strength candidates, NOT beats: the beat grid confidence is low (bar phase 0.04) and is reported as such.
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
an, mixdir, out = sys.argv[1], sys.argv[2], sys.argv[3]
A = json.load(open(an))
S = json.load(open(os.path.join(HERE, 'E2A_Iverson_V2_Audio_Spec.json')))
R = json.load(open(os.path.join(mixdir, 'report.json')))
off = S['music']['edit_offset']
r3 = lambda x: round(x, 3)

# what the edit does on each music section / accent (V2 timeline, _gen-ivcut-cinematic-v2.py)
SCENES = [(0, 'HOOK'), (6.0, 'TITLE (3D overhead)'), (8.45, 'MVP'), (12.2, 'PHILADELPHIA'), (20.6, 'THE CLASSIC (3D)'), (32.0, 'REAL GAME PROOF (NBA)'),
          (34.75, 'SECOND HOOK (freeze)'), (35.6, 'THE VARIATION (3D)'), (51.1, 'REAL GAME 2 (EuroLeague)'), (55.04, 'LEGACY CLOSE'), (60.3, 'RESOLUTION (3D + CTA)')]
EDIT_USE = {1.753: 'cut to the archive book page (opening A)', 3.46: 'hero reveal + flash', 5.201: 'hook trajectory draws',
            13.79: 'cut to the #3 detail (music-only)', 41.31: 'focus moves to the screener who opens up', 55.04: 'cut EuroLeague -> legacy close (MVP face) + flash',
            33.565: 'real-game freeze telestration on screen', 30.99: 'THE IVERSON CUT title', 47.32: 'layup, graphics reduced, music forward',
            46.48: 'finish, music-only', 61.07: 'CTA appears', 20.68: 'cut into the 3D (trail match)', 19.82: 'isolation + trail'}


def scene(t):
    s = SCENES[0][1]
    for a, n in SCENES:
        if t >= a:
            s = n
    return s


ev = {'file': 'E2A_Iverson_Cut_Music.wav (owner music, unchanged)', 'sha256': S['music']['sha256'], 'duration_source_s': A['duration'],
      'edit_offset_s': off, 'time_rule': 'SOURCE_AUDIO_TIME = EDIT_TIMELINE_TIME + edit_offset',
      'analysis_tool': A['tool'],
      'tempo': {'estimate_bpm': A['tempo']['bpm'], 'beat_grid_confidence': A['bar_phase']['confidence'],
                'note': 'LOW confidence: no edit decision relies on a beat grid; cuts use sections, accents and the voice pauses'},
      'sections': [{'SOURCE_AUDIO_TIME': s['src'], 'EDIT_TIMELINE_TIME': s['edit'], 'novelty': s['novelty'], 'scene': scene(s['edit'])} for s in A['sections']],
      'accents_top': [{'SOURCE_AUDIO_TIME': a['src'], 'EDIT_TIMELINE_TIME': a['edit'], 'strength': a['strength'], 'scene': scene(a['edit']),
                       'edit_use': next((v for k, v in EDIT_USE.items() if abs(k - a['edit']) < 0.03), '')}
                      for a in sorted(A['accents'], key=lambda x: -x['strength'])[:18]],
      'music_only_windows_edit': [[0.0, 0.25], [3.27, 3.52], [7.03, 8.28], [11.19, 12.14], [14.23, 15.13], [29.73, 30.28], [32.05, 34.65],
                                  [37.07, 37.67], [46.21, 48.21], [53.58, 54.58], [56.92, 58.32], [59.95, 64.0]],
      'end': 'track ends naturally at source 66.4 s = edit 64.0 s, 1.6 s fade on the natural tail (no loop, no stretch)',
      'disclaimer': 'Signal analysis only. Not a listening review.'}

INTERP = 'cosine (smooth, no step > 0.1 dB/ms)'
rows = []
for a in S['automation']:
    rows.append({'timestamp': a['t'], 'source_timestamp': r3(a['t'] + off), 'gainDb': a['gainDb'], 'interpolation': INTERP,
                 'scene': a.get('scene', scene(a['t'])), 'narrative_event': a['reason'], 'music_event': a['event'],
                 'voice_priority': a.get('voicePriority', 'none'), 'ducking_enabled': a.get('duckingEnabled', a.get('voicePriority') == 'high'),
                 'reason': a['reason']})
auto = {'spec': 'tactical/episodes/ivcut/E2A_Iverson_V2_Audio_Spec.json (editable; re-run tools/cinematic/music_director.py)',
        'system': 'HYBRID: manual automation first (this table), then soft voice ducking on top',
        'ducking': S['duck'], 'dynamic_eq_under_voice': S['eq'],
        'gain_reference': '0 dB = music reference level (payoff moments). Values are the manual automation; ducking adds 2-4 dB only while the voice speaks.',
        'mixes': S['mixes'], 'master': S['master'], 'points': rows,
        'measured': [{k: m[k] for k in ('mix', 'integrated_lufs', 'true_peak_dbtp', 'lra', 'music_gain_range_db')} for m in R]}
os.makedirs(out, exist_ok=True)
json.dump(ev, open(os.path.join(out, 'E2A_Iverson_V2_Music_Event_Map.json'), 'w'), indent=1, ensure_ascii=False)
json.dump(auto, open(os.path.join(out, 'E2A_Iverson_V2_Music_Automation.json'), 'w'), indent=1, ensure_ascii=False)
print('ok', len(ev['sections']), 'sections', len(ev['accents_top']), 'accents', len(rows), 'points')
