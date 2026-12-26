# E2A x OSE BARCELONA - Spain Team Tours V001 - master timeline (seconds, 30 fps output)
FPS = 30
DUR = 34.5
SRC = {
 'A01': '/tmp/ose/voice_src/01_Alfred_Hook.mp4', 'A02': '/tmp/ose/voice_src/02_Adria_Basketball_Culture.mp4',
 'A03': '/tmp/ose/voice_src/03_Marcos_Team_Tours.mp4', 'A04': '/tmp/ose/voice_src/04_Alfred_Experience.mp4',
 'A05': '/tmp/ose/voice_src/05_Adria_Custom_Program.mp4', 'A06': '/tmp/ose/voice_src/06_Alfred_Better_Players.mp4',
 'A07': '/tmp/ose/voice_src/07_Adria_Better_Team.mp4', 'A08': '/tmp/ose/voice_src/08_Marcos_Bring_Your_Team.mp4',
 'V1': '/tmp/ose/footage/V1.MP4', 'v2': '/tmp/ose/footage/v2.MP4', 'v3': '/tmp/ose/footage/v3.MP4', 'v4': '/tmp/ose/footage/v4.MP4',
 'v5': '/tmp/ose/footage/v5.MP4', 'vid1': '/tmp/ose/footage/vid1.MP4', 'vid2': '/tmp/ose/footage/vid2.MP4', 'vid3': '/tmp/ose/footage/vid3.MP4',
}
# voice takes: (take, global start). Each take is used whole (no internal edits).
VOICE = [('A01', 0.00), ('A02', 5.00), ('A03', 11.05), ('A04', 16.00), ('A05', 20.07), ('A06', 23.59), ('A07', 27.59), ('A08', 30.25)]
# shots: (id, global in, global out, source, source in, speed)
import os
HOOK = os.environ.get('HOOK', 'A')
if HOOK == 'A':   # cut to the action on "next": Alfred 1.08 s, V1 make, Alfred delivers the distance line
    HOOK_SHOTS = [('s01', 0.000, 1.080, 'A01', 0.000, 1.0), ('s02', 1.080, 2.780, 'V1', 0.000, 1.0), ('s03', 2.780, 5.000, 'A01', 2.780, 1.0)]
else:             # brief composition on Alfred first (0-2.78), V1 make on "thousands of kilometers"
    HOOK_SHOTS = [('s01', 0.000, 2.780, 'A01', 0.000, 1.0), ('s02', 2.780, 4.070, 'V1', 0.300, 1.0), ('s03', 4.070, 5.000, 'A01', 4.070, 1.0)]
# shots: (id, global in, global out, source, source in, speed)
SHOTS = HOOK_SHOTS + [
 ('s04', 5.000, 6.660, 'A02', 0.000, 1.0),
 ('s05', 6.660, 7.240, 'v5', 0.050, 1.0),
 ('s06', 7.240, 8.400, 'vid1', 6.000, 1.0),
 ('s07', 8.400, 9.300, 'A02', 3.400, 1.0),
 ('s08', 9.300, 11.067, 'vid3', 6.200, 1.0),
 ('s09', 11.067, 13.250, 'A03', 0.000, 1.0),
 ('s10', 13.250, 16.000, 'v4', 0.600, 1.0),
 ('s11', 16.000, 17.310, 'vid1', 1.700, 1.0),
 ('s12', 17.310, 20.067, 'A04', 1.310, 1.0),
 ('s13', 20.067, 21.080, 'A05', 0.000, 1.0),
 ('s14', 21.080, 22.300, 'vid2', 2.330, 1.0),
 ('s15', 22.300, 23.600, 'A05', 2.230, 1.0),
 ('s16', 23.600, 25.410, 'A06', 0.000, 1.0),
 ('s17', 25.410, 26.200, 'v2', 3.950, 0.5),   # cut after 'about' (26.18)
 ('s18', 26.200, 27.600, 'v3', 4.175, 0.5),   # +0.025 src keeps the swish on the same frame
 ('s19', 27.600, 28.270, 'A07', 0.000, 1.0),
 ('s20', 28.270, 30.267, 'vid3', 8.950, 1.0),
 ('s21', 30.267, 31.637, 'A08', 0.000, 1.0),
 ('s22', 31.637, 34.500, 'END', 0.000, 1.0),
]
