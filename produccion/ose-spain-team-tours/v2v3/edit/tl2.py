"""V002 Cinematic Documentary timeline (frames at 30 fps). Voice takes are placed whole, never retimed."""
FPS = 30
DUR_F = 1140                                   # 38.0 s = music edit length
# voice take placements (frame where the take's first sample plays)
VOICE = {'A01': 86, 'A02': 237, 'A03': 422, 'A04': 561, 'A05': 690, 'A06': 801, 'A07': 927, 'A08': 1006}
# (id, f_in, f_out, src, src_in_s, speed, zoom, (cx, cy) zoom centre in source px or None)
INTRO = {
 'A': [('s01', 0, 39, 'G4366', 0.00, 1.0, 1.0, None), ('s02', 39, 56, 'G4393', 1.00, 1.0, 1.0, None), ('s03', 56, 86, 'G4346', 0.60, 1.0, 1.0, None)],
 'B': [('s01', 0, 39, 'G4336', 0.20, 1.0, 1.0, None), ('s02', 39, 56, 'G4401', 0.40, 1.0, 1.0, None), ('s03', 56, 86, 'G4383', 0.00, 1.0, 1.0, None)],
 'C': [('s01', 0, 39, 'G4366', 0.00, 1.0, 1.0, None), ('s02', 39, 56, 'G4386', 0.30, 1.0, 1.0, None), ('s03', 56, 86, 'G4395', 0.40, 1.0, 1.0, None)],
 # chosen: A's contested layup (action from frame 1, OSE banner) + B's coach-and-team overhead + B's clean wide court for the title
 'D': [('s01', 0, 39, 'G4366', 0.00, 1.0, 1.0, None), ('s02', 39, 56, 'G4401', 0.40, 1.0, 1.0, None), ('s03', 56, 86, 'G4383', 0.00, 1.0, 1.0, None)],
}
BODY = [
 ('S1a',   86,  127, 'A01', None, 1.0, 1.0, None),      # What if your team's next
 ('S1b',  127,  161, 'G4384', 0.00, 1.0, 1.0, None),    # basketball experience was  (cut on music hit B at 5.37 s)
 ('S1c',  161,  208, 'G4396', 19.40, 1.0, 1.0, None),   # thousands of kilometers -> destination: OSE banner reveal
 ('S1d',  208,  237, 'A01', None, 1.0, 1.16, None),     # away from home?  (punch-in)
 ('S2a',  237,  263, 'A02', None, 1.0, 1.0, None),      # The best way for a
 ('S2b',  263,  305, 'G4346', 0.60, 1.0, 1.0, None),    # team to grow is to leave home,
 ('S2c',  305,  345, 'G4379', 4.30, 1.0, 1.0, None),    # face new opponents,
 ('S2d',  345,  378, 'G4350', 1.00, 1.0, 1.0, None),    # and experience a new
 ('S2e',  378,  422, 'G4342', 0.80, 1.0, 1.0, None),    # basketball culture.
 ('S3a',  422,  490, 'A03', None, 1.0, 1.0, None),      # That's the reason why we created the
 ('S3b',  490,  561, 'G4395', 0.40, 1.0, 1.0, None),    # E2A Spain Team Tours.  (title + lockup under the real OSE banner)
 ('S4a',  561,  600, 'G4331', 0.50, 1.0, 1.0, None),    # Training camps,
 ('S4b',  600,  639, 'G4356', 12.70, 1.0, 1.0, None),   # games against the Spanish teams,
 ('S4c',  639,  690, 'G4382', 0.667, 1.0, 1.0, None),    # and an international competition.
 ('S5a',  690,  721, 'A05', None, 1.0, 1.0, None),      # Every team is different,
 ('S5b',  721,  758, 'vid2', 0.60, 1.0, 1.0, None),     # so we design each program
 ('S5c',  758,  801, 'G4389', 2.30, 1.0, 1.0, None),    # around your players.
 ('S6a',  801,  856, 'A06', None, 1.0, 1.0, None),      # Because the best basketball experiences
 ('S6b',  856,  927, 'G4368', 2.08, 0.5, 1.0, None),    # aren't just about becoming BETTER PLAYERS (real 0.5x from 59.94 fps)
 ('S7a',  927,  963, 'A07', None, 1.0, 1.0, None),      # They're about becoming
 ('S7b',  963, 1006, 'G4352', 11.90, 1.0, 1.0, None),   # a BETTER TEAM.  (+ lift)
 ('S8a', 1006, 1047, 'A08', None, 1.0, 1.0, None),      # Bring your team to Spain.
 ('S8b', 1047, 1140, 'v3', 3.738, 0.5, 1.0, None),      # closing: real 0.5x swish, ball through the net on the climax (37.14 s)
]
def shots(intro='A'):
    return INTRO[intro] + BODY
