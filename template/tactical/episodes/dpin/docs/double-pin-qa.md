# Double Pin V1 — QA report (2 Dec 2026)

| Check | Result |
|---|---|
| Tactical validator `tools/dpin_validate.py` | Shooter 41 pass / 1 warn, Over 46 / 1, Seal 47 / 1 — all **PASS** (0 fail). Warn = acceleration 18.4 m/s² (limit 20). |
| `scripts/test-play.mts` | 26/26, 27/27, 28/28 |
| Ball ownership / no travel | validator: no orphan frames, hold displacement ≤ 1.3 m, every moving ball-holder dribbles |
| Defensive causes | every defender onset follows a declared cause by ≥ 0.15 s (audit in `validation/*.json`) |
| `qc-realism-v33` | ball-body frames 0 for all ten players, three plays |
| `qc-tactical3d` (edit A) | all pass except: duration 52.8 s (generic 30–40 band; brief allows 50–70) and O3 fingertip 64 mm from the engine ball point during the Seal drop step (limit 40 mm; ball-body 0, not visible at phone size) |
| `qc-bounds` (every 3rd frame) | 3 violations, all the same subtitle 3 px low on one frame of its entrance (7.9 s) |
| `qc-floor-flicker` | 1,581 frames, 0 bad |
| `qc-video` | PASS (−14.8 LUFS, TP −1.7) |
| Loudness | master −14.8 LUFS, LRA 2.7, TP −1.7 dBTP · trial −14.9 LUFS, TP −1.8 dBTP |
| Trial variant | hook C from the same take, 3 % zoom + grade + voice EQ, SSIM 0.64 vs the CTA master of C |
| Audio content | voice + `cine-09` bed only; no bounce, dribble, crowd or whoosh SFX added |
| Truth gating | every graphic claim (pinned, over, help, open, seal, right side empty, top of zone out) is drawn only inside the validator's truth window; the generator fails otherwise |
| CTA | "VIDEOS LIKE OURS? / DM “CONTENT”", lower placement, last 2.6 s, audio bit-identical (apply_content_cta QC pass) |

Known limits: wide shots of the full base action are width-bound in 9:16 (players small); the reads are shown in tighter
cameras. Real players/teams are not reproduced; the reads' exact geometry is our reconstruction (see reference analysis).
