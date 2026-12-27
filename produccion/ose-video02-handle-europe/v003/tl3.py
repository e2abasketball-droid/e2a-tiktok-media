"""V003 shot lists (30 fps). (id, reel_in, reel_out, src, src_in, speed, mode)  mode: '' | 'freeze' (hold src_in frame) | 'endbg'"""
FPS = 30
DL = '/tmp/ose6/dl/'
SRC = {k: DL + v for k, v in {
    '4342': 'G_DSCF4342.MP4', '4350': 'G_DSCF4350.MP4', '4352': 'G_DSCF4352.MP4', '4362': 'G_DSCF4362.MP4',
    '4364': 'G_DSCF4364.MP4', '4366': 'G_DSCF4366.MP4', '4368': 'G_DSCF4368.MP4', '4379': 'G_DSCF4379.MP4',
    '4382': 'G_DSCF4382.MP4', '4385': 'G_DSCF4385.MP4', '4386': 'G_DSCF4386.MP4', '4387': 'G_DSCF4387.MP4',
    '4389': 'G_DSCF4389.MP4', '4396': 'G_DSCF4396.MP4', '4402': 'G_DSCF4402.MP4', '4404': 'G_DSCF4404.MP4',
    '4405': 'G_DSCF4405.MP4', 'vid3': 'G_vid3.MP4', 'Pv3': 'P_v3.MP4', '4389b': 'G_DSCF4389.MP4'}.items()}
SRC['ALFRED'] = '/tmp/ose6/src/alfred.mp4'
SRC['ADRIA'] = '/tmp/ose6/src/adria.mp4'


# V003: one edit for both versions (A Signature Cinematic / B Advanced Motion differ in graphics + transitions only).
# Voice = V002A hybrid bus shifted +0.50 s (Nathaniel from 3.90, Alfred 6.25-8.80, Adria 26.95-28.71); music cuts on 96 BPM beats (0.5 + 0.625k).
VOFF = 0.50
A_VOICE = [('nat', 0.00, 2.24, 3.90), ('alfred', 3.17, 5.72, 6.25), ('nat', 4.95, 22.10, 9.30),
           ('adria', 1.54, 3.30, 26.95), ('nat', 22.28, 25.86, 29.05)]
S = [
    ('o1', 0.000, 1.125, '4385', 0.00, 1.0, ''),     # crossover (change of direction)
    ('o2', 1.125, 1.750, '4364', 1.55, 1.0, ''),     # quick pass in traffic
    ('o3', 1.750, 2.375, '4366', 0.40, 0.5, ''),     # the leap, real 0.5x
    ('o4', 2.375, 3.900, 'Pv3', 0.00, 1.0, ''),      # BALL REVEAL: real ball flies through the net on the music drop (3.25)
    ('s2', 3.900, 6.050, '4386', 0.00, 1.0, ''),     # HOME COURT: 1v1 from above, text on the floor
    ('s3', 6.050, 8.950, 'ALFRED', 2.97, 1.0, ''),   # Alfred sync (src 3.17 = reel 6.25)
    ('s4', 8.950, 10.600, '4387', 11.10, 1.0, ''),   # NEW OPPONENTS: #9 attacks, #23 defends
    ('s4b', 10.600, 12.000, '4389', 1.00, 1.0, ''),  # different systems: coach teaching the 1v1
    ('s5', 12.000, 13.750, '4379', 4.00, 0.0, 'ramp'),  # UNDER PRESSURE: 1x -> 0.5x real slow motion -> 1x
    ('s6', 13.750, 15.650, '4352', 11.50, 0.75, ''),   # BETTER: the team laughing together
    ('s7', 15.650, 17.750, '4396', 21.85, 1.0, ''),    # E2A x OSE BARCELONA on the real wall under the OSE banner
    ('s8', 17.750, 19.050, '4404', 3.40, 1.0, ''),     # arrival handshake
    ('s8b', 19.050, 21.050, '4402', 6.00, 1.0, ''),    # SPAIN on the floor (elevated wide)
    ('t1', 21.050, 22.000, '4342', 0.20, 1.0, ''),     # TRAIN: coach + shooting drill
    ('t2', 22.000, 23.767, '4362', 7.60, 1.0, ''),     # COMPETE: #71 rises under the OSE banner
    ('t3', 23.767, 26.450, '4350', 1.667, 1.0, ''),     # EXPERIENCE: team listening to the coach
    ('s10', 26.450, 28.800, 'ADRIA', 1.04, 1.0, ''),   # Adria sync (src 1.54 = reel 26.95)
    ('s11', 28.800, 30.700, '4404', 8.60, 1.0, ''),    # walking out together
    ('s11b', 30.700, 32.700, 'Pv3', 4.18, 0.5, ''),    # echo of the opening: a second real make through the same net, 0.5x (src 8.4-9.2 is a MISS: never use)
    ('end', 32.700, 36.500, 'Pv3', 5.18, 0.5, ''),     # CTA plate (blur/darken in gfx)
]
SHOTS = {'A': S, 'B': S}
DUR = {'A': 36.5, 'B': 36.5}
RAMP = {'s5': [(0.0, 0.55, 1.0), (0.55, 1.45, 0.5), (1.45, 1.75, 1.0)]}   # (reel_from, reel_to, speed) inside the shot

def frames(V):
    return [(s[0], round(s[1] * FPS), round(s[2] * FPS)) + s[3:] for s in SHOTS[V]]

if __name__ == '__main__':
    fr = frames('A'); prev = 0
    for f in fr:
        assert f[1] == prev, f; prev = f[2]
    assert prev == round(DUR['A'] * FPS), prev
    print(len(fr), 'shots', prev, 'frames OK')
