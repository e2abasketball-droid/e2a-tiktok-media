# E2AL-032 V3 = V2 redrawn on Graphics Engine V3 (Learn bridge) — state

Owner 25 Dec 2026 00:48Z: remake E2A Learn 031-060 with the new graphics, fixing errors. Thread "Rehacer Learn 032: defensa Box and One".

- Base: bridge branch claude/project-thread-76rupw @ 2323892a (frozen V3 engine) + V2 episode files from claude/project-thread-8oiivk (8487ae50).
- Plays, timings, captions and voice = V2 (props `e2al032.props.json` unchanged, sha256 219289d8532f…). No new voice, 0 credits.
- Audio: mix rebuilt from the ONE take in git (template/public/e2al032/take-raw.mp3 + music.mp3, LFS) on the 8oiivk tree:
  `python3 learn/episodes/E2AL-032/_voice.py`, then voice-dynamics (same args as _audio.sh, `--duration 352.64`), then the 4x limiter of
  _audio.sh. Report identical to V2 (`voice-dynamics.json` no diff), fit words unchanged; mix.final.wav 352.640 s, -14.4 LUFS,
  sha256 5a3adb98…a654. (e2a_music.py not rerun: music.mp3 is in git.)
- Bridge: `python3 tools/gev2/learn/bridge.py template/learn/episodes/E2AL-032/e2al032.props.json --out /home/user/e032 --mix <mix.final.wav> --jobs 4`
  (18 plays, bodies ~4 min, 0 overlapping bodies, ball errors 0). Film: `run.sh --frames <dir> --segment 600 --budget 1500`.

## Errors found and fixed
1. ov3 `tether` (X1 chaser -> O2 target link, 42 items) was silently dropped by the bridge. Fix = the shared port of E2AL-042
   (3b000645, branch poj5it), applied as the same ov3.ts diff (no second version).
2. `name` titles were 112 px with no width limit: long ones ran across the court and over players ("HELP ON THE BALL" 2:54,
   "BASELINE MOVEMENT" 3:49 over the cutter, "TOO MUCH ATTENTION" 4:10, the three possession titles 4:59 / 5:11 / 5:22 across the whole
   court). LearnLayer `Name`: font shrinks to fit 640 px (min 60 px), wraps inside 660 px, compact spacing under 80 px. Titles up to
   ~9 characters are unchanged (112 px).
3. Corner spots at sx ±6.85 (0.25 m from the 6.60 m line): the new bodies' feet read ON the line (same as 033/034/051). Props post-pass
   `gev2/fix_props.py` (copy of E2AL-034-gev2, CORNERS_ONLY) -> `gev2/e2al032.gev3.props.json`: 18 parked corner holds in 14 plays move
   to ±6.95 with 0.6 s blends; timings, passes, defence unchanged; 14 plays re-baked (0 overlapping bodies; overload corner-three
   closeout 0.03 -> 0.12 m). Not moved: ballscreen O2/O5 at the screen and g2 O2 after his shot (actions inside the arc, not parked).
   The bridge input is now `gev2/e2al032.gev3.props.json`.
## Checked, no change
- Shots: corner three now at 6.95, others 0.66+ m behind the arc or clearly inside. Only layup (g3): gather 0.6 s before release,
  one dribble.
- gamble: the back cut ends in a short-corner catch-and-shoot over the low defender (not a layup); kept, the low man protecting the rim
  is the box rule.
- Pins (40) drawn; no freeze/rewind/title screen items in this episode.

## Delivered (25 Dec ~07:20Z)
- Full render 10,579 frames (frames dir fullH, bundleH), stale-frame scan 0 flagged; 5:05 sheet ghost title NOT present in full frames (sheet artefact).
- Muxed by hand: video stream copy + AAC from the _final.sh chain (packet md5 1f33dd7b…), +faststart, no -shortest. -14.5 LUFS, TP -1.9, LRA 6.1. Freeze only on the end card.
- Master sha256 bc8d828925e42a1b106affd0eecbe21fe7ba33f1f26e56c9dd602fde9f1238fe, e2a-learn-masters PR #31 (LFS copy verified). UNPUBLISHED.
