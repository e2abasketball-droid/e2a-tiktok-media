# E2AL-001 "How to Attack a 2-3 Zone" on Graphics Engine V2.1 (gev2)

Remake of V7 (media branch i3bskk, master in e2a-learn-masters e2al-001/ V7). Same lesson, same voice take and mix
(public/e2al001/mix.final.m4a of i3bskk, -14.8 LUFS, TP -1.4), same tactics and time maps; only the picture changes.

- props.json = fix.py applied to V7 e2al001.props.json. Only fix: c5-skip X2 0.25 m further from O4 (gev2 bodies touched 14 frames).
- Bake + edit: `python3 tools/gev2/learn/bridge.py template/learn/episodes/E2AL-001-gev2/props.json --out <dir> --frames 9256 --mix <mix.wav>`
  then `<dir>/run.sh` (master.mp4 = silent export + V7 mix muxed).
- Bodies: 18 plays, final ball errors 0 in 17, 1 in c4-r2 (O5 layup grazes iron by 0.5 cm), 0 overlapping frames.

## State (24 Dec 00:55 UTC)
- Engine: frozen V3 merged (cadee60c). Kits: attack whiteGold, defence navy (bridge default, = V7 look; owner not chosen yet).
- Full render running in the cloud (~1.9 s/frame, ~5 h). To resume after a stop: rebuild bodies + edit with the bridge command above
  (out dir /tmp/l001/v3, anim /tmp/l001/anim3) and run `<out>/run.sh --keep` (the exporter skips frames that exist).
- Next: QC (lint, flash, loudness of master.mp4 = V7 mix), contact sheet, push master to e2a-learn-masters on a new branch, PR for owner.
