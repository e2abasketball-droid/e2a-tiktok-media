
## Progress 24 Dec ~00:50Z
- Bridge 76rupw dd456010 applied to the V5 props: 53/53 shots, every ov3 type mapped, 29 plays baked (bodies.py). Sheet (--step 30, 410 pictures) checked: plays, captions, chapters OK. Exporter needs `--force`: the reel "replay" lint FAILs on Learn shots that reuse a play (expected in Learn).
- Missing in the bridge: shot.screen `pin` (77 in 014: CHASER/WING/GAP/IN FRONT...). Added here as gev2 scene labels (vfx/labels.ts) with opt-in `minPx` so 16:9 words are not drawn at the reel minimum: bridge-pin.patch (apply on 76rupw dd456010). Sent to the 001 thread to absorb.
- Full render started 00:50Z on V2.1 + patch: /home/user/e014work/full (about 2.6 s/frame, ~9 h for 12,275 frames, resumable). If V3 (~05:00Z) is ready and better, re-run there.

## 24 Dec ~01:15Z — switched to V3
- V2.1 vs V3 bodies on c2-shift / c6-lay / c7-stepup: planted foot drift max 2.6/1.3/1.0 cm -> 0.4 cm, same plays, 0 overlaps. V3 chosen.
- Final bridge = media 76rupw cadee60c (V3 frozen e1632b5a + learnPins + shot.again + series kits whiteGold/navy). My pin patch NOT used (001 did learnPins).
- Bodies re-baked in V3 (29 plays), edit regenerated, sheet --step 60 checked (pins, captions, chapters, colours OK). Voice/captions name no team colour.
- Full render started 01:15Z: `python3 tools/gev2/learn/bridge.py <props> --out /home/user/e014work/v3full --mix <V6 wav>` then `run.sh` (resumable). Mux: video + V6 audio.

## 24 Dec ~09:20Z — DELIVERED (unpublished)
- V7 master: 12,274 fr, 409.13 s, V6 audio stream-copied (md5 713a4654… identical), -14.8 LUFS, TP -1.6, flash PASS. sha256 f7b487ec…87b7, 372 MB.
- e2a-learn-masters branch claude/project-thread-bxhsv9, PR #17 into claude/project-thread-gjv0re (replaces V6 per one-MP4 rule). Fresh-clone sha verified.

## V8 (28 Dec, owner chapter-intro audit)
- Cause: script never had spoken chapter titles (only ch1). Fix: one Nathaniel patch take (148 cr, flow ZmmZH17zWl62qJr76r2t), `_titles.py` inserts each title 0.45 s after its card + 1.0 s pause. Code = v8/v8-titles.patch on top of s87kmj 008b1c8e + v8/*.py.
- Render: bridge fin014 cadee60c, `/home/user/e014work/v8full` (--no-bodies, anim v3full), 251 min.
- Master V8 sha256 bfcc68f7…08c5, 432.7 s, -14.8 LUFS, TP -1.3, flash PASS, dropout gate PASS, real Scribe STT of master: 11 titles + last 10 s OK.
- Masters PR #75 MERGED (92c1282) into claude/project-thread-gjv0re: e2al-014 = V8 only. Fresh-clone + lfs pull sha verified. Not published.
- Rules gate (MASTER PROMPT v2): chapter/outro checks pass except ch2 heuristic ("1-3-1" vs "one-three-one", false positive) and OUTRO_REF (project reference file sha differs; our clip correlates 0.99999 with it). Play-motion findings noted only (owner: do not touch plays).
