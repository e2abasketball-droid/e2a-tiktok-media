# learnlab (Innovation Lab S2, team G): visual assessments, internal certificates, Playbook player

Status: **Lab prototypes, REVIEW_REQUIRED (coach)**. Nothing published. No Learn master, approved play, production default
or engine file was changed (only new files). Reused, not duplicated: decision_sim v3 (`tools/lab/research/decision_sim.py`),
VI analytics (`template/src/lab/vi/analytics.ts`), the engine validator (`template/scripts/test-play.mts`) and dump
(`scripts/dump-play-frames.mts`). Overlap with Read the Defense and Learn IQ V03 (read-only branch `yavgx0`) is checked
automatically and is zero (the validator fails on any overlap).

## 7.1 Visual assessment items (`tools/lab/learnlab/`)
| File | What |
|---|---|
| `gen_items.py` | generator: specs = (play, mark, level, neutral context) only; the answer is read from the validated play |
| `vi_probe.mts` | VI analytics for a list of (play, t): lanes, separation, roles, committed help, shot windows |
| `items.json` / `items_report.md` | 51 items + rejected specs + flags table + overlap report |
| `validate_items.py` | fast + `--deep` validator (re-runs test-play.mts for every play) |

Kinds: `read` (best read: shoot / drive / keep / pass), `who_left` (which defender left his man), `coach_eye` (what went
wrong, mistake clips of the Learn masters; answer = play title, distractors = sibling mistake titles).
Each item: play id + time, question, 3-4 options with measured feedback, answer, VI layers to show (max 2), justification,
concept, level, linked E2AL lesson (own master for `e2alN-*` plays; "related" for 7 others), checks (validator result, play
sha256, answer evidence, decision_sim v3 ranking + ±0.2 s jitter, VI lane / shot / role check).

Result (20 Dec): 51 items (33 read, 8 who_left, 10 coach_eye; 14 foundation / 25 intermediate / 12 advanced).
**22 items flagged COACH_REVIEW** (15 SIM_DISAGREE, 13 VI_LANE_DISAGREE, 2 VI_SHOT_DISAGREE): the play's answer is kept, the
disagreement is shown. Pattern for the coach: decision_sim v3 prefers DRIVE on many kick-out frames (known v3 bias, its
held-out score is 7/16), and VI marks the lane "closed/interceptable" when the passer's own defender stands on the line at
mark - 0.1 s (VI only skips the first 12 % of the lane). 2 specs rejected (mark missing). Only plays with test-play PASS are
used (31 of ~100 screened candidate plays, mostly Learn `e2al*` plays, fail it and were left out).

```
python3 -I tools/lab/learnlab/gen_items.py        # ~2.5 min (dumps + VI + sim)
python3 -I tools/lab/learnlab/validate_items.py --deep
```

## 7.2 Certificates (`tools/lab/learnlab/certify.py`, `interactive/learnlab-cert/`)
Reference implementation (Python, server side) + offline web prototype (content -> quiz -> score -> explanations ->
certificate PNG). See `CERTIFICATES.md` for rules, automation and the owner decisions.
```
python3 -I tools/lab/learnlab/certify.py demo --name "Alex Example" --level foundation --out /tmp/cert
python3 -I interactive/learnlab-cert/build.py     # dist/e2a-iq-certificates.html
```

## 7.3 Playbook player (`interactive/learnlab-player/`)
Plays 13 validated plays (6 families) from their engine dump (15 Hz): play/pause, 0.25-2x, scrub, arrows / screens & passes /
trails toggles, tap a player (path + role), sequential branch compare (restarts 1.5 s before the computed fork), moments =
marks + validated claims, loop a moment, the 7.1 items of that play. Keyboard: Space, arrows.
```
python3 -I interactive/learnlab-player/build.py   # dist/e2a-playbook-player.html (single file, offline)
```

## Tests
`python3 -m pytest tools/tests/test_learnlab.py` (24) ·
`NODE_PATH=$(npm root -g) node interactive/learnlab-player/tests/test_player.js --shots DIR` (17) ·
`NODE_PATH=$(npm root -g) node interactive/learnlab-cert/tests/test_cert.js --shots DIR` (20; includes browser code verified by certify.py).

## Left / right convention (found while building)
The play files call x < 0 the offence's RIGHT ("Right corner" at x = -6.6) while VI `zoneOf` names x < 0 "L". learnlab
labels use the play-author convention and the player/quiz draw basket-up mirrored so "right" is on the screen right. The
existing Read the Defense drawing (`X = x + 7.5`) shows "Right corner" players on the screen LEFT: worth a check by its owner.
