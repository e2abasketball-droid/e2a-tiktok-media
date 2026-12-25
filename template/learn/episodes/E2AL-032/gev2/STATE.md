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
## Checked, no change
- Corner spots at sx ±6.85 (0.25 m behind the 6.60 m corner line; the 042 issue was ±6.7). Shots: corner three at 6.85, others 0.66+ m
  behind the arc or clearly inside. Only layup (g3) gather 0.6 s before release, one dribble.
- Pins (40) drawn; no freeze/rewind/title screen items in this episode.
