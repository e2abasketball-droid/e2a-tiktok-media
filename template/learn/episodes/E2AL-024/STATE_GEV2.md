# E2AL-024 on Graphics Engine V2.1/V3 (thread "Rehacer Learn 024: defensa zona matchup", 23-24 Dec 2026)

Goal: same lesson, same Nathaniel take, same tactics and V2 corrections; new picture (Graphics Engine). Do not publish.

- Source = V2 (branch claude/project-thread-g1yf3v, 905e6ba0 + 696b6b89). This branch: claude/project-thread-pm6iks.
- Input for the shared bridge (Learn 001 thread, branch claude/project-thread-76rupw, tools/gev2/learn/bridge.py):
  props `learn/episodes/E2AL-024/e2al024.props.json` (19 plays, 41 shots, 91 learn items, 13 chapters) +
  mix `public/e2al024/mix.final.wav` (rebuild: `bash learn/episodes/E2AL-024/_v2_audio.sh` from template/;
  362.612 s, -14.3 LUFS, sha256 2c32322e7dc296dd…; same take, 0 credits).
- Chapters (s): 1 Intro 11.9 · 2 What is 32.4 · 3 Formation 56.4 · 4 Matching 79.1 · 5 Responsibilities 112.9 ·
  6 Cuts 139.8 · 7 Passing 160.9 · 8 Screens 189.4 · 9 High post 217.6 · 10 Reversals 243.2 · 11 Rebounding 263.0 ·
  12 Mistakes 282.2 · 13 Takeaways 338.3. 10,878 frames at 30 fps.
- Bridge: final cadee60c merged (V3 frozen engine b1vo7c e1632b5a); 024 additions 383e2748 (ov3 pin, zoneGrid, shot.again) absorbed.
- 24 Dec ~02:10Z: V3 re-bake 19 plays, ball errors final 0 (V2.1 had 4); V3 sheet (363 pictures) reviewed OK, lint 25 WARN replay only.
- Full render: `python3 tools/gev2/learn/bridge.py <props> --out /tmp/e024v3 --mix <mix>` then `/tmp/e024v3/run.sh` (resumes; ~3 s/frame).
- 24 Dec 09:45Z DONE: full render 10,878 frames, joins OK (12 stale step-30 sheet pictures 3660-3990 were 0.5 s off: deleted and redrawn).
  Master 362.6 s, -14.4 LUFS, TP -1.5, sha256 a1f14fef719b57aa…, audio = V2 mix. e2a-learn-masters PR #24 (pm6iks -> gjv0re), fresh-download sha verified.
- Lesson: never let two exporters run on the same frames dir (a retry loop around run.sh re-ran after JOIN FAILED and clobbered video.mp4).
- Status: [x] bridge  [x] sheet  [x] full render  [x] QC  [x] masters PR (awaiting owner)
