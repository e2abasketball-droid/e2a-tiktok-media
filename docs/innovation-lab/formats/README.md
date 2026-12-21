# Lab S2 formatsA: three new content formats (2D overhead prototypes, silent)

Builder: `tools/lab/formats/build_format.py --format iq|wrongright|three` -> FormatReel props (`template/src/lab/formats/`).
The three prototype episodes: `bash tools/lab/formats/episodes.sh` (props + ball suite), render with
`python3 -I tools/lab/formats/build_format.py ... --render out.mp4` (flock /tmp/lab/render.lock, concurrency 2, muted).
Tests: `python3 -m pytest -q tools/tests/test_lab_formats.py` (11, no renders).

| Format | Source | What the builder computes |
|---|---|---|
| iq "What would you do?" | play + decision time; `decision_sim` v3 ranking + explain-why | refuses if `--expect` disagrees with the model; 3 options (best + 2), countdown 3-2-1, the wrong options' consequences (lane closed / contested, from the model's `why`), best read revealed last and played out with the play's own continuation |
| wrongright | two validated plays (wrong/right) | sync point (all players within 5 cm) so the rewind lands on the same picture; the defender at fault = FIRST defender to leave his path (0.8 m), not the largest mean deviation (that blames later rotations); open man = first catch after the error; MG2 `CorrectWrong` (white ✕, red only on the fault's ring) |
| three | 3 bbintel branch plays | shared prefix proof (max diff 0 m up to the decision), setup shown once, rewind back to the decision between branches, coverage + outcome parsed from the branch titles, `SportsLowerThird` labels |

Rules checked on every build (`check_rules`): 12-25 s, hook inside 0-4 s, closing question at the end, <= 2 tactical overlays at
once, red only on the defender at fault, no split screen, captions <= 84 chars. One overhead framing per episode (view window
over every play shown). Board scale 0.9 (0.84 with IQ cards) so nothing is edge-to-edge.

Known limits: 2D board (no 3D plate: CPU budget); decision_sim values are a coaching heuristic (REVIEW_REQUIRED); qc2
FLOOR_BAD_FRAMES is a 3D wood-floor detector and fires on the navy 2D board (not applicable); RT_AUDIO = silent by design.

## formatsfix (Lab S2 wave 3, branch `lab/formatsfix`): layout v2 + text-collision check + clean covers
- `tools/lab/formats/reel_layout.py` (new) = single source of truth for FormatReel geometry: `layout_of` (the board grows / shows
  more court until the text stack under it ends at y 1480: no dead navy band above the reel UI), `place_labels` (every pill gets an
  `lp` offset so it clears every player marker, every other pill and the screen text over its whole window; coordinate descent,
  deterministic) and `text_collisions` (checked every 2 frames on the main timeline and inside both compare clips: label covers a
  player, two labels overlap, label on caption / cards / title / lower third, label clipped by the board edge, caption in the reel UI
  (> 1500), title wrapping into the board, empty band > 260 px). `check_rules(props, dump)` includes it, so the builder fails on any
  of these. The v1 IQ props reproduce the reported defect ("YOU" and "CONTEST 0.9 M" overlap) and the v1 wr/three the empty band.
- Rounding: the IQ caption now uses `{d:.1f}` like the on-screen tape ("0.9 m" in both).
- `FormatReel.tsx`: reads `props.layout` and `overlay.lp` (old props fall back to the v1 `layoutOf`); `clean: true` = text-free twin
  (no titles, captions, cards, countdown, lower thirds, pill labels, logo, compare chips). CLI: `build_format.py ... --clean`.
- Covers: `tools/lab/formats/make_format_covers.py --spec covers.json --out DIR` = clean frame (FormatReel clean still, or a frame of
  the Format2 CLEAN twin) -> existing `FactoryCover` (Anton auto-fit, IG reel + 4:5/3:4 safe areas, 2026 logo) -> `cover_guides`
  safe-area sheet. The cover title is no longer drawn over the video's own titles/subtitles and the logo sits on court, not text.
- Tests: `python3 -m pytest -q tools/tests/test_lab_formats.py` (18).
- QC helper: `tools/lab/formats/qc_sheet.py sheet MP4 OUT.jpg` (12 frames at 360x640) / `srt PROPS OUT.srt`.

### Results (21 Dec, real renders, 1 render each; previews `SHOWROOM/S2/P5_formats/*_v2*`)
| Video | Layout check | qc2 --visual-qa | Notes |
|---|---|---|---|
| iq v2 | 0 (v1: 5 incl. YOU/CONTEST overlap) | ERROR = FLOOR_BAD_FRAMES + RT_AUDIO only (not applicable: 2D navy board, silent); 12 HEURISTIC (planned freezes, 1 LOCAL_DROPOUT at the planned YOU -> BEST READ ring swap 13.5 s, B caption 23.7 cps) | caption "0.9 m" = tape |
| wr v2 | 0 (v1: empty band 343 px + 3 labels on players) | same 2 n/a ERRORs, 10 HEURISTIC | board shows the court to 14 m |
| three v2 | 0 (v1: empty band 346 px + SWITCH on X1) | same 2 n/a ERRORs, 17 HEURISTIC | |
Covers (6, clean frames, FactoryCover): `*_v2_cover.jpg` + `*_v2_cover_safe_areas.jpg` + `covers_v2_sheet.jpg`. The 2D covers show an
empty board under the title gradient (honest but plain); on detail the logo sits on a player (cover time choice, human review).

## lmpair (Lab S2 wave 4, branch `lab/lmpair`): a CLEAN Wrong vs Right pair for THE LAST MAN
- New plays `lab-lm-wrong-v4` / `lab-lm-right-v4` from `tools/lab/lmpair/gen_lm_pair.py` (lab copy of the published
  `lastman/v2/plays_lm2.py`, which is not touched): t_go 0.62 + merge_dribbles (no double dribble), drive from rest, X2 trails
  0.95 m (kick-out lane open), micro keys dropped + lint runs re-timed (feasible.retime_run).
- `python3 -I tools/lab/lmpair/build_pair.py --install` = generate -> `gates.py` (pipeline10 gate_play + qc2 --bb + turn_budget
  --measure) -> prefix proof -> copy (refuses to overwrite a different file). Measured: both PASS every gate (test-play 16/16 and
  12/12, ball suite 15/15, ball_state V2 0, lint 0 ERROR, qc2 --bb 0 ERROR, qc2 with skeleton 0 ERROR); max difference up to FORK
  2.429 s = 0.000 m, first player > 5 cm = X3 at 2.617 s (old demo pair: up to 0.89 m before 2.4 s).
- wrongright episode with it: text_collisions 0, qc2 --visual-qa only the 2 documented n/a ERRORs (FLOOR_BAD_FRAMES 2D board,
  RT_AUDIO silent); pipeline10 `--idea play:lab-lm-wrong-v4,lab-lm-right-v4 --format wrongright --render` = CANDIDATE (rendered),
  video_score 69.1 / 85. Previews: `SHOWROOM/S2/F_lmpair/`. Tests: `tools/tests/test_lab_lmpair.py` (8).

## formatskin (S2 ola 6, 2026-12-21, rama `lab/formatskin`)
- `FormatReel` acepta una prop opcional `skin` (marca blanca: paleta, fuentes, `skin.club` = escudo + nombre, lower third del club,
  disclaimer en todos los frames). Sin `skin` = look E2A **idéntico píxel a píxel** (19 stills, md5). Sustituye al fork
  `studio5/ClubFormatReel.tsx` (borrado; `whitelabel_format.py` / `client_flow.py` portados, salida idéntica al fork en 17 stills).
- Guardia de regresión: `python3 -I tools/lab/formats/e2a_identity.py check` (construye los 3 episodios, renderiza 19 frames y
  compara md5 con `tools/lab/formats/e2a_identity.json`; `record` solo tras un cambio visual intencionado).
- Last Man por defecto = par limpio `lab-lm-wrong-v4` / `lab-lm-right-v4` (`build_format.LM_PAIR`, `episodes.sh`, situación
  «Low man» en `bbintel/situations.json`; `pipeline.stages.pick_wrongright` prefiere el gemelo con la misma cola, v4↔v4).
- Métrica corregida en `meta` de wrongright: `max_diff_to_sync_m` (0..`sync_t`, lo que el hook compartido afirma idéntico),
  `max_diff_to_error_onset_m` (0..`error_onset_t`, el número antiguo `max_diff_before_sync_m`, que incluía la divergencia
  posterior al sync), `identical_until_t` (último frame con < 1 mm). Par v4: idéntico hasta 2.467 s, 0.043 m hasta el sync
  2.600 s, 0.371 m hasta el inicio del error 2.800 s. Par antiguo v2/v3: 0.887 m ya antes del sync (difieren desde 0.13 s).
