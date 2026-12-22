# E2A WEEKLY — reusable news-reel template (Remotion)

Series: international basketball news in ~75 s, 9:16 1080×1920, 30 fps, English, Nathaniel narrator, no presenter by default.
Composition `E2AWeekly` (src/weekly/Weekly.tsx) + thumbnail `E2AWeeklyCover` (src/weekly/Cover.tsx), registered in src/Root.tsx.
EP001 (14–20 Dec 2026) is the reference episode: `weekly/episodes/ep001/`.

## New episode in 8 steps
1. `weekly/episodes/epNNN/` ← copy ep001's `episode.src.json` + `script.json`.
2. Pick 8 stories inside the period. VERIFY each fact on a primary source (league/club/FIBA release, official box score)
   and write `SOURCES.md` (fact → URL → VERIFIED / NOT VERIFIED). Rewrite any line you cannot verify. No rumours.
3. Photos: only free licences (Commons CC0/CC BY/CC BY-SA, or owned/licensed). Write `LICENSES.md` (file, author, licence, date,
   use). Put files in `public/weekly/epNNN/img` (gitignored: third-party photos never go in this PUBLIC repo).
   Cut-outs: rembg (isnet-general-use) → `public/weekly/epNNN/cut/*.png`.
4. Voice: `python3 tools/narrator.py params script.json` → ONE ElevenLabs take (Nathaniel, eleven_v4, one continuous paragraph,
   one short tag) → Scribe connected to the TTS node (0 cr) → `words.json`. Music: one instrumental bed (fast, fun, not epic).
5. Edit = `episode.src.json`: stories (counter/header) + flat list of shots, each anchored to a spoken phrase.
6. `python3 tools/weekly/build_episode.py episode.src.json --words words.json --out props.json` (validates anchors, shot
   lengths ≥ 0.35 s, builds captions) → import the props in Root.tsx (one line).
7. `python3 tools/weekly/mix_episode.py --props props.json --voice voice.mp3 --music music.mp3 --out /tmp/mix`
   (voice untouched, music ducked under speech, SFX from `public/sfx/e2a/` at props.sfx, −14 LUFS / TP ≤ −1 gate).
8. Render: `npx remotion render src/index.ts E2AWeekly out.mp4 --props=weekly/episodes/epNNN/props.json --gl=swangle
   --browser-executable=<headless shell> --concurrency=3 --muted` → mux with mix.wav → QC → trial version → covers.

## Anchors
`"at": "<words>[#n][@end][±sec]"` — consecutive spoken words, case/punctuation-insensitive; `#2` = 2nd occurrence;
`@end` = end of the phrase. Inner keys ending in `At` (climbAt, lightAt, badgeAt, vanishAt) and `stats[].at` resolve the same way.
Use long unique phrases: "Two." also matches "two first-round", "Six." matches "six blocks".

## Shot types (src/weekly/shots.tsx)
photo (title/kicker/lines over a still, small lateral drift, NO auto zoom) · counter ($ count-up) · title (series title + strip)
· index (01/08 story card) · picks (draft picks vanishing) · rule (explainer card + source line) · ladder (ranking climb + cut-out)
· headline (big headline, blurred photo, cut-out) · statBig (huge number + scorebug) · streak (N lights) · trio (3 stats + head crop)
· stamp (humour/reaction card) · score (final score + badge) · passes (E2A ILLUSTRATION ball-movement network, labelled)
· record (value vs record bar) · bigNum · map (Africa outline + cities; africa.json) · montage · end (logo + EVERY WEEK).
Every photo shot shows a `credit` line (place/date "(file)" + author + licence).

## Chrome (automatic)
Gold progress line, "E2A WEEKLY EP NNN" bug, counter NN/08 + 8 pips, story header (league + headline), captions
(Inter 700, white, numbers/keywords in gold: WEEKLY EXCEPTION to the Minimal White standard because the series brief asks for it).
Safe zone: top 200 / bottom 1560 px; captions at y≈1400; credits at y≈1318.

## Presenter layer (future)
`episode.presenter = {src, mode:'pip'|'full', from, to}` plays the owner's own recording (OffthreadVideo) over the graphics.
null = no presenter. Never an AI avatar.

## Editorial rules (from EP001 brief, permanent for the series)
- Never invent figures, records, quotes, injuries or signings; no rumours as facts. One unverifiable qualifier → drop it.
- Never present a file photo as if it were from this week's game: label "(file)" and year; if a player wears another club's
  jersey, crop to the face / mask the jersey and say "other club" or use no player photo.
- No fake AI photos of real events; any illustration is labelled "E2A ILLUSTRATION · NOT GAME FOOTAGE".
- No team/league logos (trademarks) unless licensed. No presenter avatars.
- Visual change every 0.7–1.8 s (EP001: 37 shots, mean 2.1 s incl. holds with internal animation).
- Unauthorised material anywhere → episode stays INTERNAL PROTOTYPE.
- Never publish automatically; IG Reel always needs a clearly different trial version reusing the same voice take.

## Errors found in EP001 (avoid)
Doubled player (photo + offset cut-out of the same image) → use a plate + cut-out only. Headline behind cut-out → text in front.
Old-club jerseys visible after cut-out → head crop + bottom fade mask. Anchor collisions ("Two."/"two"). Commons API/upload 429
from the container → query via browser, retry with sleeps. SFX bus too hot → −5 dB on all events.

## V2 (EP001 V002, 22 Dec 2026): photo-first, no numbering
- Composition **E2AWeeklyV2** (`template/src/weekly/v2/`): `photo.tsx` (PhotoLayer, labelled Placeholder, PhotoTag, Mosaic), `fx.tsx` (headline, count, chips, ladder, results, tristat, score, recordbar, turnaround, facts, label, source), `WeeklyV2.tsx` (8 transitions, bug, discreet progress line, white subtitles with gold names/numbers).
- Episode source: `weekly/episodes/ep001_v2/episode.src.json` (`"v2": true`). Shots `photo|ident|close` with `tr`/`td`; graphics are `overlays` with `kind`. Nested anchors (`items[].at`, `games[].at`, `stats[].at`, `steps[].at`, any `*At`) are resolved by `build_episode.py`.
- Photos: `assets.photos[ID] = {label, status, src?, credit?, focus?}`. No `src` → PLACEHOLDER (never a random image). Files go in `public/weekly/<ep>/photos/` (gitignored). **Owner rule 22 Dec: never search for or download photos from the internet for the Weekly; only owner-provided or approved material.**
- Audio: `tools/weekly/mix_v2.py` (voice-first: −18 dB under speech, −9 in gaps, EQ pocket, de-esser, report of voice dominance / mono / small speaker). SFX: `ep001_v2/sfx.events.json` → `tools/audio/e2a_sound_events.py render`.
- Words: always real STT (Scribe on the uploaded take), not the TTS alignment (≈0.25 s late at the end of long takes).

## V3 — premium editorial system (EP001 V003, 22 Dec 2026)
- Composition `E2AWeeklyV3` (`template/src/weekly/v3/`): `kit3.tsx` (team palettes, Anton + Inter, Cut/Pic/FileTag/Reveal/Swap…),
  `scenes3.tsx` (12 scene types with variants: hook A/B/C, bucks, curryDark, curryRank L/R, boston, giannis, zvezdaScore, zvezdaAssists,
  milano, wnba, ahly, close A/B), `WeeklyV3.tsx` (entry transitions + adaptive captions).
- Build: `python3 tools/weekly/build_v3.py template/weekly/episodes/ep001_v3/episode.src.json --words <words.json> --out <props.json> [--variant type=X]`.
- Test stills (one browser): `cd template && node scripts/weekly-v3-stills.mjs <props> <outdir> 0.4 <frames…>`.
- Photos and cut-outs live in `template/public/weekly/<ep>_v3/` (gitignored; owner-provided, rights pending). Cut-outs made locally with rembg
  `birefnet-general`, one image per process. Never send third-party photos to external services; never remove watermarks.
- Layout by news type and photo-adaptation rules: `/mnt/project-files/E2A_WEEKLY/EP001/V003/docs/05_COMPONENTES_REUTILIZABLES.md`.

## V4 — E2AWeeklyV4 (EP001 V004, 22 Dec 2026)
- Comp `E2AWeeklyV4` (`template/src/weekly/v4/`): same props format as V3 (`tools/weekly/build_v3.py`), new scenes (`scenes4.tsx`) and reusable data-driven components (`components4.tsx`: TeamLogoReveal, MoneyCounter, MoneyField, FineAnnouncement, DraftPickRemoval, HistoricScoringRank, StatCounter, WinStreakTracker, SportsScoreboard, RecordProgressBar, ScheduleReveal, ChampionshipReveal/Trophy).
- New in the composition: `diagonal` transition (full-screen team-colour mask) and per-scene `quiet` caption windows.
- Figures live in `episode.data` (see `episodes/ep001_v4/_gen_src.py`); hooks A/B/C are lists of beats in `Hook`.
- Voice re-edits without regeneration: `tools/weekly/assemble_voice.py voice_plan_X.json` (cuts at measured silences, remaps words).
- SFX: `episodes/ep001_v4/_gen_sfx.py X` → `tools/audio/e2a_sound_events.py render`. Mix: `tools/weekly/mix_v2.py --under-db 18 --gap-db 9`.
- Stills: `node scripts/weekly-v4-stills.mjs <props> <outdir> <scale> <frames…>` (bundle at /tmp/w/bundle4).
