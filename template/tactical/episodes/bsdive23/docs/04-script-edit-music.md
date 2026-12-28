# 04 — Script, narration, edit and music

## Narration (one take, never regenerate)

Nathaniel (ElevenLabs `9rR45HW0vcBmpCbkc4m9`, `eleven_v4`, no voice settings, inline tags per phrase), ONE take of 53.16 s, 1,353 credits (flow `5lk26MAYeNNqthXdltMw`, generation `SgxxdWF6AQ3cFraqXO4L`). Words from Scribe connected to the TTS node in the same flow (0 credits). The take holds the body plus the three hooks; `_voice-bsdive23.py` cuts it into three versions at the silences (no time-stretch):

| Version | Hook | Duration | Use |
|---|---|---|---|
| A | STOP passing around the two-three zone. / Drag the middle defender OUT of the paint... then punish the space BEHIND him. | 44.17 s voice, 45.43 s video | MAIN Reel |
| B | STOP letting the two-three zone sit comfortably in the paint. Make the middle step up... then attack behind it. | 43.28 s voice | spare |
| C | Want a layup against a two-three zone? Move ONE defender... and attack the space he leaves. | 42.47 s voice, 43.72 s video | TRIAL Reel |

Body (same in A/B/C): One goes to the top. Three sinks to keep the floor spaced. / Four loops across... and pins the top defender. / Two runs the baseline, and screens the back line. / Now One attacks the gap. Watch the middle of the zone... / The middle defender HAS to step up. / THAT is the trigger. / Five dives into the space behind him. / One hard diagonal pass. Catch. Finish. / But the timing is everything. Don't dive early. / Wait for him to step up... then attack the space he just left. / Stop playing around the zone. Make it choose. / That's Basketball IQ.

The brief said "nail"; the reference shows the ball-side GAP (free-throw line extended), so the narration says "the gap" (see 01).

## Shot list (version A, video seconds)

| # | Shot | Start | Dur |
|---|---|---|---|
| open | 01 OPEN: set 2-3 on frame 0 + DESTROY THE 2-3 ZONE; red 'passing around' lanes; the middle defender named; no space drawn | 0.00 | 7.33 |
| setup | 02 SETUP: O1 to the top, O3 sinks deep (continuous with the open) | 7.33 | 3.57 |
| loop | 03 LOOP: O4 loops along the free-throw line and pins X2 (screen planted on 'pins') | 10.90 | 3.00 |
| base | 04 BASE (rewind, same moment): O2 runs the baseline and backscreens X4 on 'screens' | 13.90 | 2.83 |
| gap | 05 GAP: O1 attacks the gap (slow motion), 'Watch the middle' = push toward X5 still home | 16.73 | 3.57 |
| step | 06 STEP: X5 steps up to stop O1 (red lock ring, ghost at his spot, trail; all measured) | 20.30 | 2.33 |
| trig | 07 TRIGGER: freeze where the space behind X5 is measured open; gold space; THAT'S THE TRIGGER | 22.63 | 1.60 |
| dive | 08 DIVE (replay angle): O5 dives behind X5 into the space | 24.23 | 2.33 |
| pass | 09 PASS: bounce pass on 'pass', catch on 'Catch', layup on 'Finish' | 26.57 | 3.87 |
| timing | 10 TIMING (rewind): translucent teaching ghost of O5 dives too early while X5 is still home -> TOO EARLY | 30.43 | 3.40 |
| wait | 11 WAIT: X5 steps up on 'step up', the space opens on 'attack the space', catch on 'left' | 33.83 | 4.03 |
| close | 12 CLOSE: DON'T ATTACK WHERE THE ZONE IS. ATTACK THE SPACE IT LEAVES. over a wide replay | 37.87 | 3.30 |
| iq | 13 IQ: ATTACK THE SPACE IT LEAVES. + E2A logo (CTA burnt in after render) | 41.17 | 4.26 |

Rules applied: one continuous clock from frame 0 to the end of LOOP (no reset); remaps capped at 1.2x; every claim (pin, space, ghost, lane) gated by the validator truth windows, the generator fails otherwise; the space is never drawn before it is measured open; the teaching ghost appears only while X5 is measured home; max two tactical overlays at once; subtitles one sentence at a time.

## Music and mix

Bed: E2A cinematic library `cine-09` (heroic, 118 BPM, ElevenLabs Music, E2A account), extended by a 2.5 s self-crossfade so 45 s fits; offset picked by `scripts/tactical-music-bed.py` so the strongest onsets land on the setup (7.44), the gap (16.85), the trigger (22.70), the finish (29.05) and the close (37.95), percentiles 96–99.9 of the track. Ducking 4 dB under the voice. No bounce, dribble, crowd or whoosh sounds. `tactical-music-bed.py` speed fix: the 0.5 s moving mean was an O(N·M) convolution (hours on long tracks); now a cumulative sum with the same result (3.7 s).

Mix: `voice-dynamics.py --preserve --mix-lufs -14`: A = −14.6 LUFS, LRA 3.8, TP −1.5 dBTP; C = −14.7 LUFS, TP −1.5 dBTP. Master mux adds the oversampled limiter at −1.94 dBFS (same chain as 2-1-2 V4).

## Commands

```bash
cd template
python3 tactical/specs/_gen-bsdive23.py && bash tactical/episodes/bsdive23/_validate.sh
python3 tactical/episodes/bsdive23/_voice-bsdive23.py
python3 tactical/episodes/_gen-bsdive23.py --out tactical/episodes/bsdive23/build/props-A.json --mode A --music bsdive23/music-A.mp3
bash tactical/episodes/bsdive23/_render-master.sh A
python3 tactical/episodes/_gen-bsdive23.py --cover --out tactical/episodes/bsdive23/build/props-cover.json
```
