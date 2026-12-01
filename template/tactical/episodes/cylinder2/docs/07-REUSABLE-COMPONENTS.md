# 07 · Reusable E2A components (V2)

| Brief name | Implemented as | File |
|---|---|---|
| E2A_CylinderVisualizer_V2 | ov3 `cylinder` with `style:'v2'`, states, `statesAge` for freezes, `breach {at, z, span}` for the targeted red indicator | `src/t3d/cylinder3d.tsx` |
| E2A_ContactScanner | freeze + `limbTrail` (joint path) + `contact` marker at the audited point + breach + verdict chip | cylinder3d.tsx, Tactical3D.tsx; used in `_gen-cylinder2.py` shot `scan` |
| E2A_GhostReplay | `ghostBody` + `limbTrail` with `fromPlay` (the legal branch drawn inside the illegal shot at the same play time) | cylinder3d.tsx, Tactical3D.tsx (fromPlay → refPlay) |
| E2A_LegalVsIllegalComparison | shot `split` (two panels, own remap per panel, brand seam), each panel synced on its own contact | Tactical3D.tsx (existing), `_gen-cylinder2.py` shots `challenge`, `ab` |
| E2A_RefereeDecisionReveal | referee player (kitById) + fist key + verdict chip | spec + Scene.tsx (V1) |
| E2A_BasketballContactAnimation | branching spec: shared base + branch keys; `--solve-dwell` for a hand that stays on a limb | `tactical/specs/_gen-cylinder-v2.py`, `scripts/qc-cylinder.mts` |
| E2A_RulesExplainedTemplate | narration-driven edit generator (cuts from word timings, order/min-length asserts) | `tactical/episodes/_gen-cylinder2.py` |
| E2A_RulesQualityAudit | `qc-cylinder.mts` (LGP, semicircle, ball held, vertical drift, hands in/out, contact parts/time/point) + diagnostics A–F generator | `scripts/qc-cylinder.mts`, `episodes/cylinder2/_gen-diagnostics2.py` |

Future episodes (charge/block, push-off, illegal screen, hand-check, landing space, travel): copy `_gen-cylinder-v2.py`, change the branch keys, run qc-cylinder, then the edit generator.
