# E2AL-021 The Hammer Action — remake on the new graphics engine (state)

Owner ask 23 Dec 23:38Z: remake E2A Learn 001–030 with the new graphics, from the latest version. Nothing published.
Branch claude/project-thread-pzi0jd = final shared bridge of the Learn 001 thread (76rupw cadee60c, engine V3 frozen) + this episode.

- Source = V2 (media 2uqiix 82ae26f5): same 12 plays, same cuts (335.981 s, 11 chapters), same props. No new voice (0 credits).
- Audio: `cd template && bash learn/episodes/E2AL-021/_audio.sh` from the committed take; mix.final.wav −14.4 LUFS
  (same as V2), sha256 5f15df2f…f8bb2. Never commit the wavs.
- Render: `python3 tools/gev2/learn/bridge.py template/learn/episodes/E2AL-021/e2al021.props.json --out /tmp/e021 --mix <mix.final.wav>`
  then `/tmp/e021/run.sh --step 30` (sheet, checked 24 Dec 01:15Z) and `/tmp/e021/run.sh` (full, started 01:16Z; resumable:
  existing frames are not redrawn). Colours = series default (attack white/gold, defence navy); narration names no team colour.
- DONE 24 Dec 06:53Z: master 10,079 frames, −14.4 LUFS, TP −1.8, sha256 3f26b539…f372ed. e2a-learn-masters branch
  claude/project-thread-pzi0jd, e2al-021/…_master_V3.mp4, PR #4 (fresh-clone sha verified). Unpublished, awaiting the owner.
