# E2A Motion Graphics Library: inventory before building (Innovation Lab project 06, 2026-12-20)

Rule followed: do not duplicate an existing component under a new name. Status per requested effect:
**EXISTS** (reuse that path) / **EXTEND** (an existing piece did part of it but is tied to one composition, a play file or
world coordinates; the MG version is a standalone, screen-space, prop-driven layer) / **NEW** (nothing comparable found).

## Sources checked
| Source | Where | What it has |
|---|---|---|
| Editing technique library | `editing-library/techniques/tec-0001..0009.json` | cards (Spanish): growing number, gold keyword headline, closing question + logo, silent-readable hook, block wipe, defender POV hook, freeze with gold corners (tec-0007), rewind to the fork (tec-0008), tactical highlight on the exact word (tec-0009). Cards only, `requiere_codigo` true for 6-9. |
| Pro kit | `template/src/pro/graphics.tsx`, `fx.tsx`, `camera.tsx`, `backdrops.tsx`, `subtitles.tsx` | Burst, Kicker, Headline, Stat (count + burst), Scoreboard, Callout, Timeline (anchored to narration words), Split, Credit; Grain, Vignette, LightLeak, Flash; Camera moves; PhotoBackdrop, Inset |
| 3D screen layer | `template/src/t3d/screen3d.tsx` | KineticTitle, Stamp, PinLabel, FreezeFrame (corners + tag, no time hold), RewindTag, Logo, PremiumSubtitles (white standard), StepBadge, FocusVignette, TacticalHUD |
| 2D tactical | `template/src/tactical/screen.tsx`, `overlays.tsx` | ResultStamp, FreezeFrameOverlay, RewindFX, TimingBar, DecisionBranch, Fork; AnimatedRoute, PassLane, OpenSpace, ShotWindow, Ring, Separation (all need a Play + projector `OvCtx`) |
| Lab techniques | `template/src/lab/LabTechniques.tsx` | T02 freeze+dim (timeMap), T04 anchored ring, T05 verified pass window, T10 mask title, T11 measured space counter (all bound to the horns play board) |
| Learn | `template/src/learn/E2ALearn.tsx` | `verdict` MISTAKE / THE RIGHT WAY stamp (red/gold) inside the Learn layout |
| Cinematic | `template/src/cinematic/E2ACinematic.tsx`, `e2aElite.tsx` | titles, chips, marks, trails, iris, still/panel/poster/legacy segments (props of one composition) |
| Studio | branch `claude/project-thread-9f1gpo` `template/src/studio/StudioReel.tsx`, `v2..v5` | Phone frame, wipe, title, counter, CTA; V5 court-line wipe between two 3D renders (internal const, not exported) |
| Signature outro | branch `claude/project-thread-msl1w1` `tools/e2a_signature_outro/` | Python/ffmpeg end screen (logo sweep). Not Remotion. |
| Position kit | branch `claude/project-thread-e0967w` `template/src/cinematic/e2aPosition.tsx` | DecisionPhase (SCAN·READ·EXECUTE), ShotClock, SeriesBadge |
| European Way kits | branch `claude/project-thread-1gbmo2` `template/src/documentary/ewSeries.tsx`, `ewKit.tsx` | SeriesPhoto (face-aligned, mask entrances, Ken Burns), AgeNumber, Chip, CareerRail, LightRays, GrainVignette, Bubble/arcPoint; StopHook, PlayerCut, PortraitCard, Spotlight, FlagSweep, PathTracker, PhotoCredit |
| Subtitle standard | `produccion/E2A_SUBTITLE_STANDARD.md` | minimal white subtitles = `PremiumSubtitles look='white'` (no new subtitle component made) |

## Mapping (requested effect -> status -> file)
| # | Effect | Status | MG component (template/src/lab/mg/) | Existing piece reused / extended |
|---|---|---|---|---|
| 1 | Basketball IQ Challenge intro | NEW | `intros.tsx` IQChallengeIntro | - |
| 2 | One Screen Two Reads intro | NEW | `intros.tsx` TwoReadsIntro | (Fork in tactical/screen.tsx is a text fork, not a split screen) |
| 3 | The Art of Basketball intro | NEW | `intros.tsx` SeriesOpener preset `art` | - |
| 4 | The Deadliest Play intro | NEW | `intros.tsx` SeriesOpener preset `deadliest` | - |
| 5 | Mistake vs Correction | EXTEND | `intros.tsx` MistakeVsCorrection | E2ALearn `verdict` (Learn-only); MG adds the owner rule red-only-if-defensive |
| 6 | Visual question | NEW | `intros.tsx` VisualQuestion | - |
| 7 | Concept reveal | EXTEND | `intros.tsx` ConceptReveal | T10 mask title / KineticTitle |
| 8 | Surprise comparison | EXTEND | `intros.tsx` SurpriseComparison | pro `Split` (static stats table) |
| 9 | Freeze-frame wrapper with dim | EXTEND | `tactical.tsx` FreezeWrap | screen3d FreezeFrame + LabTechniques timeMap: MG really holds ANY child (Remotion `<Freeze>` time-remap) |
| 10 | Path reveal | EXTEND | `tactical.tsx` PathReveal | tactical AnimatedRoute (needs a Play); MG takes px points |
| 11 | Decision comparison | EXTEND | `tactical.tsx` DecisionComparison | DecisionBranch / Fork |
| 12 | Before/after wipe | NEW | `tactical.tsx` BeforeAfterWipe | - |
| 13 | Defensive error stamp | EXTEND | `tactical.tsx` DefensiveErrorStamp | ResultStamp / Stamp (gold); MG = red, anchored ring |
| 14 | Offensive advantage badge | NEW | `tactical.tsx` AdvantageBadge | - |
| 15 | Open-player detection callout | EXTEND | `tactical.tsx` OpenPlayerCallout | T11 / OpenSpace (play-bound); MG takes px + measured metres |
| 16 | Match cut helper | NEW | `transitions.tsx` MatchCut + matchOffset | ewSeries face alignment idea (photos only) |
| 17 | Court-line wipe | EXTEND | `transitions.tsx` CourtLineWipe | StudioV5 internal wipe (not exported, branch 9f1gpo) |
| 18 | Typography transition | NEW | `transitions.tsx` TypeTransition | - |
| 19 | Slow-motion reveal ramp | NEW | `transitions.tsx` SlowMoRamp + rampSpeed + slowMoRampDuration | - |
| 20 | Real-time / replay badge | EXTEND | `transitions.tsx` ReplayBadge | RewindTag / RewindFX |
| 21 | Photo entry, motivated push max 1 | EXTEND | `documentary.tsx` PhotoEntry (MAX_PUSH 1.06) | SeriesPhoto (branch 1gbmo2) / PhotoBackdrop |
| 22 | Person cut-out frame | EXTEND | `documentary.tsx` CutoutFrame | ewKit PlayerCut / Spotlight (branch 1gbmo2) |
| 23 | Historical timeline | EXTEND | `documentary.tsx` HistoricalTimeline | pro Timeline (word-anchored), CareerRail (photo rail) |
| 24 | Map pin | EXTEND | `documentary.tsx` MapPin | ewSeries Bubble/arcPoint (EuropeanWay map) |
| 25 | Stat counter / bar | EXTEND | `documentary.tsx` StatCounter | pro Stat (counter + burst, no bar) |
| 26 | Player ID lower third | NEW | `documentary.tsx` PlayerLowerThird | (Spotlight is a full card) |
| 27 | Cinematic title | EXTEND | `documentary.tsx` CinematicTitle | E2ACinematic titles |
| - | Minimal white subtitles | EXISTS | not rebuilt | `template/src/t3d/screen3d.tsx` PremiumSubtitles look `white` |
| - | Signature outro | EXISTS | not rebuilt | `tools/e2a_signature_outro/` (branch msl1w1) |
| - | Decision phase / shot clock / series badge | EXISTS | not rebuilt | `e2aPosition.tsx` (branch e0967w) |

Totals: 27 effects built as 26 components (Art + Deadliest share SeriesOpener presets): 12 NEW, 15 EXTEND; 3 EXISTS reused, not rebuilt.

## Session 2 (2026-12-21): MG2 library
29 more components + 2 improvements of this library live in `template/src/lab/mg2/` (inventory, usage blocks and limits:
`../mg2/MG2_INVENTORY.md`). Changes made HERE: `FreezeWrap` gained opt-in `push` / `flash` / `desaturate` (defaults unchanged);
`TwoReadsIntro` gained opt-in `mode:'sequential'` (owner rule: no split-screen gameplay -> pass it for gameplay) and `contentFade`. The default stays
`mode:'split'` (wave 1 had switched it to sequential; qcfix restored it: the session-1 gallery item is pixel-identical again, md5-checked).
