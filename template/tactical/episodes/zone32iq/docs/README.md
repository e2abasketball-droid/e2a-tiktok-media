# E2A Basketball IQ V5.0: How to beat a 3-2 zone

**ATTACK THE MIDDLE. PUNISH THE ROTATION.**

**Status:** delivered for owner review. **NOT published and NOT scheduled.** Publishing needs an explicit owner order; if ordered, use the master plus a modified trial variant that reuses the same voice take.

## Docs
| File | Content |
|---|---|
| `REFERENCE_23_ZONE_ANALYSIS.md` | Measured analysis of the successful V6 2-3 reel |
| `LESSONS_LEARNED_131.md` | 14 observable problems of the 1-3-1 V1 and the rules derived from them |
| `01-script-and-hooks.md` | Script, the 5 hooks evaluated, aggressive alternative script, narrator config |
| `02-tactical-play.md` | Play description, event timeline, measured advantage, truth windows, defence configuration |
| `03-tactical-research.md` | Sources consulted (2 loaded, 2 blocked) |
| `04-shots-cameras-graphics.md` | Shot list, cameras A-H, graphics, framing |
| `05-biomechanics-report.md` | Motion flags (player / time / issue / severity / fix) |
| `06-qa-report.md` | Gates A-E, 20-category scorecard, silent and mobile tests, editorial pass |
| `07-reusable-system.md` | Modules to reuse and engine lessons |

## Delivery folder map (`/mnt/project-files/tactical-studio/E2A_BEAT_32_ZONE/`)
| Folder | Content |
|---|---|
| 00_REFERENCE | 2-3 analysis, 1-3-1 lessons |
| 01_RESEARCH | tactical research |
| 02_SCRIPT | script.json, script and hooks doc |
| 03_VOICE | raw take (mp3), word timings, voice edit report |
| 04_PLAY_SPEC | play JSON (E2A_ZONE_32_HIGH_POST_CUT.json), tactical play doc |
| 05_VALIDATION | validator JSON/MD |
| 06_BIOMECHANICS | motion validation + biomechanics report |
| 07_CAMERAS | shot list doc, fit files |
| 08_GRAPHICS | Remotion props (all graphics are defined there) |
| 09_AUDIO | music/audio reports (the mixes are inside the MP4s) |
| 10_DIAGNOSTICS | the 5 diagnostic MP4s with the exact brief names |
| 11_RENDERS | `e2a-beat-32-zone-v5-master.mp4`, `e2a-beat-32-zone-v5-short.mp4` |
| 12_SUBTITLES | SRT for master and short |
| 13_COVER | cover JPG |
| 14_QA | QA report, QC JSON, contact sheets |
| 15_REPORT | final report |
| 16_REUSABLE_SYSTEM | reusable modules doc |

## Source code (media repo, branch `claude/project-thread-5436df`)
- `template/tactical/specs/_gen-zone32iq.py`: the play
- `tools/zone32iq_validate.py`: the validator
- `template/tactical/episodes/_gen-zone32iq.py`: the edit
- `template/tactical/episodes/zone32iq/`: voice, diagnostics, render scripts, docs, validation

## No Blender source
The brief mentions Blender files. **This production has no Blender source.** The E2A engine is Remotion with Tactical3DV2 (three.js): players, court, cameras and graphics are generated from JSON props. The props and the play JSON are the full, re-renderable source.

## Licences
- **Voice:** ElevenLabs (Nathaniel), under the E2A licence.
- **Music:** E2A cine-09, licensed. It is the same track as the V6 2-3 reel.
- **Assets:** no third-party animation assets and no bounce SFX.
