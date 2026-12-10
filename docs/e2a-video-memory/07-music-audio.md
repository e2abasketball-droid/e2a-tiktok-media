# 07 — Music and sound design

**Principle (permanent):** the soundtrack is designed around the basketball action — builds into the decision, releases on
the payoff, state changes follow speed changes — and **narration clarity always wins**. Genre is chosen per video;
no genre is mandatory. [OWNER]

## PERMANENT AUDIO RULE — NO BALL-BOUNCE SOUND (owner, 2026-11-18 02:54 UTC)
Never add basketball-bounce SFX: synthetic, sampled, embedded in ambience, carried from references, or inside music /
sound libraries. Since 18 Nov `music/e2a_music.py` has no dribble bounces (`--no-sfx` also drops squeak/swish/crowd),
`autoSfx` puts no bounces/catches/landings by default, and the player package defaults bounce SFX to 0. [CODE]
Check every new music bed or library track for bounces; listen to the final master before delivery. Other SFX only when
they solve a real edit need; owner dislikes loud whoosh/impact/whip — light contact sounds at most. [OWNER]

## E2A AUDIO SYSTEM V2 — CONTINUOUS NARRATION (owner brief Triple Impact V2, 2026-12-10) [CODE] [OUTPUT]
Root cause of the E2A narration "cuts" (measured on Triple Impact V1): the fit step inserted silence at sentence ends to stretch the
take to the target length (A +5.35 s, B +8.9 s, C +6.2 s; same practice in z131x and others) and the music ducking rose 8 dB inside
every pause ≥ 0.45 s. Remotion and concatenation were cleared (master = mix, residual SNR > 34 dB). Rules from now on:
1. ONE continuous take per video, one paragraph (`tools/narrator.py` default `flow: continuous`, max 2 tags, ≤ 12 words per tag).
2. **Never insert silence to reach a length.** Audio first: the edit is cut on the take. A short take means a longer script, not padding.
3. One global voice track (root `<Audio>`), never per-shot audio.
4. Ducking: `audio-mix.json` duckDb 4 / duckBassDb 3 / pauseMinSec 1.0 (no pumping in natural pauses).
5. Before delivery run `tools/e2a_narration_validator.py` on raw, processed and render (master vs mix); natural sentence pauses are
   kept, LONG / INTERRUPT / DIGITAL_SILENCE are fixed or listed for human listening. Never claim perceptual listening.
6. Before/after evidence: `tools/e2a_waveform_compare.py`.
Reference: `template/tactical/episodes/ti/v2/docs/` (AUDIO_ROOT_CAUSE, FIXES_V2, COMPONENTS_V2).

## 1. Music sources [CODE]
| Source | What | Licence |
|---|---|---|
| `music/e2a_music.py` | In-house procedural synth: styles/stories (`tactical`, `psychology`, `cine_a/b`, `hiphop_a`…), `--drop`/`--payoff` times, `--history`, `--soft-edges`, `--no-sfx` | owned |
| `music/cinematic/cine-01..10.mp3` | ElevenLabs Music library (taiko/strings/brass cinematic, 30–45 s; cine-09/cine-03 used in recent reels) | paid Creator plan; commercial OK (attribution not needed; not for paid ads on this tier — per comedy licence note) |
| `tools/audio/zerocut_dnb.py` | Fast drum & bass 160–170 BPM | owned |
| `tools/audio/darktech_states.py` | Dark techno 144 BPM with states A/B/C driven by the edit plan (`_gen-zerocut-v2.py --plan`) | owned |
| `tools/audio/darkshuffle_states.py` | Dark shuffle / UK-garage-inspired groove with psychedelic slow-motion passages | owned |
| `tools/audio/horns_minimal_bed.py` | Minimal bed of the visual standard | owned |
| ElevenLabs Music per video | e.g. comedy grooves (quirky hip-hop/funk 95–115 BPM), Inside Basketball 120 BPM drop 16 s | paid, record in MUSIC_LICENCE.md |
Licensed copyrighted songs (e.g. the Charli XCX track for First Training Australia) are **never embedded**; the owner
adds them in the Instagram app.

## 2. Genre experiments (status)
| Direction | Where | Status |
|---|---|---|
| Cinematic library (taiko/brass) | default bed for many tactical reels since 3 Nov | proven, owner-picked (test C) |
| Minimal calm bed | HORNS V2 → visual standard | standard for calm explainers |
| D&B 160–170 | Zero Cut V1 | delivered |
| Dark techno states (build → drop on read) | Zero Cut V2 (published as main reel) | owner-approved for that video |
| Dark shuffle / psychedelic slow-mo / half-time transitions | Zero Cut aggressive TEST (published as trial + TikTok; 87.6 k views on IG trial) | experiment; strong signal, n=1 |
| Hip-hop (`hiphop_a`) | 4 Rules trial | experiment |
| Quirky hip-hop/funk | Comedy | standard for comedy line |
Treat dark techno/breakbeat/shuffle as approved options for aggressive tactical edits, not as mandatory.

## 3. Mix target — SINGLE OFFICIAL STANDARD [OWNER 2026-11-29 15:32 UTC]
- **−14 LUFS integrated (±1 LU, i.e. −15…−13), true peak max −1 dBTP**, for every new master (tactical, IQ, comedy,
  real-footage, football). No other target is valid.
- **Dynamics first (owner):** never overcompress the soundtrack to hit the number. Fast electronic sections, psychedelic
  slow-motion transitions and the narration must keep their intended contrast and clarity. Reach −14 with a fixed master
  gain + true-peak limiter at the end (no loudnorm over the whole mix, no extra bus compression, never raise the music
  to fix loudness). If −14 cannot be reached without audible limiting, stop at the lower edge (−15) and report it; do
  not squash. Check LRA before/after the master stage and keep it close to the pre-master value.
- **Command:** `voice-dynamics.py --preserve --mix-lufs -14` (the script's own default/docs may still say −16 on the
  production branches — always pass `-14` explicitly).
- **Legacy masters at −16:** IQ01 V3, IQ02, Shuffle Cut V2, Hidden Layup V4, Zone V6 and other 27–29 Nov Nathaniel videos
  were approved at −16. **Do not re-render or re-master them** because of this rule [OWNER]. Re-edits of those videos
  that produce a new master use −14.
- **Superseded texts (do not follow):** `produccion/E2A_NARRATION_STANDARD.md` and `config/e2a-narrator-default.json`
  (branches 7z7nri/qy77tc) say −16; `FORMATO-CHICAGO.md`, visual standard v1 and `config/tactical_studio.json` already say
  −14. Those branch files are updated to −14 in the engine consolidation PR (owner-gated), not edited in place now.
- Trials: `scripts/trial-variant.sh` keeps the master's loudness (no loudnorm, no limiter) → a −14 master gives a −14 trial;
  a legacy −16 master keeps −16 for its trial (no re-master). The disabled +2h task recipe used loudnorm −14 [HISTORIC].
- Voice ~12 LU over music (~16 LU in phone band).
- Music 12–16 dB under voice in briefs; `e2a_music.py` leaves it ~21 dB under → add +6.5…+10 dB to land in range.
- Fixed master gain + limiter at the end (no loudnorm over SFX cuts; never raise music to fix loudness).
- Remotion plays mono vo at 0.707/channel; raw renders come out ~−16.7…−17.2 LUFS (below target) → mix offline: render **muted** and
  mux `mix.wav` with ffmpeg (faster, exact).
- Voice tail: fade 0.15 s to silence; **never pad with looped room tone** (`np.resize` loop at 0.217 s sounded like
  clicks). Inserted gaps = digital silence via `tactical-voice.py gapFill silence` (current) — the 11 Nov "acoustic gaps"
  method was for the 2.5D era.

## 4. Audio QC [CODE]
`scripts/audio-stems.py` (offline stem loudness, matches Remotion ±0.1 LU), `qc-video.py` (loudness/transients),
`voice-energy-qc.py`, ffmpeg `ebur128`/`volumedetect` (never call a silent file "musical"), sample-exact checks
(`test-audio-lock.mjs`: 0 ElevenLabs calls guard). Shared folder rewrites WAV headers (LIST chunk): compare PCM hashes.

## 5. SOUND DESIGN SYSTEM v1 (owner, 2026-12-10) [CODE]
Standard: `produccion/E2A_SOUND_DESIGN_STANDARD.md`. Library `template/public/sfx/e2a/` (30 E2A-owned synthesised SFX, 10
categories, `library.json`), event engine `tools/audio/e2a_sound_events.py` (events anchored on words/frames → 4 SFX stems;
the voice file is only read, SHA-256 checked), gate `tools/audio/e2a_audio_gate.py` (G1–G16 + human listening), templates for
the 2-1-2 A/B/C reels in `produccion/sound-design/templates/`. Applies to every new reel; old masters are not re-mixed.
This supersedes the earlier "owner dislikes loud whoosh/impact/whip" default ONLY in the controlled form of the standard
(selected events, under the voice, gate PASS); legacy `template/public/sfx/*.mp3` stay for old episodes only.
