# E2AL-052 remake on Graphics Engine V3 (Learn bridge) — state

Owner 25 Dec 00:48Z: remake Learn 031-060 with the new graphics, fixing errors. Thread "Rehacer Learn 052: rebote defensivo".

- Source = V5: picture of V4 (props = ../e2al052.props.json, V4 legs + V3 SYS-7 captions) + V5 audio (V4 mix with the 0:05-0:11
  A-DROPOUT filled). Audio reused unchanged (V5 AAC stream copied into the new master), 0 credits.
- Base: bridge 76rupw 2323892a. Bridge fix of this episode: ov3 `rebArc` ported (template/src/gev2/learn/ov3.ts), it was skipped.
- Fixes (gev2/fix_spots.py, props post-pass, timings unchanged): corner attackers 6.85 -> 6.95 m (30 plays), O2 parked on the arc at
  (-3.6, 7.2) in post / post-late / rot-switch -> 0.25 m behind, O1 rot-pnr top spot -> 0.25 m behind. No O-X contact distance changed.
- Run: python3 learn/episodes/E2AL-052/gev2/fix_spots.py ../e2al052.props.json /home/user/w52/props.gev2.json
       python3 ../tools/gev2/learn/bridge.py /home/user/w52/props.gev2.json --out /tmp/e052b --mix mix.V5.wav --jobs 4
       /tmp/e052b/run.sh --segment 600 --budget 1500   (then remux video + V5 AAC by hand, no -shortest)
