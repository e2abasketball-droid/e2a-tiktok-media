# Screen and recovery validation (V3 brief steps 6 to 9)

Two validators were run on the V3 simulation (frames sampled at 120 Hz from `tactical/plays/hidden-layup-v3.json`):

1. `tools/hidden_layup_validate.py` (FIBA throw-in, legal screens, spacing, coverage mode): **PASS, 74 pass / 10 warn / 0 fail**
   (`validation/hidden-layup-v3-tactical-validation.md`).
2. `tools/screen_advantage.py` (new: E2A_ScreenAdvantageValidator + DefenderRecoveryTracker): **PASS on Q1 to Q8**
   (`validation/hidden-layup-v3-screen-advantage.md`). Q9 (legal pass) and Q10 (finish) are answered by validator 1.

Gates are E2A editorial lines chosen for teaching clarity, not universal basketball thresholds. All distances are
centre-to-centre in metres from the simulation; nothing on screen shows an invented number.

## The advantage, question by question (V3)

| # | Question | Answer | Measured |
|---|---|---|---|
| Q1 | Is X4 close to O4 before the screen? | yes | max 1.22 m in the 0.6 s before O5 is set |
| Q2 | Is the screen legal? | yes | O5 does not move while set (0.00 m drift); 1.23 m of space to the moving X4 when set |
| Q3 | Does X4's route change because of O5? | yes | X4 comes within 0.61 m of O5, heading turns 38 deg, speed drops from 2.3 to 0.9 m/s |
| Q4 | Does O4 gain the advantage from the screen? | yes | separation 0.79 m at contact, 2.18 m at release, 2.33 m at the catch (grows 1.24 m) |
| Q5 | Could X4 recover in time? | no | at his own observed top speed (3.9 m/s) on the shortest path around O5 (4.22 m) he arrives 0.14 s after the catch |
| Q6 | Does X5 switch? | no | X5 1.64 m from O4 at the pass release, 3.67 m at the catch |
| Q7 | Is O4 available at the catch? | yes | nearest defender X4 at 2.33 m and behind O4 (farther from the passer) |
| Q8 | Is the passing lane clear? | yes | closest defender to the ball's flight: X3 at 1.64 m |
| Q9 | Is the throw-in legal? | yes | thrower out of bounds until release, release at 4.00 s (< 5 s), spot beside the backboard |
| Q10 | Is the finish clean? | yes | catch, gather and release in validator 1's finish section |

## Before / after: the decisive advantage

| Measure | V2 | V3 |
|---|---|---|
| Validator verdict | FAIL (Q4, Q6, Q7) | PASS (Q1 to Q8) |
| Separation at screen contact | 2.02 m (already open: X4 had helped on O1) | 0.79 m (X4 tight on O4) |
| Separation at the catch | 1.87 m (shrinking) | 2.33 m (growing) |
| Where the separation comes from | X4's help on the first cut | X4 running into O5 (the second screen) |
| X5 at the pass release | 0.86 m from O4 (switch-like) | 1.64 m (stays with O5) |
| X4 at the catch | not behind O4 | 2.33 m behind O4 |
| X4 top speed in the chase | 3.1 m/s | 3.9 m/s (he is trying, and still late) |

## Truth windows used by the edit

Every on-screen claim is gated by these windows (owner seconds), computed by the validator and enforced by `gate()` in
the edit generator (the build fails if a claim would appear while untrue):

| Claim | Window |
|---|---|
| FIRST SCREEN | 1.25 to 2.26 |
| SECOND SCREEN | 2.63 to 3.76 |
| DEFENDER DELAYED | 3.40 to 4.96 |
| OPEN AT THE RIM | 3.59 to 4.96 |

## How to rerun

```
cd template
python3 tactical/specs/_gen-hidden-layup-v3.py
# dump frames (120 Hz) and run both validators, see the commands in ../README.md
python3 ../tools/screen_advantage.py --frames frames.json --config advantage.json --out report.json --md
```
