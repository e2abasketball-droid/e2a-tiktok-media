# E2A SOUND DESIGN STANDARD v1 (owner brief "SOUND DESIGN SYSTEM V1", 10 Dec 2026)

**VOICE FIRST · VISUAL CLARITY FIRST · PURPOSEFUL SOUND DESIGN · NO UNNECESSARY NOISE.**
Applies to the three 2-1-2 Pin & Skip reels (A/B/C) and to every new E2A reel after them. Older delivered or published
videos are not re-mixed. Status words: [CODE] implemented and run · [OUTPUT] verified on a rendered file · [PENDING] needs a person.

## 1. What exists (names adapted to the repo)
| Brief name | Where | Status |
|---|---|---|
| E2A Sound Design Library | `template/public/sfx/e2a/` (30 FLAC, `library.json`, `LIBRARY.md`), built by `tools/audio/e2a_sfx_library.py` | [CODE] |
| Envelope analyser | `tools/audio/e2a_sfx_analyze.py` (attack, peak, tail to −40 dB, zero start/end, DC, K-loudness) | [CODE] |
| E2A Sound Event System | `tools/audio/e2a_sound_events.py` (`render` → 4 SFX stems + `sfx_sum.wav` + `events.resolved.json`; `mix`; `types`) | [CODE] |
| E2A Audio Quality Gate | `tools/audio/e2a_audio_gate.py` (G1–G16 + H1 human listening) | [CODE] |
| E2A Hook Impact System | event type `HOOK_IMPACT` + `impact_hook_sub_a/b` + §5 rules + hook test procedure §8 | [CODE] |
| E2A Tactical Transition Audio System | `TACTICAL_TRANSITION`, `SECOND_READ`, `DEFENSIVE_SHIFT` + deep/quick whooshes, swells | [CODE] |
| E2A Anticipation Engine | `PASS_REVEAL` + risers anchored by their END on the reveal frame (gate G7) | [CODE] |
| Version templates 2-1-2 A/B/C | `produccion/sound-design/templates/212-{A,B,C}.events.template.json` | [CODE], timings to fill per edit |
| Library sheet (waveform + spectrogram) | `tools/audio/e2a_sfx_sheet.py` | [CODE] |
| Reference analysis | `produccion/sound-design/REFERENCE_ANALYSIS_2026-12-10.md` | signal only |

## 2. Library (10 categories, all synthesised in-repo = E2A-owned, 0 credits, commercial use OK)
01 IMPACTS `impact_hook_sub_a` (0.9 s), `impact_hook_sub_b` (0.62 s), `impact_soft_screen` (0.42 s), `impact_reveal_tail` (1.5 s) ·
02 CLICKS `click_precise_a`, `click_soft_b`, `click_double_select`, `click_tag_on` (40–90 ms) ·
03 QUICK WHOOSHES `whoosh_quick_a` (up), `_b` (down), `_air` ·
04 DEEP WHOOSHES `whoosh_deep_a`, `whoosh_deep_rewind` (second read), `whoosh_deep_b` (space reveal) ·
05 RISERS `riser_short_1s`, `riser_2s`, `riser_3s_subtle` ·
06 CAMERA SHUTTERS `shutter_a`, `shutter_soft_b` (two clacks, no flash zap) ·
07 REVEALS `reveal_air`, `reveal_bloom` ·
08 SUBTLE TRANSITIONS `transition_soft_swell`, `transition_air_pass` ·
09 TACTICAL DECISION ACCENTS `accent_option_1` (A3), `accent_option_2` (D4), `accent_threat`, `accent_inside_clean` ·
10 MUSICAL RESOLUTIONS `resolve_hit_a`, `resolve_hit_d` (match the bed's key), `resolve_sting_final`.
Every entry in `library.json` records: name, category, duration, file, intensity 1–5, character, recommended use, uses to avoid,
licence/origin, default level (dB vs narrator), default anchor and voice behaviour, release, variants, measured envelope.
All 30 files start and end at zero, |DC| < 0.002, peak −1 dBFS [CODE]. Rebuild/modify only through the builder (deterministic).
**ElevenLabs sound effects:** allowed by the owner within the plan; none used in v1 (synthesis gave full envelope control at
0 credits). Add generated variants later only after a credit quote; record them in `library.json` with their licence.

**Legacy files in `template/public/sfx/*.mp3` (kept for old episodes, not for new work)** — measured 10 Dec:
`bounce`, `squeak`, `swish`, `rim`, `crowd_cheer`, `arena`, `buzzer` = **banned** for new reels (ball/sneaker/crowd).
`reverse_cymbal` and `riser_2s` end at −13/−12 dB (abrupt cut), `bass_hit`, `squeak`, `swish` do not end at zero,
`impact`, `impact_big`, `rim`, `shutter`, `tick` do not start at zero → superseded by the library.

## 3. Event system (how an editor uses it)
1. Copy the version template, set `voice` (processed continuous take), `words` (Scribe words), `library`.
2. Anchor each event: `at_word` / `at_phrase` (preferred: the edit is cut on words) or `t` / `frame`. Set `enabled: true` only
   for events that make the image clearer, the transition more natural or the reward stronger. Fill `visual` (required for
   whooshes/transitions: the real on-screen movement).
3. `anchor`: impacts/clicks/shutters/accents `onset`; whooshes/swells `peak` (= frame the graphic lands); risers `end`
   (= reveal frame). `offset` for fine sync (±0.03 s typical).
4. Levels: `rel_db` is relative to the narrator's median speech loudness (K-weighted); the engine reads each file's measured
   loudness, so files are normalised against each other (no single fixed gain). Starting values: clicks −19…−21, quick
   whooshes −14…−18, deep whooshes −9…−10, risers −12…−15, impacts −2…−4 (hook) / −12 (screen), resolutions −8. Then
   adjust by ear with `gain_db`.
5. `voice_mode`: `feature` (hook impacts: full level; must still pass G3), `under` (default: −3 dB more when it overlaps
   words), `gap_only` (moves up to ±0.2 s into a pause or is dropped).
6. Density ceilings (not quotas): ≤ 10 events, ≤ 2 strong impacts (≥ 4 s apart), ≤ 2 risers; whooshes within 1 s merge into
   ONE (joint movement). Guide: 5–10 relevant events per 35–40 s.
7. `python3 tools/audio/e2a_sound_events.py render EVENTS.json --out DIR` → `DIR/stem_{impacts,whooshes,clicks_fx,risers_transitions}.wav`,
   `DIR/sfx_sum.wav`, `DIR/events.resolved.json`.

## 4. Audio architecture (never again cut the voice)
TRACK 1 narration = ONE continuous processed take, global, independent of scenes; the event engine only READS it (SHA-256
recorded, gate G1). TRACK 2 music. TRACKS 3–6 = the four SFX stems. No silence is ever inserted for an effect; effects follow
the voice. Mix offline (as Audio System V2): add `sfx_sum.wav` as a third input of the episode's existing `amix normalize=0`
line, then the same single fixed gain to −14 LUFS + limiter (−2.2 dBFS) for TP ≤ −1 dBTP. Or use
`e2a_sound_events.py mix --voice V --music M --sfx DIR/sfx_sum.wav --out mix.final.wav`. Render the video muted and mux the mix.
Mixing priority: VOICE > MUSIC > SFX; an effect may lead for a moment only in a voice gap or below the voice band.

## 5. Rules per family
- **Hook impact:** first word of an aggressive hook or the first visual reveal; instant attack (transient kept), never over a
  consonant it masks, max 2 per reel, never on every cut. Must not clip (gate G5) nor raise momentary loudness > 4 LU.
- **Clicks:** discreet, precise, modern; graphic events only (player, number, formation, option, tag, screener, threat); never
  on a stressed narrator word; consecutive labels → one click.
- **Quick whoosh:** important graphic movements only; peak on the landing frame; three graphics in < 1 s → one whoosh.
- **Deep whoosh:** major transitions (perspective, transformation, defence change, return to decision, new threat, A/B switch);
  short rewinds only; never cut the narration to let it be heard.
- **Riser:** short, controlled, ends exactly on the visual reward; lower it (`gain_db`) if G3 flags masking.
- **Shutter:** selected freezes only; no white flash; action keeps continuity.
- **Envelopes:** each family has its own release (impacts 60–250 ms natural decay, whooshes fade in, risers 25 ms hand-off,
  clicks 4–6 ms); no blanket long fade; no file without zero start/end.
- **Banned:** ball bounce, sneaker squeak, crowd, explosions, childish game/UI sounds, constant glitches, whoosh on every graphic,
  impact on every cut, effects over words, unjustified abrupt cuts, loud music.

## 6. Version designs for the 2-1-2 Pin & Skip reels (templates in `produccion/sound-design/templates/`)
- **A — The Aggressive Zone Killer:** `impact_hook_sub_a` on STOP · click on the screener · one quick whoosh on the route ·
  soft screen impact · `riser_2s` into the skip reveal · `whoosh_deep_rewind` to the second read · `resolve_hit` on the finish.
- **B — The Impossible Decision:** controlled `impact_hook_sub_b` (−5) on ONE SCREEN · `accent_option_1` / `accent_option_2`
  (different pitches) for the two ways · click on the key defender · `shutter_a` on the decision freeze · `whoosh_quick_b` on
  the comparison · one resolution per possibility (max 2). No riser, no rewind (not a copy of A).
- **C — The Hidden Weakness:** `whoosh_deep_b` on BLIND SPOT · `click_soft_b` on the maps · `riser_3s_subtle` into the advantage ·
  soft swells on coverage transitions · `accent_inside_clean` on the inside alternative · `reveal_bloom` final. No boom.

## 7. Quality gate (before any approval)
`python3 tools/audio/e2a_audio_gate.py --events DIR/events.resolved.json --music music --mix mix.final.wav --master master.mp4 --version <id> --json --md`
G1 voice untouched · G2 narration validator on mix/master · G3 voice-band margin over every effect (≥ 8 dB, impacts ≥ 6 dB) ·
G4 sync ≤ 1 frame · G5 −14 ±1 LUFS, TP ≤ −1, no clipping; G5b pile-up ≤ 3 LU (4 for hook/final) · G6 density · G7 riser
resolution · G8 whooshes tied to real movement · G9 clicks discreet · G10 tails vs next event · G11 music continuity ·
G12 banned sounds · G13 vocal close · G14 residues/version id · G15 first 5 s + last 10 s report · G16 file envelopes ·
**H1 human listening PENDING** (Claude cannot hear). Keep running `tools/e2a_script_integrity.py` (real STT) for the voice and
STT the master's last 10 s, as CLAUDE.md rule 8 requires: the gate does not replace them.

## 8. Tests run 10 Dec (evidence, no audience claims)
- **Before/after on Triple Impact V2 A and C** (same image, voice, music, length; SFX only): A 8 events, C 8 events; both mixes
  −14.0/−14.1 LUFS, TP −2.1/−2.0 dBTP, LRA unchanged (2.5 / 2.0); SFX energy −24 / −30 dB under the mix on average; gate PASS
  after two fixes the gate found (C riser masked "ball" by 4 dB → `gain_db −5`; reveal_air at 7.8 dB margin → −2 dB).
  Previews: `/mnt/project-files/sound-design/v1-tests/`. Events: `template/tactical/episodes/sound-design/demos/`.
- **First-seconds hook test** on "Destroy the 2-3 zone" (opens "STOP passing around the 2-3 zone", the hook family of the
  top zone-offence reels): Option 1 voice+music (as published) · Option 2 + `impact_hook_sub_a` on STOP (sub band +24.6 dB in
  the STOP window, 1–4 kHz voice band unchanged ±0.1 dB) · Option 3 + `impact_hook_sub_b` on the first graphic reveal (0.65 s,
  lands on "passing") + one air whoosh as the pass lines land. Technical pick: **Option 2 for aggressive hooks** (marks the first
  word without touching the voice band); Option 3 when the hook's first beat is visual. Perceptual choice = owner.
- Retention: no claim until audience statistics exist (owner rule).

## 9. Successful references kept (measured 10 Dec from the masters)
| Reel (views from the 10 Dec Metricool export where the post is identified) | LUFS / LRA / TP | Hook momentary 0.4–3 s |
|---|---|---|
| Two screens three ways V3 (2-1-2), Dec (views not matched to this post) | −14.7 / 2.3 / −1.9 | −14.4 |
| 2-3 Zone Breaker V6 "Stop passing around…", 29 Nov, 1.78 M | −16.0 / 2.9 / −1.5 (legacy −16) | −16.3 |
| Destroy the 2-3 zone "STOP passing…", 2 Dec, 1.22 M | −14.8 / 3.7 / −1.8 | −14.2 |
| Triple Impact V2 A, 11 Dec | −14.1 / 2.5 / −2.1 | −13.8 |
What they share and the system keeps: a loud, clear narrator from word one, music well under the voice, low LRA (2–4 LU),
no dribble sounds, graphics cut on words. These reels used almost no designed SFX, so no link between SFX and views can be
drawn; the new system adds effects on top of that base without lowering the voice.

## 10. Known limits
No perceptual listening by Claude (H1 always PENDING) · synthetic SFX are clean but simpler than a commercial library; a
person should judge the timbre of the impacts and risers · the G3 masking test is band-energy based, not a psychoacoustic
model · resolution tones are in A/D: check against the bed's key · the gate's G2 reuses the narration validator on the mix, where
music can raise false flags (G1 proves the voice file itself is unchanged).
