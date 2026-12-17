#!/usr/bin/env python3
"""E2A SPAIN PnR HYBRID V002: edit timeline. ONE continuous Nathaniel take (flow CDPSadQbkvBLsx5XMkNQ, TTS node 9VXdd4Llcxh2Ph5zZmdS,
gen lRZeRTBUC8oLSeYSMI7e, 38.16 s, 329.5 cr, NEVER regenerate; voice/words-raw.json = its alignment). The take reads the joined loop
sentence "... and that's what makes it one of the deadliest plays in basketball." and then the alt hook "The deadliest play in
basketball?". V002 = ONE chunk raw [0.03, 33.40] placed at program 0 (cut in the -44 dB dip between "it" and "one" at raw ~33.40):
the master ends mid-sentence on "...what makes it" and loops into "One of the deadliest plays in basketball." (seam gap ~0.12 s,
the same natural gap the take has between "it" and "one"). Alt hook preview = raw [36.12, 38.16].
Program time = raw - 0.03. Acts (program seconds):
  HOOK     0.00-2.47   real possession at 1x (clip 0.90->3.37), hook typography on frame 0       "One of the deadliest plays in basketball."
  REWIND   2.47-2.87   fast rewind (clip 3.37->1.00)                                              "And the secret"
  BALLSCR  2.87-4.71   the ball screen, slow (clip 1.00->1.55)                                    "isn't the ball screen."
  THIRD    4.71-6.10   to the instant before the back screen, freeze, spotlight + ring on #10      "It's the third player."
  TO3D     6.10-7.35   court lines drawn on the freeze, dissolve into the 3D, camera rises          "First, the big sets"
  SCR1     7.35-9.11   BALL SCREEN (overhead)                                                     "a regular pick-and-roll."
  SCR2     9.11-13.00  BACK SCREEN (player height, slow)                                          "But as he rolls ... back-screens his defender."
  FORK     13.00-14.90 the dilemma (overhead, frozen)                                             "Now the defense has a problem."
  OPTB     14.90-17.79 THREAT 1 the shooter (same overhead)                                       "Protect the rim? The shooter can pop out for three."
  OPTA     17.79-21.35 THREAT 2 the roller (same overhead)                                        "Stay with the shooter? The roller can attack the space inside."
  HANDLER  21.35-25.93 THREAT 3 the handler (same overhead): #17 caught on the ball screen          "And if the ball-handler's defender gets caught? ..."
  PAY      25.93-30.25 REAL possession: two screens, three threats, the real read (pass to roller)  "Two screens. Three scoring threats. One defensive dilemma."
  END      30.25-DUR   real clip 0.00->0.90 (slow -> faster) = the frames just before the opening    "This is the Spain pick-and-roll. And that's what makes it"
                       -> visual loop: the hook starts on clip 0.90. CTA before the seam.
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
OFF = 0.03
RAW_IN, RAW_OUT = 0.03, 33.40
DUR = round(round((RAW_OUT - RAW_IN) * 30) / 30, 3)          # 1001 frames
# FULL END (owner 17 Dec 20:35Z, decision card "Frase completa al final"): the FINAL ends on the complete sentence
# "...and that's what makes it one of the deadliest plays in basketball." (same take, raw up to 36.10, the silence before the alt
# hook line), then the music's own natural ending (~0.9 s). Env E2A_SPH_END=full. The loop master stays the default.
FULL_END = os.environ.get('E2A_SPH_END') == 'full'
if FULL_END:
    RAW_OUT = 36.10
    DUR = 37.0                                                 # 1110 frames: voice ends 36.07, music tail decays to silence
ALT = (36.12, 38.16)
RAW = 'spainhybrid/v2/nathaniel-v2-raw.mp3'
T = {'hook': (0.0, 2.47), 'rewind': (2.47, 2.87), 'ballscr': (2.87, 4.71), 'third': (4.71, 6.10), 'to3d': (6.10, 7.35),
     'scr1': (7.35, 9.11), 'scr2': (9.11, 13.0), 'fork': (13.0, 14.9), 'optb': (14.9, 17.79), 'opta': (17.79, 21.35),
     'handler': (21.35, 25.93), 'pay': (25.93, 30.25), 'end': (30.25, DUR)}
FREEZE_SRC = 1.833
HOOK_SRC = 0.90
# real time maps (local s, clip s)
REAL_OPEN = [[0.0, 0.90], [2.47, 3.37], [2.87, 1.00], [4.71, 1.55], [5.45, 1.833], [6.10, 1.833]]
REVEAL_DUR = 0.75                         # court reveal + dissolve on the freeze, from T['third'][1]
PAY = [[0.0, 1.0], [1.0, 1.9], [2.6, 2.5], [3.6, 3.25], [4.32, 3.70]]
END = [[0.0, 0.0], [0.45, 0.0], [2.3, 0.42], [33.367 - 30.25, 0.90]] + ([[DUR - 30.25, 1.60]] if FULL_END else [])
_ALL = [w for w in json.load(open(os.path.join(HERE, 'voice', 'words-raw.json')))['words'] if w.get('type', 'word') == 'word']
WORDS_RAW = [w for w in _ALL if not w['text'].startswith('[')]
WORDS = [dict(w, start=round(w['start'] - OFF, 3), end=round(w['end'] - OFF, 3)) for w in WORDS_RAW if w['start'] < RAW_OUT - 0.01]
r3 = lambda x: round(x, 3)


def wt(word, nth=1, end=False):
    k = 0
    for w in WORDS:
        if w['text'].strip('.,?:!').lower() == word.lower():
            k += 1
            if k == nth:
                return w['end'] if end else w['start']
    raise KeyError(f'{word} #{nth}')


if __name__ == '__main__':
    print('DUR', DUR, round(DUR * 30))
    for w in WORDS:
        print(f"{w['start']:6.2f} {w['end']:6.2f}  {w['text']}")
