# How to beat a 2-1-2 zone V4 — QA report and V3 → V4 differences

Owner brief 2026-11-30 22:47Z. Master: `e2a-how-to-beat-212-zone-v4-master-cta.mp4`, 39.74 s, 1080×1920, 30 fps, 1,193 frames.
V3 master, V3 CTA version and every V3 source file are unchanged. Engine: Remotion + three.js (Tactical3DV2, v33), same
plays (`zone212v3-*`, validator PASS), same players, same court. No Blender.

## Timeline (video seconds)
| Time | Section | What the viewer sees / hears |
|---|---|---|
| 0.00–0.80 | Hook | Set 2-1-2 on frame 0, title HOW TO BREAK A 2-1-2 ZONE, camera already easing in. "Want to BREAK a 2-1-2 zone?" |
| 0.80–2.50 | Layers | The three zone layers light top → middle → low, fast, under the hook |
| 2.50–5.20 | Promise | Camera eases toward the wing, the gold wing receiving area appears. "One wing pass. FOUR ways to punish it." (reads not revealed yet) |
| 5.55–8.00 | Formation | TWO UP / ONE IN THE MIDDLE / TWO DOWN LOW lit with the words |
| 8.32–11.52 | Wing entry | GET IT TO THE WING; the pass leaves O1 at 9.0 s (X2 held his spot until the release: gate PASS); the four tabs appear on "choose" |
| 11.52–16.68 | READ 1 SHOOT | HE STAYS (X5), X2 late closeout; push-in on the shooter; release 14.73 on "SHOOT."; make 15.83 |
| 16.68–21.71 | READ 2 DUMP | Reset; FLIES OUT → SPACE BEHIND → DUMP; bounce pass 18.86 on "punish"; layup make 21.26 |
| 21.71–26.81 | READ 3 MIDDLE | Reset; MIDDLE DROPS → HIGH POST (same camera, slight push) → MIDDLE; pass 24.62; jumper make 26.71 |
| 26.81–31.90 | READ 4 KICK | TOP HELPS → SHOOTER ALONE → KICK OUT; kick 28.67 on "Kick"; three make 31.62 under "Make them pay." |
| 31.90–36.34 | Recap | Wing catch replay with a slow push; SHOOT / DUMP / MIDDLE / KICK lanes in turn; ONE WING CATCH. FOUR READS. |
| 36.34–39.74 | Close | "That's how you attack a 2-1-2 zone." over a slow replay of the three + E2A logo; from 37.0 s a small secondary CTA top-left: VIDEOS LIKE OURS FOR YOUR CLUB? / DM 'CONTENT' (gold), ends with the video |

## Checks on the real render
| Check | Result |
|---|---|
| `scripts/qc-video.py` | PASS: −14.7 LUFS, −1.3 dBTP, no warnings |
| `scripts/qc-floor-flicker.py` | 0 bad frames |
| Opening gates (edit asserts) | first frame = set 2-1-2; X2 holds until the pass leaves O1 |
| Cause → effect asserts | X5 moving out at "flies out"; X3 dropping at "drops"; X1 helping at "helps"; the three goes in before the cut |
| Remap speed | no segment > 1.2x (assert) |
| frame-fit (key players per read) | same as V3: SHOOT 0 frames after the push (O2 near the right edge before the push, as in V3), DUMP 0, MIDDLE 3, KICK 3 |
| Music | cine-10 refit: hits on the wing pass 9.06 s (0.60), SHOOT 15.85 (0.95), DUMP 21.20 (1.04), MIDDLE 26.68 (0.97), KICK 31.68 (1.15 = strongest) |
| CTA overlay | audio bit-identical, same 1,193 frames, CTA visible 2.74 s |
| No ball-bounce SFX | voice + music only |

## V3 → V4
- Hook: "Here's how to beat a 2-1-2 zone." → "Want to BREAK a 2-1-2 zone? One wing pass. FOUR ways to punish it." Title BEAT → BREAK.
- First 5 s: camera moving from frame 0, fast three-layer sweep, gold wing receiving area (new).
- Narration: new Nathaniel take (1,096 cr), one delivery per read (sharp SHOOT, surprise DUMP, reveal MIDDLE, payoff KICK); "Read one/two…" removed from the voice (the tabs carry it).
- Cameras: push-ins before the SHOOT release, the DUMP closeout, the MIDDLE drop and on the KICK catch; slow push in the recap.
- Chips: HE CLOSES / BASELINE OPEN → FLIES OUT / SPACE BEHIND; stamps READ 2/3 · SAME PASS, READ 4 · SAME CATCH.
- Recap split in two lines (Shoot. Dump. Middle. Kick. / One wing catch. Four reads.).
- Close: FOLLOW FOR MORE headline removed; educational line + logo; small secondary CTA (VIDEOS LIKE OURS FOR YOUR CLUB? / DM 'CONTENT').
- Duration 40.65 → 39.74 s.

## Known limits
- READ 1 slow motion between catch and shot is kept from V3 (the play's catch-to-shot window is 0.45 s).
- O2 sits near the right edge in READ 1 before the push-in (same framing as V3).
- Alternative hooks A/B are opening previews only (same take); the master uses the primary hook.
