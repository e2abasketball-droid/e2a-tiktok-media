# E2AL-016 Closeouts and Defensive Footwork — remake on Graphics Engine V2.1/V3 (state)

Owner ask 23 Dec 2026 23:38Z: remake E2A LEARN 1–30 with the new graphics (Graphics Engine V2.1, V3 if ready). Same lesson,
same voice take, same tactics and corrections (V2); new picture. Do not publish. Do not regenerate the voice.

- Base: media branch claude/project-thread-4qoeqc eb976c87 (E2AL-016 V2 + SYS rules). This branch: claude/project-thread-kyxl9g.
- Audio: rebuilt from the committed ONE take (public/e2al016/take-raw.mp3 sha256 c1e189cc…, gen 3NZClmwuYuETdKCMVOAZ) with
  `bash learn/episodes/E2AL-016/_audio.sh` (from template/): 327.122 s, -14.4 LUFS; fit/words/voice-dynamics JSON unchanged
  vs git (deterministic) = same audio as V1/V2 masters. Output public/e2al016/mix.final.wav (gitignored, rebuild in ~80 s).
- Picture input = learn/episodes/E2AL-016/e2al016.props.json (17 plays, 46 shots, 11 chapters + summary + outro; cuts in
  e2al016.meta.json). Unchanged.
- Bridge (shared, owned by the Learn 001 thread): branch claude/project-thread-76rupw,
  `python3 tools/gev2/learn/bridge.py <props.json> --mix <mix.wav> --out <dir>`. Waiting for its working commit.
- Next: bridge test on 2–3 shots (stance close-up, controlled closeout, long rotation) → compare with V2 stills → full render
  in the cloud (on V3 if frozen and better) → QC → e2a-learn-masters own branch + PR (do not delete current masters).

## Timings (from e2al016.meta.json, s)
Intro 0 · Why closeouts matter 12.09 · Stance 33.89 · Footwork 59.15 · Controlled closeout 87.98 · Vs shooter 117.17 ·
Vs driver 136.93 · Influencing direction 168.31 · Recovering after helping 190.77 · Long rotation 209.55 ·
Common mistakes 234.45 · Key takeaways 281.69 · Summary 305.76 · Outro 320.34 · end 327.12 (9,814 frames @30).
46 shots over 17 plays (pos, ctrl, m-overrun, late, help, stance, m-upright, footwork, influence, shooter, nonshooter,
driver, triple, long, m-nobal, m-straight, m-angle).

## Bridge test shots (compare against V2 stills at the same frame)
1. 33.89–51.9 `stance` side close-up (pitch 60, yaw -75, fov 30): bodies, knees, hands — hardest realism case.
2. 93.9–105.68 `ctrl` controlled closeout sprint→chop→arrive: footwork and planted-foot drift (known V2.1 weakness 2.5 cm).
3. 209.55–219.5 `long` long rotation (help + recover, 2 defenders moving): wide camera, readability.

## 24 Dec 00:30Z — bridge run
- Bridge dd456010 (76rupw): bodies 17/17 after a local engine fix (gev2/ground-reach-fix.patch: reach() past the last frame,
  play e2al16-driver; sent to the Learn 001 thread). 46/46 shots; ov3 mapped except `pin` (14) and screen `pin` (62) = the
  teaching labels (not drawn yet).
- Lint: 20 FAIL 'replay' (Learn reuses a play per chapter). gev2/mark_again.py <edit.json> writes shot.again → 0 FAIL.
- Commands: python3 tools/gev2/learn/bridge.py <props> --out /tmp/e016full --mix public/e2al016/mix.final.wav;
  python3 .../gev2/mark_again.py /tmp/e016full/edit.json; /tmp/e016full/run.sh --step 30 (sheet) / run.sh (film).
- Picture note: stance close-up defender looks more upright, feet narrower than V2 (key point of ch2).

## 24 Dec 01:25Z — full render on V3
- Bridge final cadee60c (76rupw) = Graphics Engine V3 frozen (b1vo7c e1632b5a). Local worktree /home/user/br branch gev2-016 =
  cadee60c + gev2/gev2-016-stance-and-ov3.patch (motion part only: guard.py + compile.py).
- props: python3 gev2/stance_optin.py e2al016.props.json /tmp/e016v3.props.json (gev2Stance X1 hip -0.08 lean 8 base 0.34).
- bridge → /tmp/e016v3f ; `setsid nohup ./run.sh` (resumable). 1.54 s/frame → ~4.2 h for 9,814 frames.
- Kits: series default whiteGold attack / navy defence (bridge default, do not change).
- OPEN: pin on the ch2 side close-up (33.9–51.9 s, orbit yaw -75 pitch 60 fov 30) is drawn ~200 px off X1: camera3At gives the
  pin camera (pos x 6.45 = side view) but the rendered picture is the frontal view of V2. High cameras are fine (ch4 checked).
  Fix later → re-render only that shot's frames (exporter re-renders touched frames).
- Delivery: master → own branch of e2a-learn-masters + PR (never /mnt/project-files); check sha256 after push.

## 24 Dec 06:35Z — DELIVERED (unpublished)
- Master V3 (GEV3): 5:27.12, 1920x1080 30 fps, 9,814 frames, lint 0 FAIL, joins 226 OK, -14.4 LUFS, TP -1.2, no black/freeze.
  sha256 78d0f10a4330a8b482a6c573b6b34784eb38ec9fe5e252b4b161a590fd0c9129 (verified on fresh clone after push).
- e2a-learn-masters branch claude/project-thread-kyxl9g, PR #2 into claude/project-thread-gjv0re (adds e2al-016/…_master_V3.mp4 +
  SHA256SUMS line; deletes nothing). Render took 4.3 h in the cloud (background runs die when the turn ends: keep a foreground
  sleep loop while it renders; the exporter resumes).
