# OSE Spain Team Tours — V008 (code only)

V008 = V007 with ONE change: Adria's A05 line ("Every team is different, so we design each program around your players.")
comes from his new recording. Footage, voices and renders are NOT in this public repo (private project folder only).

Technique (reusable for "replace one talking-head take inside an approved edit"):
1. `match_take8.py` — same camera re-take: similarity warp from ORB matches on the static background (people masked by the
   MediaPipe selfie segmenter), then per-channel monotone tone curves new->old fitted on the static background (mids/highs) and on
   quantiles of the same dark clothing (shadows; backgrounds rarely contain true blacks). Then the approved shot's grade applies 1:1.
2. `lipsync8.py` + the bilabial check: verify source A/V sync on /p/ closures (lips closed during the stop silence, open on the burst).
   Picture and audio use one offset (reel = take + OFFSET).
3. `voice8.py` — lav take: HPF, stationary noisereduce with a noise print from the take's own silences (strength tested on a held-out
   silence for musical-noise flicker), onset-protected late-reverb suppression, the approved per-speaker chain, iterative residual EQ
   to the replaced take's LTAS referenced to the 250-4000 Hz mean (not one band). Check with Parakeet + Whisper.
4. `voice_edl8.py` — replace only that region of the speaker's stem; other stems stay bit-identical; loudness = replaced take.
5. `mix8.py` — freeze ALL global gains of the approved mix (voice-bus normalisation and master gain computed on the approved
   dialogue/premix), so the new master differs only around the replaced line.
6. `cues8.py`, `build8.py`, `pic8.sh` — only the affected shot and subtitle cues change; every cut stays on its frame.
Result: frames outside the shot within encoder noise (<= 0.7/255), audio before the line bit-identical, after it <= -70 dBFS.
