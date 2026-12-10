# 09 — Production workflow, QC, publishing and automation

## 1. Manual production pipeline (the one actually used since 15 Nov) [OUTPUT]
Each new video runs in its own project thread, on its own branch (from the newest lineage branch), and delivers to
`/mnt/project-files/tactical-studio/<slug>/` (or the line's folder). Steps:
1. **Brief intake**: copy the owner's brief/master prompt into the delivery folder (ENCARGO/MASTER-PROMPT). If a
   reference video is mentioned but not attached, say so and proceed with the doc.
2. **Repeat check**: search the YouTube library PLAYBOOK (concept + aliases) and `11-video-index.md`.
3. **Tactics first**: canonical play → spec → play JSON → validator PASS (+ `test-play`, `test-branches`, coverage
   validators) → silent preview / stills. Sources that can't be reached are written as "not live-verified".
4. **Script** (content type → framework → PCD → script.json) and **one voice take** (owner-approved credits) → Scribe.
5. **Edit generator** → props → `qc-tactical3d`, `qc-bounds` (0), `frame-fit` (0), fragments/stills at phone size.
6. **Render** muted, one job at a time, background-tracked; mux mix; if a few frames break, re-render with `--frames`
   and splice with ffmpeg trim+concat (never `overlay enable=` splices; never merge whole renders for floor graphics).
7. **Post-render QC**: `qc-video.py`, `qc-floor-flicker.py`, loudness/TP, 12-frame contact sheet, phone-size review.
8. **Package**: master MP4, trial variant (`scripts/trial-variant.sh`, SSIM ~0.6–0.8), cover (`make-cover.py` /
   `tools/make_cover.py` on `9ybhcw`, or a clean video frame + `videoCoverMilliseconds`), SRT, ENTREGA.md (script,
   timecodes, QC, credits, known flaws), sources. Commit code (not media) on the branch and push.
9. **Report** to the owner; wait. Nothing is scheduled without an explicit order.

## 2. Publishing (only on an explicit owner order in the thread) [OWNER]
1. Commit master + trial (+cover) under `media/manual/<slug>-<date>{,-trial,-cover}` on the video's branch; push.
2. URL = `https://raw.githubusercontent.com/e2abasketball-droid/e2a-tiktok-media/<commit>/media/manual/...`
   (pinned to the commit; check `ftyp`, it serves octet-stream). jsDelivr returns 403 (repo > 50 MB). Drive works only
   if the owner uploads and shares (connector ~3 MB upload limit).
3. Read the calendar first (`getScheduledPosts`, ±60 min collisions, existing trials). Then ONE `createScheduledPost` per
   post, never in parallel: main = IG REEL + TikTok (`tiktokData.title` required) [+ YT Short only if asked; YouTube via
   Metricool had 401/ERROR issues and thumbnail errors — separate YT post without cover]; trial = IG `TRIAL_REEL`,
   `shareTrialAutomatically:false`, modified file, usually same hashtag line, often a different hook line, at the time
   the owner asked (+2…+8 h). `isAiGenerated:false`.
4. Read back: Metricool's stored media sha/size must equal the file. Record ids in memory + `CURRENT_PRODUCTION_STATE.md`.
5. Later, verify publication (status PUBLISHED + public URL) before calling it published.
- Duplicate prevention: a TRIAL_REEL counts as existing if it uses the same media, or is within +12 h with the same last
  (hashtag) line. Never republish videos marked "do not republish" in memory.
- Metricool facts: brand 7681319, tz Australia/Sydney; plan Starter 5 (unlimited scheduling, fair use; the 20/month rule
  was removed 13 Nov); review/approval flow unavailable on this plan (403 team management); posts and drafts need media;
  `videoThumbnailUrl` field exists for covers; analytics timestamps are UTC; TikTok gives no watch metrics via Metricool;
  YouTube analytics via Metricool currently empty.

## 3. Scheduled tasks (verified live 2026-11-29 15:20 UTC with `list_triggers`)
| Task | id | State |
|---|---|---|
| E2A — TACTICAL STUDIO (Chicago v3, cover) | trig_01LU2Vh8MUQdMaNRUnCuAvF4 | DISABLED (pilot window 16–19 Nov over) |
| E2A — TACTICAL STUDIO (Chicago v2 / Chicago / original) | trig_01HWkDMY… / trig_01Dnc8RB… / trig_01Rt34C8… | DISABLED [HISTORIC] |
| E2A — TACTICAL CHECK (read-only) | trig_011qiiXdbhBt4GGxiRntZ1JX | DISABLED |
| E2A — TRIAL REELS +2h (modified video) | trig_01T76WNGDwfgTb5jpgQoVtJf | DISABLED since 18 Nov (trials are now made by hand per order) |
| E2A — TRIAL REELS +2h (original) | trig_01HBvXcx6VhGW8BageAZeNcx | DISABLED [HISTORIC] |
| E2A — VIDEO REFERENCES (shadow) | trig_011TkpXz1qjJESeGNNYUcunD | DISABLED |
| E2A weekly Instagram run | trig_01YNhVxk3sQ7VVW3gfAGmNjw | ENABLED, Mondays 07:43 Madrid, report + drafts only, never publishes |
| E2A - SOCIAL MEDIA (2D daily) | trig_01TBxoqjUXYAmwzVaSgnBgbx | not listed in this project; disabled since 10 Nov per memory [HISTORIC] |
Delegation `config/delegation.tactical-studio.json` on main: status "granted", valid 14→21 Nov 2026 (+11:00) → **expired**.
`config/tactical_studio.json` still says "PILOT direct_delegated" — stale text, not an active authorisation.

## 4. Automation designs (configured vs proposed)
- **Tactical Studio V3** (configured, tested in a real pilot 14–19 Nov, now off): planner → gates per state →
  hash-chained ledger on `studio-state` (lease via `tools/studio_sync.py`) → `tactical_publisher.py` (only path to
  `createScheduledPost`; delegation sha pinned in the task; write-ahead intent → one call → record → reconcile → confirm).
  Two videos/day 10:00 + 13:00 Sydney, IG+TikTok+YT. Lessons in memory `[[e2a-tactical-studio-run-lessons]]`.
- **V4 (4 videos/day)**: SHADOW ONLY, PR #12 not merged, never authorised. Trial-compatible grid 08:30/12:00/15:30/19:00
  proposed; ~2,700 cr/day. Do not confuse with an active schedule. [PROPOSAL]
- **Video references library** (skill `e2a-video-editing-intelligence`, Drive "E2A — VIDEO REFERENCES"): shadow, cards
  all "propuesta", task disabled. [PROPOSAL]
- Re-activation of any task needs a new owner authorisation (scope + dates), and visual-standard/narrator changes
  would have to be ported to the pinned commit first.

## 5. Analytics
Weekly IG report (Monday task). Content intelligence (hub branch `claude/project-thread-5436df`,
`docs/content-intelligence/`: catalogue, insights with confidence, hooks, experiments EXP-001, pre-production checklist,
dated snapshots; never overwrite a snapshot). YouTube library (Drive, 78 folders, control sheet, PLAYBOOK doc): MP4
copy blocked by connector limits — owner decision pending (Remote Control copy recommended).

## 6. Safety summary
Shadow vs active: anything not in §3 as ENABLED is not running. Configured ≠ tested ≠ approved ≠ active. A request in
an old thread ≠ publication. Never touch Sheets/CRM/Control Center from video work. Football/comedy isolation:
`football/qa/check_isolation.py`.
