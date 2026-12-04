# E2A_EUROLEAGUE_NBA_RIM_RULE_2026 — "EUROLEAGUE VS NBA: THE BASKET INTERFERENCE RULE"

Owner brief 2026-12-04 22:10Z (+ 22:19Z: FIBA → EuroLeague, official logos). Status: V01 delivered, **NOT published,
NOT scheduled**.

Folder map (brief structure adapted to the repo):
- 01_REFERENCE: reference video not received
- 02_RULES: rules-verification.md
- 03_SCRIPT: script.json (final narration, 7 lines)
- 04_STORYBOARD: storyboard.md (scenes, timings, graphics)
- 05_AUDIO / 06_SFX_MUSIC: README (take, sfx, music, mix, loudness)
- 07_ANIMATION: template/tactical/specs/_gen-rimrule.py → plays/rimrule-master.json; audit tools/motion/rimrule_audit.py
- 08_EDIT: template/tactical/episodes/_gen-rimrule.py (composition Tactical3DRimRule)
- 09_QC: qc-report.md
- 10_PUBLICATION: publication.md
- 11_FINAL_EXPORT: in the project folder /mnt/project-files/tactical-studio/E2A_EUROLEAGUE_NBA_RIM_RULE_2026/ (MP4s are not committed)

## Isolation (safety rules of the brief)
Only NEW files plus three opt-in, additive code hooks: `rig.ts` (new player id X9 height/build), `motion33.ts`
(`aim`, `ballArcs`, `v33tip` read only when a play sets them) and a new `Tactical3DRimRule` composition in
`Root.tsx`. Shared Tactical3D.tsx, overlays3d.tsx, screen3d, sfx, music, templates, other videos and scheduled posts:
untouched. Basket effects (rimfx3d.tsx), screen graphics and subtitles are local copies for this video.
League logos live in template/public/leagues/ (gitignored; owner-supplied files).

## Rebuild (from template/)
```
python3 tactical/specs/_gen-rimrule.py && npx tsx scripts/motion-dump-v4.mts tactical/plays/rimrule-master.json /tmp/d.json 60 && python3 ../tools/motion/rimrule_audit.py --dump /tmp/d.json --play tactical/plays/rimrule-master.json --def X9
python3 tactical/episodes/rimrule/_voice-rimrule.py      # voice.wav + words.json from the ONE take
python3 tactical/episodes/rimrule/_sfx-rimrule.py        # original sfx
bash tactical/episodes/rimrule/_audio-rimrule.sh         # music bed + sfx + voice dynamics -> public/rimrule/mix.final.wav
python3 tactical/episodes/_gen-rimrule.py --out /tmp/p.json --no-sfx --voice-mix rimrule/mix.final.wav
npx remotion render src/index.ts Tactical3DRimRule out.mp4 --props=/tmp/p.json --gl=swangle --concurrency=2 --crf=18
```
