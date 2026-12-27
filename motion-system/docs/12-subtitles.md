# 12 — Subtitles (MDS module `subs`)

Owner default stays **E2A MINIMAL WHITE SUBTITLES** (`produccion/E2A_SUBTITLE_STANDARD.md`): style `sports-minimal`.
The other seven styles are opt-in looks for other profiles; none of them changes an existing video.

## What exists
| Piece | Path | What it does |
|---|---|---|
| Subtitle builder | `tools/mds/mds_subs.py` | STT words (Scribe format) -> phrase groups JSON + SRT |
| Conflict detector | `tools/mds/mds_subject_conflicts.py` | one stable slot per group avoiding protected subjects |
| Styles | `template/src/mds/subs/styles.ts` | 8 styles, slots, max widths |
| Renderer | `template/src/mds/subs/SubtitleTrack.tsx` | draws groups, positions, emphasis, enter/exit |
| Showcase | `template/src/mds/subs/gallery.tsx` | `MdsSubtitleStyles`, `MdsSubtitleConflict`, `MdsSubtitleLearn16x9` |
| Sample data (real voice) | `template/public/mds/audio/twirl_*` | Twirl Action Nathaniel excerpt, aligned words, subs, SRT |

## 1. Build the groups (always from the REAL voice)
```bash
python3 tools/mds/mds_subs.py stt-words.json --script script.json --out subs.json --srt subs.srt \
    [--window 2.2:12.3]   # excerpt: keep words inside and re-base to 0
    [--offset 0.19]       # constant STT -> audio offset
    [--keys screen,rim]   # extra key nouns for emphasis
```
If the final voice was processed after the STT (pauses edited, stretched), first align the words to that audio:
`python3 tools/mds/mds_audio_sync.py --voice final.wav --words stt.json --out sm.json --words-out aligned.json`
(affine fit + phrase DP; the Twirl take needed it: scale 1.105 and per-phrase stretches 0.99-1.23).

Rules implemented: sentence punctuation breaks; commas / pauses > 0.25 s preferred; a pause > 0.6 s always closes a group;
<= 32 chars/line, <= 2 lines, balanced, line 1 never ends on an article/preposition; number + unit/counted noun never split
(`$15 million`, `two first-round picks`, `31 points`); no orphan single words; min 0.8 s on screen; reading speed <= 17 cps
by extending into silence. When the narrator speaks faster than 17 cps and there is no silence to extend into, the group is
flagged `fast_speech` (the text is what was said: it is **never** shortened or "corrected"). Script comparison only
REPORTS mismatches (`script_check.mismatches`), numbers normalised (`fifteen` = `15`).
Emphasis: max 1 candidate per group, number > name > key noun; the style decides whether it shows.

## 2. Place them (never cover the basketball)
```bash
python3 tools/mds/mds_subject_conflicts.py subs.json subjects.json --out positions.json --font-px 66 --char-w 0.54 [--write-into subs.json]
```
`subjects.json` = `{"frame":{"w":1080,"h":1920},"tracks":[{"id":"ball","kind":"ball","keys":[{"t":0,"x":..,"y":..,"w":..,"h":..}]}]}`
(kinds: ball, face, player, rim, advantage, logo, text, other; margins/weights as `core/layout.ts`). Viterbi over groups:
overlap cost x10 + slot preference (bottom 0, top 0.10, mid 0.15) + switch penalty 0.08 -> no jumping for a marginal gain,
no bounce for one clean group, returns to the default when it is clean. `report.uncleared` lists groups no slot can clear:
reframe, shorten or drop the text there. `--font-px/--char-w` must match the style (sports-minimal: 66 / 0.54).

## 3. Render
```tsx
import {SubtitleTrack} from '../mds/subs/SubtitleTrack';
import subs from './subs.json';
import pos from './positions.json';
<SubtitleTrack data={subs} styleId="sports-minimal" positions={pos.groups} />
// or render-time avoidance (no tool run): <SubtitleTrack data={subs} subjects={tracks} />
// interview: <SubtitleTrack data={subs} styleId="interview" speaker="Coach · E2A Academy" />
```

## Styles (one quality standard)
56-72 px at 1080 w (auto by longest line, max width 860 px in 9:16 / 1400 px in 16:9), soft shadow, no box unless the
style needs a plate, max 2 lines, slots fixed per group (bottom y 1290 = owner default, top 300, mid 1010).

| Style | Use | Emphasis | Motion |
|---|---|---|---|
| sports-minimal (DEFAULT) | every E2A reel | none (white only) | 0.1 s fade |
| documentary-cinematic | Stories | none | 8 f rise per line |
| educational | Learn, Coaching Lab (16:9 aware) | gold underline on the key term | fade |
| weekly-report | Weekly | numbers in gold only | line mask reveal |
| kinetic-impact | hooks, promos | key word larger + gold | group punch (no karaoke) |
| interview | real recordings | none | fade, speaker tag + gold rule |
| commercial-premium | Creative Studio | weight only | blur-in on a navy plate |
| emotional-storytelling | tribute / endings | none | slow line-by-line fade |

## When not to use
- Not for editorial titles (use the `type` module). Subtitles = voice only.
- Coloured emphasis styles are never the default for E2A organic reels (owner rule 13): pick them only for their profile.

## Limitations (honest)
- Glyph widths are estimates (`charW`); the conflict tool's box is an estimate of the rendered block (verified on stills).
- STT word timings are the source of truth; when the final audio differs, alignment by energy is good to ~50-100 ms,
  not phoneme-exact.
- `fast_speech` groups exist in Nathaniel takes (~18-19 cps): the fix is in the script, not the subtitles.
- Render-time avoidance samples 5 instants per group; the Python tool samples at 15 Hz and is the reference.
