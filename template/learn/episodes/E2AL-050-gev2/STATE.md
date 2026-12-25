# E2AL-050 The Horns Offense — remake on Graphics Engine V3 (Learn bridge)

Owner 25 Dec 00:48Z: remake Learn 031-060 on the new engine, fixing errors. Base = latest version V5 (21 Dec):
V3 picture (owner review 20 Dec: 3:52 drop, 4:18 ball screen -> handoff) + V4 audio (A-DROPOUT fix) + V5 live dribble in `keep`.
- props.V5.json = /mnt/project-files/E2A_LEARN/E2AL-050_HORNS_OFFENSE/V5/e2al050.props.V5.json (unchanged copy)
- props.json = `python3 fix.py props.V5.json props.json` (F1 corner spots 6.70 -> 6.95, F2 drop pull-up inside the arc, F3 rev three 0.2 m further out, F4 attackers parked on the arc -> 7.05 m)
- audio = V5 master audio decoded to wav (same Nathaniel take, same timing): never regenerated
- bridge: `python3 tools/gev2/learn/bridge.py template/learn/episodes/E2AL-050-gev2/props.json --out <dir> --mix <mix.wav>` then `<dir>/run.sh`
- engine fix in this branch: tools/gev2/ball/dribble.py clear_legs crashed (min of empty) when no leg is near a bounce (hedge play)
