# Reusable improvements from this project
- tools/bsts_validate.py: screen() helper (legal/stationary screener, contact window, recovery time, never-frozen defender) and
  handoff checks (hand-height ball, giver stops, receiver on the move) reusable for any screen / DHO play.
- specs/_gen-bsts.py fight(): scripted fight-through (bump, around-the-screener path, chase with capped re-acceleration), used where
  the screen_recovery agent pins defenders behind screeners on off-ball cuts.
- _gen-bsts-reel.py: flash-forward hook with match cut, frozen-box BOX SET reveal (zoneLinks on the attackers), sequential screen
  reveal with screenTag 1 LOW / 2 HIGH, lane() green space between a cutter and the rim, build_hook() for 3-4 s hook previews
  of any line from a separate take (_hooks-bsts.sh).
- Upload path for real STT without an upload tool: commit a QA excerpt to the branch and attach its raw.githubusercontent URL.
