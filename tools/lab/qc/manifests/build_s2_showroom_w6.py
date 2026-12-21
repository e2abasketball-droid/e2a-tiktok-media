"""builds manifests/s2_showroom_w6.json = wave-4 manifest + spans (derived from render props in /tmp/lab scratch) + new wave-5/6 videos (qaspan, run once)"""
import json, sys, copy
sys.path.insert(0, '/home/user/wt/qaspan/tools/lab/qc')
import spans as SP
R = '/home/user/wt/qaspan/tools/lab/qc/manifests/'
S = '/mnt/project-files/E2A_INNOVATION_LAB/SHOWROOM/S2/'
T = '/tmp/lab/'
PL = '/tmp/lab/qaspan/plays/'
M = json.load(open(R + 's2_showroom.json'))
J = lambda f: json.load(open(f))
by = {e['name']: e for e in M}
# Point Guard plays: /tmp/lab/qascore is gone -> same files re-extracted from origin/claude/project-thread-b40wnr
for k, v in by['Point Guard V003']['plays'].items():
    by['Point Guard V003']['plays'][k] = v.replace('/tmp/lab/qascore/plays/', PL)


def f2(name, props, key):
    sp = SP.from_format2(J(props), key)
    sp['source'] += f' ({props.replace(T, "/tmp/lab/")})'
    by[name]['spans'] = sp


f2('P5 formats EURO e2al15-drift', T + 'formatsB/euro/props_master.json', 'E')
f2('P5 formats EURO e2al15-drift v2', T + 'formatsfix/euro/props_master.json', 'E')
f2('P5 formats DETAIL chicago-b-backdoor', T + 'formatsB/detail/props_master.json', 'C')
f2('P5 formats DETAIL chicago-b-backdoor v2', T + 'formatsfix/detail/props_master.json', 'C')
f2('P5 formats MIND horns-rp-a-help', T + 'formatsB/mind/props_master.json', 'H')


def fr(e, props, keymap=None):
    p = J(props)
    km = keymap or {v: k for k, v in e['plays'].items()}
    sp = SP.from_formatreel(p, km)
    sp['source'] += f' ({props})'
    e['spans'] = sp
    return e


fr(by['P5 formats IQ horns'], T + 'formatsA/iq.json')
fr(by['P5 formats IQ horns v2'], T + 'formatsfix/ep/iq.json')
fr(by['P5 formats wrong vs right split two'], T + 'formatsA/wr.json')
fr(by['P5 formats wrong vs right split two v2'], T + 'formatsfix/ep/wr.json')
fr(by['P5 formats THREE outcomes PnR'], T + 'formatsA/three.json')
fr(by['P5 formats THREE outcomes PnR v2'], T + 'formatsfix/ep/three.json')
fr(by['E pipeline P10 three v003'], T + 'pipeline10/three.json')
by['E pipeline P10 three v003']['spans']['source'] += ' [ASSUME pipeline10/three.json is the v003 edit: same 23.2 s FormatReel]'

# (a) designed / typed spans after an eye check of frames (agent, HUMAN confirms)
mg = by['B2 mg2 MG2Gallery']
# item timeline of template/src/lab/mg2/gallery2.tsx: 2.6 s per item, GhostCompare + CorrectWrong 4.2 s
mg['spans'] = {'source': 'MG2_ITEMS timeline in template/src/lab/mg2/gallery2.tsx (item starts computed), designed effects by name',
               'kind_spans': [{'t0': 0.0, 't1': 83.8, 'kind': 'silent_2d_prototype', 'label': '2D board gallery'}],
               'designed': [{'t0': 57.8, 't1': 60.4, 'checks': ['LOCAL_BLINK'], 'why': 'ChevronWipe transition demo (item 22): the chevrons sweep the marker area by design'},
                            {'t0': 63.0, 't1': 65.6, 'checks': ['BLACK_FRAMES', 'RT_BLACK'], 'why': 'LetterboxSlit transition demo (item 25): the slit closes to black by design'}]}
mg['review'] = ('agent eye check (wave 6): 64.1 s black = LetterboxSlit closing (declared designed); 59.3-60.3 s blink = ChevronWipe '
                '(declared designed); 81.2 s = ONE navy frame at the start of item 31 TwoReadsIntro (FreezeWrap -> TwoReadsIntro cut): NOT '
                'declared, looks like a real 1-frame hole between items, HUMAN confirm')
va = by['F studio3 club identity Vantryx']
va['spans'] = {'source': 'agent eye check of frames at 1.0-1.3 s and 3.6-4.2 s (wave 6)',
               'kind_spans': [{'t0': 0.0, 't1': 1.08, 'kind': 'card', 'label': 'VANTRYX brand card (dark)'},
                              {'t0': 3.7, 't1': 99.0, 'kind': 'card', 'label': 'lime-slash stinger + MOVE FIRST end card (dark)'}],
               'designed': [{'t0': 1.05, 't1': 1.25, 'checks': ['BLACK_FRAMES', 'RT_BLACK', 'FLOOR_BAD_FRAMES'], 'why': 'lime-slash stinger wipes in over black between the brand card and the court'},
                            {'t0': 3.7, 't1': 4.2, 'checks': ['BLACK_FRAMES', 'RT_BLACK', 'FLOOR_BAD_FRAMES'], 'why': 'lime-slash stinger over black before the end card'}]}
va['review'] = ('agent eye check (wave 6): 1.15 s and 3.77-4.05 s are black frames with a lime slash = stinger wipes of the client identity '
                '(declared designed). The court part 1.3-3.6 s keeps the floor gate: dark client floor, HUMAN decides if that floor is too dark')

# new videos since wave 4
new = []
e = {'name': 'A ownerfix P10 three v001 (owner sentence)', 'group': 'session2', 'kind': 'silent_2d_prototype',
     'mp4': S + 'A_ownerfix/01_owner_sentence_three_CANDIDATE/E2A_P10_three_v001.mp4',
     'plays': {'D': PL + 'lab-board-p10-the-player-3-has-the-ball-up-drop.json', 'S': PL + 'lab-board-p10-the-player-3-has-the-ball-up-switch.json',
               'B': PL + 'lab-board-p10-the-player-3-has-the-ball-up-blitz.json'},
     'plays_note': 'pipeline10 run /tmp/lab/ownerfix/pipe_owner/v001/02_play (copied to /tmp/lab/qaspan/plays)'}
new.append(fr(e, T + 'ownerfix/pipe_owner/v001/05_edit/props.json',
              {'lab-board-p10-the-player-3-has-the-ball-up-' + c: k for k, c in (('D', 'drop'), ('S', 'switch'), ('B', 'blitz'))}))
e = {'name': 'F lmpair wrong-right Last Man v4', 'group': 'session2', 'kind': 'silent_2d_prototype', 'mp4': S + 'F_lmpair/wr_lastman_v4.mp4',
     'plays': {'W': 'lab-lm-wrong-v4', 'R': 'lab-lm-right-v4'}, 'plays_note': 'F_lmpair pair gates',
     'note': '[ASSUME] spans from /tmp/lab/lmpair/wr/wr.json (same 14.7 s edit; that render wr_v4.mp4 has another sha than the showroom copy)'}
new.append(fr(e, T + 'lmpair/wr/wr.json'))
e = {'name': 'F lmpair pipeline wrongright v001', 'group': 'session2', 'kind': 'silent_2d_prototype',
     'mp4': S + 'F_lmpair/pipeline_candidate/08_package/E2A_P10_wrongright_v001.mp4',
     'plays': {'W': 'lab-lm-wrong-v4', 'R': 'lab-lm-right-v4'}, 'plays_note': 'pipeline_candidate/02_play/plays.json'}
new.append(fr(e, S + 'F_lmpair/pipeline_candidate/05_edit/props.json'))
for club, fn, props, plays in (('kestrel', 'p10_e_school_iq_whitelabel.mp4', 'wl_DEMO_P10_E_SCHOOL.json', {'H': 'lab-s2-pnr-low-man-help-out'}),
                               ('talvero', 'p10_b_academy_v2_wrongright_whitelabel.mp4', 'wl_DEMO_P10_B_ACADEMY_V2.json', {'W': 'lab-lm-wrong-v4', 'R': 'lab-lm-right-v4'}),
                               ('velmora', 's5_velmora_three_whitelabel.mp4', 'wl_DEMO_S5_VELMORA.json', {'D': 'lab-s2-pnr-drop', 'S': 'lab-s2-pnr-switch', 'B': 'lab-s2-pnr-blitz'})):
    e = {'name': f'F studio5 white-label {club}', 'group': 'session2', 'kind': 'silent_2d_prototype', 'mp4': S + f'F_studio5/{club}/{fn}', 'plays': plays,
         'plays_note': f'white-label props /tmp/lab/studio5/{props}',
         'note': 'white-label (fictitious client club): brand score measures the E2A palette, NOT meaningful here (HUMAN)'}
    new.append(fr(e, T + 'studio5/' + props))
meta = J(S + 'B_demo3d/qc/showcase.meta.json')
e = {'name': 'B demo3d next-gen showcase v2', 'group': 'session2', 'kind': 'silent_3d_prototype', 'mp4': S + 'B_demo3d/E2A_LAB_S2_nextgen_showcase_v2.mp4',
     'plays': {'G': meta['play']}, 'plays_note': 'B_demo3d/qc/showcase.meta.json', 'spans': SP.from_demo3d(meta, 'G')}
new.append(e)
new.append({'name': 'D audio styles comparison (5 Nathaniel takes)', 'group': 'session2', 'kind': 'narrated_2d_with_audio',
            'mp4': S + 'D_audio_styles/STYLES_COMPARISON.mp4',
            'note': 'text cards + 5 REAL voice takes back to back (no court, no play): new kind narrated_2d_with_audio (audio applies in full: '
                    'measured -14.5 LUFS / TP -1.4 dBFS on the MP4); no play -> tactical / realism HUMAN-PENDING; listening HUMAN'})
for e in new:
    SP.load(e.get('spans'))
out = [by[x['name']] for x in M] + new
json.dump(out, open(R + 's2_showroom_w6.json', 'w'), indent=1)
print(len(out), 'entries;', sum(1 for e in out if e.get('spans')), 'with spans')
