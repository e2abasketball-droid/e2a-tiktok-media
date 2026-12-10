# 03 · Scenario validation (rules accuracy audit)

Measured on the rendered poses (same `poseAt` the renderer uses) by `scripts/qc-cylinder.mts` (E2A_RulesQualityAudit / E2A_ContactAnalysis): capsule bodies per limb, first contact ≤ 1 cm, penetration limits (limbs ≤ 8 cm, trunks ≤ 3.5 cm). Raw output: `contacts-legal.json`, `contacts-illegal.json`. Both **PASS**. The edit generator refuses to build if either audit fails.

Court frame: basket centre (0, 1.575) m; attacker O1 (1.88 m) drives towards the baseline; defender X1 (1.91 m) faces him. Referee R1 = lead official on the baseline at (2.75, −0.55), ~4.9 m from the contact.

| | LEGAL (scenes 1, 2, 4, 5, 6, 9, 10) | ILLEGAL (scenes 7, 8) |
|---|---|---|
| Ball | O1 dribbles, gathers (1.46 s), two-step take-off (1.86 s), shot released 2.06 s | same drive; release 1.99 s |
| X1 legal guarding position | retreats with 4 backward shuffle steps, sets at (0.25, 3.95): facing + both feet down **1.64 s** before the first contact | same set position (1.21 s before the contact) |
| X1 movement | vertical jump: take-off 2.025 s, horizontal drift to contact **0 cm**, both hands inside his cylinder (−15 cm), lands 2.55 s | no jump; leans 0.34→0.46 rad and swings his LEFT hand out of his cylinder (hand **20–47 cm outside**) |
| O1 movement | airborne, travelling forward from his take-off spot into X1 (leaves his own vertical space) | airborne, travelling forward |
| First contact | 2.158 s: O1 right hand (follow-through) → X1 left forearm (X1's arm vertical, inside his cylinder) | **1.967 s: X1 left hand → O1 right (shooting) forearm, before the release** |
| Body contact | 2.183 s chest-to-chest at (0.26, 4.09, 1.79 m), max penetration 1.7 cm | none (min gap 9 cm) |
| No-charge semicircle | X1 feet ≥ 2.30 m from basket centre (outside r 1.25) | ≥ 2.38 m |
| Rule | 33.2 (attacker left his vertical position and caused contact with a vertical defender; defender not penalised), 33.3, 33.4 (torso contact) | 33.1 (defender entered the shooter's cylinder and caused illegal contact), 33.11 (hand restricts the shooting arm), 34.1 |
| Expected decision | **No defensive foul** (play on; a charge is possible but is not claimed or shown) | **Defensive (personal) foul** on X1 |
| Confidence | High for "no defensive foul". The video never claims an offensive foul. | High |
| Contact marker | placed at the measured chest-to-chest point, appears at the measured frame | placed at the measured hand-forearm point, appears at the measured frame |

Narration ↔ animation: every rules sentence corresponds to a measured fact above ("both feet on the floor", "jumps straight up inside his cylinder", "the attacker leaves his space and creates the contact", "leans out and swipes the shooter's arm", "left his cylinder and caused the contact"). The hook "Would you have called a foul?" (caption) is fair: the constructed legal example is defensible as a no-call.
