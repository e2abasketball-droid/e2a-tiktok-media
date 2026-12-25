# E2AL-059 V6 = V5 lesson redrawn on Graphics Engine V3 (Learn bridge) + fixes

- Source: V5 render props (project folder V5/e2al059.props.V5.json = V3 props + P0 live-dribble fix in c9-drag). Audio = V5 master AAC (= V4, md5 fe3cacce…), muxed unchanged.
- `python3 fix_v6.py e2al059.props.V5.json e2al059.props.V6.json` then
  `python3 tools/gev2/learn/bridge.py template/learn/episodes/E2AL-059/gev3/e2al059.props.V6.json --out /tmp/e059/br --mix /tmp/e059/mix_V5.wav` and `/tmp/e059/br/run.sh`.
- Fixes: F1 corner spots on the 3-pt line (6.60 -> 6.95, talk/talk-bad/p3/m-trailer); F2 floor words moved clear of players.
- Bridge/engine (shared): freeze stamps drawn (Learn item 'freeze'); floorText `plate:true` drawn (floorLayer.label plate option).
