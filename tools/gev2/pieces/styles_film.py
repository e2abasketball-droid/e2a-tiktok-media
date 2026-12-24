#!/usr/bin/env python3
"""THE LOOKS, 33.6 s: one moment of the Spain pick and roll in every style of the engine. Same bodies, same camera, same three seconds; only the look changes.

  python3 tools/gev2/pieces/styles_film.py edit.json [--no-music] [--full]        writes the edit (Gev2Edit) at 720 x 1280 (--full: 1080 x 1920)
  python3 tools/gev2/edit_frames.py edit.json sheet.jpg --frames 45,137,228 --serve <bundle>
  cd template && node scripts/gev2-export.mjs edit.json styles_film.mp4 --preset reel --serve <bundle>

| what | how |
|---|---|
| moment | ball screen to the catch of the lob, real speed: 3.05 s = 6 beats of cine-09 (118 bpm). It ends just after the catch, so no cut hides the ball in the air |
| camera | one path for all shots, solved by the smart camera: high enough to read both screens, low enough to see the hall (that is where a look lives), basket always in the picture |
| cuts | hard, on the beat, eleven times the same distance: the eye compares |
| words | name of the look and what it is for, lower left; nothing else. Only the broadcast look has more, because that is its subject: score bug and two player tags, one after the other |
| order | the three final looks, four moods, the two first versions, then the television look, the dark and the white one for the climax of the track (28.2 s) |

Copy it for another play: change PLAY, WINDOW and WHO. A new style of styles.ts: one line in LOOKS."""
import argparse
import json
import pathlib
import re
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))      # tools/: `common` by its full name, the Lab has one too
from gev2.pieces import common as Q  # noqa: E402

PLAY, WHO, FPS, BEATS = 'gev2-spain', ['O1', 'O5', 'X1', 'X5'], 30, 6
FILM = 11                                   # the film of V2 shows the first eleven; the looks of V2.1 come with --only (13 looks would last 40 s)
SHOT = 14.0                                 # seconds on the shot clock of the hall and of the score bug at the first frame of a look: one clock, not two
TRACK = Q.bpm_of('cine-09')
SEC = BEATS * 60 / TRACK['bpm']             # one look
#         style, name, what it is for
LOOKS = [('signatureV2', 'Signature', 'The everyday reel'),
         ('cinematic3d', 'Cinematic', 'Hooks and big finishes'),
         ('tacticalPro', 'Tactical Pro', 'Explaining a set'),
         ('goldenHour', 'Golden Hour', 'Endings and stories'),
         ('nightGlass', 'Night Glass', 'Spacing and numbers'),
         ('tacticalStudio', 'Tactical Studio', 'Quiet lessons'),
         ('signature', 'Signature 2.0', 'First version, deeper tones'),
         ('cinematic', 'Theatre', 'First version, one warm key'),
         ('hybridBroadcast', 'Hybrid Broadcast', 'Game situations'),
         ('darkElite', 'Dark Elite', 'Scouting an opponent'),
         ('whiteLab', 'White Lab', 'Technique, step by step'),
         ('socialV21', 'Social V2.1', 'Hooks and close shots'),
         ('tacticalV21', 'Tactical V2.1', 'Explaining, hall visible')]


def window(P):
    """the three seconds of the play: they end 0.12 s after the lob is caught"""
    end = P.marks['lob.catch'] + 0.12
    return [[0, round(end - SEC, 3)], [round(SEC, 3), round(end, 3)]]


def camera(time):
    """one path for all looks, solved from who matters (no typed coordinates): low enough to see the hall, a little from the side (from the middle the emblem on the floor is cut by the
    edge of the picture), basket and shot clock below the score bug, the defender who chases the ball above the words, free wood at the lower left for them"""
    with tempfile.NamedTemporaryFile(suffix='.json') as f:
        Q.node('preset', PLAY, 'elevated', f.name, json.dumps({'seconds': round(SEC, 3), 'time': time, 'ids': [*WHO[:2], 'X1'], 'rim': True, 'yaw': 30, 'pitch': 78, 'fov': 34, 'safe': {'t': 0.3, 'b': 0.29}}))
        return json.loads(pathlib.Path(f.name).read_text())['camera']


def shirt(who):
    """the number on the shirt, from the place where the engine takes it"""
    return re.search(rf"NUMS[^\n]*\b{who}: '(\d+)'", (pathlib.Path(__file__).resolve().parents[3] / 'template/src/gev2/World.ts').read_text())[1]


def build(music=True, full=False, only=()):
    P = Q.Play(PLAY)
    time, shots, layers = window(P), [], []
    path = camera(time)
    edge = lambda i: round(i * SEC * FPS)      # noqa: E731  cuts on the frame nearest to the beat: never more than half a frame off, nothing adds up
    for i, (style, name, use) in enumerate([q for q in LOOKS if q[0] in only] if only else LOOKS[:FILM]):
        a, b = edge(i) / FPS, edge(i + 1) / FPS
        stop = round(b - 0.002, 3)      # words end with their look, not on the first frame of the next one
        s = {'anim': P.anim, 'play': P.raw, 'intel': P.intel, 'style': style, 'tier': 'PRODUCTION', 'duration': round(b - a, 4), 'time': time, 'camera': path, 'shotClock': round(SHOT + time[0][1], 3),
             'cam': {'role': 'tactical', 'why': f'the look {name}', 'essential': [{'ids': WHO, 't0': time[0][1], 't1': time[1][1]}], 'allow': ['line', 'angle', 'contact']}}
        layers.append({'type': 'lower', 't0': round(a + 0.06, 3) if i else -0.6, 't1': stop, 'args': {'title': name, 'sub': use}})      # the first picture of the film has its words already
        if style == 'hybridBroadcast':
            layers.append({'type': 'score', 't0': round(a + 0.06, 3), 't1': stop, 'args': {'home': {'name': 'NAVY', 'score': 71}, 'away': {'name': 'WHITE', 'score': 70}, 'period': 'Q4', 'clock': 18.4 + time[0][1], 'shot': round(SHOT + time[0][1], 3), 'ball': 'home', 'beat': 'broadcast'}})
            # player tags stand in the scene (a stem goes to the head): on the dark stands, above the letters of the boards, away from the basket; who throws, then who catches
            s['labels'] = [{'text': f'{shirt(who)} {role}', 'on': who, 'role': 'attack', 'at': 'head', 'dx': dx, 'dy': dy, 'px': 40, 'beat': 'broadcast', 'clip': clip}
                           for who, role, dx, dy, clip in (('O1', 'GUARD', -70, -390, [0.1, 1.5]), ('O5', 'CENTER', 30, -350, [1.56, s['duration']]))]
        shots.append(s)
    layers[-1]['t1'] = round(edge(len(shots)) / FPS + 0.6, 3)      # and the last picture still has its words
    E = {'format': 'reel', 'fps': FPS, 'tier': 'PRODUCTION', 'shots': shots, 'cuts': [], 'layers': layers}
    if not full:
        E['px'] = 0.6667
    if music:      # the drop (7.7 s of the track) falls on the third look, the climax (28.2 s) on the last ones
        E['audio'] = {'src': f"music/cinematic/{TRACK['file']}", 'from': round(TRACK['drop'] - 2 * SEC, 3), 'fadeIn': 0.05, 'fadeOut': 1.0}
    return E, edge(len(shots))


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('out'), a.add_argument('--no-music', action='store_true'), a.add_argument('--full', action='store_true'), a.add_argument('--only', default='', help='styles, separated by commas: a part of the film, to look at a change')
    a = a.parse_args()
    E, n = build(not a.no_music, a.full, [q for q in a.only.split(',') if q])
    pathlib.Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(a.out).write_text(json.dumps(E))
    print(f"{a.out}: {len(E['shots'])} looks, {n} frames, {n / FPS:.1f} s, play {E['shots'][0]['time'][0][1]} to {E['shots'][0]['time'][1][1]} s")


if __name__ == '__main__':
    main()
