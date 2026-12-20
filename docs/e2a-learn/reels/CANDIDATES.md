# E2A Learn reels — rendered candidates (V004, 2026-12-20)

Status of all three: **CANDIDATE · not owner-approved · REVIEW_REQUIRED (coach) · NOT published, NOT scheduled.**
Deliverables (not in this public repo): `/mnt/project-files/E2A_LEARN/V004/REELS/<slug>/` = master 9:16, TRIAL variant
(`trial-variant.sh`, same voice take, SSIM ~0.61-0.63), SRT, cover (frame 0.2 s), 540p preview, first 3 s, contact sheet, QC.md +
qc.json, audio (raw take, Scribe words, processed voice, -14 mix), script/plan/words.

| Slug | Source (master) | Hook | Length | Voice take | Music bed | Master loudness | Auto QC |
|---|---|---|---|---|---|---|---|
| `help-timing` | E2AL-009 ch. 4 Help and Recover, shots 04-beat/stunt/commit/early/late | Help too early or too late? Both lose. | 33.15 s | Nathaniel eleven_v4, 1 take, 30.5 s, 267 cr | `cine_a` (e2a_music.py, owned, --no-sfx) | -14.1 LUFS / TP -2.0 / LRA 1.9 | PASS (all rows) |
| `drop-gives-up` | E2AL-004 ch. 2 Drop Coverage, shots 02-drop/2v2/wins/pullup/pop/depth | Drop protects the rim. So what does it give up? | 32.07 s | 1 take, 29.4 s, 267 cr | `drive_a` | -14.1 / -1.9 / 2.1 | integrity `words` FAIL (see notes), rest PASS |
| `zone-corner-closeout` | E2AL-012 ch. 4 Defending the Corners, shots 04-hard/rot/ctrl/wild/late/trade | The corner is the hardest job in a zone. | 35.75 s | 1 take, 33.0 s, 281 cr | `susp_a` | -14.0 / -2.1 / 2.2 | PASS (all rows) |

Real STT: each raw take was attached to its flow by URL and transcribed with Scribe (168 / 161 / 182 cr). Transcribing straight
from the TTS node (0 cr) returned the TTS alignment itself (identical timings, including the unspoken `[tag]` words), so it
was NOT used as proof. Captions/SRT are built from the real Scribe words.

## Review notes (human / coach)

- **drop-gives-up**: Scribe heard "Deeper against **the** non-shooter, higher against **the** shooter" (script: "a ... a"). One take,
  never retried (owner rule); meaning unchanged; captions show what is spoken. Decide by listening. The `depth` beat's two depth
  zones (reused openSpace overlays) only appear near the end card: consider `play_from`/`keep` tweaks in a re-edit (same take).
- **help-timing**: the hook beat reuses the "too late" play (04-late) and the beat comes back at 24.8 s; acceptable as hook/payoff
  echo, check it reads as intended.
- **zone-corner-closeout**: camera framing changes per beat (focus sets differ) — check the cut rhythm on a phone; the claim "the low
  man closes out, the other low takes the post, the wing sinks into the gap" is the master's own narration (X5/X4/X3 roles of
  play `c4-good`), coach to confirm the wording without player numbers.
- All: perceptual listening (voice continuity, music level, no bounce) and phone-size viewing are PENDING; automatic PASS is not approval.
- Master last-10 s STT: proven indirectly (master audio == mix, residual -35 to -37 dB; words in the last 10 s = Scribe words of the
  uploaded take ending with the script's last sentence). A direct STT upload of the rendered master needs a public URL (not available
  without pushing) — do it at publication time if the owner wants it.
