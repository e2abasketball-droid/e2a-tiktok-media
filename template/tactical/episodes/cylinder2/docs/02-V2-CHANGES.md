# 02 · What changed in V2

**Animation (source, not effects)**
- One parametric base, two branches: `tactical/specs/_gen-cylinder-v2.py` → `plays/cyl2-legal.json`, `cyl2-illegal.json`. Divergence at **1.76 s** (`marks.branch`, `base.branchAt`). The script asserts O1 and X1 pelvis/body/steps are identical before 1.76 s.
- Legal branch: X1 set at 1.16 s (facing, both feet), loads, jumps vertically at 2.025 s, arms up inside his cylinder. O1 jumps forward out of his own take-off space: hand on X1's raised forearm 2.158 s, chest to chest 2.183 s. O1 lands, two recovery steps, stays up, asks the referee (palms open). No fall.
- Illegal branch: same O1 until the hit. X1 does not jump: leans (torso pitch to 0.48 rad, pelvis +5 cm forward), left hand comes down on O1's right (shooting) forearm at 1.958 s while the ball is still held (release 1.99 s), stays on it ~0.1 s and drags it down; the shot comes out short.
- Hand dwell targets solved per frame by `scripts/qc-cylinder.mts --solve-dwell` (writes `specs/_cylinder-dwell.json`).

**Graphics (new, opt-in, reusable)** in `src/t3d/cylinder3d.tsx`
- Cylinder V2 (`style:'v2'`), states REVEALING / NEUTRAL / LEGAL_VERTICALITY / CONTACT_ANALYSIS / FADING_OUT; illegal = cylinder stays white + targeted red `breach` (floor arc + ring segment at contact height + front line), not a red tube.
- `limbTrail`: tapered ribbon of a joint's path (hand / wrist / elbow), optionally from another play (`fromPlay`).
- `ghostBody`: translucent capsule silhouette of a player taken from another play at the same time (GhostReplay).
- Contact marker placed at the point measured by the audit (not on the torso, not on the ball).

**Story / edit** (`tactical/episodes/_gen-cylinder2.py`, cuts driven by the narration word timings)
challenge split → first play + freeze NO WHISTLE? → cylinder reveal → legal side profile → proof → same drive (rewind) → arm-contact push-in → call → Contact Scanner → A/B split → takeaway CONTACT ≠ AUTOMATIC FOUL → short end + CTA. 44.0 s.

**Voice / audio**: new Nathaniel take (eleven_v4, one take with the primary hook and both alternatives, ~1,043 credits), cine bed, mix −14.6 LUFS integrated, peak ≤ −1.5 dBFS. No bounce SFX.
