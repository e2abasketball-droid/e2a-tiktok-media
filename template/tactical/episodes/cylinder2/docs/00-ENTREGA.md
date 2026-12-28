# THE CYLINDER PRINCIPLE · V2 · delivery (NOT published)

Folder: `/mnt/project-files/tactical-studio/E2A_CYLINDER_PRINCIPLE/V2/` (V1 untouched one level up).

| File | What |
|---|---|
| e2a-cylinder-principle-v2-master.mp4 | Master, primary hook, 43.97 s, CTA |
| e2a-cylinder-principle-v2-trial.mp4 | Trial reel: hook B ("One of these plays is a foul…"), same take, modified file (SSIM 0.66) |
| e2a-cylinder-principle-v2-cover.jpg | Cover "LEGAL OR FOUL?" (A/B split at contact) |
| *.srt | Subtitles master / trial |
| diagnostics/e2a-cylinder-v2-diagnostics.mp4 | A legal no graphics · B illegal same camera · C side by side · D contact tracking · E cylinder states · F continuous (540×960, silent) |
| docs/ | 01 V1 issues + root causes · 02 V2 changes · 03 FIBA verification · 04 hooks + script · 05 timestamped QA · 06 limitations · 07 reusable components · 08 caption + thumbnail · contact sheet |

Sources: media repo branch `claude/project-thread-uckhe3` (specs/_gen-cylinder-v2.py, plays/cyl2-*.json, episodes/_gen-cylinder2.py, episodes/cylinder2/, src/t3d/cylinder3d.tsx, scripts/qc-cylinder.mts).
Rebuild: `python3 tactical/specs/_gen-cylinder-v2.py` → contact audit `scripts/qc-cylinder.mts` (usage in its header) → `python3 tactical/episodes/_gen-cylinder2.py --mode P --out props-P.json` → render Tactical3DV2 → mux `public/cylinder2/mix-P.wav` (limiter) → `tools/apply_content_cta.py --variant C_clubShort --set headline="VIDEOS LIKE OURS?" --set topY=1430`.
Voice: one Nathaniel take, ~1,043 credits (flow X8cMuMvc0H0R1GjuMMlR). Never regenerate.
