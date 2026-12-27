# MDS demos E and F

## DEMO E — "What E2A Studio can make for your club" (Creative Studio profile, 9:16, 27.7 s)
Compositions `MdsDemoEClub` (E2A), `MdsDemoEClubHarbour` (Harbour City Basketball, FICTIONAL), `MdsDemoEClubRedgum`
(Redgum Valley Basketball Club, FICTIONAL). Same component `DemoE`; only the `skin` prop changes (`E/skins.ts`: palette,
club name, monogram crest, fictional flag -> "CONCEPT — FICTIONAL CLUB" disclaimer). Fonts, spacing, timing, components
and audio are identical. All figures are SAMPLE DATA (tagged on every card).

- Timeline: `E/timeline.json` (shared by `DemoE.tsx` and the audio script).
- Components: sp.team-intro, sp.player-card, sp.result-card, sp.stat-bars, sp.standings, ty.impact-title,
  ty.club-color-text, tr.team-color (one transition family, 3 uses), demo-local SVG crest (`E/Crest.tsx`).
- Audio (shared by the three skins, gitignored): `python3 template/src/mds/demos/E/audio_demoE.py`
  -> `template/public/mds/demos/E/demoE_mix.wav` (music/e2a_music.py track drive_a, `--no-sfx --no-duck --history ''`;
  7 SFX from `template/public/sfx/e2a/`; one fixed gain + limiter to -14 LUFS).
- Render: `tools/mds/render.sh MdsDemoEClub out.mp4` (and the two other ids).

## DEMO F — E2A Learn clarity demo (Learn profile, 16:9, 30.4 s)
Composition `MdsDemoFLearn`: card BEFORE -> original span -> card AFTER -> same span + MDS Learn layer (sequential).
- Source span: E2AL-004 V7 master, 52.0–66.0 s (chapter 2 "Drop coverage"). Copy it (gitignored, the master is only read):
  `template/src/mds/demos/F/make_span.sh` -> `template/public/mds/demos/F/e2al004_v7_52-66.{mp4,wav}`.
- Data: `python3 template/src/mds/demos/F/prep_demoF.py` -> `F/data/demoF.json` (committed): word timings from the V7
  props (`episode.words`), one-line subtitle groups (tools/mds/mds_subs.py), subtitle y per group clear of projected
  player boxes and the master's baked captions, per-frame play time + orbit camera (re-implementation of
  `t3d/camera3d.ts`, verified on master frames) so tactical overlays follow the real play.
- Render: `tools/mds/render.sh MdsDemoFLearn out.mp4`.
