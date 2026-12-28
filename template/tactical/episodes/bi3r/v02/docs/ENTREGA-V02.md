# E2A_BASELINE_INBOUND_THREE_READS — V02 (premium rebuild)

Owner brief 2026-12-06 01:05Z. NOT published, NOT scheduled. V01 files in the parent folder are untouched.

## Files (this folder)
- `E2A_BASELINE_INBOUND_THREE_READS_FINAL_V02.mp4` — 1080x1920, 30 fps, **48.44 s**, H.264 CRF 20, AAC 256k, **−14.7 LUFS, TP −1.4 dBTP**
- `E2A_BASELINE_INBOUND_THREE_READS_TRIAL_V02.mp4` — trial-reel variant (5 % zoom, grade, voice EQ, re-limited): SSIM 0.55 vs master, −15.1 LUFS, TP −1.5
- `E2A_BASELINE_INBOUND_THREE_READS_FINAL_V02_en.srt` — English subtitles (15 cues, from the re-anchored word timings)
- `cover-V02.jpg` — thumbnail from a real V02 frame (2.9 s: covered cut, red lane, red X)
- `qc-contact-sheet-V02.png`, `V02_animation-tests_contact-sheet.jpg`

## Script (one Nathaniel take, eleven_v4, 724 cr, owner OK on card 6 Dec 10:53Z)
1. STOP... forcing this inbound pass!
2. This baseline play has three reads.
3. First, watch the two. He cuts to the basket.
4. If his defender loses him, hit him for the layup.
5. If that cut is covered, four and five set staggered screens.
6. Screen one... screen two...
7. and the one comes off both for an open three.
8. Now watch the five's defender. If he switches onto the shooter...
9. five dives to the rim for the finish.
10. Don't force the first option. Read what the defense gives you.

"Screen one... screen two..." was added so the voice lands on each screen (SCREEN 1 / SCREEN 2 must read separately).

## Structure (s)
| 0.0 hook | 3.3 hook 2 | 6.0 read 1 | 15.7 read 2 | 28.7 read 3 | 39.2 recap ×3 | 43.9 diagram + close |

## Hook
Read-2 timing (the defense takes the cut away): X5 sits in the lane between the ball and the 2. Red passing lane 3 → 2, red X on the lane, red ring + "COVERED" on X5, push-in, **freeze at play time 1.85 s, before any pass** (no turnover animation), "STOP FORCING THIS PASS". Then a pull-back on the same frozen frame to the whole floor: "1 INBOUND / 3 READS". Read 1 then shows the same cut as a good option when it is open.

## Opening leg defect: fixed at the source (checked in the output)
Cause: X4 (the 4's defender) stepped back toward the 4 at play 4.0–4.45 s in a deep stance; the rig spiked the pelvis (1,200 m/s²) and stretched the leg. Fix in the isolated play spec (`specs/_gen-bi3r2.py`): no step-back, a soft drift. Also fixed: X2's deep squat when he backs off (now a slow drift, knee flex 162° → 113–125°) and the inbounder's kneeling lunge after the pass (now a two-step walk-in, 164° → 101°). v33 motion QC on all 10 players × 3 reads: max knee flex 135° (normal running), X4 94°. Final frames 0.1–0.9 s and read 1 checked in the real MP4.
Remaining (accepted): one-frame pelvis spikes at the start of O2's cut (432 m/s², 1/120 s, not visible at 30 fps) and on landings after layups/finishes.

## Pacing
V01 30.9 s → V02 48.4 s. Every read: orientation freeze (1.9 s read 1, 0.9 s reads 2/3, with labels and pins) → defensive response → offensive movement → score. Play speed 0.4–0.9x (slow but natural); short freezes on the decisions (read 1 "LOSES HIM", read 2 the screeners 4 and 5, read 3 the switch).

## Reads
- **Read 1, basket cut:** INBOUNDER / CUTTER pins, 2's route drawn, X2 "LOSES HIM", freeze before the pass, O2 OPEN, pass, layup, LAYUP chip.
- **Read 2, staggered three:** rewind; X5 "CUT COVERED"; freeze with 4 and 5 marked; **SCREEN 1** and **SCREEN 2** labels in turn, both screens on **one stable camera** (fit-searched, tighter than V01: 18.75 m vs 24.5 m); close-up only after the 1 is open; shot camera on the make; OPEN THREE.
- **Read 3, switch and dive:** rewind; X5 red outline + "FIVE'S DEFENDER"; **freeze "DEFENSIVE SWITCH"** with red raised arrow along X5's switch and a gold opening on the floor; switch and dive in **one frame** (same camera); 5 dives, 3 passes, 5 finishes; FINISH.
- **Recap:** 1 BASKET CUT / 2 STAGGERED THREE / 3 SWITCH AND DIVE → diagram ONE INBOUND / THREE READS → READ THE DEFENSE. + E2A 2026 logo.

## QA
- Choreography validator (`tools/bi3r2_validate.py`): PASS, 0 fail, 2 warn (acceleration 25 m/s² for X1 / O5 in sharp cuts, under the 30 limit). Every on-screen claim (CAUGHT/OPEN/COVERED/SWITCH/DIVE) is gated by its truth window.
- `qc-video.py` on the real MP4: PASS. Warnings are intentional: red flash on the hook freeze (2.0 s) and the rewind/recap transitions.
- `qc-floor-flicker.py`: 0 bad frames, 0 blinks. Black-floor scan: darkest floor band mean luma 90/255 (no black floor anywhere).
- Audio: −14.7 LUFS, TP −1.4 (rule −14 ±1, TP ≤ −1). No ball-bounce sound. SFX = E2A whoosh/impact/tick/swish/whip accents.
- Subtitles: word-synced, TTS timings re-anchored on the take's silences (TTS ran up to 0.35 s late after 22 s).

## Music
cine-10 has no 50 s version: an isolated 52.6 s copy was made by repeating 4 bars (same tempo, 30 ms crossfade, outside the shared library); payoff lands on the read-3 dive. The shared music library was not modified.

## Limitations
- The club behind the original board is not verified: no club named.
- Read 2 wide frames: players are smaller than in close-ups, because both screens, the 1 and the passer must share one stable frame (brief).
- Shorts may show through the jersey hem in low close-ups (known renderer limitation).

## Social (proposal, not posted)
- **YouTube Shorts title:** Stop Forcing This Inbound Pass: 1 Baseline Play, 3 Reads #basketball
- **IG caption:** Stop forcing the first option. 🏀 One baseline inbound, three reads: 1️⃣ basket cut 2️⃣ staggered screens for the three 3️⃣ switch? The 5 dives. Read what the defense gives you. Coaches: which read does your team miss? 👇 #basketball #basketballcoach #basketballiq #inbounds #BLOB #coaching #E2ASports
- Thumbnail: `cover-V02.jpg`.

Repo: e2a-tiktok-media, branch `claude/project-thread-bx228g` (isolated files `*bi3r2*`, `episodes/bi3r/v02/`).
