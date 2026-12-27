# E2AL-004 · Pick and Roll Defensive Coverages · remake on Graphics Engine V2.1/V3

Thread "Rehacer Learn 004: coberturas pick and roll" (23 Dec 2026). Branch `claude/project-thread-wlxs83` (from `claude/project-thread-ea4muq` 15b62b8c).
Owner ask (23 Dec 23:38Z): remake E2A Learn 1–30 with the new graphics, latest version. Not published. Current master is NOT replaced or deleted.

## Sources (do not regenerate anything)
- Latest version = **V8** = V7 picture + audio-only fix (music dropouts 0:08/0:10). Project folder `E2A_LEARN/E2AL-004_PNR_DEFENSIVE_COVERAGES/V8/`.
- Audio: the AAC stream of the V8 master, copied as is (mono 48 kHz, 464.81 s, −14.9 LUFS, TP −1.6). Voice = Nathaniel take of 8 Dec + V6 patch. 0 credits.
- Edit/timeline: `e2al004.props.V7.json` (project folder V7/): 62 shots, 21 plays, 128 Learn graphics, 13,945 frames @30.
- Plays: the 21 `template/tactical/plays/e2al4-*.json` on this branch are the V7 versions taken from those props (incl. V7 level-good 3-second fix).
- Episode source of V6/V7: `template/learn/episodes/E2AL-004/` (copied from `claude/project-thread-cwbw97` 5721aa9).
- `timeline.json` here: chapters (10) and shot → play map.

## Plan
1. Bodies + ball for all 21 plays with `tools/gev2/bodies.py` (out `/tmp/e2al4/anim`, not in git).
2. Bridge 16:9 Learn → gev2 from the Learn 001 thread (shared, do not write our own).
3. Draft + QC, then full render (on V3 if frozen and better), mux V8 audio, loudness, SRT unchanged.
4. Push master to own branch of e2a-learn-masters (`e2al-004/`) + PR for the owner.

## How to resume (if the machine changed)
```bash
pip install scipy; (cd template && npm ci)
# props = V7 props with the fixed plays of this branch (rebuild): python3 - see "props" below
python3 tools/gev2/learn/bridge.py /tmp/e2al4/e2al004.props.gev2.json --out /tmp/e2al4/br --mix /tmp/e2al4/mix.v8.wav --jobs 3
bash /tmp/e2al4/br/run.sh --force      # --force: the lint FAILs only on Learn replays (marked by the 2D badge "REPLAY"); resumes from the frames on disk
```
- props: load V7 props from the project folder, replace every `episode.plays[k]` by `template/tactical/plays/e2al4-<k>.json` of this branch.
- mix: `ffmpeg -i <V8 master> -map 0:a -c copy v8audio.m4a` then decode to wav (24-bit 48 kHz).

## Log
- 23 Dec ~23:55Z: started; plays written; bodies running.
- 24 Dec 00:10Z: engine fix closeout_path (blitz-short crash). New ball judge found visible faults; fixed in plays: scram (pick-up travel ->
  dribble to the end), hedge-late / hedge-notag / switch-bad (layup released under the ring -> released at y 2.0 m; also removes a 3-step travel).
  Left as known: ball touches the receiver's trunk ~0.05 s before the catch on the pass behind the hedge (roller catches from behind; 15-25 cm),
  ball grazes a defender's forearm/thigh/upper arm during a dribble (blitz-split, hedge-good, hedge-over, ice-pop head 12 cm at the pass windup).
- 24 Dec 00:20Z: bridge (76rupw dd456010) merged; fix numeric diagram cols; new pins layer (learnPins, 53 labels). Test sheets OK.
- 24 Dec 00:35Z: full render started (tacticalV21, ~2.1-2.6 s/frame, 13,945 frames => 8-10 h).
- 24 Dec 00:50Z: V3 frozen (b1vo7c e1632b5a) tested: 21/21 bodies, same 6 known ball touches, nothing new. V2.1 render stopped at ~1,100 frames.
  Merged the final shared bridge 76rupw cadee60c (V3 + shared learnPins: our pins.tsx removed, PIVOT LOCK, kits whiteGold,navy default).
  Bridge re-run (re-bake in V3) -> /tmp/e2al4/br; `bash run.sh` (no --force needed now). Full render on V3 started 00:58Z.

## 24 Dec 08:55 UTC: DELIVERED
- Full V3 render done (13,945 frames), muxed with the V8 audio. −14.9 LUFS, TP −1.6 dBTP, 464.83 s.
- Master pushed to e2a-learn-masters branch claude/project-thread-wlxs83 as e2al-004/..._master_V9.mp4, sha256 5b3919e10d07438b26f772a5582af9de77192fbe2751866b1110eb480c2a0108 (downloaded back, matches). PR #15 into claude/project-thread-gjv0re. V8 kept until the owner decides.
- Render tip: background runs stop at 2 h; the exporter resumes, so 10-min foreground chunks (`timeout 570 bash run.sh`) work. The final encode takes ~15 min.

## 25 Dec: V10 (owner corrections)
- AT THE LEVEL 2:41: play e2al4-level-good, X1 now recovers over the top and ends at (-1.8, 8.15), 1 m in front of O1 on his line to the rim (was behind, y 9.8-9.9). Re-baked (0 ball errors), redraw.py --delete -> 858 frames (4407-5264) redrawn; rest identical to V9.
- Outro: mix.v10.wav = V8 mix with 457.30-460.95 s replaced by music bed (music.mp3 of cwbw97, lag -191, gain 1.6191, residual -57 dB) + Learn 001 standard outro ref at 457.33 (compressed 2.5:1, active-RMS matched, limiter -2 dB). Details v10_outro_fix.json. STT (Scribe) of last 10 s OK.
- Master V10 sha256 ad48bca5efefa06258bb596cfd4a0b60cba824a808f8a09728b5713adab0dcf1 -> e2a-learn-masters PR #62 (removes V9). SRT V10 in project folder V10/.

## 27 Dec: V11 (eight owner corrections)
- Drop (drop-good): X5 retreats ~0.75 m toward the rim while the roller comes down (3.49-4.5 s), instead of standing still.
- At the level (level-good): X1 goes over the screen and straight in front of O1, no circling; X5 starts retreating at 3.05 s to make room (else 14 overlap frames).
- Switch mistake (switch-bad, shots 23/47): O1 stops in the crowded paint and throws an overhead pass to the left-corner shooter (O3): three; X3 closes out late.
- Blitz (blitz-good, blitz-short, every shot): X1 and X5 shoulder to shoulder in front of O1 (0.8 m apart) from 3.05 s; blitz-short pass is now overhead over the trap. blitz-split kept with its gap on purpose (it is the "split the blitz" mistake).
- ICE (ice-good, ice-pop, ice-bad): after the pass out X5 goes back to O5. ice-bad (angle set late, shots 31/43): stop in the middle, kick out to the left corner (O2), three, X2 closes out late.
- Overcommitted hedge mistake (shot 49): 0.5 s longer (starts 0.3 s earlier, cut 0.2 s later at 400.953); shots 48/50 shortened; audio unchanged.
- Late weak-side rotation mistake (shot 55): new play e2al4-blitz-latehelp, X4 stays glued to O4 and only leaves on the skip pass, still 2.8 m from the shooter at the release. Shot 27 keeps blitz-short. Anim note in the play file.
- All bakes 0 ball errors, 0 overlaps (known: ice-pop X1 head 13.9 cm at 3.77 s, same as V9/V10). Shot changes: v11_shot_changes.json. redraw.py on the 8 re-baked plays + manual delete of the changed shots and the two 2D diagrams (257.6-269.7 s, 328.1-335.0 s); frames.sha1.json rewritten with --plan so the exporter keeps the rest.
