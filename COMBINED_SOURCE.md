# E2A — Código fuente Remotion combinado (10 dic 2026)

Este paquete reúne **la versión más actual** del motor de vídeo de E2A (repo `e2a-tiktok-media`), juntando en una sola
rama (`claude/project-thread-ye0v4w`) todo el trabajo que estaba repartido en ramas `claude/*` sin fusionar.

## Qué hay dentro
- `template/src/` — código Remotion (React + three.js). `Root.tsx` registra las 24 composiciones:
  Tactical3D (reels 9:16), E2ALearn (16:9), Tactical3DLandscape, RimRule, NewFouls, Defensive Masterclass,
  EuropeanWay (documental), Comedy, CTA, laboratorios (AnimLab, ChoreoLab, Probe3D) y las plantillas antiguas (Main, Daily, Pro, Tactical 2.5D).
- `template/tactical/` — jugadas, generadores de episodios y props de los reels.
- `template/learn/` — E2A Learn: kits (`learn/lib/*.py`), validadores, herramientas y los episodios E2AL-001…060.
- `tools/`, `template/tools/`, `template/scripts/`, `scripts/` — narrador, QC, mezcla de audio, portadas, variantes trial.
- `produccion/`, `docs/e2a-video-memory/`, `CLAUDE.md` — estándares y memoria de producción.
- Modelos 3D de jugadores (`.glb`) y logos de marca.

## Qué NO hay (a propósito)
- `node_modules`, renders, másters y cualquier MP4/MP3/WAV/FLAC (voces, músicas, vídeos), fotos y fotogramas, `media/`.
- Secretos o credenciales (no hay ninguno en el repo) y material privado FBCV.
- Para renderizar un episodio concreto hace falta su audio (`template/public/...`): está en GitHub en la rama combinada.

## Cómo usarlo
```bash
cd template
npm ci
npx tsc -p . --noEmit          # comprobación de tipos (0 errores al empaquetar)
npx remotion studio             # vista previa
npx remotion render src/index.ts E2ALearn out.mp4 --props=learn/episodes/E2AL-060/e2al060.props.json --gl=swangle
```

## Cómo se combinó
1. Base: `claude/project-thread-v7qtr7` (E2AL-060, lo más nuevo de E2A Learn, incluye la cadena 001→050).
2. Fusión limpia con `claude/project-thread-d1dmmy` (Zone Breaker 2-1-2 + Sound Design System v1 + Triple Impact).
3. Después, el resto de ramas con trabajo sin fusionar, de la más antigua a la más nueva.
4. Motor 3D (`template/src/t3d/…`): fusión a 3 bandas archivo por archivo. Se añadieron los cambios de cada rama que encajaban
   sin conflicto real; los cambios aditivos de los episodios Learn 051–059 se unieron a mano. Comprobado: TypeScript 0 errores,
   las 24 composiciones cargan y se renderizaron fotogramas de prueba de Tactical3DV2 y E2ALearn.
5. `learn/lib/dho.py` existía en dos versiones distintas (E2AL-047 y E2AL-052): queda la de 047/056 y la de 052 está en
   `learn/lib/_variants/`.

### Cambios del motor que NO se incorporaron (ramas antiguas de reels, 27 nov–5 dic)
Estas ramas modificaron el motor 3D de forma incompatible con la versión actual. Su código de episodio sí está incluido, pero para
re-renderizar exactamente esos vídeos usa su propia rama:
- `claude/l13-04-rejecting-the-screen` (2026-12-05): compile33.ts library33.ts motion33.ts 
- `claude/project-thread-2fjqcf` (2026-12-05): compile33.ts library33.ts motion33.ts 
- `claude/project-thread-5436df` (2026-11-30): compile33.ts library33.ts motion33.ts 
- `claude/project-thread-65b62c` (2026-12-02): Scene.tsx Tactical3D.tsx compile33.ts library33.ts motion33.ts overlays3d.tsx screen3d.tsx 
- `claude/project-thread-f1b97v` (2026-11-19): asset_licences.json 
- `claude/project-thread-pf5wsp` (2026-12-02): Scene.tsx Tactical3D.tsx compile33.ts library33.ts motion33.ts overlays3d.tsx screen3d.tsx 
- `claude/project-thread-qocfjn` (2026-11-27): Tactical3D.tsx overlays3d.tsx rules3d.tsx 
- `claude/project-thread-uckhe3` (2026-12-01): Tactical3D.tsx compile33.ts library33.ts motion33.ts 
- `claude/project-thread-unp1er` (2026-12-03): Scene.tsx Tactical3D.tsx compile33.ts library33.ts motion33.ts overlays3d.tsx screen3d.tsx 
- `claude/project-thread-uxzlvy` (2026-12-01): Scene.tsx Tactical3D.tsx compile33.ts library33.ts motion33.ts overlays3d.tsx screen3d.tsx 
- `claude/project-thread-vrko0c` (2026-12-02): Scene.tsx Tactical3D.tsx compile33.ts library33.ts motion33.ts overlays3d.tsx screen3d.tsx 
- `claude/project-thread-x06xul` (2026-12-01): compile33.ts library33.ts motion33.ts 
- `claude/project-thread-yvyx8g`: cambios antiguos de `playkit.py` sustituidos por las reglas de balón posteriores (`ball_rules`).

## Ramas incluidas (base + 103 ramas, de la más nueva a la más antigua)

| Rama | Commit | Fecha | Último cambio |
|---|---|---|---|
| `claude/project-thread-v7qtr7` | 03983e3 | 2026-12-10 | E2AL-060: final AAC chain with 15.5 kHz lowpass (true peak -2.3 dBTP) |
| `claude/project-thread-1sw2dn` | ea4ef1c | 2026-12-10 | E2AL-057: ch9 table rows follow the narration (no 4 s freeze), finish paths |
| `claude/project-thread-npnhvc` | aa38cb9 | 2026-12-10 | E2AL-056 g3: X5 recovers off the passing lane (ball_contact_audit 0), still late |
| `claude/project-thread-pcarwd` | 833ad16 | 2026-12-10 | E2AL-055: ONE Nathaniel take (308.9 s, real Scribe check word-for-word), voice fit 5:59.6, mix -14.8 LUFS, final prop |
| `claude/project-thread-1h1s69` | f168318 | 2026-12-10 | E2AL-051: voice fit (Scribe-verified take), edit generator, AUDIO SYSTEM V2 mix, render scripts |
| `claude/project-thread-zp9e86` | de0df8b | 2026-12-10 | E2AL-059: voice fit, edit generator, audio mix, render scripts, thumbnail |
| `claude/project-thread-03dzgj` | c787544 | 2026-12-10 | E2AL-053: Nathaniel take (one generation, verified by independent Scribe transcription), fit, mix -14.4 LUFS, final p |
| `claude/project-thread-x5gatu` | 73e2788 | 2026-12-10 | E2AL-054: Nathaniel take (one take, verified by real transcription), voice fit 5:59.8, -14.8 LUFS mix, final props |
| `claude/project-thread-e35o4e` | 3cb63c1 | 2026-12-10 | E2AL-058: one Nathaniel take (ASR-checked 799/799), voice fit 359.6 s, mix -14.9 LUFS, props |
| `claude/project-thread-ikxc40` | 5c201a4 | 2026-12-10 | E2AL-052: voice take + music bed assets |
| `claude/project-thread-d1dmmy` | 3596725 | 2026-12-10 | zb212: ignore large regenerable audio stems |
| `claude/project-thread-to0i9m` | c4b8f62 | 2026-12-10 | Sound Design System v1: Audio Quality Gate, standard, 2-1-2 A/B/C templates, demos, tests, CLAUDE.md rule 12 |
| `claude/project-thread-hhxwyf` | a6c84f1 | 2026-12-10 | Triple Impact B V3: QC, final-10s STT PASS, docs, Script Integrity rule in CLAUDE.md/08 |
| `claude/project-thread-bwroti` | be1d488 | 2026-12-10 | E2AL-046: ignore regenerated WAV intermediates |
| `claude/project-thread-nxov7o` | 61c79bd | 2026-12-10 | E2AL-049: music bed for the final mix |
| `claude/project-thread-r1rxub` | 5a841e9 | 2026-12-10 | chore(e2al047): ignore generated mix WAVs |
| `claude/project-thread-3czamb` | 5d158fd | 2026-12-10 | E2AL-041 The Iverson Cut: final props/meta, thumbnail framing (master delivered, unpublished) |
| `claude/project-thread-keza3m` | 6727b67 | 2026-12-10 | E2AL-048: voice take + music mp3 (wavs ignored, as earlier episodes) |
| `claude/project-thread-6mzh80` | ff17b3d | 2026-12-10 | E2AL-042: public take-raw.mp3 + music.mp3 (wavs gitignored, as in 040) |
| `claude/project-thread-ahns85` | c5962ea | 2026-12-10 | E2AL-043: moving comparison diagrams (ch1) and table hand-off to the court caption (ch9), no frozen frames |
| `claude/project-thread-yo17as` | 2475ff6 | 2026-12-10 | E2AL-045: pass up the line lobbed over the trappers' hands (ball_contact_audit 0), O4 trails to the right slot (spaci |
| `claude/project-thread-hn5w43` | e09c2e4 | 2026-12-10 | E2AL-044: original music bed |
| `claude/project-thread-yp91b9` | 452a939 | 2026-12-10 | E2AL-036: thumbnail props, final meta (master 5:59, -15.0 LUFS, TP -1.7) |
| `claude/project-thread-sj1ua2` | 6de227b | 2026-12-10 | E2AL-038: chapter-6 card drift, thumbnail props, final props; music + take (as 026) |
| `claude/project-thread-iczyj4` | 6cfff0e | 2026-12-10 | E2AL-032: thumbnail (deny frame), final mux without -shortest |
| `claude/project-thread-59m2f1` | e1be618 | 2026-12-10 | E2AL-035: review fixes (trap/corner/lines cameras, FIBA floor labels, trap zones in mistakes, shots sorted by time, c |
| `claude/project-thread-iwlmqh` | 62f9f95 | 2026-12-10 | E2AL-040: intro title split, 040 thumbnail script, docstring |
| `claude/project-thread-htnu4u` | 067032a | 2026-12-10 | E2AL-037: slow motion through the illegal closing (mistake #1) |
| `claude/project-thread-bdf96n` | 3c4e924 | 2026-12-10 | E2AL-033 attack box-and-one: edit generator, audio mix, render/final scripts, thumbnail |
| `claude/project-thread-jqnfje` | 49d745b | 2026-12-10 | E2AL-039: thumbnail props script |
| `claude/project-thread-1o9ik0` | 620fdb1 | 2026-12-09 | E2AL-024: original music bed (no SFX) |
| `claude/project-thread-vqv49x` | c6964af | 2026-12-09 | E2AL-023: music bed; ignore regenerable wav mixes |
| `claude/project-thread-cfz3tf` | 4ccee60 | 2026-12-09 | E2AL-027: thumbnail props |
| `claude/project-thread-ro5xqi` | 524e0cd | 2026-12-09 | E2AL-022: final mux (no -shortest), thumbnail props, final props |
| `claude/project-thread-098b0l` | b67bc13 | 2026-12-09 | E2AL-029: thumbnail, final/QC scripts, QC json, fixes from visual review (rendered master 5:56) |
| `claude/project-thread-7xq2r8` | cf191cc | 2026-12-09 | E2AL-028: ignore generated wavs |
| `claude/project-thread-4s5r61` | bb100bd | 2026-12-09 | E2AL-025: thumbnail props, slow camera drift on 8 held shots (freezedetect QC) |
| `claude/project-thread-j08v0o` | 5a62e06 | 2026-12-09 | E2AL-021: READ 2 clip on the main court camera |
| `claude/project-thread-yzr9s8` | 97e4441 | 2026-12-09 | E2AL-026: thumbnail props (catch between the lines, c7-gap) |
| `claude/project-thread-62dast` | e78bf55 | 2026-12-09 | Stack PnR Remastered V2: very different trial version (hook B, game arena, hiphop bed, same take, trial-variant 1.04) |
| `claude/project-thread-5cko6j` | f06d279 | 2026-12-09 | E2AL-019: thumbnail script, one-chunk render option, peak-safe final audio (-14.8 LUFS, TP -2.5) |
| `claude/project-thread-jy7wni` | 71d6df3 | 2026-12-09 | E2AL-018: QC fixes (steal in front of O2, inbound lane, dribble bounces, crossover timing, long-pass cut), thumbnail, |
| `claude/project-thread-bmrwct` | 9559528 | 2026-12-09 | E2AL-016 final: thumbnail props, chapters meta; master delivered to e2a-learn-masters e2al-016/ |
| `claude/project-thread-w6wy0k` | 6573973 | 2026-12-09 | E2AL-003 V2 delivery note |
| `claude/project-thread-jhhicm` | 5c0908a | 2026-12-09 | E2AL-013 The 1-3-1 Zone Defense: script, 13 plays, rules.py (79/79), edit, audio; resp3d overlays; zone131 AREAS131;  |
| `claude/project-thread-rujuu3` | 922db14 | 2026-12-09 | E2AL-014: voice fit (6:01, 51 pauses in measured silences), edit generator (12 chapters, 52 shots, MISTAKE #1-5 / THE |
| `claude/project-thread-0a2p8m` | 56750d1 | 2026-12-09 | E2AL-017 The Read and React Offense: script, 13 validated plays, voice fit, mix, edit, thumbnail |
| `claude/project-thread-6mvx80` | 2f9986c | 2026-12-09 | E2A Learn 001 V2: ball-handling rules in learn/README + V2 notes |
| `claude/project-thread-w32vha` | 419866e | 2026-12-09 | z131x: ignore regenerable wav stems |
| `claude/project-thread-yvyx8g` | e17ef2f | 2026-12-09 | docs: E2AL-002 V2 review notes + Learn ball QC tools in README |
| `claude/project-thread-difcbo` | a8c55bd | 2026-12-08 | tsz V3 very different IG trial: hook B + game arena, no ceiling discs, grade/zoom variant (same take) |
| `claude/project-thread-msl1w1` | 7f8c8f2 | 2026-12-08 | media: Reel 1 E2A V3 signature outro (1080x1920 upload copy for Metricool) |
| `claude/project-thread-1gbmo2` | c28b1d8 | 2026-12-08 | EP02 Luka: stronger push-ins, final script, assets, QC report, SFX cues |
| `claude/project-thread-58uy08` | d5f3d9d | 2026-12-08 | European Way V02: master, trial and cover for owner-ordered IG + TikTok publishing (8 Dec) |
| `claude/project-thread-92imxi` | f869da2 | 2026-12-07 | blind-pig V03: continuous backdoor (jab read beat, no 0.22x freeze), camera tracks into the finish, arrow synced, X2  |
| `claude/project-thread-bx228g` | 918d8c6 | 2026-12-06 | media: baseline inbound three reads V03 for IG trial reel + TikTok |
| `claude/project-thread-rfda7p` | 8753b67 | 2026-12-06 | One screen. Two reads.: very different IG trial-reel variant (high-midcourt cam, game lighting, question hook, 3-word |
| `claude/project-thread-rfvven` | 96f5441 | 2026-12-05 | media: EuroLeague new fouls V02 master + cover for publication (owner order 5 Dec 21:02Z) |
| `claude/project-thread-kyfehj` | 8e43fc8 | 2026-12-05 | E2A 1922 historical photo animation: isolated non-generative pipeline (code only, no third-party image) |
| `claude/l13-04-rejecting-the-screen` | f3e66d8 | 2026-12-05 | L13.04 Rejecting the Screen: 4 plays, opt-in v33 crossover dribble, 16:9 edit generator, storyboard, animatic (scratc |
| `claude/project-thread-2fjqcf` | d5231f9 | 2026-12-05 | media: 2-1-2 rotations V2 IG trial (hook B 'Stop watching the ball') + cover; _render-hook.sh |
| `claude/project-thread-674tk1` | 5fc01b3 | 2026-12-04 | rimrule: EuroLeague vs NBA basket interference reel V01 (local composition Tactical3DRimRule, rim fx, master action + |
| `claude/football-body-orientation` | 0e5fd85 | 2026-12-04 | football: FOOTBALL MOTION SYSTEM v1 + FB-20261204 body orientation (no voice) |
| `claude/project-thread-l80k4w` | 8966822 | 2026-12-04 | media: Baseline inbound very different trial (hook B, game lighting, cine-10, 5% zoom grade, new cover) for IG trial  |
| `claude/project-thread-unp1er` | ab6ecac | 2026-12-03 | media: Two screens V3 different trial (hook B, game lighting, cine-09, 5% zoom grade, new cover) for IG trial 4 Dec 0 |
| `claude/project-thread-65b62c` | 0be9bfe | 2026-12-02 | dpin: short trial version (mode T, hook B, 35.5 s, same take) + media for Metricool |
| `claude/project-thread-pf5wsp` | 912c355 | 2026-12-02 | Defensive Masterclass P1: Trial Reel cover + reusable DM cover template (opt-in athleteFix.matte for cover stills) |
| `claude/project-thread-vrko0c` | eee69b8 | 2026-12-02 | Destroy the 2-3 zone V3: media for posts (Reel IG+TikTok, IG trial hook C), owner order 2 Dec 00:57Z |
| `claude/project-thread-uxzlvy` | 00ceb24 | 2026-12-01 | hornsdr V1: HORNS defensive reads edit, Decision Lens / Branch Fork / Tactical Snapshot components, owned music, mast |
| `claude/project-thread-uckhe3` | 057e510 | 2026-12-01 | Cylinder Principle: media for posts (V1 Reel IG+TikTok now, V2 IG trial +4 h), owner order 1 Dec 19:26Z |
| `claude/project-thread-x06xul` | 49ca33e | 2026-12-01 | 2-1-2 V4: full renders with alt hooks A (main Reel) and B (IG trial) + CTA, media for 1 Dec posts |
| `claude/project-thread-5436df` | ed26fb7 | 2026-11-30 | fix(zone212def V2): merge overlapping same-foot steps (touchdown snap), snap metric in foot QA, final QA docs + diagn |
| `claude/project-thread-vuu3q0` | ff9f010 | 2026-11-30 | media: Inside Basketball V2 reel for Metricool scheduling (owner approved public upload 2026-11-30) |
| `claude/project-thread-mgqokk` | 05a3653 | 2026-11-29 | Merge memory docs branch (already on main via #18) so this push is a fast-forward |
| `main` | c399c15 | 2026-11-29 | docs: E2A video memory system (CLAUDE.md + knowledge base) (#18) |
| `claude/project-thread-ye0v4w` | c399c15 | 2026-11-29 | docs: E2A video memory system (CLAUDE.md + knowledge base) (#18) |
| `claude/project-thread-79kq0g` | 30e9705 | 2026-11-29 | library: MP4 copy manifest (73 Metricool masters -> Drive folders) |
| `claude/project-thread-mpg3sk` | 42c3430 | 2026-11-28 | fix(comedy): EP002 V01 final — latest caption wins on overlaps, ACE stare framing/blink, wall-impact camera, cover  |
| `claude/project-thread-qocfjn` | 60b5163 | 2026-11-27 | 4 Rules Part 2: media for IG Reel + TikTok and IG trial reel |
| `claude/football-setpiece-001` | 617cfd1 | 2026-11-24 | football: FB-SETPIECE-001 V09 narrated release candidate |
| `claude/football-phase2-third-man-run` | 1bf7f56 | 2026-11-23 | football: phase 2 — V02 edit, music composition, render QC, docs |
| `claude/project-thread-rd9po3` | a73af5f | 2026-11-22 | football: phase 1 — independent E2A Football division and e2a-football-director agent |
| `claude/project-thread-f1b97v` | 91c9c28 | 2026-11-19 | brand: new official E2A Sports Academy logo (2026) in all engines |
| `tactical-media` | f1dcb26 | 2026-11-17 | media: trial-reel variant for Metricool 431098706 (owner rule 2026-11-16) |
| `studio-state` | ad2e1b9 | 2026-11-17 | studio: release studio-2026-11-18 |
| `claude/project-thread-y9hcu3` | 38ed5c0 | 2026-11-16 | media: Twirl Action reel + cover for Metricool (owner request 2026-11-16) |
| `claude/project-thread-9ybhcw` | 6446823 | 2026-11-15 | tactical: Instagram cover step in the daily procedure (owner activation 2026-11-15) |
| `claude/trusting-ptolemy-jsp6fh` | e0d3828 | 2026-11-09 | Add 2026-11-11 episode storyboards, narration audio and build script |
| `claude/trusting-ptolemy-6od8sl` | 99cbfb7 | 2026-11-08 | Add 2026-11-10 videos (Petrović 62-point final, blitzing the pick and roll) and music history |
| `claude/manual-2026-11-08` | 2e2f368 | 2026-11-07 | Magic Johnson 1980 cinematic pilot v2 (manual, 2026-11-08 08:00 Sydney) |
| `claude/trusting-ptolemy-fmgbax` | c3b4783 | 2026-11-07 | Add 2026-11-09 episode storyboards (records only; template code stays on feature/e2a-v3) |
| `claude/clever-albattani-yjp3lt` | 770969c | 2026-11-04 | Instagram: record 2026-11-06 Ep05 scheduling |
| `claude/nice-cannon-4i4hzs` | c6288a0 | 2026-11-04 | Add 2026-11-04 extra video (Bill Russell 11 titles in 13 seasons) |
| `claude/clever-albattani-str6di` | 2ff3f19 | 2026-11-03 | Instagram: record 2026-11-05 scheduling |
| `feature/music-v2` | 7dea847 | 2026-11-03 | Ignore Python cache in music/ |
| `claude/clever-albattani-mngz83` | 61687ff | 2026-11-02 | Instagram: merge prior work, preflight script, 2026-11-02 status (no free slots; TikTok cross-post conflict) |
| `claude/trusting-bohr-yw5h8g` | f5128ce | 2026-11-01 | Add 2026-11-03 videos (Jordan flu game, UCLA cut, Lithuania 1992, switch everything, self-talk) and template plans 6- |
| `claude/clever-albattani-t7d4f1` | 8958cad | 2026-11-01 | Add Instagram automation spec, docs and preflight scripts |
| `claude/trusting-bohr-uuh67a` | 2999562 | 2026-11-01 | Fix template .gitignore paths |
| `claude/clever-albattani-97q0lk` | ffd5b2b | 2026-10-31 | Instagram: record 2026-11-01 scheduling in CLAUDE.md |
| `claude/clever-albattani-aiqe67` | b1d0501 | 2026-10-30 | Instagram: record Ep03 scheduling in CLAUDE.md |
| `claude/clever-albattani-l35v88` | 601e7d6 | 2026-10-29 | Instagram: merge scaffold and PR #1 work; record 2026-10-30 idempotency check |
| `claude/clever-albattani-z3apm7` | 6f78c17 | 2026-10-29 | Instagram: record scheduling results and status in CLAUDE.md |
| `claude/magical-hamilton-xyxh96` | f81c535 | 2026-10-29 | Add Instagram automation scaffold and media URL checker |
