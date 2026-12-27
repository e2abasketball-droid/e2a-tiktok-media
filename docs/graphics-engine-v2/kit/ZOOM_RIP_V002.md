# Zoom Rip Action V002 — rebuild guide (27 Dec 2026)

Owner brief 27 Dec 17:41Z "ELITE BASKETBALL REALISM & CINEMATIC REBUILD". Order: basketball accuracy, realism, cinematic execution. V001 stays untouched (`ZOOM_RIP.md`).

| What | Where |
|---|---|
| Scenario (opt-ins: coverage `apart`, flags `handoffShare` 0.08 + `dribbleGuard` false, duration 7.25 s so the make is on screen) | `tools/gev2/tactics/scenarios/zr/gev2-zr2.json` → `template/tactical/plays/gev2-zr2.json` |
| Strict motion gate (NEW, opt-in) | `tools/gev2/qc/motion_gate.py`, tests `tools/gev2/qc/test_motion_gate.py` |
| `apart` coverage (defender keeps a minimum distance in a window, ramped + low-passed) | `tools/gev2/tactics/defense.py` (`apart`), wired in `scenario.py` simulate |
| `handoffShare` (giver keeps his hand on the ball longer: both hands share it) | `tools/gev2/ball/refit.py` (default 0 = unchanged) |
| Edit (analyst camera + DHO / rip / finish angles, 11 shots, 33.0 s) | `tools/gev2/pieces/zoomrip2.py`, story `stories/zoom-rip-v002.json` |
| Sound | `tools/gev2/pieces/zoomrip2_audio.py` (cine-10, 17 dB under voice, 10 library SFX, no bounce/sneakers) |
| Voice (ONE take, never regenerate) | `template/public/zoomrip2/take-nathaniel.mp3`, script `template/tactical/episodes/zoomrip2/script.json`, STT words `stories/zoom-rip-v002.words.json`; master = 0–31.3 s, alt hook 31.76–35.14 s for a trial |

## Commands
```
python3 tools/gev2/tactics/scenario.py tools/gev2/tactics/scenarios/zr/gev2-zr2.json        # PASS, both screens LEGAL, 3/3 expect ok
python3 tools/gev2/tactics/intel.py template/tactical/plays/gev2-zr2.json
python3 tools/gev2/bodies.py gev2-zr2 --out /tmp/zr2/anim                                     # needs scipy
python3 tools/gev2/qc/motion_gate.py /tmp/zr2/anim/gev2-zr2.anim.json template/tactical/plays/gev2-zr2.json   # must say PASS
python3 tools/gev2/pieces/zoomrip2_audio.py tools/gev2/pieces/stories/zoom-rip-v002.json --voice take.wav --anim /tmp/zr2/anim --out /tmp/zr2/audio
python3 tools/gev2/pieces/zoomrip2.py tools/gev2/pieces/stories/zoom-rip-v002.json --anim /tmp/zr2/anim --out edit.json --mix /tmp/zr2/audio/mix.wav --srt subs.srt
python3 tools/gev2/pieces/upgrade.py edit.json edit_v3.json --look v3 && GEV2_ANIM=/tmp/zr2/anim python3 tools/gev2/pieces/placement.py edit_v3.json placed.json
# plate (layers []) --preset reel --profile ULTRA --budget 520 --segment 300, then overlay.sh placed.json bundle plate.frames MASTER.mp4 mix.wav
```

## Lessons (reusable)
- **The engine's own judge forgives 5 cm of trunk and 7 cm of limb**; a slow close angle shows them. Run `motion_gate.py` before any edit of a play that will be shown slowly or close.
- **The defence + body bake is chaotic**: any change (even the play's duration) moves contacts elsewhere. Change one thing, re-bake, re-gate; keep every passing scenario as a snapshot. Extending 6.6 → 7.25 s needed 14 variants.
- Baked hips sway ~0.1 m around the tracks: tracks 0.6 m apart can still cross shins. Use `apart` windows instead of moving paths.
- `handoffShare` makes the giver's arm stay out longer: pair it with `dribbleGuard: false` or the receiver's first push collides with the giver.
- A layup authored to end at the play's last second is NOT a make on screen: the refit retimes it (here 6.64 → 6.85 s). Check the ball through the net on a frame.
- Analyst camera for this set (9:16): orbit target (0.3, 3.9, 0.5), dist 25.5, pitch 42, yaw 90, fov 34 (sideline, basket on the right, all ten players).
- Floor painters in this reel use coach coordinates (not mirrored); check one still before trusting a floor word position.
- Export workers hold the render lock for `--budget` seconds: a big budget on a short test blocks the next render.
