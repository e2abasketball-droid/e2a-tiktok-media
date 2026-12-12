# Reference analysis — owner upload "WhatsApp Video 2026-12-10 at 15.11.52" (10 Dec 2026)

**Method and limits.** Claude cannot listen to audio. Everything below comes from the signal (RMS envelopes at 1–10 ms,
band energies 20–150 Hz / 300–3000 Hz / 4–16 kHz, spectral centroid, spectral flux), a spectrogram and frames sampled at
2 fps. The reference mixes a presenter's voice with the effects, so values near speech are approximate. Words spoken
were NOT transcribed; on-screen captions were read from frames. Nothing from this file (audio or image) is used in E2A
productions: only principles.

**File.** 576×1024, 30 fps, 23.7 s video / 21.9 s AAC 44.1 kHz stereo. Integrated −13.5 LUFS (mono fold −16.6), LRA 4.1 LU,
true peak +0.3 dBTP (6 clipped samples at 20.1 s, on the end-card boom). Format: talking head (bottom) + a card at the top that
names each effect and shows its waveform; captions "unexpected moments", "for pop-ups", "for hooks", "builds hype",
"transition clips", "more sounds?", "more engagement", "comment SFX"; Instagram end card from 19.6 s.

## Effects found (times = reference file)

| Effect (card label) | When | Duration | Measured character | Envelope |
|---|---|---|---|---|
| Vine Boom | onset 0.45 s, right after the spoken label | ≈1.0 s (0.45→1.4 s), voice resumes 1.45 s | sub-dominant (peak ≈50 Hz), low band +15–20 dB over mid; centroid falls ≈1.9 kHz → 250 Hz over 0.9 s (bright attack, dark sustain = the "boom" drop) | instant attack, ≈0.9 s sustain/decay, natural release |
| Click + Quick Whoosh (one card) | 3.33–3.60 s; second demo 5.20–5.45 s | ≈0.25 s each | high band only, centroid 2.6 → 6 kHz; no low end | fast attack, fast decay to silence |
| Deep Whoosh | 5.85–6.35 s | ≈0.45 s | starts as high air (centroid ≈3.4 kHz) and lands on a low body (20–150 Hz peak at 6.1 s) | swell in, short low landing, quick release |
| Riser | 7.80–9.85 s | ≈2.0 s | almost no energy below 150 Hz; mid band climbs ≈15 dB/s (−53 → −23 dBFS, ≈30 dB); centroid rises slowly 1.3 → 1.6 kHz (mostly an amplitude/brightness build) | continuous build, ends exactly where the voice comes back (hand-off, no tail) |
| Camera Shutter | 11.33–11.40 s | <0.1 s, then ≈200 ms of near silence | two transients ≈20–30 ms apart, centroid ≈4.8 kHz | two clicks, decays to −49 dB in 30 ms |
| Right / Wrong ending | 13.5–16.0 s | ≈0.5–0.9 s per demo | "Right" card: tapered waveform, energy falls over 100+ ms; "Wrong" card: rectangular block, energy drops ≈20 dB within 10 ms (≈15.43 s) | the subject of the demo: progressive release vs abrupt cut |
| End-card boom | 20.15 s, after 0.45 s of digital silence (hard cut 19.6 s) | ≈1.3 s audible, to −90 dB at 21.8 s | fundamental ≈127–140 Hz with sub, peak −1.1 dBFS, clips | instant attack, long exponential decay |

**Relation sound–image.** Each effect sits on a card change (graphic event) and in a pause of the voice: the presenter
stops, the effect plays, the voice resumes. That is a demo format; for E2A the voice must **never stop for an effect**
(owner rule; Triple Impact V2 audit), so the E2A system places effects under/around a continuous narration instead.

**Lessons kept (principles, not copies).**
1. One sound = one function; the card/graphic and the sound start together.
2. Low impacts work because they are rare and the attack is clean; the "boom" drop (bright attack → dark body) is what
   makes it read on phones — E2A version: `impact_hook_sub_a/b` (saturated harmonics, short dark room, no meme pitch).
3. Risers are useful only if they resolve exactly on the reveal; the reference riser hands off with no tail —
   E2A risers are anchored by their END and release in 25 ms.
4. Endings matter: the abrupt "Wrong" ending is a 20 dB drop in 10 ms. Every E2A file now starts and ends at zero with a
   per-sound release; the gate measures it (G16). Several legacy E2A SFX failed this (see the standard, §Legacy).
5. Not copied: the clipping end boom (TP +0.3 dBTP), the digital-silence hard cut before the end card, the meme timbre,
   the stop-start voice.
