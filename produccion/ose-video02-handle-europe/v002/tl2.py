"""V002 shot lists (30 fps). (id, reel_in, reel_out, src, src_in, speed, mode)  mode: '' | 'freeze' (hold src_in frame) | 'endbg'"""
FPS = 30
DL = '/tmp/ose6/dl/'
SRC = {k: DL + v for k, v in {
    '4342': 'G_DSCF4342.MP4', '4350': 'G_DSCF4350.MP4', '4352': 'G_DSCF4352.MP4', '4362': 'G_DSCF4362.MP4',
    '4364': 'G_DSCF4364.MP4', '4366': 'G_DSCF4366.MP4', '4368': 'G_DSCF4368.MP4', '4379': 'G_DSCF4379.MP4',
    '4382': 'G_DSCF4382.MP4', '4385': 'G_DSCF4385.MP4', '4386': 'G_DSCF4386.MP4', '4387': 'G_DSCF4387.MP4',
    '4389': 'G_DSCF4389.MP4', '4396': 'G_DSCF4396.MP4', '4402': 'G_DSCF4402.MP4', '4404': 'G_DSCF4404.MP4',
    '4405': 'G_DSCF4405.MP4', 'vid3': 'G_vid3.MP4', 'Pv3': 'P_v3.MP4'}.items()}
SRC['ALFRED'] = '/tmp/ose6/src/alfred.mp4'
SRC['ADRIA'] = '/tmp/ose6/src/adria.mp4'

# ---------------- V002-B  ELITE SPORTS CAMPAIGN (continuous Nathaniel take at reel 2.90) ----------------
N_OFF_B = 2.90
B = [
    ('b01', 0.00, 0.55, '4386', 0.95, 1.0, ''),      # cold open: close 1v1, ball low
    ('b02', 0.55, 1.10, '4379', 4.55, 1.0, ''),      # #71 attacks the outstretched defender
    ('b03', 1.10, 2.00, '4385', 0.70, 1.333, ''),    # crossover -> jumper -> natural whip pan up to the rim
    ('b04', 2.00, 2.75, 'Pv3', 0.50, 0.5, ''),       # match cut: ball drops through the net (OSE banner), real 2x slow motion
    ('b05', 2.75, 4.85, '4368', 0.70, 1.0, ''),      # "win at home": drive + layup under the OSE banner
    ('b06', 4.85, 5.85, '4366', 0.05, 0.5, ''),      # change of rhythm: slow-motion leap at the rim
    ('b06f', 5.85, 6.55, '4366', 0.55, 0.0, 'freeze'),  # cinematic freeze + title WHAT IF THE GAME CHANGES?
    ('b07', 6.55, 7.55, '4352', 7.55, 1.0, ''),      # intense: defender bursts into the lens
    ('b08', 7.55, 8.75, '4387', 11.30, 1.0, ''),     # New opponents: 1v1 face-up
    ('b09', 8.75, 9.95, 'vid3', 1.30, 1.0, ''),      # Different systems: coach and group
    ('b10', 9.95, 11.85, '4364', 1.85, 1.0, ''),     # Decisions under pressure: pass (tracked)
    ('b11', 11.85, 13.85, '4352', 11.50, 0.75, ''),  # That's what makes you better: teammates, breath
    ('b12', 13.85, 15.00, 'Pv3', 4.45, 0.5, ''),     # Together with OSE Barcelona: swish under the real OSE banner + logo reveal
    ('b13', 15.00, 16.95, '4404', 3.50, 1.0, ''),    # E2A is bringing international teams: arrival, handshake
    ('b14', 16.95, 19.25, '4382', 1.00, 1.0, ''),    # to Spain: elevated wide + Spain map
    ('b15', 19.25, 20.30, '4389', 1.00, 1.0, ''),    # TRAIN: coach 1v1 with a player
    ('b16', 20.30, 22.30, '4362', 7.50, 1.0, ''),    # COMPETE: game, shot under the OSE banner
    ('b17', 22.30, 24.70, '4350', 2.00, 1.0, ''),    # EXPERIENCE: the whole team with the coach
    ('b18', 24.70, 26.45, '4404', 8.60, 1.0, ''),    # Bring your team to Spain: walking together
    ('b19', 26.45, 28.30, '4387', 13.00, 0.5, ''),   # Take on the European challenge: slow-motion defence
    ('b20', 28.30, 34.00, 'Pv3', 7.00, 0.5, 'endbg'),  # end card plate
]

# ---------------- V002-A  CINEMATIC DOCUMENTARY (hybrid: Nathaniel + Alfred + Adria) ----------------
# voice events: (kind, file_in, file_out, reel_at)
A_VOICE = [('nat', 0.00, 2.24, 3.40), ('alfred', 3.17, 5.72, 5.75), ('nat', 4.95, 22.10, 8.80),
           ('adria', 1.54, 3.30, 26.45), ('nat', 22.28, 25.86, 28.55)]
A = [
    ('a01', 0.00, 1.30, 'Pv3', 0.25, 0.5, ''),       # quiet open: ball through the net
    ('a02', 1.30, 2.40, '4385', 0.00, 1.0, ''),      # crossover + jumper
    ('a03', 2.40, 3.40, '4405', 1.30, 1.0, ''),      # layup drops through the net
    ('a04', 3.40, 5.55, '4368', 0.65, 1.0, ''),      # "Your team knows how to win at home"
    ('a05', 5.55, 8.45, 'ALFRED', 2.97, 1.0, ''),    # Alfred on camera, sync (src 3.17 = reel 5.75)
    ('a06', 8.45, 10.10, '4386', 0.90, 1.0, ''),     # New opponents
    ('a07', 10.10, 11.50, '4389', 1.00, 1.0, ''),    # Different systems: coach teaching 1v1
    ('a08', 11.50, 13.25, '4379', 3.75, 1.0, ''),    # Decisions under pressure
    ('a09', 13.25, 15.15, '4352', 11.50, 0.75, ''),  # That's what makes you better
    ('a10', 15.15, 17.25, '4396', 21.20, 1.0, ''),   # Together with OSE Barcelona: camera finds the real OSE banner
    ('a11', 17.25, 19.65, '4404', 3.40, 1.0, ''),    # E2A is bringing international teams: arrival
    ('a12', 19.65, 20.55, '4402', 5.00, 1.0, ''),    # to Spain: elevated wide
    ('a13', 20.55, 21.50, '4342', 0.20, 1.0, ''),    # Train together
    ('a14', 21.50, 23.60, '4362', 7.60, 1.0, ''),    # Compete against local clubs
    ('a15', 23.60, 25.95, '4350', 2.00, 1.0, ''),    # Experience a different basketball culture
    ('a16', 25.95, 28.30, 'ADRIA', 1.04, 1.0, ''),   # Adria on camera, sync (src 1.54 = reel 26.45)
    ('a17', 28.30, 30.20, '4404', 8.60, 1.0, ''),    # Bring your team to Spain
    ('a18', 30.20, 32.20, '4366', 0.05, 0.5, ''),    # Take on the European challenge
    ('a19', 32.20, 37.00, '4405', 4.00, 0.5, 'endbg'),  # end card plate
]
SHOTS = {'A': A, 'B': B}
DUR = {'A': 37.0, 'B': 34.0}

def frames(V):
    out = []
    for s in SHOTS[V]:
        out.append((s[0], round(s[1] * FPS), round(s[2] * FPS)) + s[3:])
    return out

if __name__ == '__main__':
    for V in 'AB':
        fr = frames(V); prev = 0
        for f in fr:
            assert f[1] == prev, (V, f); prev = f[2]
        assert prev == round(DUR[V] * FPS), (V, prev)
        print(V, len(fr), 'shots', prev, 'frames OK')
