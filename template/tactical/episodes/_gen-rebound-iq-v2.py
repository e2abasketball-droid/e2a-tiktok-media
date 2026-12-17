#!/usr/bin/env python3
"""E2A SPORTS - BASKETBALL IQ - REBOUNDING IQ V2 (owner ultra-premium rebuild brief 2026-12-04 17:05Z). English, E2A only.
V1 generator (_gen-rebound-iq.py) and V1 master untouched. V2 storyboard (anchored to the narration words):
 01 HOOK     reb2-open: SAME miss, two rebounders. STOP = punch + hit-freeze (the visual interruption), gold ring on X7
             (prepares early, already on his man), red ring on X4 (waits for the miss); suspense: O4 runs past X4.
 02 RODMAN   reb2-heights with the owner-supplied face cutout on X7 (head-anchored, faceDecal3d.tsx), prominent, slow
             push-in, real head motion; 6'7" / 7'0" pins; "Illustration. Not archival footage."
 03 EDGE     reb2-ready: X7 moves on the release
 04 READ     READ THE FLIGHT: shot path (white), possible area (soft gold zone), actual rebound direction (gold arc,
             only once it leaves the ring)
 05 SEAL     no freeze: locate -> turn -> establish -> maintain (O9 probes both sides) at 0.35-0.6x, three-quarter
             medium camera (torso, hips, feet); FIND YOUR MAN / WIN THE SPACE / NO PUSH. NO HOLD.
 06 ATTACK   one continuous camera through the catch (no cut at the catch): release -> path -> jump -> catch -> land
 06b REPLAY  the catch again, slower, closer: TWO HANDS / SECURE IT
 07 DIFF     callback to the opening: reb2-open plays out (X7 secures it, X4 lost O4)
 08 HEIGHT   the catch over the taller player, slow (no freeze): HEIGHT HELPS. / ANTICIPATION + POSITION
 09 END      READ. SEAL. ATTACK. + 2026 logo
  python3 tactical/episodes/_gen-rebound-iq-v2.py --words W.json --voice V --out props.json [--hook A|B|C] [--music M]"""
import argparse, json, os

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(D))
PL = {k: json.load(open(os.path.join(T, 'tactical', 'plays', f'{v}.json'))) for k, v in
      (('READY', 'reb2-ready'), ('OPEN', 'reb2-open'), ('HEIGHTS', 'reb2-heights'))}
M = PL['READY']['marks']
REL, RIM, TK, CATCH, LAND = M['release'], M['rim'], M['takeoff'], M['catch'], M['land']
PDUR = PL['READY']['duration']
GOLD, WHITE, RED = '#C9A24D', '#FFFFFF', '#E5483A'

LINES = [('hook', 'STOP waiting for the miss.'),
         ('rodman', 'Dennis Rodman was six-foot-seven... and he led the NBA in rebounding seven seasons in a row.'),
         ('edge', 'His edge? He reacted before everyone else.'),
         ('read', 'First: READ. Watch the release, the angle, the flight. They hint where the ball might go.'),
         ('seal', 'Next: SEAL. Find your man, turn, and hold your spot. No pushing. No grabbing.'),
         ('attack', 'Then: ATTACK. As the ball comes off the rim, move into its path, jump with balance... and secure it with two hands.'),
         ('diff', 'Watch the difference. One player reacts late. The other wins the space first.'),
         ('height', 'Height helps. But anticipation and positioning change the battle.'),
         ('iq', "That's Basketball IQ.")]
HOOKS = {'A': ('STOP waiting for the miss.', 0, (['STOP', 'WAITING FOR', 'THE MISS.'], [0])),
         'B': ('How did Dennis Rodman beat players taller than him?', 4, (['HOW DID RODMAN', 'BEAT TALLER', 'PLAYERS?'], [0])),
         'C': ("The rebound isn't won when you jump. It starts earlier.", 5, (["IT'S NOT WON", 'WHEN YOU JUMP.', 'IT STARTS EARLIER.'], [2]))}
norm = lambda s: ''.join(c for c in s.lower() if c.isalnum())


def line_words(words, lines):
    res, i = {}, 0
    for k, text in lines:
        n = len(text.split())
        seg = words[i:i + n]
        assert [norm(w['text']) for w in seg] == [norm(x) for x in text.split()], (k, [w['text'] for w in seg])
        res[k] = seg
        i += n
    return res, i


orb = lambda tg, dist, pitch, yaw=0, fov=46: {'type': 'orbit', 'target': tg, 'dist': dist, 'pitch': pitch, 'yaw': yaw, 'fov': fov}
key = lambda at, rig, ease=None: {'at': round(at, 3), 'rig': rig, **({'ease': ease} if ease else {})}
r3 = lambda x: round(x, 3)

# cameras (rim (0, 1.575, 3.05); the battle around (-2.4, 2.3); heights pair at y = 8)
CAM_OPEN = orb([-1.1, 2.4, 0.9], 12.4, 62, 120, 50)        # both pairs, the flight, the rim
CAM_OPEN2 = orb([-1.0, 1.9, 0.6], 12.0, 62, 118, 50)
CAM_FACE0 = orb([-0.02, 8.0, 1.5], 5.6, 88, 180, 38)        # Rodman prominent (front), restrained push-in
CAM_FACE1 = orb([-0.1, 8.0, 1.56], 5.0, 88, 181, 38)
CAM_EDGE = orb([2.4, 4.4, 1.4], 11.0, 62, -63, 50)
CAM_READ = orb([0.2, 3.4, 2.0], 13.2, 66, -40, 50)
CAM_SEAL0 = orb([-2.2, 2.8, 1.15], 7.4, 80, -120, 46)       # approach: wide enough for X7 coming from the lane
CAM_SEAL = orb([-2.32, 2.45, 1.0], 4.6, 84, -120, 44)       # three-quarter medium: torso, hips, feet of both
CAM_ATK = orb([-1.6, 2.0, 2.6], 7.8, 82, -118, 46)          # rim + path + jump + catch + landing, one camera
CAM_ATK2 = orb([-1.9, 1.95, 2.45], 7.0, 82, -112, 46)
CAM_REP = orb([-2.0, 1.85, 1.85], 5.6, 86, -116, 44)        # replay: hands, ball, shoulders, landing
CAM_DIFF = orb([-0.4, 2.6, 1.4], 10.8, 66, 125, 50)
CAM_FIN = orb([-1.95, 1.85, 1.75], 5.2, 84, -96, 42)


def ring(p, fr, to, color=GOLD, size=1.0, pulse=False):
    return {'type': 'ring', 'player': p, 'color': color, 'size': size, 'pulse': pulse, 'from': r3(fr), 'to': r3(to)}


ttl = lambda lines, gold, fr, to, y=250, size=104: {'type': 'title', 'lines': lines, 'gold': gold, 'reveal': 'mask', 'from': r3(fr), 'to': r3(to), 'y': y, 'size': size, 'noOut': False}
chip = lambda text, fr, to, tone='gold', y=330, size=50: {'type': 'chip', 'text': text, 'tone': tone, 'align': 'center', 'size': size, 'from': r3(fr), 'to': r3(to), 'y': y}
pin = lambda p, text, fr, to, tone='gold', size=42: {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'from': r3(fr), 'to': r3(to), 'size': size}
sec = lambda n, text, fr, to, y=230: {'type': 'section', 'n': n, 'text': text, 'from': r3(fr), 'to': r3(to), 'y': y}
micro = lambda text, fr, to, y=540: {'type': 'micro', 'text': text, 'from': r3(fr), 'to': r3(to), 'y': y}


def inv(remap, pt):
    for (a, pa, *_), (b, pb, *_) in zip(remap, remap[1:]):
        if pa <= pt <= pb and pb > pa:
            return a + (b - a) * (pt - pa) / (pb - pa)
    raise ValueError(pt)


def speeds(remap, lo=0.3, hi=1.25, tag=''):
    out = []
    for (a, pa, *_), (b, pb, *_) in zip(remap, remap[1:]):
        if pb != pa:
            sp = (pb - pa) / (b - a)
            assert lo <= sp <= hi, ('playback speed', tag, a, b, round(sp, 3))
            out.append(round(sp, 2))
    return out


def build(words, voice, music, hook='A', env='cinema'):
    htext, hsync, (title, gold) = HOOKS[hook]
    lines = [('hook', htext)] + LINES[1:]
    W, n_main = line_words(words, lines)
    assert n_main == len(words), (n_main, len(words))
    s0 = lambda k: W[k][0]['start']
    e0 = lambda k: W[k][-1]['end']
    wd = lambda k, i: W[k][i]['start']
    we = lambda k, i: W[k][i]['end']
    t_end = r3(e0('iq') + 1.6)
    ta2 = wd('attack', 13) - 0.08                                   # "jump": the slow replay starts
    cuts = {'hook': 0.0, 'rodman': s0('rodman') - 0.12, 'edge': s0('edge') - 0.1, 'read': s0('read') - 0.1, 'seal': s0('seal') - 0.1,
            'seal2': wd('seal', 10) - 0.12, 'attack': s0('attack') - 0.1, 'replay': ta2, 'diff': s0('diff') - 0.1, 'height': s0('height') - 0.1, 'iq': s0('iq') - 0.15}
    order = list(cuts)
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    L = lambda k, i, sh: wd(k, i) - cuts[sh]
    shots, EV, SP = [], {}, {}

    # 01 HOOK: same miss, two rebounders. STOP = punch + hit-freeze; X7 gold (ready early), X4 red (waits) -------------------------
    d = dur['hook']
    tstop = L('hook', hsync, 'hook')
    hold = 0.55 if hook == 'A' else 0.4
    P0 = 1.12                                                       # the release just happened: X7 already turns to O9
    rm = [[0, max(0.6, P0 - tstop * 0.55)], [tstop, P0], [tstop + hold, P0], [d, 2.62]]
    SP['hook'] = speeds(rm, 0.3, 1.25, 'hook')
    EV['stop'] = tstop
    shots.append({'id': 'hook', 'name': f'01 HOOK {hook}: one prepares early, one waits', 'at': 0.0, 'play': 'OPEN', 'remap': rm,
                  'camera': [key(0, CAM_OPEN), key(tstop, CAM_OPEN), key(d, CAM_OPEN2, 'inOut')],
                  'ov3': [ring('X7', tstop, d, GOLD, 1.0, True), ring('X4', tstop, d, RED, 1.0),
                          {'type': 'rebArc', 't0': REL, 't1': RIM, 'ahead': 0.0, 'color': '#FFE3A3', 'size': 0.03, 'from': 0.0, 'to': r3(d)}],
                  'screen': [{'type': 'flash', 'from': r3(tstop), 'to': r3(tstop + 0.16), 'strength': 0.35},
                             {'type': 'punch', 'from': r3(tstop), 'to': r3(tstop + 0.25)},
                             {'type': 'freeze', 'from': r3(tstop), 'to': r3(tstop + hold)},
                             ttl(title, gold, tstop, d, 250, 96),
                             dict(pin('X7', 'READY EARLY', tstop + 0.1, d, 'gold', 40), z=0.0, dy=44),
                             dict(pin('X4', 'WAITING', tstop + 0.25, d, 'red', 40), z=0.0, dy=40)]})

    # 02 RODMAN: the owner-supplied face on X7 (illustration), prominent, restrained push-in, real head motion ---------------------
    d = dur['rodman']
    t67, t7 = L('rodman', 3, 'rodman'), L('rodman', 11, 'rodman')
    rm = [[0, 0.4], [d, min(3.9, 0.4 + d * 0.6)]]
    SP['rodman'] = speeds(rm, 0.3, 1.25, 'rodman')
    shots.append({'id': 'rodman', 'name': "02 RODMAN: 6'7\", 7 straight rebounding titles", 'at': cuts['rodman'], 'play': 'HEIGHTS', 'remap': rm,
                  'camera': [key(0, CAM_FACE0), key(d, CAM_FACE1, 'inOut')],
                  'ov3': [ring('X7', t67 - 0.1, d, GOLD, 1.0), ring('O9', t67 + 0.3, d, WHITE, 1.0)],
                  'screen': [ttl(['DENNIS RODMAN'], [0], 0.05, t7 - 0.1, 250, 100),
                             pin('X7', '6\'7"', t67 - 0.1, d, 'gold', 52), pin('O9', '7\'0"', t67 + 0.3, d, 'white', 52),
                             ttl(['NBA REBOUNDING LEADER', '7 SEASONS IN A ROW'], [1], t7 - 0.1, d, 230, 84),
                             chip('1991-92 TO 1997-98', t7 + 0.25, d, 'gold', 440, 44),
                             micro('Illustration. Not archival footage.', 0.2, d, 1330)]})

    # 03 EDGE: he moves on the release -------------------------------------------------------------------------------------------------
    d = dur['edge']
    tre = L('edge', 3, 'edge')
    rm = [[0, REL - 0.45], [tre, REL], [d, min(REL + (d - tre) * 0.9, 1.6)]]
    SP['edge'] = speeds(rm, 0.15, 1.25, 'edge')
    EV['release_edge'] = cuts['edge'] + tre
    shots.append({'id': 'edge', 'name': '03 EDGE: he reacted before everyone else', 'at': cuts['edge'], 'play': 'READY', 'remap': rm,
                  'camera': [key(0, CAM_EDGE), key(d, orb([1.6, 4.0, 1.4], 10.6, 63, -63, 50), 'inOut')],
                  'ov3': [ring('X7', 0.0, d, GOLD, 1.0, True), ring('O2', 0.0, tre + 0.4, WHITE, 0.9)],
                  'screen': [pin('O2', 'RELEASE', tre - 0.1, tre + 0.8, 'white', 40), chip('MOVES ON THE RELEASE', tre, d, 'gold', 330, 52),
                             {'type': 'flash', 'from': r3(tre), 'to': r3(tre + 0.2), 'strength': 0.25}]})

    # 04 READ THE FLIGHT: shot path (white) / possible area (soft zone) / actual direction (gold, after the ring) ---------------------
    d = dur['read']
    tr, ta, tf, th = L('read', 4, 'read'), L('read', 6, 'read'), L('read', 8, 'read'), L('read', 10, 'read')
    rm = [[0, max(0.0, REL - 0.65 * tr)], [tr, REL], [th, RIM - 0.3], [d, RIM - 0.3]]
    SP['read'] = speeds(rm, 0.25, 1.25, 'read')
    shots.append({'id': 'read', 'name': '04 READ THE FLIGHT', 'at': cuts['read'], 'play': 'READY', 'remap': rm,
                  'camera': [key(0, CAM_READ), key(d, orb([-0.4, 2.9, 2.0], 11.2, 66, -36, 50), 'inOut')],
                  'ov3': [ring('X7', 0.0, d, GOLD, 0.95),
                          {'type': 'rebArc', 't0': REL, 't1': RIM, 'ahead': 0.35, 'color': WHITE, 'size': 0.032, 'from': r3(tr), 'to': r3(d)},
                          {'type': 'openSpace', 'at': [-1.9, 1.85], 'r': 1.15, 'rx': 1.55, 'angle': 0.5, 'color': GOLD, 'from': r3(th), 'to': r3(d)}],
                  'screen': [{'type': 'rewind', 'from': 0.0, 'to': 0.3}, sec('1', 'READ THE FLIGHT', 0.05, d), {'type': 'freeze', 'from': r3(th), 'to': r3(d)},
                             chip('RELEASE', tr, ta, 'white', 380, 48), chip('ANGLE', ta, tf, 'white', 380, 48),
                             chip('FLIGHT', tf, th, 'white', 380, 48), chip('POSSIBLE AREA', th, d, 'gold', 380, 46)]})

    # 05 SEAL: never frozen. locate -> turn -> establish -> maintain, three-quarter medium -----------------------------------------
    d = dur['seal']
    tfind, tturn, thold, tnop = L('seal', 2, 'seal'), L('seal', 5, 'seal'), L('seal', 7, 'seal'), L('seal', 10, 'seal')
    rm = [[0, 0.72], [tfind, 1.12], [tturn, 1.6], [thold, 1.88], [d, min(2.3, 1.88 + (d - thold) * 0.45)]]
    SP['seal'] = speeds(rm, 0.24, 1.25, 'seal')
    shots.append({'id': 'seal', 'name': '05 SEAL: find your man, win the space', 'at': cuts['seal'], 'play': 'READY', 'remap': rm,
                  'camera': [key(0, CAM_SEAL0), key(tturn, CAM_SEAL, 'inOut'), key(d, orb([-2.45, 2.35, 1.02], 4.3, 84, -126, 44), 'linear')],
                  'ov3': [ring('X7', 0.0, d, GOLD, 1.0), ring('O9', tfind, d, WHITE, 0.95),
                          {'type': 'print', 'player': 'X7', 'n': 4, 'color': GOLD, 'opacity': 0.8, 'from': r3(tturn), 'to': r3(d)},
                          {'type': 'hipMark', 'player': 'X7', 'color': GOLD, 'from': r3(thold), 'to': r3(d)}],
                  'screen': [{'type': 'rewind', 'from': 0.0, 'to': 0.3}, sec('2', 'SEAL', 0.05, d), pin('O9', 'FIND YOUR MAN', tfind, tturn + 0.3, 'white', 40),
                             chip('WIN THE SPACE', thold, d, 'gold', 380, 50)]})

    # 05b SEAL, second angle (side-on, higher): the legal contact while O9 probes both sides, no freeze ------------------------------
    d = dur['seal2']
    rm = [[0, 1.72], [d, M['releaseSeal'] + 0.05]]
    SP['seal2'] = speeds(rm, 0.24, 1.25, 'seal2')
    shots.append({'id': 'seal2', 'name': '05b SEAL: legal contact, maintain', 'at': cuts['seal2'], 'play': 'READY', 'remap': rm,
                  'camera': [key(0, orb([-2.55, 2.4, 1.05], 5.0, 74, 150, 44)), key(d, orb([-2.55, 2.4, 1.05], 4.7, 74, 160, 44), 'linear')],
                  'ov3': [{'type': 'hipMark', 'player': 'X7', 'color': GOLD, 'from': 0.0, 'to': r3(d)}],
                  'screen': [{'type': 'rewind', 'from': 0.0, 'to': 0.25}, chip('NO PUSH.  NO HOLD.', 0.05, d, 'white', 380, 48),
                             micro('Legal: body position, arms inside your cylinder.', 0.4, d, 470)]})

    # 06 ATTACK: one camera through the catch (no cut): release -> path -> jump -> catch -> landing ------------------------------------
    d = dur['attack']
    toff, tpath = L('attack', 6, 'attack'), L('attack', 12, 'attack')
    rm = [[0, 1.85], [toff, 2.42], [tpath, 2.86], [d, min(LAND + 0.1, 2.86 + (d - tpath) * 0.95)]]
    SP['attack'] = speeds(rm, 0.24, 1.25, 'attack')
    t_catch = inv(rm, CATCH)
    EV.update(rim=cuts['attack'] + 0.0, catch=cuts['attack'] + t_catch)
    shots.append({'id': 'attack', 'name': '06 ATTACK THE BALL (continuous camera)', 'at': cuts['attack'], 'play': 'READY', 'remap': rm,
                  'camera': [key(0, CAM_ATK), key(d, CAM_ATK2, 'inOut')],
                  'ov3': [ring('X7', 0.0, d, GOLD, 1.0),
                          {'type': 'rebArc', 't0': RIM, 't1': CATCH, 'ahead': 0.25, 'color': GOLD, 'rim': True, 'from': 0.0, 'to': r3(t_catch + 0.3)}],
                  'screen': [sec('3', 'ATTACK THE BALL', 0.05, d),
                             {'type': 'hud', 'tag': 'BALL', 'text': 'OFF THE RIM', 'from': 0.0, 'to': r3(toff + 0.6), 'y': 470},
                             {'type': 'hud', 'tag': 'BALL', 'text': 'LOOSE', 'from': r3(toff + 0.6), 'to': r3(t_catch), 'y': 470},
                             {'type': 'hud', 'tag': 'BALL', 'text': 'SECURED', 'from': r3(t_catch), 'to': r3(d), 'y': 470},
                             chip('INTO ITS PATH', tpath, d, 'white', 380, 48)]})

    # 06b REPLAY: the catch, closer and slower: TWO HANDS / SECURE IT -------------------------------------------------------------------
    d = dur['replay']
    tbal, ttwo = L('attack', 15, 'replay'), L('attack', 20, 'replay')
    rm = [[0, TK - 0.3], [ttwo, CATCH + 0.02], [d, min(PDUR, LAND + 0.45)]]
    SP['replay'] = speeds(rm, 0.12, 1.25, 'replay')
    t_c2, t_l2 = inv(rm, CATCH + 0.0), inv(rm, LAND)
    EV.update(catch_replay=cuts['replay'] + t_c2, land=cuts['replay'] + t_l2)
    shots.append({'id': 'replay', 'name': '06b REPLAY: two hands, secure it', 'at': cuts['replay'], 'play': 'READY', 'remap': rm,
                  'camera': [key(0, CAM_REP), key(d, orb([-1.98, 1.8, 1.65], 5.2, 86, -110, 44), 'inOut')],
                  'ov3': [{'type': 'handRing', 'player': 'X7', 'hand': 0, 'color': GOLD, 'from': r3(t_c2 - 0.15), 'to': r3(t_l2)},
                          {'type': 'handRing', 'player': 'X7', 'hand': 1, 'color': GOLD, 'from': r3(t_c2 - 0.15), 'to': r3(t_l2)}],
                  'screen': [{'type': 'rewind', 'from': 0.0, 'to': 0.3}, chip('TWO HANDS', ttwo - 0.1, t_l2, 'gold', 380, 52),
                             chip('SECURE IT', t_l2, d, 'gold', 380, 52)]})

    # 07 DIFF: callback to the opening (same two rebounders, played to the end) -------------------------------------------------------
    d = dur['diff']
    tlate, tother = L('diff', 3, 'diff'), L('diff', 7, 'diff')
    rm = [[0, 1.6], [d, min(3.9, 1.6 + d * 0.5)]]
    SP['diff'] = speeds(rm, 0.3, 1.0, 'diff')
    shots.append({'id': 'diff', 'name': '07 DIFF: the opening, played out', 'at': cuts['diff'], 'play': 'OPEN', 'remap': rm,
                  'camera': [key(0, CAM_DIFF), key(d, orb([-0.9, 2.5, 1.5], 9.4, 68, 128, 50), 'inOut')],
                  'ov3': [ring('X4', 0.0, d, RED, 1.0), ring('X7', 0.0, d, GOLD, 1.0)],
                  'screen': [dict(pin('X4', 'REACTS LATE', tlate, d, 'red', 40), z=0.0, dy=40), chip('WINS THE SPACE FIRST', tother, d, 'gold', 330, 52)]})

    # 08 HEIGHT: the catch over the taller player, slow, no freeze --------------------------------------------------------------------
    d = dur['height']
    tbut = L('height', 2, 'height')
    rm = [[0, CATCH - 0.35], [d, min(PDUR, LAND + 0.55)]]
    SP['height'] = speeds(rm, 0.12, 1.25, 'height')
    shots.append({'id': 'height', 'name': '08 HEIGHT HELPS. POSITION WINS.', 'at': cuts['height'], 'play': 'READY', 'remap': rm,
                  'camera': [key(0, CAM_FIN), key(d, orb([-1.95, 1.85, 1.7], 5.6, 84, -90, 42), 'linear')],
                  'ov3': [ring('X7', 0.0, d, GOLD, 1.0), ring('O9', 0.0, d, WHITE, 0.95)],
                  'screen': [ttl(['HEIGHT HELPS.'], [], 0.05, tbut - 0.05, 250, 100),
                             ttl(['ANTICIPATION', '+ POSITION'], [0, 1], tbut - 0.05, d, 250, 100),
                             pin('O9', '7\'0"', 0.4, d, 'white', 42)]})

    # 09 END ---------------------------------------------------------------------------------------------------------------------------
    d = dur['iq']
    rm = [[0, min(PDUR - 0.6, LAND + 0.55)], [d, PDUR]]
    shots.append({'id': 'iq', 'name': "09 END: That's Basketball IQ.", 'at': cuts['iq'], 'play': 'READY', 'remap': rm,
                  'camera': [key(0, orb([-1.95, 1.8, 1.4], 6.6, 82, -112, 40)), key(d, orb([-1.95, 1.8, 1.4], 7.2, 82, -106, 40), 'linear')],
                  'ov3': [ring('X7', 0.0, d, GOLD, 1.0)],
                  'screen': [ttl(['READ.', 'SEAL.', 'ATTACK.'], [2], 0.05, d, 250, 112),
                             chip('BASKETBALL IQ', 0.25, d, 'gold', 720, 52), {'type': 'logo', 'big': True, 'y': 1300, 'from': 0.4, 'to': r3(d)}]})

    kw = ['STOP', 'miss.', 'Rodman', 'jump.', 'earlier.', 'six-foot-seven...', 'seven', 'edge?', 'reacted', 'READ.', 'release,', 'angle,', 'flight.', 'hint',
          'SEAL.', 'turn,', 'hold', 'No', 'ATTACK.', 'rim,', 'path,', 'balance...', 'two', 'hands.', 'difference.', 'late.', 'space',
          'Height', 'anticipation', 'positioning', 'IQ.']
    lines_used = [t for _, t in lines]
    ep = {'id': f'e2a-rebounding-iq-v2-hook{hook}', 'title': 'REBOUNDING IQ: READ. SEAL. ATTACK.', 'fps': 30, 'voice': voice,
          'tail': r3(t_end - e0('iq')), 'autoSfx': False, 'pinV2': True, 'env': env, 'athleteRenderer': 'v33',
          'words': [w for k, _ in lines for w in W[k]], 'subtitleGroups': [len(t.split()) for t in lines_used], 'subtitleBlock': True,
          'subtitleCommas': True, 'subtitleY': 1420, 'subtitleHide': [[r3(cuts['iq']), t_end]], 'keywords': kw, 'gradeBottom': 0.3,
          'shots': shots, 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    return {'episode': ep}, {'duration': t_end, 'cuts': {k: r3(v) for k, v in cuts.items()}, 'dur': dur, 'speeds': SP,
                             'events': {k: r3(v) for k, v in EV.items()}}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', required=True)
    ap.add_argument('--voice', default='rebound-iq-v2/voice-A.wav')
    ap.add_argument('--out', required=True)
    ap.add_argument('--hook', default='A', choices='ABC')
    ap.add_argument('--music')
    ap.add_argument('--env', default='cinema')
    ap.add_argument('--fit', help='also write an episode file with play ids + .words.json (frame-fit / qc-tactical3d)')
    a = ap.parse_args()
    props, meta = build(json.load(open(a.words)), a.voice, a.music, a.hook, a.env)
    json.dump(props, open(a.out, 'w'))
    if a.fit:
        ep = dict(props['episode'])
        ep['plays'] = {k: v['id'] for k, v in PL.items()}
        json.dump(ep, open(a.fit, 'w'))
        json.dump(ep['words'], open(a.fit.replace('.json', '.words.json'), 'w'))
    print(json.dumps(meta))
