# E2AL-035 V3 — remake on Graphics Engine V3 (Learn bridge) + fixes (25 Dec 2026)

Same lesson, same Nathaniel take, same edit timing (360.32 s, 10,810 frames). Base = V2 (media `claude/project-thread-xpbzzr` 456731fe)
on the Learn bridge (`claude/project-thread-76rupw` 2323892a, engine V3 frozen). Kits = series default (attack white/gold, defence navy).

Audio: the V2 master is not in the recreated masters repo, so the mix was rebuilt from the repo with the V1/V2 chain (`_voice.py` from
take-raw.mp3, committed music.mp3, voice-dynamics `--preserve`, limiter -2 dB): props identical, voice-dynamics report byte-identical,
-14.8 LUFS / TP -1.6 dBFS (= V1 numbers). No new voice, 0 credits. `public/e2al035/mix.final.wav` is untracked (rebuild with the above).

| Id | Finding | Fix |
|---|---|---|
| V3-1 | right-corner attacker O4 at sx 6.75 (and 6.85 after the pivot), feet on the corner 3-pt line (6.6) in 11 plays | OSET O4 (6.95, 1.45), ctrap adjust (7.0, 1.6) |
| V3-2 | gamble: "the high post is empty" but O5 caught on the top of the arc (0.9, 8.2), 6.7 m from the rim | flash to (0.3, 6.3) = high post; same one-dribble drive and dump pass |
| V3-3 | escape: the trailer's contested three came from 8.4 m (1.7 m behind the arc) | spot-up (-2.5, 8.7) = 7.55 m, jog starts 0.4 s earlier; X1 sprints back to (-1.5, 8.0) and closes out to (-2.1, 7.35) (closest body 0.74 m at the shot); shot flagged `contested` (narrated "Contested shot") |

Checks: validate.py 140/140 · validate_trap131 0 real fails (6 expected) · test-play 212/212 · three_sec 0 · ballhandling 0.
Edit: only the remap of 09-m6-bad (gamble) moved with the shorter drive (generator re-anchors to marks); captions/graphics identical.
| V3-4 | m_basket: the back-cutter planted 3 times between the catch and the takeoff (travel, counted on the baked gev3 feet) | pass released and caught 0.22 s later (same flight, apex unchanged): catch on the first plant = 0-step, then 2 steps; X5 chase spot (-2.4, 7.4) so his run no longer crosses X2's closeout |
| V3-5 | floor words with `plate: true` (CENTER LINE, BACKCOURT, SIDELINE) drawn bare | floorLayer plate from 059 (aa90ccef, floorLayer.ts + ov3.ts hunks only) |

Layup steps after the fix (plants between control and takeoff): ctrapbad 1, gamble 2, m_basket 2, m_split 2.
| V3-6 | floor words CENTER LINE / BACKCOURT sat on the new centre-court logo (03-meet, 04-lines); SIDELINE (x 8.35, outside the court) was cut by the frame | CENTER LINE at x -4.6 (03) / 3.6 (04), BACKCOURT 3.6, SIDELINE (6.4, 16.3) size 0.5 near the sideline (floorText yaw is ignored by the bridge) |
