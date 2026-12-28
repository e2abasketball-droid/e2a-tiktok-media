# 12 — Proven fixes, rejected approaches, recurring traps

## 1. Rejected / superseded approaches (and why)
| Approach | Why it was dropped | Replaced by |
|---|---|---|
| 2.5D billboard engine for premium tactics | Not real 3D; limited cameras/realism | Tactical3D(V2) (12 Nov) |
| Photo/stat "history & curiosity" daily reels (2D Pro) | Reach stalled at ~150–300; old short-caption reels stopped after 11 Nov | 3D tactical reels |
| Fixed music loop `music_v3.mp3` (same 45 s, near-silent first 16 s) | Repetitive, weak | Cinematic library / per-video beds |
| Procedural music judged only by measurements | Owner didn't like it by ear | Cinematic library (test C) and genre-specific generators |
| Music only 4–9 dB under voice | Narration masked | Audio mix v7 (~21 dB under; briefs 12–16 dB) |
| ~40 SFX per Reel, shake everywhere (v4/v5) | Noisy | Sound budget ~4 SFX, shake only hook/climax → now voice+music only |
| Ball-bounce SFX, `autoSfx` bounces | Owner rule 18 Nov | No bounce anywhere |
| Loud whoosh/impact/whip | Owner preference (RAM V2) | Light contact sounds or none |
| Inserted digital silence in the 2.5D era / room-tone loop padding | Audible gaps; `np.resize` loop clicks every 0.217 s | `gapFill silence` between lines + 0.15 s fade at take end |
| Loudnorm over the whole mix | Pumps around SFX cuts | One fixed master gain + limiter |
| Deuce narrator | Owner chose Nathaniel V3 as permanent (27 Nov) | Narration Standard v1 |
| Supervised publishing via `createScheduledPostForReview` | Metricool 403 (plan lacks team management) | owner_manual → delegated pilot → now manual per order |
| Automatic +2 h identical trial copy | Owner: Instagram must not see the same file | Modified variant; now made by hand per order |
| jsDelivr / Drive for media URLs | jsDelivr 403 (repo > 50 MB); Drive upload ≤ 3 MB from cloud | raw.githubusercontent pinned to commit |
| Realism V3 / V3.1 / V3.2 as the new look | Owner: gains too small / not enough | V3.3 compiler + v33 look via visual standard |
| L2 cloth bake | 41 % stretch | LOD-B shader cloth |
| Many close via points around screens | Players looked seated (stretched legs) | 1–2 via points per curve, minimum-jerk runs |
| `zoneGrid` hand-drawn zone areas | Not tied to real positions | Dynamic Defensive Coverage |
| Merging several renders for floor graphics | Flicker | One clean render; splice only identical-shot cuts |
| Gratuitous orbits, zooms that cut players | Spectacle without explanation | One tactical camera per idea, frame-fit 0 |
| Same hook/structure for every video | Formula fatigue | Content type → framework + PCD |
| Old white E2A logo | Rebrand 19 Nov | 2026 Sports Academy logo |
| Film Room v0.8 rich UI | "poco intuitiva y demasiado complicada" | v0.9 minimal |

## 2. Proven fixes worth reusing
- Camera through the backboard (Stagger V2 band) → pitch 60 + qc-tactical3d basket/glass check.
- Titles clipped in top band (16 Nov slots lost) → title y ≥ 252, `qc-bounds` before final render.
- Ball through the torso on catches → `catchV2` (+ `catchV2: 2` over-shoulder).
- Ball jump 0.45 m on pass frame → `stateOf` cache with 6 decimals.
- Foot slide 125–167 mm/frame → global planted-ankle fix (18 Nov); V3.3 compiler 55.7 → 1.4 cm.
- Jagged jersey edges → `build_player.py --cloth-cut iso` (default).
- Tiled/black/white frames → concurrency 1 for full court / V4; never parallel Remotion jobs; detect & re-render frames.
- Floor flicker → activeKeys/stable, fin/fout 0, one shot per frozen frame (`qc-floor-flicker.py`).
- Low-energy voice → voice-dynamics `--preserve` curve; real expressiveness needs a new tagged take (owner OK).
- Wrong defender leg highlighted → read the loaded leg from pose data.

## 3. Recurring traps (check every time)
- **Anchors** match the first occurrence; punctuation stripped ("it?" = "It", "Three." hit "Three times", "game." hit
  "game starts"). Use unique multi-word anchors; `#2` cannot take an offset.
- Assets added after `remotion bundle` must be copied into `bundle/public` or the render 404s.
- `remotion still` per frame re-bundles and can hang → bundle once.
- First-load timeout → `--timeout=240000`. Concurrency must be ≤ cores (4).
- A detached `&` render died when the session idled → use tracked background commands.
- `pgrep -f "remotion render"` inside `bash -c` matches itself → wait on the output file.
- Audio-only Remotion render still renders frames → remix with ffmpeg.
- ffmpeg `overlay enable=` splice failed silently → trim + concat.
- Shared folder rewrites WAV headers (LIST chunk) and adds C2PA/uuid boxes → compare PCM/frame hashes; `export.json`
  hashes on the mount can be stale.
- Scribe started before TTS finished is charged; Scribe may transcribe tone tags.
- Pins over another body fail QC → use a top title; stacked players make pins collide.
- Stamp at y 330 overlaps 2-line titles; subtitles at y 1290 covered feet; 2-line bursts below 1360 break the bottom.
- `t0 − 0.5 < t1` merges catch and shot load → keep `t0 ≥ t1 + 0.6`.
- Shooter's inner foot on the line (6.593 m) → check soles vs |x| > 6.60 corner / d > 6.75 arc.
- Repo is public: the auto-mode classifier sometimes blocks pushing media; never push footage/frames.
- Network: Wikimedia rate-limits, coaching/rules sites DNS-blocked, drive.google.com blocked in some envs, YouTube can't be
  checked from the cloud.

## 2026-12-21 Zone Overload V001 (Continuous Learning)
- [OUTPUT] Rim camera from behind the finisher (yaw -150) stacked the pinned X5 visually on the open cutter: the WIDE OPEN payoff read as contested. Check payoff shots side-on (yaw -90 fixed it).
- [CODE] Word anchors: `wt('screen')` hit the earlier "step-up screen"; use the occurrence (`wt(w, n)`) or a time window. The plates generator's speed/continuity asserts caught it.
- [OUTPUT] E2A library tracks end naturally ~43.2 s (cine-10): choose the music offset so the track reaches the program end (audio gate G11 caught a silence at the end).
- [OUTPUT] An ellipsis written as a dash in an eleven_v4 continuous take produced a 0.18 s digital silence (narration validator DIGITAL_SILENCE). Prefer a comma.
- [OUTPUT] 10 m-wide plays in portrait are width-bound: players small, empty floor at the bottom. Plan partial shots or a side camera for paint beats.
- Regression: `tools/zo_validate.py` (52 checks: step-up set before use, help step, pins before cut, pass lane, open block, pull-up inside the arc).
