# 06 · Remaining limitations (honest list)

- **No Blender.** The E2A 3D pipeline is Remotion + three.js (V3.3 athlete mesh); "editable sources" are the generators and plays listed in 07.
- **Contact = geometric proximity, not physics.** qc-cylinder measures distances between rig capsules (hand sphere vs forearm capsule, torso vs torso). No collision simulation, no soft-body deformation.
- **Hand dwell is approximate.** Hand-to-forearm axis distance: 2.0 cm at 1.958–1.967 s, 6.4 cm at 2.0 s, 13 cm at 2.033–2.067 s, 8.8 cm at 2.1 s (forearm radius ~4 cm): visually the palm stays on the arm through the push-in, but on two frames it hovers a few cm above the skin.
- **Small mesh interpenetration** at the legal chest contact (1.7 cm) and the hand contact (4–8 cm at the deepest frame).
- **Referee** is a normal player model with a grey kit, no whistle prop.
- **Music** is the E2A procedural cine bed (original), not a licensed commercial track.
- Silent viewing relies on chips (LEGAL / FOUL, REACHING IN, ARM CONTACT) and the red marker; burned subtitles carry the narration.
