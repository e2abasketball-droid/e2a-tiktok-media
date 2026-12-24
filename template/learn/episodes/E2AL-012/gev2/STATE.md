# E2AL-012 «The 3-2 Zone Defense» — remake on Graphics Engine V2.1/V3

Thread «Rehacer Learn 012: defensa zona 3-2» (owner order 23 Dec 2026 23:38Z: remake Learn 1–30 with the new graphics).
Not published. The current master (V5) is not replaced or deleted.

## Source (picture = V4, audio = V5)
- Latest version = **V5**: V4 video stream-copied + one audio dropout filled at 0:03.07 (music bed only). 13,985 frames, 466.167 s, 30 fps.
- Plays / edit: media branch `claude/project-thread-vzmecj` `a5b30f9a` (V4). This folder is a copy of that episode folder.
  `e2al012.props.json` = E2ALearn props (79 shots, 30 plays, 150 `learn` items), built by `_gen-e2al012.py`.
- Audio: the V5 master's AAC track (-14.8 LUFS, TP -1.4). Rebuild the wav:
  `ffmpeg -i e2al-012/E2AL-012_The-3-2-Zone-Defense_16x9_1080p_master_V5.mp4 -vn -c:a pcm_s24le e2al012_V5_mix.wav`
  (master in e2a-learn-masters, default branch). **Voice is never regenerated.**
- Rules that hold: owner V4 review (high post hp_catch, corner→short corner: X4 out, X3 rim, X5 stays), off-ball spacing rules,
  one screen one focus, white subtitles, −14 LUFS, no ball-bounce sound, standard E2A Learn outro (already in the V5 audio).

## Chapters (s)
0 Intro 0.0 · 1 Understanding the 3-2 zone 8.433 · 2 Individual responsibilities 41.96 · 3 Positioning & ball movement 71.391 ·
4 Defending the corners 116.56 · 5 Baseline & short corner 150.821 · 6 Defending the high post 177.708 · 7 Defending overloads 209.07 ·
8 237.891 · 9 258.05 · 10 281.501 · 11 Common mistakes 315.63 · 12 Game situations 381.849 · summary 446.731 · outro 459.122
(full titles and cut points: `e2al012.meta.json`).

## What the bridge must support for 012 (inventory of the props)
- Camera: only `orbit` rigs (159 keys).
- ov3 overlays: marker 780, passDash 98, ring 55, prevMarks 19, coverage 14, protect 8, zoneLinks 6, groupBand 4, covLink 3,
  route 2, floorText 2, openSpace 2.
- learn[] 2D layer: caption 51, badge 38, verdict 22, chapter 12, tag 12, point 6, diagram 2, intro, table, summary, outro, legend, bug, progress.
- Play flags: v33 athletes, turnSteps, calmArms, catchV2, handBallClear, dribbleGuard, lowStepUp (1 play), zone 3-2 kit.

## Plan
1. Wait for the shared bridge (thread Learn 001, branch `claude/project-thread-76rupw`, `tools/gev2/learn/bridge.py <props> --mix <wav> --out <dir>`).
2. Test stills of key shots (high post, short corner, overload, mistakes) side by side with V5 before any long render.
3. Full render on V3 if it is frozen and better, else V2.1. Cloud, 4 cores, no GPU (≈1.2 s/frame → ≈4–5 h for 13,985 frames).
4. QC: validator, 3-second audit, loudness (audio is stream-copied from V5), white subtitles, contact sheet.
5. Push the master as `e2al-012/..._V6.mp4` on branch `claude/project-thread-qe0g26` of e2a-learn-masters and open a PR (V5 stays until the owner approves).

## Log
- 23 Dec 23:55Z: source identified, episode folder copied, V5 mix extracted (/home/user/e2al012/e2al012_V5_mix.wav), bridge requested.
- 24 Dec 00:00Z: merged bridge 76rupw dd456010. Full edit written: `python3 tools/gev2/learn/bridge.py template/learn/episodes/E2AL-012/e2al012.props.json --out /tmp/e2al12/full --mix <V5 wav> --anim /tmp/e2al12/anim2 --jobs 3` (bodies 30 plays, ~7 min; 21 plays have 1-3 frames of ball errors).
- 24 Dec 00:20Z: added ov3 `coverage` to ov3.ts (was not mapped; 14 uses). Sheet 0-42 s OK vs V5. Speed 2.24 s/frame → full film ≈ 8.7 h on 4 cores.
- Open: 82 `pin` screen items (role labels) not drawn by the bridge yet (asked thread 001 who does them). Kits follow the engine default (attack navy, defence white; V5 had defence navy).
- 24 Dec 01:00Z: pins → scene labels (screenPx 18); replay lint fixed (shot.again). Both in bridge.py.
- 24 Dec 01:20Z: merged FROZEN V3 (b1vo7c e1632b5a; one conflict in motion/compile.py, both fixes kept). 012 bodies V2.1 vs V3 (30 plays):
  worst planted-foot drift 3.5 → 0.4 cm, slides 2 → 0, overlapping-body frames 20 → 5, ball errors 31 → 33 (1-3 frames per play). Same look. **Full render on V3.**
- Full render: `python3 tools/gev2/learn/bridge.py ... --out /tmp/e2al12/fullv3 --anim /tmp/e2al12/anim3 --jobs 3` then `bash /tmp/e2al12/fullv3/run.sh` (resumes; repeat until done).
- 24 Dec ~01:30Z: one-shot export OOM (node heap 8 GB on 79 shots) → gev2/render_pieces.sh (10 pieces of 8 shots, frame-exact, resumable). Started; 1.65 s/frame → ≈6.4 h.
- 24 Dec ~01:10Z: merged FINAL bridge cadee60c/900e1c7c (V3 inside, learnPins, kits whiteGold,navy = series). Re-baked bodies /tmp/e2al12/anim4 (0-1 overlap frames per play, 23/30 plays ball errors 0). Render restarted with render_pieces.sh.
- 24 Dec 09:50Z: render done (13,985 fr, -14.8 LUFS, clean decode). Master V6 sha c391d293… pushed to e2a-learn-masters branch claude/project-thread-qe0g26, verified on fresh download; PR #23 (V5 kept).
