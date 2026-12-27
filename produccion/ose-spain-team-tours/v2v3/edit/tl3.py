"""V003 Cinematic Motion timeline: same voice placements and music as V002; picture changes = speed ramps,
founder->player match cut, integrated typography (applied by v3fx.py on top of these graded segments)."""
import tl2
FPS, DUR_F, VOICE = tl2.FPS, tl2.DUR_F, tl2.VOICE
# ramps: list of (t_out_s, speed) knots, linear in between; speed <= 1 on 59.94 fps sources = real frames only (no interpolation)
RAMP = {
 's01': [(0.0, 1.0), (0.40, 1.0), (0.62, 0.5), (1.30, 0.5)],     # contested drive at real speed, the leap in real 0.5x
 'S6b': [(0.0, 1.0), (0.10, 1.0), (0.32, 0.5), (2.40, 0.5)],     # takeoff at real speed, release and flight in real 0.5x
}
def shots():
    out = []
    for s in tl2.shots('D'):
        sid = s[0]
        if sid == 's01': out.append(('s01', 0, 39, 'G4366', 0.00, 'ramp', 1.0, None))
        elif sid == 'S6a':
            out.append(('S6a', 801, 826, 'A06', None, 1.0, 1.0, None))            # Because the best
            out.append(('S6m', 826, 856, 'FM4457', 1.45, 1.0, 1.0, None))         # Alfred rises into his own jump shot (silent clip)
        elif sid == 'S6b': out.append(('S6b', 856, 927, 'G4368', 2.62, 'ramp', 1.0, None))   # match cut: the player's takeoff
        else: out.append(s)
    return out
