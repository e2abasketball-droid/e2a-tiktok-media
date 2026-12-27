# 13 — Audio-visual sync and voice-first mix (MDS module `audio`)

Voice first. The voice is never cut, padded, moved or re-timed for music, SFX or visuals. SFX stay in the Sound Design
System (`tools/audio/e2a_sound_events.py`, library `template/public/sfx/e2a/`, gate `e2a_audio_gate.py`); this module
only analyses the audio, emits cues for the picture and automates the music.

## What exists
| Piece | Path |
|---|---|
| Analyser -> `syncmap.json` | `tools/mds/mds_audio_sync.py` |
| Voice-first music automation + A/B/C comparison | `tools/mds/mds_mix.py` |
| Cue hook (frames) | `template/src/mds/audio/useSyncCue.ts` (`useSyncCue`, `useSyncCues`, `cueFrame`) |
| Review strip | `template/src/mds/audio/SyncMapView.tsx` |
| Demo | `template/src/mds/audio/SyncMapDemo.tsx` -> composition `MdsSyncMapDemo` (9:16, 15 s, real voice) |
| Sample data | `template/public/mds/audio/twirl_sync_*` (syncmap, plan, subs, mixed excerpt) |
| Tests | `tools/mds/tests/test_audio_sync.py` |

## 1. Analyse
```bash
python3 tools/mds/mds_audio_sync.py --voice voice.wav --music music.wav --words stt.json \
   [--plan plan.json] [--window 0:15 --word-window 0:14.45] [--offset 0] --out syncmap.json [--words-out aligned.json]
```
- **Speech**: energy VAD (threshold = max(-45 dBFS, p97 - 32 dB)).
- **Word alignment**: if the voice was processed after the STT, the words are fitted to THIS audio: affine (scale +
  offset, Jaccard of activity masks) then a phrase-level DP (phrases -> runs of speech segments). Twirl Action: the STT
  file and the delivered voiceover differ (scale 1.105, per-phrase stretch 0.99-1.23); aligned Jaccard 0.80 vs 0.63 affine.
- **Pauses**: `pause_inside_phrase` (> 0.6 s without punctuation), `silence_over_2.9s` anywhere incl. head/tail.
- **Energy / brightness**: RMS and spectral-centroid deltas over 1.5 s windows (strongest per 1.5 s).
- **Stressed words**: word peak level vs its +-3 s neighbourhood (z-score + duration bonus), content words, <= 3 / 10 s.
- **Music**: spectral-flux onsets refined in the time domain (< 20 ms on click tests), autocorrelation tempo with a
  log-normal prior around 120 BPM, beat comb + local snap, downbeat = beat phase with the most low-band (< 150 Hz) flux
  (`downbeat_confidence` ~1.0 means "not sure").
- **Cues** `title_in, stat_reveal, screen, basket, visual_hit, scene_change, photo_reveal, product_in, logo_in, logo_out`:
  from a plan (`at_phrase` / `at_word` / `t`, `which: start|end`, `occurrence`, `offset`, `snap:false`) or auto-suggested
  from the words (numbers -> stat_reveal, "screen" -> screen, "basket/rim" -> basket, sentence after a pause ->
  scene_change, stressed -> visual_hit, end card -> logo_in/out). Snapping: nearest downbeat > beat > strong onset within
  `--tol` (80 ms) **only if the snapped time stays on its word** (word start - 60 ms .. word end).

## 2. Use the cues in Remotion
```tsx
import {useSyncCue} from '../mds/audio/useSyncCue';
import sm from './syncmap.json';
const titleIn = useSyncCue(sm, 'title_in', 0, 145)!;   // frame (fallback 145)
const basket  = useSyncCue(sm, 'basket');              // null if absent
const pathK = ramp(frame, basket - 40, 40, 'calm');    // a path that LANDS on the word
<SyncMapView syncmap={sm} y={1500} h={130} />          // review layer
```

## 3. Mix (voice first)
```bash
python3 tools/mds/mds_mix.py --voice voice.wav --music music.wav --syncmap syncmap.json --profiles A,B,C --out DIR [--excerpt 0:15] [--cleanup]
```
| Profile | SMR target in speech | duck | pre-roll / recovery | swell |
|---|---|---|---|---|
| A voice priority | 18 dB | 9 dB | 150 / 700 ms | 0 |
| B documentary balanced | 14 dB | 6 dB | 180 / 800 ms | +2 dB |
| C cinematic | 10 dB | 4 dB | 120 / 600 ms | +3 dB |
Gaps shorter than ~0.9 s stay ducked (no pumping between words); swells only where the voice is silent; master = fixed gain
to -14 LUFS + 4x-oversampled limiter at -1.5 dBFS (TP <= -1 dBTP), no compression. Gates: LUFS -14 +-1, TP <= -1,
SMR within 2 dB of target, no pumping (duck slope <= 0.12 dB/ms, recovery <= 0.03 dB/ms, <= 4 duck cycles / 10 s).
`--cleanup` (real recordings only): HPF 80 Hz, gentle de-ess, light afftdn, mild expander as a de-reverb approximation.

Twirl Action A/B/C (same stems, 42.6 s): all PASS; A -14.0 LUFS / TP -1.5 / SMR 18.0 (short-term median 19.0, p10 15.4);
B -14.1 / -1.5 / 14.0; C -14.1 / -1.5 / 10.0. Report + 15 s excerpts:
`/mnt/project-files/E2A_MOTION_DESIGN_SYSTEM/audio/MIX_REPORT.md`. **Measured, not listened to**: a human pass is required.

## When not to use
- Not a replacement for listening. Not for SFX placement. Never on third-party music (and never reconstruct a song).
- Auto cues are suggestions: review them in `SyncMapView` and prefer an explicit plan for final edits.

## Limitations (honest)
- Tempo / downbeat on ambient or rubato beds is unreliable (Twirl bed: 95.9 BPM estimated, downbeat confidence 1.09 =
  weak). Snapping then falls back to onsets or no snap.
- Energy alignment is ~50-100 ms accurate, not phoneme-level. Stressed-word detection on dense TTS is modest
  (z ~0.7-1.2).
- LRA of TTS mixes is low (1.8-2.5 LU) because the takes are dense; the tool does not add compression to fix or worsen it.
