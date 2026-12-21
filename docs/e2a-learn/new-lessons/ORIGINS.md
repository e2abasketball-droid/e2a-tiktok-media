# E2A Learn V005 — new lessons: origins of every reused piece

Branch `v005/lessons` (worktree `/home/user/wt/lessons`). Nothing here is third-party footage; all animation is generated
by the E2A Tactical3D engine from canonical play files written in this branch.

| Piece | Origin | Notes |
|---|---|---|
| Play helpers `template/learn/episodes/E2AL-N01/_kit.py` | E2AL-015 V3 `plays.py`, branch `claude/project-thread-co3t5b`, commit `9980509a` | copied helpers (Registry, place, deny/straight/sag, triple, cut_finish), extended |
| Off-ball play kit `learn/lib/offball.py` (OBPlay) | already in this lineage (unchanged) | used, not modified |
| N01 plays `E2AL-N01/plays.py` → `tactical/plays/learn-n01-*.json` | new (this branch) | front cut, back cut, cut through, 3 mistakes, game |
| N02 plays `E2AL-N02/plays.py` → `tactical/plays/learn-n02-*.json` | new; `corner`, `rise`, `midcut`, `lane` adapt E2AL-015 V3 penetration plays (co3t5b `9980509a`) | finish, extra/hold, blbad, game are new |
| Edit generators `E2AL-N01/_gen.py`, `E2AL-N02/_gen.py` | head/camera/overlay helpers from E2AL-015 V3 `_gen-e2al015.py` (co3t5b `9980509a`) | bodies new |
| N01 script `E2AL-N01/script.json` | own script (written before the academy spec existed) | follows the 10-part educational standard |
| N02 script `E2AL-N02/script.json` | academy spec `docs/e2a-learn/academy/lessons/N02.md`, branch `v005/academy`, commit `6184f14b` | adapted: "weak-side defender", "attacks the baseline", a "right way" line after each mistake, game split into game speed + replay, explicit check answer |
| Voice tools `learn/tools/nlesson_voice.py`, `nlesson_audio.sh`, `nlesson_render.sh`, `nlesson_v33legs.py` | modelled on E2AL-015 `_voice.py`, `_audio.sh`, `_render.sh`, `_v3legs.py` (co3t5b `9980509a`) | generalised (per-episode `voice-cfg.json`) |
| Standard outro (`v005-lessons/e2a-learn-outro-ref.wav`, untracked) + `outro_standard.py` words | branch `claude/project-thread-vzmecj` (E2AL-001 standard outro) | sha256 `06ba7998…191c`; never regenerated |
| Music | existing E2A generator `../music/e2a_music.py` (track `hiphop_a`, `--no-sfx --soft-edges`) | no ball-bounce / sneaker sounds |
| Voice | ElevenLabs Nathaniel `9rR45HW0vcBmpCbkc4m9`, `eleven_v4`, one continuous take per lesson | owner-approved pilot budget ~10,000 cr |

## Credits ledger (ElevenLabs, 21 Dec 2026)
| Item | Estimate | Charged (tool) |
|---|---|---|
| N01 TTS (one take, 459 words) | 1,209.5 | 1,210 |
| N01 Scribe (from TTS node, same flow) | 0 | 0 |
| N02 TTS (one take, 607 words) | 1,684.5 | 1,685 |
| N02 Scribe (from TTS node, same flow) | 0 | 0 |
| **Total** | | **2,895 of 10,000 approved** |

Account counter read before/after N01 moved by 1,784 (312,862 → 314,646) vs the tool's 1,210; the difference was not
explained by the tools (possibly other sessions spending at the same time). No retries, no regenerations.

## Not verified
- STT of the rendered master's last 10 s: the Scribe connector needs a file on the flow; without a public URL (no push) the
  master cannot be uploaded. Instead: Scribe of the full raw take (real STT, script integrity PASS) + a byte/sample check
  that the master's voice tail equals the take tail + the standard outro. See each `ENTREGA_V1.md`.
- Tactical content: REVIEW_REQUIRED (coach). Automated validators ≠ coach approval.
