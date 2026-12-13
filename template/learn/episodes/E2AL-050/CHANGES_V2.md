# E2AL-050 The Horns Offense: V2 (13 Dec 2026)

Owner audit prompts C-050-1..4 on the V1 master (sha 67c1d95b…). Branch from mgxks2 ea4fd0a2 (017 shared SYS fixes).

| Item | V1 | V2 |
|---|---|---|
| C-050-1 pass apex (SYS-2) | tag skip O1→O3 5.17 m (rendered V3.3 ball), 4 more passes 3.43–3.46 m | playkit pass cap (shared): max 2.74 m, 0 above 3.4 m; tag skip arc 3.4 (speed 13 m/s), hedge roll pass arc 3.0 (receiver under control) |
| C-050-2 three seconds | g2 O3 stays at (0.3, 4.65) after the kick: 3.4 s | O3 clears to the weak-side short corner right after the kick; bsdho roller (O5) clears to the short corner after the reversal (was 4.1 s) |
| C-050-3 A-DROPOUT | — | deferred by the owner |
| C-050-4 text ≥ 18 px (SYS-7) | 5-column diagram player numbers 9–15 px | shared MiniCourt min 18 px (017 fix in base) |
| C-050-4 shot arcs out of the top (SYS-9) | g1/g3 replays on CAM_TOP (region stops above the rim), g2 push-in 0.96 | replays on CAM_MAIN, game shots end on a slow pull-out (1.03); new check learn/tools/shot_arc_frame.py: 0 frames out |
| C-050-4 captions (SYS-7) | 4 captions under reading time, long replay titles read in silence | reading-time pass + SYS-3 caption_cover (1 caption moved to the top); 4 captions and 3 replay titles shortened |

Unchanged: cuts and duration (407.772 s) so the V1 audio is reused bit-identical (stream copy). Still in the plays (as in V1):
m-bigs / m-stop are taught mistakes (bigs in the lane); test-play dhopnr ball speed 16.8 m/s, drop/split generic "open"
≥ 1.8 m, m-moving (taught moving screen). Elbows at y = 5.95 sit on the validate.py boundary (counted inside; strict
count only flags m-bigs / m-stop).

Render: `W=/tmp/e2al50v2/chunks CONC=4 bash learn/episodes/E2AL-050/_render.sh` (needs public/e2al050/mix.final.wav,
gitignored: decode of the V1 master audio), then `bash learn/episodes/E2AL-050/_final_v2.sh V1.mp4 OUT.mp4`.
