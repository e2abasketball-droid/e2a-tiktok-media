# AUDIT — memory preservation checkpoint (2026-11-29)

## 1. Phase-1 audit: where knowledge lived before this checkpoint
| Source | Durable? | Coverage | Problem |
|---|---|---|---|
| Project memory (79 notes, ~237 KB) | yes (shared store) | Per video/topic: decisions, ids, commits, lessons, owner rules | Fragmented, chronological, many superseded lines (Deuce, −14 vs −16 LUFS, +2h task), no index by topic, not in the repo |
| `template/TACTICAL3D.md` (265 l., Spanish) | yes, branch only | Engine features changelog 12–21 Nov | Stops at Realism V2; not on main |
| `produccion/tactical/FORMATO-CHICAGO.md`, `PROCEDIMIENTO.md`, `PROMPT-DIARIO.md` | yes, branch | Format, daily pipeline | Still names Deuce (its −14 LUFS matches the official standard) |
| `produccion/E2A_NARRATION_STANDARD.md`, `horns-roll-pop-minimal/E2A_BASKETBALL_VISUAL_STANDARD_V1.md`, `arrow131-v2/*STANDARD.md` | yes, branch | Narrator, look, floor graphics/voice dynamics | Scattered per production folder |
| Per-episode docs (`tactical/episodes/<id>/docs`, `ENTREGA.md` in project folders) | yes | Exact build steps and QC per video | Need an index → `11-video-index.md` |
| Knowledge Hub (`docs/content-intelligence` on branch 5436df; `docs/sistemas/produccion-video.md` on main) | yes | Performance insights; older system docs | Not linked from the media repo |
| Root `CLAUDE.md` in media repo | **did not exist** | — | New sessions had no bootstrap |
| Earlier thread conversations | not accessible here | — | Only their memory notes and files survive |

## 2. Created in this checkpoint (branch `claude/project-thread-mgqokk`, docs only)
`CLAUDE.md` (root) and `docs/e2a-video-memory/{README, CURRENT_PRODUCTION_STATE, AUDIT, 01…13}.md`. Nothing else in the
repo was modified. Project memory: new note `e2a-video-memory-system` + index line.

## 3. Conflicts found and how they are recorded
| Conflict | Resolution in docs |
|---|---|
| Narrator Deuce (format docs, older notes) vs Nathaniel (27 Nov) | Nathaniel is the rule (explicit owner supersession); Deuce = historic |
| Mix −14 LUFS (format, visual standard, studio config) vs −16 (narration standard, latest videos) | **Resolved by owner 29 Nov 15:32 UTC: −14 LUFS ±1 LU, TP ≤ −1 dBTP**, dynamics preserved, −16 legacy videos not re-rendered; branch files saying −16 fixed at consolidation |
| "Every Reel → trial +2 h automatically" (task) vs task disabled 18 Nov and trials made by hand at owner-chosen offsets | Rule = every Reel gets a modified trial; mechanism = manual per order |
| Visual standard says HORNS look is default vs code default `athleteRenderer: legacy` | Standard applies per episode (preset keys); code default unchanged by design |
| Chicago format 32–36 s vs later briefs 28–53 s and data (30–40 s best) | Format kept; length per brief, aim 28–40 s |
| Max 2 overlays (visual std) vs max 3 (Blind Pig brief) | 2 by default; 3 only if a brief says so |
| `config/tactical_studio.json` "PILOT direct_delegated" vs expired delegation and disabled tasks | Stale config text; not an authorisation |
| Memory says 3-2 Zone trial "left to the +2h task" but the task was disabled | Owner confirmed 29 Nov: trial NOT published (automation inactive); do not publish |

## 3b. Update 2026-11-29 15:45 UTC (owner message 15:32 UTC)
- Loudness unified to −14 LUFS ±1 LU / TP ≤ −1 dBTP in CLAUDE.md, `07`, `08`, state; dynamics rule added; −16 legacy videos not re-rendered.
- 3-2 Zone Defense trial recorded as NOT published (automation inactive), do not publish (state §2, `11`).
- Branch overlap re-checked: this branch adds 17 new files only; no other remote branch has a root `CLAUDE.md` or `docs/`.

## 4. Gaps (could not verify or recover)
- Original long conversations (exact wording of many briefs/feedback) — only summaries in memory and saved brief files.
- Publication of posts **before 26 Nov** not re-verified live today (statuses are from memory: MEM-PUB / MEM-SCHED).
- YouTube publication cannot be checked from the cloud; Metricool YT data empty.
- ElevenLabs remaining balance unknown.
- Whether `tools/make_cover.py` (9ybhcw) and `template/scripts/make-cover.py` (lineage) are identical — not compared.
- Football voice going forward (Deuce used before the Nathaniel rule) — ask the owner.
- Exact numeric similarity default of Nathaniel voice settings (connector doesn't expose it).
- (Resolved 15:30 UTC) Open PRs verified via GitHub API: #1–#3, #7–#9, #12–#17 open; none of the post-13-Nov production branches has a PR.

## 5. Self-audit: can a fresh session answer the 20 questions?
| # | Question | Answer location | OK? |
|---|---|---|---|
| 1 | Video production objective | `01` §Who / Positioning | yes |
| 2 | Tools and code components | `03` §2–5, CLAUDE.md §1–2 | yes |
| 3 | Editing principles | `02` | yes |
| 4 | Mandatory visual/audio rules | CLAUDE.md §3, `01`, `07` | yes (−14 single standard) |
| 5 | How players and ball are represented | `03` §3, `04` §1 | yes |
| 6 | How to create a new animation | `04` §2 | yes |
| 7 | How realism is evaluated | `04` §3 | yes |
| 8 | Camera/graphics synchronisation | `05` §3, `06`, `03` anchors | yes |
| 9 | Narration generation & sync (now Nathaniel; Deuce historic) | `08` | yes |
| 10 | Music experiments | `07` §2 | yes |
| 11 | Prohibited SFX | `07` top, CLAUDE.md §3.2 | yes |
| 12 | QC checks | CLAUDE.md §5, `09` §1, `05` §4, `04` §3 | yes |
| 13 | Reusable work in previous videos | `11`, `03` §1 | yes |
| 14 | What's in progress | `CURRENT_PRODUCTION_STATE.md` | yes |
| 15 | What's actually published | state §1–2, `11` status keys | yes (pre-26 Nov = memory evidence) |
| 16 | Permissions for publishing / paid tools | CLAUDE.md §4, `08` §4, `09` §2 | yes |
| 17 | Unresolved technical limits | `04` §5, `03` §8, state §6 | yes |
| 18 | Which doc for which task | CLAUDE.md §7, `README.md` | yes |
| 19 | Link to educational assets | `10` | yes |
| 20 | What the next session does first | state §7 | yes |

## 6. Recovery checkpoint
- Files exist and were re-read after writing (see commit on `claude/project-thread-mgqokk`).
- Safety: `git diff --stat origin/main` shows only `CLAUDE.md` and `docs/e2a-video-memory/*` added. No production code,
  config, scheduled task, Metricool post, Sheet or Drive file was changed; no credits spent; nothing installed.
- How to resume: open a new thread/session → it reads `CLAUDE.md` → `docs/e2a-video-memory/CURRENT_PRODUCTION_STATE.md`
  → the topic doc → `git fetch origin claude/project-thread-qy77tc` (or the video's branch). Project memory notes stay
  the per-video source of truth for ids and decisions.
- Note: this branch is based on `main`, so `CLAUDE.md` is only seen by sessions that check out this branch until it is
  merged (owner decision). Project memory points to it so threads can read it with `git show`.
