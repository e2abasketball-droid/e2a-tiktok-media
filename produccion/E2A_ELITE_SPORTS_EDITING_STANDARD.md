# E2A ELITE SPORTS EDITING STANDARD v1 (14 Dec 2026)
Born in E2A Originals EP02 "The Iverson Cut" V3. Applies to cinematic documentary reels (E2ACinematic). Tactical reels keep the Chicago format + Visual Standard v1; these rules add to them, they don't replace them.

## 1. Principles
1. **One system everywhere:** one type superfamily, one palette per episode, the same label language in photo, 3D, real footage and close.
2. **Type lives inside the image** (depth typography, number behind the athlete) rather than stacked on top.
3. **Stillness is a tool.** Photos are static compositions; movement comes from masks, type and cuts. **No automatic photo zooms: max 1-2 perceptible pushes per video, each with a written reason (`push.why`).**
4. **Negative space and asymmetry** over centred, filled frames.
5. **Hierarchy over decoration:** no constant grain, flashes, glitch, frames or boxes. Every effect must answer: what does it help the viewer understand or feel?
6. **Voice first:** music is the second narrator, never on top of the first. Target ≥ +9 dB speech-band voice over music while speaking (≥10 LU ideal). Swells only at 2-4 structural moments.
7. **Clarity > effect** in tactical parts: world-space labels, no digital zoom on 3D plates, one idea per shot.

## 2. Typography (system B, OFL fonts in `template/public/fonts/e2a/`)
- Display/titles: Barlow Condensed 800. Labels: Barlow Semi Condensed 700. Subtitles: Barlow Semi Condensed 600.
- Alternatives kept for tests: A (all Barlow Condensed), C (Archivo Black + Inter Tight).
- `typo: 'A'|'B'|'C'` prop in E2ACinematic (opt-in; default unchanged = legacy Anton/Inter).

## 3. Subtitles V4 (extends the Minimal White Subtitle Standard)
White only, no box, no karaoke; 58-70 px auto by line length; max 2 lines with manual breaks; 0.2 s line mask reveal; y ≈ 1330. Three levels: L1 subtitle, L2 emphasis (still white), L3 editorial title (may use team / E2A colours). If an L3 title says the spoken line, skip the subtitle.

## 4. Layout zones (9:16, 1080×1920)
Titles y 200-420 · picture/action 420-1250 · subtitles 1290-1450 · CTA/credits 1480-1700 · platform UI below. Labels never enter the title zone while a title is on.

## 5. Audio
Manual automation (music_director.py): pre-roll 100-200 ms before speech, recovery 400-900 ms, max slope ≈ 0.07 dB/ms, light ducking (2 dB, release ~650 ms), moderate dynamic mid EQ. Always deliver mixes A (voice priority) / B (documentary) / C (cinematic) with short fragments; −14 LUFS ±1, TP ≤ −1.

## 6. Real footage
Broadcast frame (option A) by default: plain dark field, one kicker line, source line, thin rings + numbers, freeze telestration only on the decisive frame. Never remove watermarks/scorebugs; label unlicensed footage on every frame.

## 7. Reusable components (status)
| Component | File | Status |
|---|---|---|
| TYPO systems A/B/C + font loading | `src/cinematic/e2aElite.tsx` | implemented |
| SubsV4 | e2aElite.tsx | implemented |
| StillSeg (static still, mask reveal, depth text, isolate, shade, explicit push) | e2aElite.tsx | implemented |
| PanelsSeg (editorial multi-panel) | e2aElite.tsx | implemented |
| PosterSeg (hero poster, number behind) | e2aElite.tsx | implemented |
| LegacySeg (ending with path + CTA) | e2aElite.tsx | implemented |
| EnterWrap (signature mask transition with leading line) | e2aElite.tsx | implemented |
| Minimal broadcast frame for real footage (`frame.minimal`) | E2ACinematic.tsx | implemented |
| Thin telestration rings (`thin`) | E2ACinematic.tsx | implemented |
| 3D "mark" labels (no box) | `src/t3d/screen3d.tsx` PinLabel tone `mark`/`markCyan` | implemented (opt-in) |
| Tracked reframe of real footage (option B) | n/a | tested by crop only, not a component |
| Automatic zone/collision validator | n/a | proposal |

## 8. Gates before delivery
Visual (stills at phone scale, contact sheet, no collisions, ≤2 pushes), audio (loudness, speech-band margin, slopes, mono), tactical (validators, flicker 0), mobile (safe zones), plus honest limits (listening/STT) in the QC report.
