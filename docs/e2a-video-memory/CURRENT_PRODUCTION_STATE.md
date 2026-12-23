# CURRENT PRODUCTION STATE

**As of 2026-11-29 15:45 UTC (loudness + Zone trial update)** — previous snapshot 15:25 UTC (16:25 Madrid / 02:25 Sydney 30 Nov).** Evidence: Metricool `getScheduledPosts`
(brand 7681319, 26 Nov 00:00 → 3 Dec 23:59 Sydney) and `list_triggers`, both read at ~15:20 UTC; project memory.
Update this file at the end of every task (date + evidence). Describe reality only.

## 1. Scheduled, not yet published (Metricool status PENDING)
| Post | Video | Time (Sydney / Madrid) | Media commit |
|---|---|---|---|
| 446478671 IG REEL + TikTok | Hidden Layup V4 master | 30 Nov 05:49 / 29 Nov 19:49 | qy77tc 2626432 `media/manual/hidden-layup-v4-2026-11-29.mp4` |
| 446480103 IG TRIAL_REEL | Hidden Layup V4 trial variant | 30 Nov 09:49 / 29 Nov 23:49 | same commit, `-trial.mp4` |
| 446315010 IG TRIAL_REEL | 2-3 Zone Breaker V6 trial (hook C caption) | 30 Nov 06:40 / 29 Nov 20:40 | 5436df |
| 463201250 TikTok (public) | E2A Stories EP01 "One Pair of Shoes" (Giannis) FULL V002 — owner test publication, owner order 11 Dec 00:13 Madrid | 11 Dec 13:15 / 11 Dec 03:15 | branch `claude/e2a-stories-ep01-giannis-v002` 74b1309 `media/manual/e2a-stories-giannis-ep01-v002-20261211.mp4` (sha256 5b38d09e…, Metricool copy verified) |
| 463201398 IG TRIAL_REEL | same, modified trial variant (3 % zoom, grade/sharpen, voice EQ; SSIM 0.85; −14.1 LUFS) | 11 Dec 13:15 / 11 Dec 03:15 | same commit, `-trial.mp4` (sha256 d85a09f9…, verified) |
| 468472578 TikTok (public) | E2A Stories EP02 Kobe Bryant FULL V02 (with music) — owner order 14 Dec 22:18 Madrid | 15 Dec 08:50 Sydney / 14 Dec 22:50 Madrid | branch `claude/e2a-stories-ep02-kobe-full-v02` 0d74660 `media/manual/e2a-stories-kobe-ep02-full-v02-20261215.mp4` (sha256 7fce054e…, Metricool copy verified) |
| 468472916 IG TRIAL_REEL | same file, NOT modified (owner order 14 Dec 22:20 Madrid: "que el reel de prueba sea igual, no modifiques nada") | 15 Dec 08:50 Sydney / 14 Dec 22:50 Madrid | same commit and file (Metricool copy verified) |
Verified 14 Dec 22:56 Madrid: both PUBLISHED — TikTok https://www.tiktok.com/@e2a.basketball/video/7719280456834764053 · IG trial https://www.instagram.com/reel/Dg8dYV7O0b1/
| 483302220 TikTok (public) | E2A Stories EP04 Caron Butler FULL V01 (with music) — owner order 23 Dec 23:27 Madrid | 24 Dec 10:00 Sydney / 24 Dec 00:00 Madrid | branch `claude/e2a-stories-ep04-caron-full-v01` 3658690 `media/manual/e2a-stories-caron-ep04-full-v01-20261224.mp4` (sha256 7c6d3006…, same edit as the chat delivery: audio bit-identical, video re-encoded for the 100 MB limit, SSIM 0.99; Metricool copy verified) |
| 483302601 IG TRIAL_REEL | same file, NOT modified (owner order: same video for TikTok and trial reel) | 24 Dec 10:00 Sydney / 24 Dec 00:00 Madrid | same commit and file (Metricool copy verified) |
Verified 24 Dec 00:10 Madrid: both PUBLISHED — TikTok https://www.tiktok.com/@e2a.basketball/video/7722639561951563016 · IG trial https://www.instagram.com/reel/DhTxR8whjGu/
Note: E2A Stories is a separate production line (its own project folder, not this repo's pipeline); music rights for public use were still pending at scheduling time.
After these times: re-read Metricool and record PUBLISHED + URLs (do not assume).

## 2. Published, verified today (status PUBLISHED with public URL)
2-3 Zone Breaker V6 main 446314903 (IG+TT, 29 Nov) · Shuffle Cut V2 445833598 + trial 445833704 · IQ02 V2 445262207 +
trial 445262342 · IQ01 V3 444896800 + trial B 444912293 · 4 Rules P2 444029594 + trial 444029766 · Zero Cut V2
443502694, aggressive trial 443502880, TikTok 443502999 · 3-2 Zone Defense 442577250 (IG+TT main only; trial **NOT published**, see below) ·
Comedy EP001 V03 442493135 + trial 442493162 · NBA vs EuroLeague trial 441343480.
**3-2 Zone Defense trial reel: NOT published** [OWNER 2026-11-29]. It was left to the +2 h Trial Reels task, which was
inactive, so it never ran. Do not assume it exists and **do not publish it now**; only a new explicit owner order changes this.
No YouTube posts via Metricool in this window (YouTube line handled through the Drive library, see §4).

## 3. Delivered, awaiting the owner (NOT published)
| Item | Location | Waiting for |
|---|---|---|
| Inside Basketball collab Reel + Stories (real footage, Barcelona) | `/mnt/project-files/e2a-inside-basketball-production/`; code `liveaction/` on branch `claude/project-thread-vuu3q0` 445897d | player/presenter **consent**, confirm handle **@e2a_basketball** on end card, caption/hashtags; then trial variant |
| Comedy EP002 "The Ball Hog" V01 | `/mnt/project-files/E2A_SPORTS/YOUTUBE_COMEDY/03_EPISODES/EP002_THE_BALL_HOG/` | owner review; owner said don't publish, no EP003 yet |
| First Training Australia TYPO_FINAL | `/mnt/project-files/first-training-australia/` | player consent |
| Hidden Layup V2/V3 (superseded by V4) | `hidden-layup/`, `hidden-layup/v3/` | none (V4 is the one scheduled) |
| Zero Cut V1, IQ01 V1/V2, IQ02 V1, Shuffle V1, Zone 3-2 trial file | respective folders | none (later versions used) |
| Pistol (21), Pistol Fake Handoff, Flex, Double Drag v1, Floppy, Iverson, Slip vs Hedge (parked) | `tactical-studio/<slug>/` | owner choice to publish (never asked) |
| Football FB-SETPIECE-001 V09, third-man run V02 | `/mnt/project-files/football/productions/` | owner review; next set piece not started until approval |
| Film Room course v0.9 | artifact (see memory `[[e2a-film-room-course]]`) | owner + E2A tactical review |
| Realism V3.3 GO/NO-GO report | `realism-v3-3/` | owner decision on default switch (currently NO-GO for default) |

## 4. Blockers and external dependencies
- **YouTube library**: 78 video folders in Drive, MP4s only linked (2 physically copied); cloud connector limit ~3 MB
  upload. Owner decision pending: Remote Control copy from the owner's PC (recommended) / links only / low-quality copies.
- **Consents**: Inside Basketball and First Training Australia players (faces visible).
- **Licences**: league logos (NBA/EuroLeague, used in a published reel by owner choice) unconfirmed; MakeHuman CC0 player
  key not in `config/asset_licences.json`.
- **MPFB / Blender**: ZIPs never received; no Blender binary (bpy via pip only).
- **ElevenLabs balance**: usage tool often needs re-auth; balance unverifiable.
- **Unmerged code**: all work since 13 Nov lives on branches (superset `claude/project-thread-qy77tc`). No consolidation
  PR yet; open PRs #12–#17 unmerged.
- **Metricool YouTube**: earlier 401/ERROR and thumbnail errors; 8 library videos "NEEDS VERIFICATION".

## 5. Automations
All video tasks DISABLED (Tactical Studio ×4, Tactical Check, Trial Reels ×2, Video References). Only "E2A weekly
Instagram run" (Mon 07:43 Madrid, report/drafts) is enabled; next run 30 Nov 06:43 UTC. Tactical Studio delegation
expired 21 Nov. Trial reels are now created by hand per owner order.

## 6. Known open technical issues
V3.3 P1 motion jerks (head/pelvis at start, fast wrist), one-frame skeleton flags, small players in 9:16 wide shots,
no real cloth, ball briefly hidden in long orbits, `legLoad` leg must be data-driven, branch docs/config still saying −16 LUFS
(superseded by the official −14; fix in consolidation PR), visual standard not applied to any automated pipeline.

## 7. Exact next steps
1. After 30 Nov 09:49 Sydney: verify Hidden Layup V4 main/trial and Zone V6 trial in Metricool; update §1–§2 and memory.
2. Owner answers: Inside Basketball consent + handle → then caption, trial variant, scheduling (only on order).
3. Owner decision on the YouTube library MP4 copy route.
4. Ask the owner whether to open a consolidation PR (`qy77tc` + side branches → main) so future work starts from main.
5. Next new reel: start from `qy77tc` (or `5436df` for scheme 2-3m), follow `CLAUDE.md` §5, Nathaniel narrator.
6. Loudness decided (owner 29 Nov): −14 LUFS ±1 LU, TP ≤ −1 dBTP, dynamics preserved; legacy −16 videos not re-rendered.
