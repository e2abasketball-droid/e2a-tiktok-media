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

## 3. Mix targets (current, with the conflict flagged)
- **Narration-era standard (27 Nov onwards):** `voice-dynamics.py --preserve --mix-lufs -16` → final **−16 LUFS**
  integrated, TP ≤ −1 dBTP, voice ~12 LU over music (~16 LU in phone band). Used by IQ01 V3, IQ02, Shuffle, Hidden
  Layup, Zone V6. [CODE `produccion/E2A_NARRATION_STANDARD.md`]
- **Earlier standard:** −14 LUFS ±1, TP ≤ −1 (Chicago format, visual standard v1, `config/tactical_studio.json`).
- **Conflict (unresolved formally):** visual standard says −14, narration standard says −16. Latest practice = −16 for
  Nathaniel videos. Ask the owner once if a delivery spec demands −14; otherwise follow −16. `scripts/trial-variant.sh` keeps the
  master's loudness (no loudnorm, no limiter); the disabled +2h task recipe used loudnorm −14.
- Music 12–16 dB under voice in briefs; `e2a_music.py` leaves it ~21 dB under → add +6.5…+10 dB to land in range.
- Fixed master gain + limiter at the end (no loudnorm over SFX cuts; never raise music to fix loudness).
- Remotion plays mono vo at 0.707/channel; raw renders come out ~−16.7…−17.2 LUFS → mix offline: render **muted** and
  mux `mix.wav` with ffmpeg (faster, exact).
- Voice tail: fade 0.15 s to silence; **never pad with looped room tone** (`np.resize` loop at 0.217 s sounded like
  clicks). Inserted gaps = digital silence via `tactical-voice.py gapFill silence` (current) — the 11 Nov "acoustic gaps"
  method was for the 2.5D era.

## 4. Audio QC [CODE]
`scripts/audio-stems.py` (offline stem loudness, matches Remotion ±0.1 LU), `qc-video.py` (loudness/transients),
`voice-energy-qc.py`, ffmpeg `ebur128`/`volumedetect` (never call a silent file "musical"), sample-exact checks
(`test-audio-lock.mjs`: 0 ElevenLabs calls guard). Shared folder rewrites WAV headers (LIST chunk): compare PCM hashes.
