#!/usr/bin/env python3
"""E2AL-010 V9 script (owner review 2026-12-28): script.V3.json (the V8 narration) -> script.json.

Changed lines are re-voiced in ONE Nathaniel patch take (public/e2al010/patch-v9.mp3, same voice / model / tags, legacy
"lines" prompt like the original take); every other line keeps its original audio (orig = take-raw.mp3, p3 = the V3
patch lines inside take-raw.v3.flac). _v9_take.py rebuilds the take from these sources with measured-pause cuts.
  v3_map  [kind, V2 index] per line (old | chg | new): the edit generator keeps its V2 anchors (learn/tools/v3map.py)
  v9_src  [source, V2 index] per line (orig | p3 | p9)

What changes (owner points 2, 3, 4, 5, 6, 7, 8):
  25/26  situations 1 and 2 = the new reversal rotation (phase A: who stays with the passer, who takes the inbounder,
         who protects the middle; phase B/C: who takes the new receiver, who forms the new trap, who holds the middle and
         then the weak diagonal, D5 inside)
  35     the advantage behind an unnecessary trap is THREE against TWO (was 'one defender against two')
  new    'Common mistakes.' introduces chapter 9 (then ~1 s pause before the first example)
  40-48  the nine corrections without the repeated 'Fix': The correction / What should happen / A better solution /
         The right approach / Correct positioning / The right rotation / How to recover
  58     possession 3 ends in MAN-TO-MAN (ball stays with D3, D5 rim first, the others find a man and call it)
"""
import json, os
D = os.path.dirname(os.path.abspath(__file__))
T1 = 'tag:calm, clear coaching tone'
V3 = json.load(open(os.path.join(D, 'script.V3.json')))
NEW = {
    25: "One: the pass back. D one stays with the passer, D two comes out on the inbounder, and D four steps up to protect the middle.",
    26: "Two: the reversal. D two slides to the new receiver, D four leaves the middle to trap with him, D three holds the middle, then takes the weak diagonal, and D five stays inside.",
    35: "The risk: an unnecessary trap leaves two defenders against three, and the offense finds the open man.",
    40: "One. Front line too wide. The correction: stay connected.",
    41: "Two. An open middle. What should happen: someone always owns it.",
    42: "Three. The second line traps too early. A better solution: arrive with the dribble.",
    43: "Four. Silence. The right approach: call trap, ball, rotate.",
    44: "Five. A safety too high. Correct positioning: deeper than the deepest attacker.",
    45: "Six. Chasing the ball. The correction: protect space first.",
    46: "Seven. A slow reversal. The right rotation: move on the pass, not the catch.",
    47: "Eight. Pressing a broken press. How to recover: sprint back.",
    48: "Nine. Reaching fouls. A better solution: move your feet.",
    58: "D three stays with the ball, D five protects the rim first, and the others find a man and call it out. Five on five, man-to-man.",
}
INSERT_BEFORE = {40: "Common mistakes."}
lines, vmap, src = [], [], []
for k, (line, (kind, old)) in enumerate(zip(V3['lines'], V3['v3_map'])):
    if k in INSERT_BEFORE:
        lines.append([T1, INSERT_BEFORE[k]]); vmap.append(['new', None]); src.append(['p9', None])
    if k in NEW:
        lines.append([line[0], NEW[k]]); vmap.append(['chg', k]); src.append(['p9', k])
    else:
        lines.append(list(line)); vmap.append([kind, old]); src.append(['p3' if kind == 'chg' else 'orig', old])
first = {i for i, (kd, _) in enumerate(vmap) if kd == 'new'}
idx = {old: i for i, (kd, old) in enumerate(vmap) if kd != 'new'}
chapters = []
for c in V3['chapters']:
    i = idx[c['line']]
    if i - 1 in first:
        i -= 1                    # the chapter starts with its spoken intro
    chapters.append(dict(c, line=i))
s = dict(V3, lines=lines, v3_map=vmap, v9_src=src, chapters=chapters,
         note=V3['note'] + ' | V9 (owner review 28 Dec): reversal rotation phases A/B/C, 3 v 2, "Common mistakes." intro, '
         'varied corrections, man-to-man ending: ONE Nathaniel patch take -> public/e2al010/patch-v9.mp3 (see mk_script_v9.py). Never regenerate.')
json.dump(s, open(os.path.join(D, 'script.json'), 'w'), indent=1)
print(len(lines), 'lines;', sum(1 for x in src if x[0] == 'p9'), 'patch lines')
