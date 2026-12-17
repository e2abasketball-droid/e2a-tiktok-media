# Production decisions (Rebound IQ v1)

| # | Decision | Why |
|---|---|---|
| 1 | Framework READ / SEAL / ATTACK, not the reference's READ / HIT / GRAB | own method; "hit" invites illegal contact |
| 2 | Hero is a generic 6'7" E2A player (X7, navy #7) against a generic 7'0" (O9); no figure is called Rodman | brief: never present a 3D model as archival Rodman; on-screen micro text says so |
| 3 | Rodman facts limited to 6'7" and 7 straight rebounding-leader seasons (1991-92 to 1997-98) | verified (source register); titles/HOF not needed in the voice |
| 4 | "They hint where the ball might go", "A HINT, NOT A GUARANTEE", "Height helps" | brief: never deterministic, never "height is irrelevant" |
| 5 | Seal = body position with chest/back, arms inside the cylinder, no hands on the opponent (audited: closest hand 0.60 m from O9's trunk) | FIBA legal guarding / cylinder principles; no push, hold or elbows |
| 6 | No separate short-miss / long-miss A/B scene; the real flight plus an illustrative "likely area" | brief allows it; one honest rebound reads better than a staged pair |
| 7 | One rebound, the same shot in LATE and READY (same ring contact, same flight) | the comparison changes only the decision, not the physics |
| 8 | Ball: one authoritative object; shot -> ring contact -> rebound arc -> two-hand catch at the jump apex -> chin (rebound_audit 20/20) | brief: no floating/teleporting ball |
| 9 | Jersey: the continuous-straps garment from the FBCV branch (code only; FBCV branding never used) | brief: no detached straps |
| 10 | Voice: one Nathaniel take, the 2 alternative hook lines recorded at the end of the same take | 3 hooks rendered with a single take; owner approves credits on the card |
| 11 | Audio: voice + music only, no bounce/dribble SFX; −14 LUFS ±1, TP ≤ −1 dBTP | E2A standards |
| 12 | Uniform height scaling for the 6'7" / 7'0" models | known limitation: proportions not individually modelled |
| 13 | Back number "7" reads narrow in some back views (Anton glyph on the cylindrical UV) | known minor flaw, front view is clear |
| 14 | Nothing is published or scheduled | owner rule |

## E2A components (how each brief component is built)
| Brief component | Implementation |
|---|---|
| E2A_ReboundTrajectory | new opt-in overlay `rebArc` (telestration3d.tsx): the authoritative flight (flightAt33), dotted, future path faint, ring-contact flash |
| E2A_ReboundZone | `openSpace` ellipse at the catch area, labelled LIKELY AREA (illustrative) |
| E2A_SealPosition | `hipMark` + ring on the rebounder, SEAL section, NO PUSH / NO HOLD chip |
| E2A_FootworkTrace | `print` footprints of X7 through the turn into the seal |
| E2A_ReboundDecisionComparison | stacked split, LATE (top) vs READY (bottom), same camera and clock |
| E2A_ReboundBallState | HUD chip BALL: IN FLIGHT / OFF THE RIM / LOOSE / SECURED |
| E2A_ReboundCatchIK | engine: `reboundOut` grip2 two-hand catch at rebBall, palms close in the last 0.1 s, herm3 to chin |
| E2A_JerseyMeshQA | qa/E2A_Rebound_JerseyMeshQA_sheet.png (front/back, 8 poses) |
| Player highlight | gold ring (E2A player) / white ring (opponent) / red ring (mistake) |

## Final edit decisions (v1)
| # | Decision | Why |
|---|---|---|
| 15 | Main = hook A "STOP waiting for the miss." | it matches the picture (the navy player watching the ball, frozen) and lands in 2.5 s; B is the trial hook; C (question, 3.7 s) is the slowest start |
| 16 | Trial = hook B version through scripts/trial-variant.sh (3 % zoom, grade, voice EQ, re-encode), SSIM 0.61 vs the master | owner trial rule: different file, same voice take |
| 17 | Final true-peak limiter at −2 dBFS before AAC (AAC overshoot took −1.5 to −0.4 dBTP) | master −14.8 LUFS / −1.8 dBTP (qc-video PASS) |
| 18 | Subtitles hidden in the LATE/READY split and on the end card | the split's bottom panel sits under the subtitle band; the chips (REACTS LATE / WINS THE SPACE FIRST) carry the words |
| 19 | Rodman and split shots re-rendered as frame ranges and spliced with trim+concat (same props) | text overlap fix found on review; no full re-render |
| 20 | Music cine-09 (E2A library, ElevenLabs instrumental), offset 0, ducked −4 dB; no bounce/dribble SFX added | 45 s track; last ~1.3 s of the end card is voice tail + silence |
