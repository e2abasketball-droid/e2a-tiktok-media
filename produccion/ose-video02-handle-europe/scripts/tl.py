"""Shot lists for Version A (Cinematic Documentary) and Version B (High Retention). 30 fps, 1080x1920.
Each shot: (id, reel_in_s, reel_out_s, source, src_in_s, speed, zoom, (cx,cy) or None, note/category)."""
FPS = 30
D = '/tmp/ose6/dl/'
SRC = {'ADRIA': '/tmp/ose6/src/adria.mp4', 'ALFRED': '/tmp/ose6/src/alfred.mp4'}
def path(s): return SRC.get(s, D + s + '.MP4')
N_OFF_A = 7.35          # Nathaniel take time 0 at reel 7.35 (whole take, continuous)
A = [
 ('a01', 0.00, 0.90, 'G_DSCF4366', 0.00, 1.0, 1.00, None, 'Hook: contested layup, OSE banner'),
 ('a02', 0.90, 2.80, 'ADRIA',      1.47, 1.0, 1.10, (540, 820), 'Real people: Adria on camera'),
 ('a03', 2.80, 4.30, 'FM_DSCF4457', 0.80, 1.0, 1.00, None, 'Alfred shooting (J-cut under his VO)'),
 ('a04', 4.30, 7.10, 'ALFRED',     2.61, 1.0, 1.10, (540, 860), 'Alfred on camera'),
 ('a05', 7.10, 9.30, 'G_DSCF4384', 2.00, 1.0, 1.00, None, 'Your team at home: team drill overhead'),
 ('a06', 9.30, 11.85, 'G_DSCF4383', 0.00, 1.0, 1.00, None, 'Europe plays a different game: wide court'),
 ('a07', 11.85, 13.30, 'G_DSCF4401', 0.40, 1.0, 1.00, None, 'Different systems: coach + team overhead'),
 ('a08', 13.30, 14.60, 'G_DSCF4397', 1.50, 1.0, 1.00, None, 'Faster decisions: 1v1 read'),
 ('a09', 14.60, 15.95, 'G_DSCF4368', 1.70, 1.0, 1.00, None, 'Bigger challenge: contested layup'),
 ('a10', 15.95, 18.10, 'P_v3',       3.40, 1.0, 1.00, None, 'Not about points: clean swish lands on "score"'),
 ('a11', 18.10, 19.75, 'P_DSCF4408', 2.00, 1.0, 1.00, None, 'Adapt'),
 ('a12', 19.75, 20.70, 'G_DSCF4385', 0.20, 1.0, 1.00, None, 'Decide'),
 ('a13', 20.70, 22.00, 'G_DSCF4342', 1.00, 1.0, 1.00, None, 'Compete: duel at the rim, OSE banner'),
 ('a14', 22.00, 24.30, 'G_DSCF4404', 3.00, 1.0, 1.00, None, 'Together: arrival with backpacks'),
 ('a15', 24.30, 26.95, 'G_vid1',     1.00, 1.0, 1.00, None, 'International teams in Spain: OSE court'),
 ('a16', 26.95, 28.00, 'G_DSCF4346', 0.60, 1.0, 1.00, None, 'Train together'),
 ('a17', 28.00, 29.70, 'G_DSCF4402', 6.00, 1.0, 1.00, None, 'Face local Spanish clubs'),
 ('a18', 29.70, 31.85, 'G_DSCF4391', 2.00, 1.0, 1.00, None, 'Live European basketball: backlit silhouettes'),
 ('a19', 31.85, 33.80, 'G_vid3',     1.00, 1.0, 1.00, None, 'Bring your team: group with coach'),
 ('a20', 33.80, 38.00, 'G_DSCF4383', 4.00, 0.5, 1.00, None, 'End card background (slow, darkened)'),
]
N_OFF_B = -2.36         # main block N 10.96-22.36 at reel 8.60-20.00
B = [
 ('b01', 0.00, 0.60, 'G_DSCF4368', 2.20, 0.5, 1.00, None, 'Hook: layup, real slow motion'),
 ('b02', 0.60, 1.20, 'P_v2',        1.00, 1.0, 1.00, None, 'Shooter'),
 ('b03', 1.20, 1.90, 'FM_DSCF4457', 1.45, 1.0, 1.00, None, 'Alfred shooting'),
 ('b04', 1.90, 4.45, 'ALFRED',      2.91, 1.0, 1.10, (540, 860), 'Alfred on camera'),
 ('b05', 4.45, 5.50, 'G_DSCF4401',  0.40, 1.0, 1.00, None, 'Different systems'),
 ('b06', 5.50, 6.75, 'G_DSCF4397',  1.50, 1.0, 1.00, None, 'Faster decisions'),
 ('b07', 6.75, 8.45, 'G_DSCF4366',  0.00, 0.5, 1.00, None, 'A bigger challenge (slow motion)'),
 ('b08', 8.45, 9.65, 'P_v2',        4.00, 1.0, 1.00, None, 'How fast'),
 ('b09', 9.65, 10.25, 'P_DSCF4410', 2.00, 1.0, 1.00, None, 'Adapt'),
 ('b10', 10.25, 10.95, 'G_DSCF4385', 0.20, 1.0, 1.00, None, 'Decide'),
 ('b11', 10.95, 12.30, 'P_v3',       3.80, 1.0, 1.00, None, 'Compete: swish'),
 ('b12', 12.30, 14.60, 'G_DSCF4404', 3.00, 1.0, 1.00, None, 'Together: arrival'),
 ('b13', 14.60, 17.30, 'G_DSCF4342', 1.00, 1.0, 1.00, None, 'OSE court duel'),
 ('b14', 17.30, 18.40, 'G_DSCF4384', 6.00, 1.0, 1.00, None, 'Train together'),
 ('b15', 18.40, 20.10, 'G_DSCF4397', 15.0, 1.0, 1.00, None, 'Face local Spanish clubs'),
 ('b16', 20.10, 22.10, 'ADRIA',      1.37, 1.0, 1.10, (540, 820), 'Adria on camera: closing question'),
 ('b17', 22.10, 24.10, 'G_DSCF4350', 1.00, 1.0, 1.00, None, 'Bring your team: team together'),
 ('b18', 24.10, 31.00, 'G_DSCF4390', 1.00, 0.5, 1.00, None, 'End card background'),
]
VERS = {'A': A, 'B': B}
