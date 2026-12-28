# 01 · V1 issue register and root causes

Source inspected: the V1 export (`e2a-cylinder-principle-v1-master.mp4`, 50.8 s), its props (`episodes/cylinder/build/props-A.json`), the plays `cyl-legal/illegal.json` and the spec `tactical/specs/_gen-cylinder.py`. V1 files are untouched.

| V1 time | Owner's issue | Root cause (category) | V2 fix (where) |
|---|---|---|---|
| 0:00–0:04 | High camera, athletes small, fall unrealistic | **Camera framing** (V1 CAM_A: orbit pitch 72, dist 8.6 m, from the +x side) + **character animation** (O1 sat down in ~0.3 s after the chest contact, a scripted pelvis drop with no stepping) | Hook is a court-level split (pitch 84–85°, dist 5.6–6.2 m). Legal attacker no longer falls: lands on both feet off balance, two backward recovery steps, opens palms to the referee (`specs/_gen-cylinder-v2.py`, O1_LEGAL) |
| 0:05–0:16 | Cylinder explanation too long, "cage" look | **Excessive graphics + editing**: 12 equally spaced vertical lines (`lines` default 12) plus static boundary labels, ~11 s on the concept | Cylinder V2 (`style:'v2'`): thin floor contour, 4 key verticals, 0.07 surface, top ring. Reveal is ~5 s, on a freeze, no boundary chips |
| 0:17–0:30 | Legal jump / contact / fall need realism | **Animation**: the fall (above); jump was already vertical (drift 0 cm) but read badly from a camera that hid the feet | Side camera on the shooting-arm side with feet in frame; no fall; contact is measured (hand→forearm 2.158 s, chest 2.183 s) |
| 0:31–0:39 | **Illegal arm contact not visible** (most serious) | **Camera framing** (side camera on +x while the reaching hand is on X1's left = −x, so the bodies hid it) + **contact timing** (hand touched the forearm for one frame only and left) | All analysis cameras moved to −x. Hand dwell solved per frame (`qc-cylinder.mts --solve-dwell`): the left hand lands on the shooting forearm at 1.958 s (before the 1.99 s release) and stays ~0.1 s dragging it down; slow-motion push-in |
| 0:40–0:46 | Weak final comparison | **Editing**: repeated the two plays sequentially | Synced A/B split (each branch aligned on its own contact frame), plus the Contact Scanner freeze with a ghost of the legal defender |
| 0:46–0:50.8 | Outro too long, CTA competes | **Editing** | End card ~4.5 s total including the last line; CTA is the existing component, short, last ~2.4 s |
| whole | Two plays not built from one base | **Choreography architecture** | `CONTACT_SCENARIO_BASE` + two branches at 1.76 s, asserted identical frame for frame before the branch |

Not causes: no Blender scene exists in this pipeline (Remotion + three.js, V3.3 athlete); root motion/foot locking come from the choreo engine's step model, which was already in use and was kept.
