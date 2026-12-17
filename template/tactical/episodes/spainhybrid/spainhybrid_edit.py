#!/usr/bin/env python3
"""E2A FILM BREAKDOWN - SPAIN PICK & ROLL: edit timeline of the ONE Nathaniel take (flow lUZfMG9RDrzyMMdBuRWA, TTS node
PX5utcGU8LiTkdWlLCCA, gen ds7vR531rU0597rfVdLd, 31.68 s, 290 cr; voice/words-raw.json = its alignment). Never re-spoken, padded
inside a phrase or stretched: cut AT its own pauses (silencedetect -38 dB >= 70 ms; boundaries at the pause midpoints) and
placed with fixed offsets (edit = raw + off). The gaps between phrases are the action (each read needs its finish on screen).

Visual acts (edit seconds; V = the shared timeline of Version A hybrid and Version B original):
  HOOK   0.00-1.833  real possession at real speed (B: 3D broadcast camera)      "Everyone sees the pick-and-roll."
  FREEZE 1.833-5.35  frozen on the instant before the back screen, spotlight on the third player (#10)
  REVEAL 5.35-6.25   court geometry drawn on the frozen frame (A only)            "Watch this."
  TO3D   6.25-7.25   match cut to the 3D at the same instant, camera rises to the overhead
  SCR1   7.25-10.25  SCREEN 01 - BALL SCREEN (overhead, 0.5x)                     "The first screen forces the defense to react."
  SCR2   10.25-13.5  SCREEN 02 - BACK SCREEN (player height, slow motion)          "Then a third player back-screens the roller's defender."
  FORK   13.5-15.5   the dilemma, both arrows from the same frame                  "Now the defense has a problem."
  OPT_B  15.5-19.3   OPTION B SHOOTER (theoretical read, overhead)                 "Protect the rim, and the back-screener can pop for three."
  OPT_A  19.3-23.0   OPTION A ROLLER (what happened, overhead)                     "Stay with the shooter, and the roller attacks the space inside."
  REAL   23.0-27.35  back to the real possession with overlays (B: 3D broadcast)   "Here, the shooter's defender stays home. So the ball finds the roller."
  RECAP  27.35-31.1  two screens, three threats (overhead)                          "Two screens. Three threats. One defensive dilemma."
  END    31.1-DUR    question card SWITCH? DROP? BLITZ? + discreet brand           "This is the Spain pick-and-roll. How would you guard it?"
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
CHUNKS = [(0.00, 5.30, 0.00),     # HOOK "Everyone sees the pick-and-roll. But the player who breaks this defense isn't the one setting it."
          (5.30, 6.10, 0.30),     # "Watch this."
          (6.10, 8.88, 1.00),     # "The first screen forces the defense to react."
          (8.88, 12.12, 1.10),    # "Then a third player back-screens the roller's defender."
          (12.12, 13.89, 1.30),   # "Now the defense has a problem."
          (13.89, 16.84, 1.50),   # "Protect the rim, and the back-screener can pop for three."
          (16.84, 20.34, 2.30),   # "Stay with the shooter, and the roller attacks the space inside."
          (20.34, 24.51, 2.60),   # "Here, the shooter's defender stays home. So the ball finds the roller."
          (24.51, 28.07, 2.80),   # "Two screens. Three threats. One defensive dilemma."
          (28.07, 31.68, 3.00)]   # "This is the Spain pick-and-roll. How would you guard it?"
DUR = 37.0
RAW = 'spainhybrid/nathaniel-spainhybrid-raw.mp3'
T = {'hook': (0.0, 1.833), 'freeze': (1.833, 5.35), 'reveal': (5.35, 6.25), 'to3d': (6.25, 7.25), 'scr1': (7.25, 10.25),
     'scr2': (10.25, 13.5), 'fork': (13.5, 15.5), 'optb': (15.5, 19.3), 'opta': (19.3, 23.0), 'real': (23.0, 27.35),
     'recap': (27.35, 31.1), 'end': (31.1, DUR)}
FREEZE_SRC = 1.833                 # clip time of the frozen hook frame (frame 55)
PAY = [(0.0, 1.9), (0.85, 2.75), (2.75, 2.75), (4.35, 4.35)]   # REAL act: (local s, clip s) keys, freeze 0.85-2.75 at clip 2.75
_ALL = [w for w in json.load(open(os.path.join(HERE, 'voice', 'words-raw.json')))['words'] if w.get('type', 'word') == 'word']
WORDS = [w for w in _ALL if not w['text'].startswith('[') and not w['text'].endswith(']')]
r3 = lambda x: round(x, 3)


def chunk_of(t):
    for a, b, off in CHUNKS:
        if a - 1e-6 <= t < b - 1e-6 or (b == CHUNKS[-1][1] and a <= t <= b + 1e-6):
            return a, b, off
    return None


def edit_t(t, ref=None):
    c = chunk_of(t if ref is None else ref)
    if c is None:
        return None
    a, b, off = c
    return r3(min(t, b) + off)


def wt(word, nth=1, end=False):
    k = 0
    for w in WORDS:
        if w['text'].strip('.,?:!').lower() == word.lower():
            k += 1
            if k == nth:
                return edit_t(w['end'], w['start']) if end else edit_t(w['start'])
    raise KeyError(f'{word} #{nth}')


def edit_words():
    return [{'text': w['text'], 'start': edit_t(w['start']), 'end': edit_t(w['end'], w['start'])} for w in WORDS]


if __name__ == '__main__':
    for w in edit_words():
        print(f"{w['start']:6.2f} {w['end']:6.2f}  {w['text']}")
