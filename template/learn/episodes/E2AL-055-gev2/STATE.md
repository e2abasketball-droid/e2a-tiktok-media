# E2AL-055 Press Break Using the Inbounder — remake on Graphics Engine V3 (Learn bridge)

- Owner 25 Dec 2026: remake Learn 031-060 with the new graphics, fixing errors. Thread "Rehacer Learn 055: press break con sacador".
- Source = V5 (V4 owner fixes of 20 Dec + SYS-7 short captions of 21 Dec): `e2al055.props.json` = V5 render props + fixes below.
- Audio = the V5 master AAC stream (= V2 take, never regenerated), muxed by stream copy. Frames 10,688 (= V5).
- Bridge = claude/project-thread-76rupw @ 2323892a.

## Fixes
1. Bridge: ov3 `pressLine` was not drawn (9 items: endline lines, 1 m throw-in marks of chapter 2 and mistake #7). Ported to `template/src/gev2/learn/ov3.ts`.
2. Possession 1 (play p1, also in the end shot): O5 caught and shot the corner three standing ON the 3-pt line (x -6.6). Moved behind it (x -6.95, 0.55 m from the sideline), smooth from t 7.4 s. Only track O5 of p1 changed.

3. Possession 2 (play p2): O5 waited 1.1 s (t 6.4-7.5) ON the arc (6.8 m) before his cut; pushed out to 7.1 m with 0.6 s blends.

## Checked, no change
- `shot.screen` items: only pins (136) — no freeze/rewind/title lost. No `tether` items.
- Layups p2/p3 at 0.47 m from the rim.

## Commands
python3 tools/gev2/learn/bridge.py template/learn/episodes/E2AL-055-gev2/e2al055.props.json --out /tmp/e055 --mix mix.wav --frames 10688
/tmp/e055/run.sh --keep ; then mux video.mp4 + V5 AAC (-c copy).
