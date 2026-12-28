# 06 · QA report (final renders, 30 Nov 2026)

**Files checked:** `e2a-beat-32-zone-v5-master.mp4` (31.6 s, 948 frames) and `e2a-beat-32-zone-v5-short.mp4` (21.0 s, 630 frames). Both are 1080×1920 at 30 fps, H.264 with AAC 256k.

## Measured checks
| Check | Master | Short |
|---|---|---|
| `scripts/qc-video.py` (E2A config −14 ±1 LUFS) | PASS, no warnings | PASS, no warnings |
| Integrated loudness | −15.0 LUFS (at the lower edge of the band) | −14.9 LUFS |
| True peak | −1.5 dBTP | −1.5 dBTP |
| Frame count (ffprobe count_frames) | 948 / 948 | 630 / 630 |
| `qc-floor-flicker.py` | 0 bad frames | 0 bad frames |
| `qc-text-density.py` | peak 2 informative layers, 0 s above 2 | same props family |
| Tactical validator | PASS 43 / 1 warn / 0 fail | same play |
| Motion validator | 14 flags, no pelvis_low (see 05) | same play |
| Explicit freezes | 0 s (slow motion down to 0.077x instead; the defence keeps moving) | 0 s |

Notes on loudness: the first mux of the master measured −0.8 dBTP after AAC encoding. A light peak limiter (0.85) brought it to −1.5 dBTP with integrated loudness still at −15.0. Reaching −14.0 would need about 1 dB more limiting on the voice peaks, so it was not pushed (standard rule: keep the dynamics).

## Fixes made after the first full render (editorial pass)
1. **Close (25.9 s →):** the titles "ATTACK / THE MIDDLE." and "E2A / BASKETBALL IQ" sat on top of the backboard. The close camera target was moved from y 6.6 to 3.6 (court lower in frame), checked with stills, and only frames 777-947 (master) and 477-629 (short) were re-rendered and spliced. The titles are now on the dark stands.
2. **Red "HELP ROTATION" label:** it appeared about 1.5 s after the narrator says "The help steps up". The truth-window threshold went from 0.6 m to 0.3 m of X5 movement toward O5 (X5 is already closing at > 1.2 m/s at that point). The label now appears at about 13.9 s, at the end of the line. Only the rotation segment was re-rendered (frames 300-555 / 222-402).
3. **Splice check:** frame diffs against the first render are about 0.2-0.3 everywhere outside the changed label and close, so no jump was added at the seams.

## Gates
| Gate | Result | Evidence |
|---|---|---|
| A · Basketball validity | **PASS** | Validator PASS: ten players in 3-2 shape, the pass lane is open (1.53 m clearance), the helper is chosen by the simulation (X5, +1.59 m), O4 is open (3.41 m at the catch), and every defender's movement has a cause. |
| B · Animation realism | **PASS with reservations** | No teleport, no fall, foot slide max 0.024 m. 14 short flags; X5's turn at about 4.1 s owner (1-frame pelvis pop) is visible in slow motion. O5's threat is a face-up only (no jab). |
| C · Visual comprehension | **PASS** | Stills show the 3-2 tethers, the gold HIGH POST path, the red label on X5, the gold opening and cut arrow, and the hoop in frame through the finish. |
| D · Production quality | **PASS with reservations** | Loudness at the lower edge (−15.0). Soft light pool on the floor in the overhead shots. Music is cine-09, the same track as V6. In the hook (about 1.5 s) and the formation shot, the title slightly touches the top of the backboard. |
| E · Final delivery | **PASS** | Full frame count, audio muxed and in sync (word timings from Scribe), files play in ffprobe/ffmpeg without errors. |

## Scorecard (editorial judgement, not measured)
| # | Category | Score | Main reason |
|---|---|---|---|
| 1 | Tactical correctness | 8 | Validated action; single read only (no counter shown) |
| 2 | Defensive rotation realism | 7 | X5 commit is caused and timed; X1 sag is subtle on screen |
| 3 | Offensive movement | 7 | Flash and cut are clear; O5 threat is a face-up only |
| 4 | Character animation | 6 | 14 short flags; small players in the overheads |
| 5 | Footwork | 6 | 7 leg_overreach flags of 1-2 frames |
| 6 | Ball mechanics | 7 | Continuous possession, lead passes; the bounce pass reads small at overhead scale |
| 7 | Scoring realism | 7 | Legal layup with a late contest |
| 8 | Camera composition | 7 | Hoop in frame through the finish; overheads show a light pool |
| 9 | Camera continuity | 8 | Rotation shot is one continuous move with no cut |
| 10 | Graphics accuracy | 8 | All graphics gated by validator truth windows |
| 11 | Motion graphics quality | 7 | Clean, but the same family as V6 |
| 12 | Lighting | 6 | Floor light pool in the overheads |
| 13 | Material quality | 6 | Standard engine materials |
| 14 | Narration | 8 | Nathaniel standard, one take, expressive tags |
| 15 | Audio mixing | 7 | −15.0 LUFS, at the edge of the band |
| 16 | Editing rhythm | 6 | Long slow-motion section; first basket on screen at about 19.8 s (master) |
| 17 | Hook strength | 7 | Clear promise; not tested with an audience |
| 18 | Mobile readability | 7 | Large subtitles and labels; players small in the overheads |
| 19 | Educational clarity | 8 | One idea, recap and takeaway |
| 20 | Overall | 7 | — |

## Silent test (watched without audio, from stills and contact sheets)
- **3-2 formation:** yes ("3-2 ZONE · THREE UP · TWO DOWN" plus tethers).
- **Ball movement:** yes (ball trail on the passes).
- **High-post flash:** yes (gold path and pin).
- **Why the defence reacts:** partly. X5 moves toward the ball handler, but there is no jab to sell the threat.
- **Defender leaving an area:** yes (red label and arrow on X5, gold opening behind him).
- **Cutter exploiting it:** yes (gold cut arrow).
- **The pass:** yes (lane graphic, then the ball).
- **Why the basket happens:** yes (replay chips HELP STEPS UP / SPACE OPENS / BASELINE CUT).

## Mobile test (frames reviewed at 240-360 px width, smaller than a phone)
- Subtitles, labels and titles stay legible.
- The ball is visible in the obliques and small in the overheads.
- The court orientation is clear: the basket is always at the top.
- The CTA and logo are legible over the court.

## Editorial pass (per section)
- **Opening:** the title is on frame 0 with motion behind it, and the hook line starts at 0.12 s.
- **Setup:** the formation is introduced at 2.55 s. In the 1-3-1 this took more than 4 s.
- **Flash:** fluid and clear.
- **Commitment:** X5's reaction comes after the catch and the face-up. It is justified, but a jab would sell it better.
- **Cut:** O4 starts 0.09 s after X5's commit. That is correct, but the timing is subtle in slow motion.
- **Pass:** a natural bounce pass.
- **Finish:** a legal layup with a late contest.
- **Replay:** 5.3 s with three labels. It clarifies the play but costs time.
- **Ending:** a two-line takeaway on the court, with the logo, and no dark card.
