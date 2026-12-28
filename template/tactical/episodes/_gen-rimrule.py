#!/usr/bin/env python3
"""E2A SPORTS - EUROLEAGUE VS NBA: THE BASKET INTERFERENCE RULE (owner brief 2026-12-04 22:10Z + 22:19Z update).
English, E2A only. ONE master action (tactical/plays/rimrule-master.json, validated by tools/motion/rimrule_audit.py)
reused for both rulesets. Composition: Tactical3DRimRule (local copy src/t3d/rimrule/Tactical3DRR.tsx).
 01 HOOK    the shot hits the rim, gold rim pulse, freeze before the touch: EUROLEAGUE "LEGAL?" / NBA "ILLEGAL?"
 02 RIM     wide: release -> flight; close: slow motion rim contact, gold rim sweep, RIM CONTACT, ball pops straight up
 03 EL      EuroLeague rules: replay, the touch after rim contact -> green LEGAL
 04 CYL     NBA rules: the imaginary cylinder rises from the ring (real 3D geometry), ball inside it
 05 BI      the same touch, freeze on the contact, cylinder turns red: ILLEGAL / BASKET INTERFERENCE (+2)
 06 SPLIT   side by side, both logos: LEGAL (green) vs INTERFERENCE (red)
 07 END     DID YOU KNOW THIS RULE? + small E2A logo
  python3 tactical/episodes/_gen-rimrule.py --words tactical/episodes/rimrule/words.json --out props.json [--music M] [--voice V]"""
import argparse, json, math, os

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(D))
PL = {'M': json.load(open(os.path.join(T, 'tactical', 'plays', 'rimrule-master.json')))}
MK = PL['M']['marks']
REL, RIM, TK, TOUCH, LAND, FLOOR, PDUR = MK['release'], MK['rim'], MK['takeoff'], MK['touch'], MK['land'], MK['floor'], MK['end']
HIT = PL['M']['rimrule']['hit']
ANG = math.atan2(HIT[1] - 1.575, HIT[0] - 0.0)          # contact angle on the ring (world xy)
GOLD, WHITE, RED, GREEN = '#C9A24D', '#FFFFFF', '#E5483A', '#2FBF71'

LINES = [('hook', 'This is LEGAL in the EuroLeague... but ILLEGAL in the NBA!'),
         ('rim', 'Watch closely. The shot hits the rim... and bounces straight up.'),
         ('el', 'In the EuroLeague, once the ball has touched the rim, this play can be LEGAL.'),
         ('cyl', "But in the NBA, there's an imaginary CYLINDER directly above the basket."),
         ('bi', "Touch the ball inside that cylinder... and it's basket INTERFERENCE."),
         ('split', 'Same play. Different rules.'),
         ('end', 'Did you know that?')]
SUBS = [6, 5, 2, 5, 4, 3, 3, 4, 5, 4, 4, 4, 3, 3, 4, 2, 2, 4]
norm = lambda s: ''.join(c for c in s.lower() if c.isalnum())
r3 = lambda x: round(x, 3)
orb = lambda tg, dist, pitch, yaw=0, fov=46: {'type': 'orbit', 'target': tg, 'dist': dist, 'pitch': pitch, 'yaw': yaw, 'fov': fov}
key = lambda at, rig, ease=None: {'at': r3(at), 'rig': rig, **({'ease': ease} if ease else {})}

# cameras (rim (0, 1.575, 3.05); shooter O2 at (3.4, 4.9); defender X9 to (-0.38, 1.88))
CAM_HOOK0 = orb([-0.1, 1.65, 2.95], 4.4, 86, -112, 44)
CAM_HOOK1 = orb([-0.12, 1.68, 3.1], 3.7, 85, -100, 42)
CAM_WIDE0 = orb([1.4, 2.9, 1.9], 8.5, 80, -46, 50)
CAM_WIDE1 = orb([0.7, 2.3, 2.4], 7.2, 82, -40, 48)
CAM_RIM0 = orb([-0.05, 1.6, 3.05], 3.3, 88, -96, 42)
CAM_RIM1 = orb([-0.05, 1.6, 3.15], 3.0, 88, -92, 42)
CAM_EL0 = orb([-0.15, 1.7, 3.15], 5.0, 85, -114, 44)
CAM_EL1 = orb([-0.15, 1.7, 3.05], 3.8, 85, -104, 42)
CAM_CYL0 = orb([-0.05, 1.6, 3.4], 4.8, 76, -122, 44)
CAM_CYL1 = orb([-0.05, 1.6, 3.5], 4.3, 78, -100, 44)
CAM_BI0 = orb([-0.12, 1.68, 3.2], 3.8, 84, -104, 42)
CAM_BI1 = orb([-0.12, 1.68, 3.25], 3.2, 85, -94, 40)
CAM_SPL_L = orb([-0.12, 1.68, 2.95], 5.8, 85, -100, 44)
CAM_SPL_R = orb([-0.12, 1.68, 2.95], 5.8, 85, -100, 44)
CAM_END0 = orb([0.0, 1.6, 3.2], 4.6, 80, -110, 44)
CAM_END1 = orb([0.0, 1.6, 3.3], 4.9, 78, -150, 44)


def line_words(words, lines):
    res, i = {}, 0
    for k, text in lines:
        n = len(text.split())
        seg = words[i:i + n]
        assert [norm(w['text']) for w in seg] == [norm(x) for x in text.split()], (k, [w['text'] for w in seg])
        res[k] = seg
        i += n
    return res, i


def inv(remap, pt):
    for (a, pa), (b, pb) in zip(remap, remap[1:]):
        if pa <= pt <= pb and pb > pa:
            return a + (b - a) * (pt - pa) / (pb - pa)
    raise ValueError(pt)


def speeds(remap, tag):
    out = []
    for (a, pa), (b, pb) in zip(remap, remap[1:]):
        if pb != pa:
            sp = (pb - pa) / (b - a)
            assert 0.08 <= sp <= 1.25, ('playback speed', tag, a, b, round(sp, 3))
            out.append(round(sp, 2))
        else:
            out.append(0)
    return out


ov = lambda typ, fr, to, **k: {'type': typ, 'from': r3(fr), 'to': r3(to), **k}


def build(words, voice, music, sfx=True, voice_mix=None):
    W, n = line_words(words, LINES)
    assert n == len(words), (n, len(words))
    assert sum(SUBS) == len(words)
    s0 = lambda k: W[k][0]['start']
    e0 = lambda k: W[k][-1]['end']
    wd = lambda k, i: W[k][i]['start']
    t_end = r3(e0('end') + 1.6)
    cuts = {'hook': 0.0, 'wide': s0('rim') - 0.1, 'rim': wd('rim', 3) - 0.08, 'el': s0('el') - 0.12, 'cyl': s0('cyl') - 0.12,
            'bi': s0('bi') - 0.12, 'split': s0('split') - 0.1, 'end': s0('end') - 0.15}
    order = list(cuts)
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    L = lambda k, i, sh: wd(k, i) - cuts[sh]
    shots, SP, EV, SFX = [], {}, {}, []
    sfx_at = lambda sh, t, name, vol: SFX.append((sh, t, name, vol))

    # 01 HOOK --------------------------------------------------------------------------------------------------------------------
    d = dur['hook']
    tl, ti = L('hook', 2, 'hook'), L('hook', 7, 'hook')
    tc = 0.42                                                    # rim contact on screen
    tf = 1.02                                                    # freeze: ball above the ring, the hand on its way
    PF = 2.47
    rm = [[0, RIM - tc * 0.95], [tc, RIM], [tf, PF], [d, PF]]
    SP['hook'] = speeds(rm, 'hook')
    EV.update(hook_rim=tc, hook_freeze=tf)
    shots.append({'id': 'hook', 'name': '01 HOOK: rim contact, freeze before the touch, LEGAL? / ILLEGAL?', 'at': 0.0, 'play': 'M', 'remap': rm,
                  'camera': [key(0, CAM_HOOK0), key(tf, CAM_HOOK1, 'out'), key(d, orb([-0.12, 1.68, 3.12], 3.45, 85, -96, 41), 'linear')],
                  'ov3': [ov('rimGlow', tc, tc + 1.1, color='#E9C46A', style='contact', angle=r3(ANG))],
                  'screen': [{'type': 'flash', 'from': r3(tf), 'to': r3(tf + 0.16), 'strength': 0.3},
                             {'type': 'punch', 'from': r3(tf), 'to': r3(tf + 0.25)},
                             {'type': 'freeze', 'label': '', 'from': r3(tf), 'to': r3(d)},
                             {'type': 'rrLeague', 'league': 'el', 'text': 'LEGAL?', 'tone': 'green', 'y': 250, 'from': r3(tl - 0.08), 'to': r3(d)},
                             {'type': 'rrLeague', 'league': 'nba', 'text': 'ILLEGAL?', 'tone': 'red', 'y': 430, 'from': r3(ti - 0.08), 'to': r3(d)}]})
    sfx_at('hook', tc, 'rim_ting', 0.5)
    sfx_at('hook', tf, 'hook_hit', 0.55)
    sfx_at('hook', ti - 0.08, 'tick', 0.35)

    # 02a WIDE: shooter, release, flight ---------------------------------------------------------------------------------------------
    d = dur['wide']
    rm = [[0, REL - 0.62], [d, REL - 0.62 + d * 0.95]]
    SP['wide'] = speeds(rm, 'wide')
    p_wide_end = rm[-1][1]
    shots.append({'id': 'wide', 'name': '02a WIDE: the shot', 'at': r3(cuts['wide']), 'play': 'M', 'remap': rm,
                  'camera': [key(0, CAM_WIDE0), key(d, CAM_WIDE1, 'inOut')],
                  'ov3': [],
                  'screen': [{'type': 'rewind', 'from': 0.0, 'to': 0.3}]})
    sfx_at('wide', 0.0, 'whoosh', 0.35)

    # 02b RIM: slow motion rim contact, gold sweep, the ball pops straight up ------------------------------------------------------------
    d = dur['rim']
    trim = L('rim', 6, 'rim') + 0.05                            # "rim..."
    tup = L('rim', 8, 'rim')                                     # "bounces"
    p0 = min(p_wide_end, RIM - 0.25)
    rm = [[0, p0], [trim, RIM], [d, 2.36]]
    SP['rim'] = speeds(rm, 'rim')
    EV['rim_contact'] = cuts['rim'] + trim
    shots.append({'id': 'rim', 'name': '02b RIM CONTACT: slow motion, signature gold rim', 'at': r3(cuts['rim']), 'play': 'M', 'remap': rm,
                  'camera': [key(0, CAM_RIM0), key(d, CAM_RIM1, 'inOut')],
                  'ov3': [ov('rimGlow', trim, trim + 1.4, color='#E9C46A', style='contact', angle=r3(ANG))],
                  'screen': [{'type': 'flash', 'from': r3(trim), 'to': r3(trim + 0.14), 'strength': 0.22},
                             {'type': 'rrKicker', 'text': 'RIM CONTACT', 'y': 250, 'from': r3(trim), 'to': r3(d)},
                             {'type': 'chip', 'text': 'BOUNCES STRAIGHT UP', 'tone': 'gold', 'align': 'center', 'size': 48, 'y': 400, 'from': r3(tup), 'to': r3(d)}]})
    sfx_at('rim', trim, 'rim_ting', 0.6)

    # 03 EUROLEAGUE: the touch after rim contact -> LEGAL ----------------------------------------------------------------------------------
    d = dur['el']
    tt, tlg = L('el', 7, 'el'), L('el', 14, 'el')                # "touched", "LEGAL."
    ttouch = tlg - 0.45
    rm = [[0, RIM - 0.33], [tt, RIM + 0.02], [ttouch, TOUCH], [tlg + 0.1, TOUCH + 0.05], [d, min(PDUR, TOUCH + 0.05 + (d - tlg - 0.1) * 0.45)]]
    SP['el'] = speeds(rm, 'el')
    EV['el_touch'] = cuts['el'] + ttouch
    shots.append({'id': 'el', 'name': '03 EUROLEAGUE: after rim contact the touch can be legal', 'at': r3(cuts['el']), 'play': 'M', 'remap': rm,
                  'camera': [key(0, CAM_EL0), key(d, CAM_EL1, 'inOut')],
                  'ov3': [ov('rimGlow', inv(rm, RIM), inv(rm, RIM) + 1.1, color='#E9C46A', style='contact', angle=r3(ANG)),
                          ov('contactFlash', ttouch, ttouch + 0.7, color=WHITE),
                          ov('rimGlow', tlg, d, color=GREEN, style='confirm')],
                  'screen': [{'type': 'rewind', 'from': 0.0, 'to': 0.3},
                             {'type': 'rrRulesTag', 'league': 'el', 'y': 230, 'from': 0.1, 'to': r3(d)},
                             {'type': 'chip', 'text': 'BALL TOUCHED THE RIM', 'tone': 'gold', 'align': 'center', 'size': 46, 'y': 400, 'from': r3(tt - 0.05), 'to': r3(tlg - 0.05)},
                             {'type': 'rrVerdict', 'text': 'LEGAL', 'tone': 'green', 'y': 380, 'sub': 'PLAY ON', 'from': r3(tlg), 'to': r3(d)}]})
    sfx_at('el', 0.0, 'rewind', 0.3)
    sfx_at('el', ttouch, 'touch', 0.35)
    sfx_at('el', tlg, 'confirm', 0.45)

    # 04 NBA: the imaginary cylinder --------------------------------------------------------------------------------------------------
    d = dur['cyl']
    tn, tc_ = L('cyl', 3, 'cyl'), L('cyl', 7, 'cyl')             # "NBA,", "CYLINDER"
    rm = [[0, RIM - 0.1], [tc_, 2.3], [tc_ + 0.6, 2.36], [d, 2.36]]
    SP['cyl'] = speeds(rm, 'cyl')
    EV['cylinder'] = cuts['cyl'] + tc_
    shots.append({'id': 'cyl', 'name': '04 NBA: the imaginary cylinder rises from the ring', 'at': r3(cuts['cyl']), 'play': 'M', 'remap': rm,
                  'camera': [key(0, CAM_CYL0), key(tc_, CAM_CYL0), key(d, CAM_CYL1, 'inOut')],
                  'ov3': [ov('rimCyl', tc_ - 0.1, d + 0.2, color='#E9C46A', h=1.45, grow=0.9, opacity=0.18, fout=0.0)],
                  'screen': [{'type': 'rewind', 'from': 0.0, 'to': 0.3},
                             {'type': 'rrRulesTag', 'league': 'nba', 'y': 230, 'from': r3(tn - 0.08), 'to': r3(d)},
                             {'type': 'rrKicker', 'text': 'THE IMAGINARY CYLINDER', 'y': 400, 'size': 58, 'from': r3(tc_), 'to': r3(d)}]})
    sfx_at('cyl', 0.0, 'rewind', 0.3)
    sfx_at('cyl', tc_ - 0.1, 'shimmer', 0.45)

    # 05 BASKET INTERFERENCE: the same touch inside the cylinder, freeze, red ----------------------------------------------------------
    d = dur['bi']
    tin, tcy, tbi = L('bi', 3, 'bi'), L('bi', 5, 'bi'), L('bi', 9, 'bi')   # "inside", "cylinder...", "INTERFERENCE."
    ttouch = tin + 0.2
    rm = [[0, 2.4], [ttouch, TOUCH], [tbi - 0.05, TOUCH], [d, min(PDUR, TOUCH + (d - tbi + 0.05) * 0.4)]]
    SP['bi'] = speeds(rm, 'bi')
    EV.update(bi_touch=cuts['bi'] + ttouch, bi_verdict=cuts['bi'] + tbi)
    shots.append({'id': 'bi', 'name': '05 NBA: touch inside the cylinder = basket interference', 'at': r3(cuts['bi']), 'play': 'M', 'remap': rm,
                  'camera': [key(0, CAM_BI0), key(ttouch, CAM_BI1, 'out'), key(d, orb([-0.12, 1.68, 3.25], 3.05, 85, -90, 40), 'linear')],
                  'ov3': [ov('rimCyl', 0.0, d, color='#E9C46A', alertAt=r3(tcy), h=1.45, grow=0.01, opacity=0.18, fin=0.0),
                          ov('contactFlash', ttouch, ttouch + 0.9, color='#FF8A7A'),
                          ov('rimGlow', tbi, d, color=RED, style='alert')],
                  'screen': [{'type': 'rrRulesTag', 'league': 'nba', 'y': 230, 'from': 0.0, 'to': r3(tbi - 0.05)},
                             {'type': 'freeze', 'label': '', 'from': r3(ttouch), 'to': r3(tbi - 0.05)},
                             {'type': 'punch', 'from': r3(ttouch), 'to': r3(ttouch + 0.25)},
                             {'type': 'tint', 'color': 'rgba(229,72,58,0.9)', 'strength': 0.45, 'from': r3(tbi), 'to': r3(min(d, tbi + 1.2))},
                             {'type': 'rrVerdict', 'text': 'ILLEGAL', 'tone': 'red', 'y': 250, 'sub': 'BASKET INTERFERENCE  ·  +2 POINTS', 'from': r3(tbi), 'to': r3(d)}]})
    sfx_at('bi', ttouch, 'touch', 0.35)
    sfx_at('bi', tcy, 'alarm_low', 0.3)
    sfx_at('bi', tbi, 'neg_hit', 0.55)

    # 06 SPLIT: same play, different rules ---------------------------------------------------------------------------------------------
    d = dur['split']
    tdf = L('split', 2, 'split')                                  # "Different"
    tt6 = 0.75
    rm = [[0, 2.38], [tt6, TOUCH], [d, min(PDUR, TOUCH + (d - tt6) * 0.35)]]
    SP['split'] = speeds(rm, 'split')
    shots.append({'id': 'split', 'name': '06 SPLIT: LEGAL (EuroLeague) vs INTERFERENCE (NBA)', 'at': r3(cuts['split']), 'play': 'M', 'remap': rm,
                  'camera': [key(0, CAM_SPL_L), key(d, orb([-0.12, 1.68, 3.0], 5.4, 85, -96, 44), 'linear')],
                  'ov3': [ov('contactFlash', tt6, tt6 + 0.7, color=WHITE), ov('rimGlow', tdf, d, color=GREEN, style='confirm')],
                  'split': {'play': 'M', 'remap': rm, 'dir': 'h', 'ratio': 0.5, 'seam': 'brand',
                            'camera': [key(0, CAM_SPL_R), key(d, orb([-0.12, 1.68, 3.0], 5.4, 85, -96, 44), 'linear')],
                            'ov3': [ov('rimCyl', 0.0, d, color='#E9C46A', alertAt=r3(tdf), h=1.45, grow=0.01, opacity=0.18, fin=0.0),
                                    ov('contactFlash', tt6, tt6 + 0.7, color='#FF8A7A'), ov('rimGlow', tdf, d, color=RED, style='alert')]},
                  'screen': [{'type': 'rrSplitHead', 'y': 200, 'verdictAt': r3(tdf), 'from': 0.0, 'to': r3(d),
                              'left': {'league': 'el', 'text': 'LEGAL', 'tone': 'green'}, 'right': {'league': 'nba', 'text': 'INTERFERENCE', 'tone': 'red'}}]})
    sfx_at('split', 0.0, 'transition', 0.4)
    sfx_at('split', tdf, 'split_hit', 0.5)

    # 07 END ----------------------------------------------------------------------------------------------------------------------------
    d = dur['end']
    rm = [[0, LAND + 0.2], [d, min(PDUR, LAND + 0.2 + d * 0.45)]]
    SP['end'] = speeds(rm, 'end')
    shots.append({'id': 'end', 'name': '07 END: DID YOU KNOW THIS RULE?', 'at': r3(cuts['end']), 'play': 'M', 'remap': rm,
                  'camera': [key(0, CAM_END0), key(d, CAM_END1, 'linear')],
                  'ov3': [ov('rimCyl', 0.0, d, color='#E9C46A', h=1.45, grow=0.6, opacity=0.1)],
                  'screen': [{'type': 'scrim', 'opacity': 0.35, 'from': 0.0, 'to': r3(d)},
                             {'type': 'title', 'lines': ['DID YOU KNOW', 'THIS RULE?'], 'gold': [1], 'reveal': 'mask', 'y': 620, 'size': 120, 'from': 0.05, 'to': r3(d), 'noOut': True},
                             {'type': 'logo', 'big': False, 'y': 1180, 'width': 260, 'from': 0.35, 'to': r3(d)}]})
    sfx_at('end', 0.0, 'transition', 0.35)

    # sfx -> shot-local cues (files: public/sfx/rimrule/*.mp3, original, generated by tactical/episodes/rimrule/_sfx-rimrule.py)
    if sfx:
        by = {s['id']: s for s in shots}
        for sh, t, name, vol in SFX:
            by[sh].setdefault('sfx', []).append({'at': r3(t), 'name': f'rimrule/{name}', 'volume': vol})
    ep = {'id': 'e2a-euroleague-vs-nba-rim-rule-v01', 'title': 'EUROLEAGUE VS NBA: THE BASKET INTERFERENCE RULE', 'fps': 30, 'voice': voice,
          'tail': r3(t_end - e0('end')), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [w for k, _ in LINES for w in W[k]], 'subtitleGroups': SUBS, 'rrSubs': True, 'subtitleY': 1450, 'subtitleSize': 60,
          'subtitleHide': [[r3(cuts['end']), t_end]], 'gradeBottom': 0.3, 'shots': shots, 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    if voice_mix:
        ep['voiceMix'] = voice_mix                                # final mix: voice + music bed + sfx (_audio-rimrule.sh)
    return {'episode': ep}, {'duration': t_end, 'cuts': {k: r3(v) for k, v in cuts.items()}, 'dur': dur, 'speeds': SP,
                             'events': {k: r3(v) for k, v in EV.items()}, 'sfx': [(sh, r3(cuts[sh] + t), n) for sh, t, n, _ in SFX]}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=os.path.join(D, 'rimrule', 'words.json'))
    ap.add_argument('--voice', default='rimrule/voice.wav')
    ap.add_argument('--out', required=True)
    ap.add_argument('--music')
    ap.add_argument('--no-sfx', action='store_true', help='no sfx cues in the edit (they are already in --voice-mix)')
    ap.add_argument('--voice-mix', help='e.g. rimrule/mix.final.wav')
    a = ap.parse_args()
    props, meta = build(json.load(open(a.words)), a.voice, a.music, not a.no_sfx, a.voice_mix)
    json.dump(props, open(a.out, 'w'))
    print(json.dumps(meta, indent=1))
