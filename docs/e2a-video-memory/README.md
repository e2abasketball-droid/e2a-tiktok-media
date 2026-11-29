# E2A video memory — index

Persistent, structured memory of the E2A video production system, written 2026-11-29 so that new sessions can resume
without the old conversation history. Three layers:

1. **Bootstrap** — repo root `CLAUDE.md` (loaded automatically, < 150 lines).
2. **Knowledge base** — the numbered files below. Load on demand, one topic at a time.
3. **Live state** — `CURRENT_PRODUCTION_STATE.md` (reality only, with evidence). Update it at the end of every task.

| File | Content |
|---|---|
| `CURRENT_PRODUCTION_STATE.md` | What is in progress, delivered, scheduled, published (verified), blocked; next steps |
| `01-creative-identity.md` | Brand, logo, palette, typography, tone, claims, audience |
| `02-editing-retention.md` | Frameworks, hooks (PCD), open loops, freezes, slow-mo, rewinds, loops, CTA — when they help/hurt |
| `03-architecture-3d.md` | Engine map: files, data model, interfaces, commands, branches, limits |
| `04-character-animation.md` | Athlete rig, Realism V2→V3.3, Motion V4, choreo, catches, Blender/MPFB/mocap status |
| `05-tactical-graphics.md` | Overlay catalogue (gold/red paths, markers, coverage, walls, cues, telestration), rules |
| `06-cameras.md` | Camera model, proven framings, fit tools, camera QC, lessons |
| `07-music-audio.md` | Music engines and library, genre experiments, mix targets, SFX policy, audio QC |
| `08-narration-elevenlabs.md` | Nathaniel standard, history (Deuce/Liam), workflow, word timing, credit rules |
| `09-production-automation.md` | End-to-end pipeline, QC gates, delivery, Metricool, trial reels, scheduled tasks |
| `10-course-reuse.md` | Film Room course, Course3D, master assets, play metadata |
| `11-video-index.md` | Every important production: branch/commit, files, versions, lessons, verified status |
| `12-lessons-rejected.md` | Proven fixes, rejected approaches and why, recurring traps |
| `13-context-optimization.md` | How to keep future sessions small and safe |
| `AUDIT.md` | Phase-1 audit, source coverage, conflicts, gaps, 20-question self-audit, recovery checkpoint |

## Sources used (and their weight)
- **Project memory** (`/tmp/claude/memory/team/silo/e2a-*.md`, 79 notes, shared by all threads of the claude.ai project).
  Written by each thread at the moment of the work: the richest record of decisions, ids and lessons.
- **Repository docs/code** on `origin/claude/project-thread-qy77tc` (and other branches named per fact).
- **Live checks on 2026-11-29 ~15:20 UTC**: `list_triggers` (scheduled tasks) and Metricool `getScheduledPosts`
  (26 Nov → 3 Dec, Sydney).
- The original long conversations of earlier threads were **not** readable from this session; everything here comes
  from the durable records above. See `AUDIT.md` → gaps.

## Rules for maintaining this memory
- One fact in one place; link instead of copying. Update the file that owns the topic, then `CURRENT_PRODUCTION_STATE.md`.
- Always tag status: `[CODE]` `[OUTPUT]` `[OWNER]` `[PROPOSAL]` `[ASSUME]` `[HISTORIC]`.
- Never write "published" without Metricool/URL evidence. Never write secrets, emails or personal data (public repo).
- Times: store UTC or with explicit zone; the owner works in Madrid time, the brand schedules in Sydney time.
