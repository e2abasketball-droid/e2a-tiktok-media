#!/usr/bin/env python3
"""E2A SPORTS - BASKETBALL IQ - REBOUND IQ: READ. SEAL. ATTACK. (owner master prompt 2026-12-04 12:59Z). English, E2A only.
Plays (tactical/specs/_gen-rebound-iq.py, validated by tools/motion/motion_validate.py + tools/motion/rebound_audit.py):
  READY = reb-ready  X7 (6'7", navy, the E2A rebounder) reads the release, seals O9 (7'0") legally, attacks the ball at
                     the apex of a two-foot jump, two hands, chin, balanced landing.
  LATE  = reb-late   same shot and same rebound; X7 watches the ball, moves after the ring contact, O9 wins it.
  HEIGHTS = reb-heights  the two generic models side by side (no archival footage, no likeness).
Storyboard (~45 s, anchored to the Nathaniel take's words):
 01 HOOK     LATE: ball up, X7 standing and watching, freeze on "miss." -> STOP / WAITING FOR THE MISS.
 02 PROOF    HEIGHTS: 6'7" vs 7'0" pins, "NBA REBOUNDING LEADER / 7 SEASONS IN A ROW (1991-92 TO 1997-98)"
 03 EDGE     READY: X7 moves on the release (MOVES ON THE RELEASE)
 04 READ     READY: shot flight with the predicted path (E2A_ReboundTrajectory = rebArc), RELEASE / ANGLE / FLIGHT,
             likely area (E2A_ReboundZone = openSpace) on "hint" -- a hint, never a certainty
 05 SEAL     READY: side camera, turn + hold (E2A_SealPosition = hipMark + footprints = E2A_FootworkTrace), freeze on
             "No pushing. No grabbing." -> NO PUSH. NO HOLD. (legal contact: chest/back, arms inside the cylinder)
 06 ATTACK   READY: off the ring (rim flash), into its path, balanced two-foot jump, two hands (handRings), chin.
             Ball state chip (E2A_ReboundBallState): IN FLIGHT -> OFF THE RIM -> LOOSE -> SECURED
 07 DIFF     split (E2A_ReboundDecisionComparison): LATE top, READY bottom, same camera, same clock
 08 HEIGHT   READY freeze at the catch, HEIGHT HELPS. / ANTICIPATION + POSITION
 09 END      READ. SEAL. ATTACK. + 2026 logo; "That's Basketball IQ."
Hook variants (--hook A|B|C): A = "STOP waiting for the miss." (main), B / C reuse the alt-hook lines recorded at the end
of the SAME take (never a second take).
  python3 tactical/episodes/_gen-rebound-iq.py --words W.json --voice V --out props.json [--hook A] [--music M]"""
import argparse, json, os

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(D))
PL = {k: json.load(open(os.path.join(T, 'tactical', 'plays', f'{v}.json'))) for k, v in
      (('READY', 'reb-ready'), ('LATE', 'reb-late'), ('HEIGHTS', 'reb-heights'))}
M = PL['READY']['marks']
REL, RIM, TK, CATCH, LAND = M['release'], M['rim'], M['takeoff'], M['catch'], M['land']
GOLD, WHITE, RED, GREEN = '#C9A24D', '#FFFFFF', '#E5483A', '#3BC46B'

LINES = [('hook', 'STOP waiting for the miss.'),
         ('rodman', 'Dennis Rodman was six-foot-seven... and he led the NBA in rebounding seven seasons in a row.'),
         ('edge', 'His edge? He reacted before everyone else.'),
         ('read', 'First: READ. Watch the release, the angle, the flight. They hint where the ball might go.'),
         ('seal', 'Next: SEAL. Find your man, turn, and hold your spot. No pushing. No grabbing.'),
         ('attack', 'Then: ATTACK. As the ball comes off the rim, move into its path, jump with balance... and secure it with two hands.'),
         ('diff', 'Watch the difference. One player reacts late. The other wins the space first.'),
         ('height', 'Height helps. But anticipation and positioning change the battle.'),
         ('iq', "That's Basketball IQ.")]
ALT_BY_HOOK = [('A', 'STOP waiting for the miss.'), ('B', 'STOP trying to outjump everyone.'),
               ('C', 'How did a six-foot-seven player dominate seven-footers?')]
ALT = [('hookB', 'STOP trying to outjump everyone.'), ('hookC', 'How did a six-foot-seven player dominate seven-footers?')]
HOOK_TITLES = {'A': (['STOP', 'WAITING FOR', 'THE MISS.'], [2]), 'B': (['STOP', 'TRYING TO', 'OUTJUMP EVERYONE.'], [2]),
               'C': (["HOW DID 6'7\"", 'BEAT', 'SEVEN-FOOTERS?'], [2])}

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

# cameras (court: rim at (0, 1.575, 3.05), baseline y = 0; shooter O2 at the right wing (5.0, 6.0); battle at (-2.3, 2.3))
CAM_HOOK = orb([-0.2, 3.5, 1.5], 12.4, 62, 117, 50)
CAM_EDGE = orb([2.4, 4.4, 1.4], 11.0, 62, -63, 50)       # shooter, ball, X7 standing, O9, rim
CAM_READ = orb([0.2, 3.4, 2.0], 13.2, 66, -40, 50)       # the full flight: release -> rim -> landing area
CAM_SIDE = orb([-2.2, 2.4, 1.3], 7.2, 76, 120, 40)       # seal, side-on (the validated motion-proof angle)
CAM_ATK = orb([-1.6, 2.2, 1.9], 7.6, 72, 135, 44)        # rim + the jump + the catch
CAM_DIFF = orb([-2.3, 2.4, 1.6], 7.8, 70, 125, 42)       # same camera for LATE and READY
CAM_HT = orb([0.0, 8.0, 1.32], 5.6, 86, 180, 40)         # heights, front-on, chest height
CAM_FIN = orb([-2.1, 2.1, 1.6], 6.2, 80, 140, 40)        # the catch, close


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


def speeds(remap, lo=0.25, hi=1.25):
    for (a, pa, *_), (b, pb, *_) in zip(remap, remap[1:]):
        if pb != pa:
            sp = (pb - pa) / (b - a)
            assert lo <= sp <= hi, ('playback speed', a, b, sp)


def build(words, voice, music, hook='A', env='cinema'):
    lines = [('hook', dict(ALT_BY_HOOK)[hook])] + LINES[1:]
    W, n_main = line_words(words, lines)
    assert n_main == len(words), (n_main, len(words))
    s0 = lambda k: W[k][0]['start']
    e0 = lambda k: W[k][-1]['end']
    wd = lambda k, i: W[k][i]['start']
    we = lambda k, i: W[k][i]['end']
    t_end = r3(e0('iq') + 1.6)
    cuts = {'hook': 0.0, 'rodman': s0('rodman') - 0.12, 'edge': s0('edge') - 0.1, 'read': s0('read') - 0.1, 'seal': s0('seal') - 0.1,
            'attack': s0('attack') - 0.1, 'diff': s0('diff') - 0.1, 'height': s0('height') - 0.1, 'iq': s0('iq') - 0.15}
    order = list(cuts)
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    L = lambda k, i, sh: wd(k, i) - cuts[sh]
    Le = lambda k, i, sh: we(k, i) - cuts[sh]
    shots = []
    EV = {}

    # 01 HOOK (LATE): the ball goes up, X7 stands and watches; freeze on "miss." ----------------------------------------------------
    d = dur['hook']
    tfz = Le('hook', len(W['hook']) - 1, 'hook') - 0.1
    PFZ = 1.75                                                  # ball high in the air, X7 still watching
    rm = [[0, max(0.0, PFZ - tfz * 0.85)], [tfz, PFZ], [d, PFZ]]
    pfz = rm[1][1]
    EV['hook_freeze'] = tfz
    title, gold = HOOK_TITLES[hook]
    shots.append({'id': 'hook', 'name': f'01 HOOK {hook}', 'at': 0.0, 'play': 'LATE', 'remap': rm,
                  'camera': [key(0, CAM_HOOK), key(d, orb([0.2, 3.3, 1.5], 9.8, 63, 117, 50), 'inOut')],
                  'ov3': [ring('X7', 0.25, d, RED, 1.0, True),
                          {'type': 'rebArc', 't0': REL, 't1': RIM, 'ahead': 0.0, 'color': '#FFE3A3', 'size': 0.035, 'from': 0.0, 'to': r3(d)}],
                  'screen': [ttl(title, gold, 0.05, d, 250, 96), {'type': 'freeze', 'from': r3(tfz), 'to': r3(d)},
                             pin('X7', 'WAITING', tfz - 0.3, d, 'red', 42), {'type': 'punch', 'from': r3(tfz), 'to': r3(tfz + 0.25)}]})

    # 02 PROOF (HEIGHTS): the edge was not height --------------------------------------------------------------------------------
    d = dur['rodman']
    t67, t7 = L('rodman', 3, 'rodman'), L('rodman', 11, 'rodman')       # "six-foot-seven...", "seven seasons"
    shots.append({'id': 'rodman', 'name': '02 PROOF: Rodman 6\'7", 7 straight rebounding seasons', 'at': cuts['rodman'], 'play': 'HEIGHTS',
                  'remap': [[0, 0.2], [d, min(2.9, 0.2 + d * 0.4)]],
                  'camera': [key(0, orb([0.0, 8.0, 1.32], 6.6, 86, 180, 40)), key(d, CAM_HT, 'inOut')],
                  'ov3': [ring('X7', t67 - 0.1, d, GOLD, 1.0), ring('O9', t67 + 0.3, d, WHITE, 1.0)],
                  'screen': [ttl(['DENNIS RODMAN'], [0], 0.05, t7 - 0.1, 250, 100),
                             pin('X7', '6\'7"', t67 - 0.1, d, 'gold', 52), pin('O9', '7\'0"', t67 + 0.3, d, 'white', 52),
                             ttl(['NBA REBOUNDING LEADER', '7 SEASONS IN A ROW'], [1], t7 - 0.1, d, 230, 84),
                             chip('1991-92 TO 1997-98', t7 + 0.25, d, 'gold', 440, 44),
                             micro('Generic E2A players. Not archival footage.', 0.2, d, 1330)]})

    # 03 EDGE (READY): he moves on the release -----------------------------------------------------------------------------------
    d = dur['edge']
    tre = L('edge', 3, 'edge')                                          # "reacted"
    rm = [[0, REL - 0.45], [tre, REL], [d, min(REL + (d - tre) * 0.9, 1.55)]]      # stops before the seal (no spoiler)
    EV['release_edge'] = cuts['edge'] + tre
    shots.append({'id': 'edge', 'name': '03 EDGE: he reacted before everyone else', 'at': cuts['edge'], 'play': 'READY', 'remap': rm,
                  'camera': [key(0, CAM_EDGE), key(d, orb([1.6, 4.0, 1.4], 10.6, 63, -63, 50), 'inOut')],
                  'ov3': [ring('X7', 0.0, d, GOLD, 1.0, True), ring('O2', 0.0, tre + 0.4, WHITE, 0.9)],
                  'screen': [pin('O2', 'RELEASE', tre - 0.1, tre + 0.8, 'white', 40), chip('MOVES ON THE RELEASE', tre, d, 'gold', 330, 52),
                             {'type': 'flash', 'from': r3(tre), 'to': r3(tre + 0.2), 'strength': 0.25}]})

    # 04 READ (READY): the flight, the predicted path, the likely area ----------------------------------------------------------------
    d = dur['read']
    tr, ta, tf, th = L('read', 4, 'read'), L('read', 6, 'read'), L('read', 8, 'read'), L('read', 10, 'read')   # release, angle, flight, hint
    rm = [[0, max(0.0, REL - 0.65 * tr)], [tr, REL], [th, RIM - 0.25], [d, RIM - 0.25]]
    speeds(rm)
    EV['read_release'] = cuts['read'] + tr
    shots.append({'id': 'read', 'name': '04 READ: release, angle, flight', 'at': cuts['read'], 'play': 'READY', 'remap': rm,
                  'camera': [key(0, CAM_READ), key(d, orb([-0.4, 2.9, 2.0], 11.2, 66, -36, 50), 'inOut')],
                  'ov3': [ring('X7', 0.0, d, GOLD, 0.95),
                          {'type': 'rebArc', 't0': REL, 't1': CATCH, 'ahead': 0.35, 'color': GOLD, 'rim': True, 'from': r3(tr), 'to': r3(d)},
                          {'type': 'openSpace', 'at': [-2.0, 1.8], 'r': 1.15, 'rx': 1.5, 'angle': 0.5, 'color': GOLD, 'from': r3(th), 'to': r3(d)}],
                  'screen': [{'type': 'rewind', 'from': 0.0, 'to': 0.3}, sec('1', 'READ', 0.05, d), {'type': 'freeze', 'from': r3(th), 'to': r3(d)}, chip('RELEASE', tr, ta, 'white', 380, 48), chip('ANGLE', ta, tf, 'white', 380, 48),
                             chip('FLIGHT', tf, th, 'white', 380, 48), chip('A HINT, NOT A GUARANTEE', th, d, 'gold', 380, 44),
                             pin('X7', 'LIKELY AREA', th + 0.2, d, 'gold', 38)]})

    # 05 SEAL (READY): find, turn, hold; legal --------------------------------------------------------------------------------------
    d = dur['seal']
    tfind, tturn, thold, tnop = L('seal', 2, 'seal'), L('seal', 5, 'seal'), L('seal', 7, 'seal'), L('seal', 11, 'seal')
    seal_frz = 1.95
    rm = [[0, 0.95], [tturn, 1.5], [thold + 0.25, seal_frz], [d, seal_frz]]
    speeds(rm, 0.2, 1.25)
    shots.append({'id': 'seal', 'name': '05 SEAL: find your man, turn, hold your spot', 'at': cuts['seal'], 'play': 'READY', 'remap': rm,
                  'camera': [key(0, orb([-2.5, 2.9, 1.3], 9.8, 74, 110, 42)), key(tturn, CAM_SIDE, 'inOut'), key(d, orb([-2.2, 2.4, 1.3], 6.8, 77, 122, 40), 'inOut')],
                  'ov3': [ring('X7', 0.0, d, GOLD, 1.0), ring('O9', tfind, d, WHITE, 0.95),
                          {'type': 'print', 'player': 'X7', 'n': 4, 'color': GOLD, 'opacity': 0.8, 'from': r3(tturn), 'to': r3(d)},
                          {'type': 'hipMark', 'player': 'X7', 'color': GOLD, 'from': r3(thold), 'to': r3(d)}],
                  'screen': [{'type': 'rewind', 'from': 0.0, 'to': 0.3}, sec('2', 'SEAL', 0.05, d), pin('O9', 'YOUR MAN', tfind, tturn + 0.2, 'white', 40),
                             chip('TURN', tturn, thold, 'white', 380, 48), chip('HOLD YOUR SPOT', thold, tnop, 'gold', 380, 48),
                             {'type': 'freeze', 'from': r3(inv(rm, seal_frz)), 'to': r3(d)},
                             chip('NO PUSH.  NO HOLD.', tnop - 0.05, d, 'gold', 380, 50),
                             micro('Legal box-out: body position, arms inside your cylinder.', tnop + 0.2, d)]})

    # 06 ATTACK (READY): off the rim, into its path, balance, two hands --------------------------------------------------------------
    d = dur['attack']
    tcome = L('attack', 6, 'attack') - 0.2
    toff, tpath, tbal, ttwo = L('attack', 8, 'attack'), L('attack', 12, 'attack'), L('attack', 15, 'attack'), L('attack', 20, 'attack')
    rm = [[0, seal_frz], [tcome, seal_frz], [toff, RIM], [tpath, 2.22], [tbal, TK], [ttwo, CATCH + 0.02], [d, min(PL['READY']['duration'], LAND + 0.55)]]
    speeds(rm, 0.1, 1.25)
    t_rim, t_catch, t_land = inv(rm, RIM), inv(rm, CATCH), inv(rm, LAND)
    EV.update(rim=cuts['attack'] + t_rim, catch=cuts['attack'] + t_catch, land=cuts['attack'] + t_land)
    shots.append({'id': 'attack', 'name': '06 ATTACK: into its path, balance, two hands', 'at': cuts['attack'], 'play': 'READY', 'remap': rm,
                  'camera': [key(0, CAM_SIDE), key(toff, CAM_ATK, 'inOut'), key(t_catch, CAM_FIN, 'inOut'), key(d, CAM_FIN)],
                  'ov3': [ring('X7', 0.0, d, GOLD, 1.0),
                          {'type': 'rebArc', 't0': RIM, 't1': CATCH, 'ahead': 0.25, 'color': GOLD, 'rim': True, 'from': r3(max(0, t_rim - 0.3)), 'to': r3(t_catch + 0.4)},
                          {'type': 'handRing', 'player': 'X7', 'hand': 0, 'color': GOLD, 'from': r3(t_catch - 0.1), 'to': r3(t_land)},
                          {'type': 'handRing', 'player': 'X7', 'hand': 1, 'color': GOLD, 'from': r3(t_catch - 0.1), 'to': r3(t_land)}],
                  'screen': [sec('3', 'ATTACK', 0.05, d), {'type': 'freeze', 'from': 0.0, 'to': r3(tcome)},
                             {'type': 'hud', 'tag': 'BALL', 'text': 'IN FLIGHT', 'from': 0.0, 'to': r3(t_rim), 'y': 470},
                             {'type': 'hud', 'tag': 'BALL', 'text': 'OFF THE RIM', 'from': r3(t_rim), 'to': r3(t_rim + 0.6), 'y': 470},
                             {'type': 'hud', 'tag': 'BALL', 'text': 'LOOSE', 'from': r3(t_rim + 0.6), 'to': r3(t_catch), 'y': 470},
                             {'type': 'hud', 'tag': 'BALL', 'text': 'SECURED', 'from': r3(t_catch), 'to': r3(d), 'y': 470},
                             chip('INTO ITS PATH', tpath, tbal, 'white', 380, 48), chip('BALANCE', tbal, ttwo, 'white', 380, 48),
                             chip('TWO HANDS', ttwo, d, 'gold', 380, 52)]})

    # 07 DIFF: LATE (top) vs READY (bottom), same camera, same clock --------------------------------------------------------------
    d = dur['diff']
    tlate, tother = L('diff', 3, 'diff'), L('diff', 8, 'diff')
    rm = [[0, REL + 0.1], [d, min(3.35, REL + 0.1 + d * 0.62)]]
    speeds(rm, 0.2, 1.0)
    shots.append({'id': 'diff', 'name': '07 DIFF: late vs ready', 'at': cuts['diff'], 'play': 'LATE', 'remap': rm,
                  'camera': [key(0, CAM_DIFF), key(d, CAM_DIFF)],
                  'ov3': [ring('X7', 0.0, d, RED, 1.0)],
                  'split': {'play': 'READY', 'remap': rm, 'camera': [key(0, CAM_DIFF), key(d, CAM_DIFF)], 'ratio': 0.5, 'seam': 'brand',
                            'ov3': [ring('X7', 0.0, d, GOLD, 1.0)]},
                  'screen': [chip('LATE', 0.1, d, 'red', 120, 46), chip('READY', 0.1, d, 'gold', 1080, 46),
                             chip('REACTS LATE', tlate, tother, 'red', 820, 44), chip('WINS THE SPACE FIRST', tother, d, 'gold', 1700, 44)]})

    # 08 HEIGHT: the catch over the taller player ---------------------------------------------------------------------------------
    d = dur['height']
    tbut = L('height', 2, 'height')
    rm = [[0, CATCH - 0.25], [0.35, CATCH], [d, CATCH]]
    shots.append({'id': 'height', 'name': '08 HEIGHT HELPS. POSITION WINS.', 'at': cuts['height'], 'play': 'READY', 'remap': rm,
                  'camera': [key(0, CAM_FIN), key(d, orb([-2.1, 2.1, 1.7], 6.4, 82, 150, 40), 'linear')],
                  'ov3': [ring('X7', 0.0, d, GOLD, 1.0), ring('O9', 0.0, d, WHITE, 0.95)],
                  'screen': [{'type': 'freeze', 'from': 0.35, 'to': r3(d)}, ttl(['HEIGHT HELPS.'], [], 0.05, tbut - 0.05, 250, 100),
                             ttl(['ANTICIPATION', '+ POSITION'], [0, 1], tbut - 0.05, d, 250, 100),
                             pin('X7', '6\'7"', 0.4, d, 'gold', 42), pin('O9', '7\'0"', 0.4, d, 'white', 42)]})

    # 09 END ------------------------------------------------------------------------------------------------------------------------
    d = dur['iq']
    shots.append({'id': 'iq', 'name': "09 END: That's Basketball IQ.", 'at': cuts['iq'], 'play': 'READY', 'remap': [[0, LAND + 0.4], [d, LAND + 0.4]],
                  'camera': [key(0, orb([-2.1, 2.1, 1.4], 7.0, 80, 140, 40)), key(d, orb([-2.1, 2.1, 1.4], 7.6, 80, 145, 40), 'linear')],
                  'ov3': [ring('X7', 0.0, d, GOLD, 1.0)],
                  'screen': [{'type': 'freeze', 'from': 0.0, 'to': r3(d)}, ttl(['READ.', 'SEAL.', 'ATTACK.'], [2], 0.05, d, 250, 112),
                             chip('BASKETBALL IQ', 0.25, d, 'gold', 720, 52), {'type': 'logo', 'big': True, 'y': 1300, 'from': 0.4, 'to': r3(d)}]})

    kw = ['STOP', 'miss.', 'six-foot-seven...', 'seven', 'edge?', 'reacted', 'READ.', 'release,', 'angle,', 'flight.', 'hint', 'SEAL.',
          'turn,', 'hold', 'No', 'ATTACK.', 'rim,', 'path,', 'balance...', 'two', 'hands.', 'difference.', 'late.', 'space', 'Height',
          'anticipation', 'positioning', 'IQ.']
    lines_used = [t for _, t in lines]
    ep = {'id': f'e2a-rebound-iq-v1-hook{hook}', 'title': 'REBOUND IQ: READ. SEAL. ATTACK.', 'fps': 30, 'voice': voice,
          'tail': r3(t_end - e0('iq')), 'autoSfx': False, 'pinV2': True, 'env': env, 'athleteRenderer': 'v33',
          'words': [w for k, _ in lines for w in W[k]], 'subtitleGroups': [len(t.split()) for t in lines_used], 'subtitleBlock': True,
          'subtitleCommas': True, 'subtitleY': 1420, 'subtitleHide': [[r3(cuts['diff']), r3(cuts['height'])], [r3(cuts['iq']), t_end]], 'keywords': kw, 'gradeBottom': 0.3, 'shots': shots, 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    ev = {'hook_freeze': r3(EV['hook_freeze']), 'release_edge': r3(EV['release_edge']), 'read_release': r3(EV['read_release']),
          'rim': r3(EV['rim']), 'catch': r3(EV['catch']), 'land': r3(EV['land']), 'end_card': r3(cuts['iq'])}
    return {'episode': ep}, {'duration': t_end, 'cuts': {k: r3(v) for k, v in cuts.items()}, 'dur': dur, 'events': ev}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', required=True)
    ap.add_argument('--voice', default='rebound-iq/voice.mix.wav')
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
