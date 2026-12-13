# E2AL-057 V2 — corrections from the QA audit (owner brief 13 Dec 2026)

Same Nathaniel take and the same V1 mix (no new voice, 0 credits). Audited master: V1 sha256 3616d3fa…, 10,790 frames.
Base: claude/project-thread-mgxks2 @ ea4fd0a2 (d15e600 + the shared SYS-1..7 fixes of E2AL-017 V2; it already holds the
057 episode of 1sw2dn unchanged). The audit report folder (`/mnt/project-files/e2a-learn-qa/E2AL-057/reports/`) was not
available: findings taken from the owner's prompts. Tools `pass_apex.mts` and `three_sec_audit.py` copied from 8ctaeq.

| Id | Finding | Fix |
|---|---|---|
| C-057-1 S-3SEC (P1) | O5 > 3 s in the lane in 11-g1/g2/g3 (and validator FAIL in 11 plays: mid, c5-good/static, c6-deny/hilo/kick/cut, g1, g2, g3-bad/good) | Post spot (2.0, 2.45) → (2.75, 2.45) (CSET, `mid`, `g2`); starts (-1.6, 3.2)/(-2.5, 3.3)/(-2.6, 3.6) → x -2.8/-2.85; high-post flashes end on the free-throw line (0.2 / -0.1, 6.1) (SYS-1) and pop back out to y 6.3; X5 fronts at (0.95, 5.5); the weak top uses WING_HP so he is not on the flash; `g3` post-up ends (2.8, 1.55); `c6-cut` cutter exits to the short corner (2.9, 0.9); `hilo` seal (2.75, 1.75); `m-collapse` driver backs out after the kick. Result: validator 3-sec FAIL 11 → 0, three_sec_audit 0 streaks > 2.8 s. |
| C-057-1 (follow-on) | the new post spot sits on X5's old drop route | X5 corner drop = an arc ~0.78 m around the post (`X5_DROP`, vmax 3.0 m/s, front spot (3.0, 1.8), still in the 2-1-2 middle band); defender spots nudged where they touched the moved posts (g2 X4 start, hilo X4, g3-bad X2/X4, outlet X4). |
| C-057-2 S-HIGHPASS (P2) | skip 4.21–4.23 m (07-skip, 11-g3-bad/good) | `arc=3.6` → `3.0` on both skips + playkit `pass_tmax()` cap (SYS-2). Max apex of all 53 passes: 2.38 m. |
| C-057-3 S-XREF (P3) | 2D card 'ON PAPER, THE TWO OVERLAP' subs 'E2AL-057' / 'E2AL-002' | 'THE 2-1-2 ZONE' / 'THE 2-3 ZONE DEFENSE'. |
| C-057-4 A-DROPOUT | intro | Deferred by the owner: no action. |
| SYS-3 | caption over the action | `caption_cover.place_captions()` in the generator: 6 captions moved to the top; 'CORRECTED: THE MIDDLE CROSSES…' held 7.5 s (it covered the shot at the top). 0 covering. |
| SYS-7 | reading time | reading-time pass (words/3.3 + 0.6 s); subs dropped/shortened on '2 · TOPS', '1 · CENTRAL DEFENDER', 'EVERYONE RETURNS'. 0 short items. |
| SYS-6 | SRT | srt.py limits: 98 cues, 0 violations. |

Checks on all 25 plays (`learn/qc/E2AL-057-V2/`): validate 331/331, test-play 416/416, ball_contact 0 CONTACT/INTERCEPT
(V1 had 1), ballgrip 0, three_sec_audit 0.
Edit: duration 359.669 s and every cut identical to V1, so the V1 AAC track is muxed back by stream copy (bit-identical audio).
Render: lock-aware chunk workers (CONC=2 each, 450-frame chunks) with `public/e2al057/mix.final.wav` decoded from the V1
master (gitignored), then concat + `-map 1:a -c:a copy` from the V1 master.
