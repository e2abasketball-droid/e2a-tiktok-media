# Experiment log V3 — muscle relief (round 3, night 23→24 Dec 2026)

Line: Character Artist (anatomy). Files: template/src/gev2/skin.ts (RELIEF, MUSCLES, MUSCLE_PARS, muscle relief GLSL), template/src/gev2/Athlete.tsx
(uLoad uniform: knee and elbow bend per frame from the posed bones). Test: reel cut edit_v001_final.json, frames 128, 505(+506), 650, plus 0 and 990
(closest players). V3 base = 0994474 with /tmp/gev3/int2 bodies; V2.1 = /tmp/gev3/players2/b_v21 (reel21 bodies, statement layers removed).
Pictures in /tmp/gev3/muscle3/.

| id | what it tries to improve | parameters | compared against | result observed | cost | problems | decision | picture |
|---|---|---|---|---|---|---|---|---|
| M3-01 | arms/legs read as smooth tubes (reel frames 128/505/650) | 21 gaussian muscle ellipsoids in bind space (calf heads, soleus, vastus medialis, knee cap, hamstring tendons, knee hollow, shin edge, deltoid x3, biceps, triceps x2 + tendon, forearm x3), placed on a4_base skin vertices; exact analytic gradient, normal tilted by screen derivatives like the pores; k=1 (2-7 mm) | V3 base | at full size barely visible (shoulder of #9 only) | +21 exp per skin pixel on limbs, render time unchanged within noise | none | too weak, raise | c505.jpg |
| M3-02 | same, stronger | k=3 | V3 base | deltoid/calf hint at full size, nothing at 360 px | same | none | still weak | c505b.jpg |
| M3-03 | same + belly tint | k=6, tone 0.2 (belly lighter) | V3 base, k=6 tone 0 | calves, hamstring tendons, VMO and knee cap read at full size on dark and light skin; relief pixels +3 levels lighter (86.1→89.0, 80.4→85.3, 88.0→91.5) = paler | same | lighter players | replaced by M3-04 | z650.jpg, z650b.jpg, z650c.jpg |
| M3-04 | same, without getting lighter | k=6, tone 0.2 minus 0.6 x the same muscles twice as wide (belly lighter, rim darker, zero on average); leg gain 0.75 straight → 1.3 bent knee, arm +15 % bent elbow | V3 base | lum of relief pixels 86.1→85.8, 80.4→81.8, 88.0→87.8 (not paler); HF detail +4 %, HF of frame-to-frame difference +2 % (505→506, 0→1): no added shimmer; at full size calves/knees/triceps/deltoid visible on dark and light skin, not dirty | same | NOT visible at 360 px wide: fails the owner's 2-second test | kept as OPTION (RELIEF.k = 6), default k = 0 | zh650.jpg, zf0.jpg, pairs_360.jpg |
| M3-05 | try 2 for the 360 px test | k=10, tone 0.3 | M3-04 | still indistinguishable at 360 px; at full size shins start to look striped | same | stripes | discarded | z10.jpg, pairs_try2.jpg |

Verdict: at 360 px a calf is 3-5 px wide; no shader relief can be seen there. The relief is a full-size (1080 px) improvement only. Per the round-3
rule (not visible after two tries) it is not the default: RELIEF.k = 0 gives the V3-base shader byte for byte (frame 505 identical file). Turn on with
RELIEF.k = 6 for reels watched full screen.
