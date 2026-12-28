# 03 · FIBA verification per scenario (OBR 2026 v1.1, Art. 33 + 34)

Rule text read in V1 (`episodes/cylinder/docs/02-FIBA-RULES-REFERENCES.md`). Numbers below come from `episodes/cylinder/contacts2-{legal,illegal}.json` (scripts/qc-cylinder.mts, geometric proximity on the rig capsules, not physics).

## LEGAL_VERTICALITY_BRANCH → no defensive foul (all checks PASS)
| Item | Value | Rule |
|---|---|---|
| Starting position | X1 facing O1, both feet on the floor, set 1.64 s before the first contact | 33.3 initial LGP; 33.4 (ball handler: time/distance do not apply) |
| Semicircle | X1's nearest foot 2.30 m from the basket centre (> 1.25 m) | 33.10 not involved |
| Ball | O1 controls it (both hands) until release 2.06 s | — |
| Defender movement | Vertical jump at 2.025 s, horizontal drift to contact 0 cm, hands inside his cylinder (−15 cm) | 33.2: must not be penalised for leaving the floor vertically with arms extended above within his cylinder |
| Contact | O1 right hand on X1's raised forearm 2.158 s, then chest to chest 2.183 s; O1 airborne and moving toward X1 | 33.2: the player who left his vertical position is responsible |
| Ruling shown | "NO DEFENSIVE FOUL" / "that contact isn't a defensive foul" | Deliberately NOT claimed: offensive foul / charge (a referee may judge marginal contact incidental) |

## ILLEGAL_CONTACT_BRANCH → defensive foul (all checks PASS)
| Item | Value | Rule |
|---|---|---|
| Same start | Identical to the legal branch until 1.76 s (asserted) | — |
| Ball | Still in O1's hands at contact (release 1.99 s) → shooting action | 34 (personal foul on a player in the act of shooting) |
| Defender movement | No jump; leans forward, left hand 22–47 cm outside his own cylinder | 33.1 / 33.2 (left his cylinder) |
| Contact | X1 left hand → O1 right (shooting) forearm at 1.958 s, max penetration 7.8 cm, hand stays ~0.1 s | 33.11: contact with the hands that impedes the opponent's movement is a foul |
| Ruling shown | "ILLEGAL CONTACT · DEFENSIVE FOUL", referee fist | 34.1 |

Claims avoided: every collision is a foul; a fall proves a foul; leaving the cylinder is automatically a foul; jumping vertically makes all contact legal; the defender must be stationary. The script was narrowed accordingly ("In this example, that contact isn't a defensive foul"; "It's not about the contact").
