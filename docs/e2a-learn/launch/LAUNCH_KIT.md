# E2A Learn V005 · Launch kit (free content for acquisition)

21 Dec 2026 · agent `launch` · branch `v005/launch`. **Nothing here is published, scheduled or sent.** 0 ElevenLabs credits:
every sound in the reels is the existing master audio. Automatic QC is not owner/coach approval and is not a listening test.

Goal: show the value of E2A Learn before anyone pays, without crippling the free content. Free = one complete idea per clip,
a demo quiz with explanations, story frames. Paid = the full lesson (every option, mistakes, full possessions), the structured
3-level path, decision training and the internal E2A evaluations.

Project folder (not in this public repo): `/mnt/project-files/E2A_LEARN/V005/LAUNCH/` → `reels/`, `comparisons/`, `stories/`,
`assessment_demo/`.

## Inventory of deliverables

| # | Deliverable | Path | Status |
|---|---|---|---|
| 1 | Demo lesson candidates (8) + justification | this file §1 | READY_FOR_REVIEW |
| 2 | 12 reel fragments with exact in/out | `docs/e2a-learn/launch/fragments.json` (built from `fragments_src.json`) | VALIDATED_AUTO (boundaries) · PENDING_HUMAN_REVIEW |
| 2b | 6 cut 9:16 candidates (mp4, srt, cut.json, qc.json, contact sheet, sha256) | `…/V005/LAUNCH/reels/<id>/` | PRODUCTION_CANDIDATE · PENDING_HUMAN_REVIEW |
| 3 | 3 intro-vs-advanced pairs (guide + stills + boards) | this file §3 · `comparisons.json` · `…/LAUNCH/comparisons/` | READY_FOR_REVIEW |
| 4 | Demo quiz, 13 questions | `DEMO_QUIZ.md`, `demo_quiz.json` | FUNCTIONAL_PROTOTYPE · PENDING_HUMAN_REVIEW (coach) |
| 4b | Assessment experience demo (screens of `interactive/learn-certify`, v005/assess 6448820) | `…/LAUNCH/assessment_demo/C1-C4*.png` | FUNCTIONAL_PROTOTYPE (assess agent's app; screens only) |
| 5 | 10 story frames 1080x1920 | `…/LAUNCH/stories/S01-S10*.png` | READY_FOR_REVIEW |
| 6 | CTA copy bank (20 lines) | `CTA_BANK.md`, `cta_bank.json` | READY_FOR_REVIEW |
| — | Tools | `tools/learn_launch/` (props_io, fragments, reframe, qc, compare, demo_quiz, story, tests) | VALIDATED_AUTO (6 tests pass) |

## 1. Demo lesson candidates

Criteria: broad appeal, Foundation/Intermediate entry point (levels from `docs/e2a-learn/academy/academy.json`, v005/academy),
current master in the project folder (needed to cut), QC state and open issues from `docs/e2a-learn/inventory/inventory.json`
(v005/inventory 9027bb0). None of the 60 is owner-approved for publication.

| Lesson | Level · module | Current master | Open P0/P1 (inventory) | Why a demo | Verdict |
|---|---|---|---|---|---|
| E2AL-015 The Art of Off-Ball Movement | L1 · M1-2 | V3 (20 Dec, owner-reviewed corrections) | none (3× P2 5-second-guarded notes at 3:33, 5:38, 6:12, outside the clips) | most universal topic: every player moves without the ball; clean reads (deny → backdoor, sag → stay wide) | **Primary demo** |
| E2AL-020 Attacking Defensive Closeouts | L2 · M2-1 | V3 | P1 A-DROPOUT at 0:07.3 (intro only, owner deferred) | shoot / drive / pass read in < 1 s; strong "Basketball IQ" message | **Primary demo** (clips avoid the intro) |
| E2AL-009 Help Defense & Rotations | L1 · M1-4 | V6 (new take 20 Dec) | P1 A-DROPOUT 0:10.4 (intro), P1 LISTEN full V6 listen pending | the defensive counterpart; low man / stunt is clear and visual | Demo after the owner's V6 listen |
| E2AL-052 Defensive Rebounding | L1 · M1-4 | V5 candidate (libfix, audio-only dropout fix; video = V4) | V4 had P1 A-DROPOUT (intro), fixed in the V5 candidate | universal, rules-based (FIBA: no holding/pushing) | Demo |
| E2AL-017 The Read and React Offense | L1 · M1-3 | V3 | none | the clearest "principles beat set plays" message | Demo (no clip cut yet) |
| E2AL-004 Pick and Roll Defensive Coverages | L2 · M2-4 | V7 | P1 A-DROPOUT (3, intro) | coaches' favourite topic; shows depth of the paid content | Teaser for coaches (no clip cut yet) |
| E2AL-007 European Spacing Principles | L1 · M1-2 | V4 (master not in the cloud folder) | **P0 B-DOUBLE-DRIBBLE** in plays mid-bad/bl-empty | best brand fit, but blocked | NOT a demo until the P0 is fixed |
| E2AL-016 Closeouts and Defensive Footwork | L1 · M1-4 | V2 (master not in the cloud folder) | none | good L1 defense entry | Candidate, but cannot be cut here (master only on the owner PC) |

## 2. Reel fragments (12) and the 6 cut candidates

Rules applied (`tools/learn_launch/fragments.py`): in/out = whole sentences of one chapter, in = first word − ≤ 0.40 s, out = last
word + ≤ 0.50 s, both inside a pause (never mid-word; re-checked by `qc.py` and a test), 20-45 s, the clip states a complete idea
(read + action + why). Narration words = current-version props (`/tmp/learnreg/props_latest`, inventory agent; identical to the
episode branches' props for these 6 episodes).

| id | Lesson | Master s in-out | Len | Idea | Cut |
|---|---|---|---|---|---|
| F01-read-your-defender | 015 ch 2 | 27.44-62.76 | 35.3 | deny → backdoor, straight → V-cut, sag → stay wide | yes |
| F02-backdoor-cut | 015 ch 4 | 94.74-121.72 | 27.0 | step up, plant, cut; bounce pass; empty paint | yes |
| F03-baseline-cut | 015 ch 7 | 173.76-197.84 | 24.1 | weak-side corner cuts behind the helper, wing refills | no |
| F04-read-before-the-catch | 020 ch 3 | 61.83-87.01 | 25.2 | far+late shoot / fast drive / controlled attack the side | yes |
| F05-flying-closeout | 020 ch 5-6 | 114.23-148.70 | 34.5 | drive past his shoulder, against his momentum | no |
| F06-drive-creates-help | 020 ch 8 | 171.60-194.91 | 23.3 | drive anyway, helper commits, kick to the corner | yes |
| F07-ball-you-man | 009 ch 2 | 37.34-58.11 | 20.8 | ball-you-man position | no |
| F08-stunt-or-full-help | 009 ch 4 | 94.36-128.72 | 34.4 | stunt vs full help by the low man; leaving early = open three | yes |
| F09-box-out-sequence | 052 ch 3 | 62.42-98.97 | 36.5 | locate, contact, hold, pursue; holding/pushing = foul | yes |
| F10-reading-denial | 017 ch 6 | 172.90-200.10 | 27.2 | denial becomes a layup | no |
| F11-five-out-spacing | 017 ch 3 | 87.89-113.59 | 25.7 | five-out spacing basics | no |
| F12-drop-coverage | 004 ch 2 | 50.23-88.02 | 37.8 | what drop gives up | no |

### How the 9:16 cut is made (no 3D re-render)
`python3 -m tools.learn_launch.reframe docs/e2a-learn/launch/fragments.json <out>` then `python3 -m tools.learn_launch.qc <out>/*/`.
- One view only (no split screen, no PiP). Top: "E2A LEARN" + the chapter idea as title (Anton). Middle: the master. Below: white
  minimal subtitles (Inter SemiBold, no box, no karaoke, 2-4 word blocks from the narration words, SRT delivered too). Footer:
  source lesson. End card 2.6 s: E2A 2026 logo file + two CTA lines.
- Reframe: for every frame the player/ball positions are projected with the master's own camera (same maths as the renderer,
  `template/scripts/tactical_framing.py`) → a W-wide window that follows the action. The master's own text (chapter cards,
  diagrams, names, panels, captions: `learn` overlays in the props) must stay readable; when action + text do not fit in W, the
  shot shows the **whole frame** ("one wide view" fallback); framing only changes on the master's own cuts, and a fragment that
  could crop < 70 % of its frames is shown whole throughout (a panel that keeps changing size reads badly).
- Audio: master audio [in, out], fade after the last word (never into the next word), fixed gain to −14 LUFS + limiter.

### Results (QC `tools/learn_launch/qc.py`, which reuses `template/scripts/qc-video.py`)
| id | Source | Total s | LUFS / TP | Framing | Captions | QC |
|---|---|---|---|---|---|---|
| F01 | 015 V3 | 37.9 | −14.0 / −3.8 | whole frame | 25 | PASS |
| F02 | 015 V3 | 29.6 | −14.1 / −3.5 | whole frame | 18 | PASS |
| F04 | 020 V3 | 27.8 | −14.1 / −3.7 | whole frame | 24 | PASS |
| F06 | 020 V3 | 25.9 | −14.0 / −4.7 | whole frame | 21 | PASS |
| F08 | 009 V6 | 37.0 | −14.0 / −4.3 | whole frame | 28 | PASS |
| F09 | 052 V5 cand. (video = V4) | 39.1 | −14.0 / −4.7 | crop W 1280 (77 %) + whole frame on card shots | 29 | PASS |

PASS rows: 1080x1920 h264/aac 30 fps, −14 ±1 LUFS, TP ≤ −1, 20-48 s, no mid-word in/out, captions = words, decoder complete,
no dropout (< −55 dBFS ≥ 40 ms) in the voiced part, end card present; 0 transient / flat-band warnings, no silence > 2.9 s in the clip.

**Honest limits.** (1) The master is a 16:9 tactical wide shot: in 5 of 6 clips the action plus the master's on-screen text does
not fit a tighter window, so the panel is the whole frame (1080x608) and the master's small labels are hard to read on a phone;
our own title and subtitles carry the message. A true mobile reel needs the existing V004 path (`tools/learn_reels`, re-render
with the mobile camera) — not done here by design (no re-render). (2) Nobody has listened to or watched these on a phone.
(3) Mixed master text + our subtitles: both say the same thing (both come from the master), but check it is not too busy.
(4) Trial variant: the owner rule "every IG Reel gets a modified trial version" (same audio, ≈3 % zoom/grade, SSIM < 0.95,
`template/scripts/trial-variant.sh`) applies only when one of these is chosen for publishing; not produced now.

## 3. Intro vs advanced (same theme, two levels)

Boards (1080x1920) + the two 1920x1080 stills per pair in `…/LAUNCH/comparisons/`. Each still is taken at the middle of the quoted
narration sentence of the current master (`comparisons.out.json` has versions and times).

| Pair | Lower level | Higher level | Free vs paid message |
|---|---|---|---|
| P1 Helping as five | L1 · 009 V6 @112.9 s "When the drive keeps coming, the low man gives the full help" | L3 · 060 V4 @74.1 s "The scram switch is an off-ball exchange of assignments." | free: the low-man rule; paid: the rotation system, X-out, then switching defenses and the scram |
| P2 The corner stays | L1 · 015 V3 @237.7 s "If his defender helps, the pass back to the corner is an open three." | L2 · 020 V3 @186.9 s "His man in the corner stays open." | free: why the corner stays home; paid: creating that shot on purpose by reading closeout + helper |
| P3 Attacking a zone | L2 · 008 V4 @105.0 s "One player fills the corner, one works the short corner" | L3 · 014 V5 @149.9 s "Now the open spots are the high post and the weak-side wing." | free: the zone's soft spots; paid: the same spots against a 1-3-1 with traps, skips and multiple reads |

Note: E2AL-060 has an open P0 (double dribble in play `prerev`, 3:10-3:14); the P1 still (1:14) is outside it, but 060 must not be
used as a demo clip until fixed.

## 4. Demo quiz + assessment experience
- `DEMO_QUIZ.md` / `demo_quiz.json`: 13 questions (10 L1, 3 L2) from the assess bank (all `AUTO_VALIDATED` there; ids kept):
  off-ball reads, spacing (2 freeze-frame hotspots), closeouts, help defense, PnR drop, decision making. Built with
  `python3 -m tools.learn_launch.demo_quiz <bank.json> …`.
- Assessment experience: `interactive/learn-certify/dist/e2a-learn-certify.html` (assess agent, v005/assess) captured with Playwright
  at 390x844: C1 levels home (Foundation 30 q / 40 min, pass 75 % + 60 % per competency, price TBD), C2 rules screen, C3 a question,
  C4 an answer selected. Every screen carries the "internal E2A evaluations, not official titles, paying never guarantees passing,
  DEMO – NOT VALID" notice. The free demo should use the demo quiz, not the real exam forms.

## 5. Story frames (10, 1080x1920, `…/LAUNCH/stories/`)
`python3 -m tools.learn_launch.story <academy.json> <bank.json> <assess media dir> <out>`; all text from real data.
S01 positioning · S02 three levels (academy.json: objective, masters per level 6 / 28 / 26, est. hours, final E2A evaluation) ·
S03 lesson card E2AL-015 (academy objectives) · S04 backdoor diagram drawn from play `bd` of E2AL-015 (`court_svg.py`) ·
S05/S06 question + answer reveal (Q-LSN-E2AL-015-0) · S07/S08 freeze-frame hotspot + reveal (Q-IQ-SP-02-corners-deep, bank SVG) ·
S09 free vs E2A Learn (60 masters, 3 levels, decision training, internal evaluations; no price) · S10 CTA with logo.
No follower count, no testimonials, no metrics beyond counts in academy.json.

## 6. CTA copy bank
`CTA_BANK.md` (20 lines: reel end card 5, caption 5, story 4, bio 3, site hero 3).

## Needs owner / coach
- Owner: choose which (if any) clips/frames to use; decide the whole-frame look vs a re-rendered mobile reel; final CTA wording.
- Coach: confirm each clip teaches the idea completely in isolation (F01-F09), the 13 quiz items, the comparison captions.
- Listening + phone viewing of the 6 reels (none done). E2AL-009 V6 still needs the owner's full listen (inventory P1 LISTEN).

## Reproduce
```
python3 -m tools.learn_launch.fragments resolve docs/e2a-learn/launch/fragments_src.json docs/e2a-learn/launch/fragments.json
python3 -m tools.learn_launch.reframe docs/e2a-learn/launch/fragments.json /tmp/v005launch/out [ids]
python3 -m tools.learn_launch.qc /tmp/v005launch/out/*/
python3 -m tools.learn_launch.compare docs/e2a-learn/launch/comparisons.json /mnt/project-files/E2A_LEARN/V005/LAUNCH/comparisons/
python3 -m pytest tools/learn_launch/tests -q
```
Needs: fontTools + brotli (Anton woff2 → TTF in /tmp), cairosvg (story SVGs), the main checkout's `template/public` (logo, Anton).
