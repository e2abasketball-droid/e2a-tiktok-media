# E2A Premium — real-footage editing library (Signature Campaign techniques)

Reusable techniques proven on **E2A × OSE Barcelona Spain Team Tours V006 Signature Campaign** (27 Dec 2026, delivered unpublished).
Style target: *premium sports documentary × cinematic motion design*. Every intervention must improve clarity, rhythm or emotion;
one visual idea at a time; faces, ball, rim and hands are never covered.

Code:
- `e2a_premium_fx.py` — generic library: plane tracking, person mattes, text layers, per-word reveals, warped compositing, routes.
- Episode implementations (copy and adapt): `produccion/ose-spain-team-tours/v6/scripts/` (`fx6.py`, `voice_edl6.py`, `v6chain.py`,
  `mix6.py`, `cues6.py`) and the Remotion typography in `produccion/ose-spain-team-tours/v6/remotion_src/v6/`.

Status vocabulary: `[OUTPUT]` used in a delivered master; `[PROPOSAL]` not yet used.

## Picture techniques

| # | Technique | Where | Recipe / parameters | Rules learned |
|---|---|---|---|---|
| P1 | **Wall-band type with light trace** `[OUTPUT]` | `fx6.wall_type()` (S1 E2A PRESENTS, S5 SPAIN) | Track the wall (`track()` on a texture region, people masked), map a canvas onto a 4-point band quad, two thin orange lines trace the band edges (0.3 s), letters slide up from the bottom line (stagger 18–45 ms), occluders (stanchions) as polygons, people in front via mattes. | Pick a real dark band (wall padding) so white type needs no scrim. Use it at most twice per reel: it becomes the campaign signature. |
| P2 | **Floor type on the parquet** `[OUTPUT]` | `fx6.fx_s3c`, `fx_s4b`, floor half of `opt_B` | Homography fitted to court lines (quad json per shot), INK colour with 12 % texture so the wood shows through, motion blur from the homography velocity, players occlude. | Words land on the spoken syllable. A word mid-reveal can read wrong on a still (rise mask) — check stills 0.3 s after the word. |
| P3 | **Type behind the speaker** `[OUTPUT]` | `fx6.fx_s2a` | Person matte refined with a guided filter; the head may cover the base of the big word, never the face. Top darkening 0.55 only while the type is up. | Keep the face 100 % clear; size the type so the head covers ≤ 25 % of the word. |
| P4 | **Roto reveal transition** `[OUTPUT]` | `fx6.roto_reveal()` | Outgoing players stay (matte) for 7 frames while the incoming shot wipes in behind them with a 90 px soft edge, then they dissolve (1.0 → 0.45 → 0). | Only between two sports shots with clear silhouettes; ~0.23 s; quiet air SFX at −27 dB. |
| P5 | **Court → globe → city** `[OUTPUT]` (V006; replaced by P10 in V007) | `fx6.fx_s2b`, `globe_layer()`, `topo_rings()`, `ortho()` | Court lines glow (dark floor pixels, players excluded) → the free-throw circle lifts into an orthographic globe (Natural Earth via world-atlas, ISC), country highlighted, route as a screen-space bezier **from beyond the horizon** to the pin, label, globe sinks back. Floor darkened 0.45 during the map. | Never draw a route from a specific country unless confirmed: it reads as an origin. Rotate the globe gently (lon 46→10, lat 22→36). |
| P6 | **Whiteboard comes alive** `[OUTPUT]` | `fx6.fx_s6b` (after `fx_board6.py` privacy blur) | Track the board, draw a half court in navy ink, O markers 1–5, actions in orange (dashed = pass, solid = cut), each stroke draws on in 0.16–0.24 s; players' heads occlude the drawing. | Blur any names on the board FIRST (minors). Keep the play generic and technically coherent; never present it as a club's real system. |
| P7 | **Rings under the players** `[OUTPUT]` | `fx6.fx_s6c` | Seed points on a reference frame, Lucas–Kanade median tracking, ring at the feet (lowest matte pixel), staggered 60 ms, fade after 0.85 s. | Thin, small, orange; for "your players / every player" lines only. |
| P8 | **Real slow-motion ramp** `[OUTPUT]` | `fx6.fx_s7c` | Read the 59.94 fps source directly; speed curve 1.0x through the gather → 0.5x for take-off (time-remap with frame indices, no interpolation). | Never ramp a person who is speaking. Deep whoosh −22 dB on the cut in. |
| P9 | **Per-shot typography placement** `[OUTPUT]` | `cues6.py` | One concept per shot in the free wall space; subtitles move away from the ball/hand (e.g. above the dribbler, over a dark hoodie at the board). Snap phrase starts/ends to cuts within 0.1 s; never two phrases on one frame. | Check the right-hand UI column (x > 940, y 960–1500) and the bottom 420 px. |
| P10 | **The court becomes the destination** `[OUTPUT]` (V007, replaces P5) | `court_map/` | Real painted lines grow from two points of the measured restricted-area arc into a Natural Earth 1:50m coastline (similarity only), the arc closes the outline; thin orange air-route Bézier designed on screen and back-projected to the floor lands on the real city; per-frame homography + arc/lane glue; clean-floor occluder. Outline 0.9 s, route 0.57 s on a music accent, 0.5 s hold. | Keep the whole map inside one painted area; measure the real arc; 5 cm physical width matched to the real lines; no glow/fill/labels/arrows. |

## Typography system (V006)
- **L1 titles:** Barlow Condensed 800 (700 for the small lead line), white, soft shadow, words land on the syllable (Title6).
- **L2 strategic words:** same family in orange `#F3820F`, at most one or two per phrase.
- **L3 subtitles:** Barlow Semi Condensed 600, 62 px, white, progressive words (Caption6), hidden when the picture already carries the words.
- Fonts: `template/public/fonts/e2a/*.woff2` (OFL). For Python/PIL convert to TTF with fontTools (needs `brotli`).

## Audio techniques

| # | Technique | Where | Recipe | Rules learned |
|---|---|---|---|---|
| A1 | **Breath cut inside a phrase** `[OUTPUT]` | `voice_edl6.py` (A03 EDL) | Find vowel end and next consonant onset on the waveform/spectrum, cut only inside the inhale/silence, 5–10 ms crossfades, leave ~100–130 ms. Cover with B-roll so lips are never on screen at the cut; land the next cut on the first word after the gap. | Never remove syllables, never time-stretch, never pitch. Verify with STT and with/without music (comparison file). |
| A2 | **Gentle homogenisation chain** `[OUTPUT]` | `v6chain.py` | HPF 80 Hz → partial EQ match to a reference take (0.6×, ±5 dB) → −20 LUFS → de-esser → 1.6:1 comp → light late-reverb suppression (floor −4 dB, onset-protected). | Prefer a little room over a metallic voice. Measure consonant band + STT before/after. |
| A3 | **Isolation of a weak take (real voice)** `[OUTPUT]` | ElevenLabs Voice Isolator on the original recording, then A2 with ±6/8 dB EQ | Align the isolated take to the original word by word (offset must be 0 = same performance). | Isolation ≠ synthesis: never replace a founder with a generated voice. |
| A4 | **Recover a word tail swallowed by a fade** `[OUTPUT]` (V007) | `produccion/ose-spain-team-tours/v7/scripts/culture_tail7.py` | Keep the delivered samples bit-identical, divide the known chain fade out of the float samples, 15 ms equal-power crossfade into a longer processing of the SAME recording (closest chain match, aligned on the vowel), end with a short fade on the natural decay; shift everything after by whole frames. | Never synthesise or stretch; stop where the recording turns into room noise (V007: +90 ms). Re-time captions/titles tied to later words. |
| A4 | **Music automation with anticipation** `[OUTPUT]` | `mix6.py` (`P` breakpoints) | Music protagonist +1.5 dB in the first 2.5 s; −8 dB under speech with a 700–4500 Hz mid carve (−4 dB) and a −1.5 dB sidechain; step back slowly under the build-up words, lift on the reveal word; lift after the emotional line; climax on a real visual (swish). | Voice 13–17 dB over music per phrase; −14 LUFS, TP ≤ −1 with a transparent limiter (≤ 1.6 dB GR). |
| A5 | **Room tone bed** `[OUTPUT]` | `mix6.py` | Quietest 10 ms frames of the founders' own takes, crossfaded 0.25 s grains at −62 dBFS under the dialogue span. | Narrator changes never fall into digital silence; no hall noise, no ball sounds. |
| A6 | **Quiet motion SFX** `[OUTPUT]` | `tools/audio/e2a_sound_events.py` + `e2a_audio_gate.py` | 5–7 events per 35 s, each tied to a visible motion (roto, pin, reveal, slow-mo), −22 to −31 dB under the voice; clicks off stressed words. | Never one whoosh per title. No bounce (owner rule). |

## QC checklist used on V006
STT of the master per narrator + last 10 s (Parakeet TDT 0.6B + Whisper small); loudness/TP; audio gate G1–G16;
black/frozen/A-B-A blink scan; contact sheet with safe zones; whiteboard privacy crop at full resolution; logos = official files only.
