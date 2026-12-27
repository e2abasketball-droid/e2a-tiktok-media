"""V007: V006 montage with the new s2b (THE COURT BECOMES THE DESTINATION, same clip G4382, later moment) and every cut from
Marcos (s4a) to s7b 4 frames later, following the recovered end of "culture"; s7c/s7d/s8a/s8b stay on their V006 music accents.
V006 Signature Campaign montage (30 fps), from the V004/V005 montage. Concept: FROM INDIVIDUAL PLAYERS TO ONE TEAM.
Founder shots take their source time from the narration EDL (lip sync); every intra-take audio splice is covered by B-roll."""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voice_edl7 as V
FPS = 30; DUR_F = 1050          # 35.0 s
VOICE_TAKES = {'A01', 'A02', 'A03', 'A04', 'A05', 'A06', 'A07', 'A08'}
# (sid, frame_in, frame_out, src, src_in_s or None for founders, speed, zoom, center, note)
SHOTS = [
 # S1 opening (music protagonist): individual -> wide OSE court (E2A PRESENTS in the space, behind the players) -> rim
 ('s1a',   0,  24, 'G4386', 0.05, 1.0, 1.0, None, 'close 1v1 drive, real contact'),
 ('s1b',  24,  57, 'G4383', 0.00, 1.0, 1.0, None, 'high wide OSE court: E2A PRESENTS on the back wall, players in front'),
 ('s1c',  57,  77, 'G4366', 0.30, 0.5, 1.0, None, 'contested layup, real 0.5x (59.94p)'),
 # S2 hook
 ('s2a',  77, 160, 'A01', None, 1.0, 1.0, None, "Alfred: What if your team's next basketball experience was"),
 ('s2b', 160, 224, 'G4382', 172 / 30, 1.0, 1.0, None, 'thousands of kilometers away from home? the court lines become the Iberian coast, orange route lands on Barcelona'),
 # S3 Adria
 ('s3a', 224, 274, 'A02', None, 1.0, 1.0, None, 'Adria: The best way for a team to grow is to'),
 ('s3b', 274, 294, 'G4404', 8.70, 1.0, 1.0, None, 'leave home: team with bags walking in with the coach'),
 ('s3c', 294, 330, 'G4387', 12.00, 1.0, 1.0, None, 'face new opponents: real 1v1, type on the parquet'),
 ('s3d', 330, 360, 'vid3', 1.00, 1.0, 1.0, None, 'and experience a new: players listening to the coach'),
 ('s3e', 360, 397, 'G4350', 2.00, 1.0, 1.0, None, 'basketball culture: seated group, type on the wall behind the heads'),
 # S4 Marcos: anticipation on the overhead (covers the three splices incl. the V006 breath cut) -> hard cut on "Spain"
 ('s4a', 397, 429, 'A03', None, 1.0, 1.0, None, "Marcos: That's the reason why"),
 ('s4b', 429, 476, 'G4393', 2.00, 1.0, 1.0, None, 'we created the E-2-A: overhead, progressive anticipation (covers all A03 splices)'),
 ('s4c', 476, 511, 'A03', None, 1.0, 1.0, None, 'Marcos: SPAIN TEAM TOURS (reveal, option chosen from tests A-D)'),
 # S5 services (real footage, graphics only where they show what really happens)
 ('s5a', 511, 550, 'G4342', 0.90, 1.0, 1.0, None, 'TRAINING CAMPS: coach corrects the shot'),
 ('s5b', 550, 587, 'G4362', 2.00, 1.0, 1.0, None, 'GAMES AGAINST THE SPANISH TEAMS'),
 ('s5c', 587, 638, 'G4398', 0.90, 1.0, 1.0, None, 'AN INTERNATIONAL COMPETITION (illustration, intense collective play)'),
 # S6 Adria + whiteboard comes alive -> match to the real team from above
 ('s6a', 638, 664, 'A05', None, 1.0, 1.0, None, 'Adria: Every team is different,'),
 ('s6b', 664, 707, 'vid2', 0.60, 1.0, 1.0, None, 'so we design each program: whiteboard alive (names blurred)'),
 ('s6c', 707, 739, 'G4401', 0.40, 1.0, 1.0, None, 'around your players: coach + team from above'),
 # S7 better players -> better team
 ('s7a', 739, 789, 'A06', None, 1.0, 1.0, None, 'Alfred: Because the best basketball experiences'),
 ('s7b', 789, 819, 'G4377', 3.30, 1.0, 1.0, None, "aren't just about becoming: individual skill"),
 ('s7c', 819, 901, 'G4336', 0.10, 0.5, 1.0, None, 'BETTER PLAYERS: individual finish, speed ramp into real 0.5x'),
 ('s7d', 901, 925, 'G4352', 0.00, 1.0, 1.0, None, 'BETTER TEAM: teammates together (cut on the beat after "team"); "Bring" starts here (J-cut)'),
 # S8 invitation + final basket + lockup
 ('s8a', 925, 957, 'A08', None, 1.0, 1.0, None, 'Marcos: (Bring) your team to Spain'),
 ('s8b', 957, 1050, 'v3', 4.4953, 0.5, 1.0, None, 'final basket: swish on the music climax 32.595, lockup + CTA (V007: in-point 1 source frame earlier + STARTPTS fix = no duplicated first frame; frames 1+ identical to V006)'),
]
def founder_src_in(src, a):
    t = a / FPS; segs = [s for s in V.reel_segments() if s['take'] == src]
    for s in segs:
        if s['ra'] - 0.002 <= t <= s['rb']: return s['a'] + (t - s['ra']), s
    raise ValueError((src, a, t, segs))
def check():
    prev = 0; errs = []
    for sid, a, b, src, si, sp, z, c, note in SHOTS:
        if a != prev: errs.append(f'gap/overlap before {sid}: {prev}->{a}')
        prev = b
        if src in VOICE_TAKES:
            s0, seg = founder_src_in(src, a)
            if (b - 1) / FPS > seg['rb'] + 0.12: errs.append(f'{sid}: on-camera shot runs past its audio segment end ({(b-1)/FPS:.3f} > {seg["rb"]})')
    if prev != DUR_F: errs.append(f'end {prev} != {DUR_F}')
    # every interior splice must be under B-roll
    for s in V.reel_segments():
        if s['seg'] > 0:
            f = s['ra'] * FPS
            for sid, a, b, src, *_ in SHOTS:
                if a <= f < b and src == s['take']: errs.append(f'splice {s["take"]}#{s["seg"]} at {s["ra"]} is on camera in {sid}')
    return errs
def shots():
    for sid, a, b, src, si, sp, z, c, note in SHOTS:
        if src in VOICE_TAKES: si = founder_src_in(src, a)[0]
        yield sid, a, b, src, si, sp, z, c, note
if __name__ == '__main__':
    print('\n'.join(check()) or 'timeline OK')
    for s in shots(): print('%-4s %4d-%4d %5.2f-%5.2f %-6s src %.3f x%.1f  %s' % (s[0], s[1], s[2], s[1]/FPS, s[2]/FPS, s[3], s[4], s[5], s[8]))
