# Experiment log V3 — benches and first rows (reel thread, 24 Dec 2026, 01:25–01:40 UTC)

Question: in the third shot of the reel (frames 102–183, camera at eye level) the bench of the navy team stands behind the play and reads as a row of heads on sticks: navy tops on a
dark board, black hair on a black stand, every man on the same mark looking straight ahead. Test frames 112, 140 and 165, enlarged. Opt-in: `"arena": {"people": 1}`; without the key frame
300 of the reel is the same file, byte for byte. The look `v3` of `pieces/upgrade.py` asks for it.

| id | what it tries to improve | parameters | result observed | decision |
|---|---|---|---|---|
| PE-01 | a body under the head: the muscle from neck to shoulder, a top with shoulders in gold and a zip, heads that follow the ball, uneven seats | cone 0.150 to 0.057 m over the chest, gold yoke, hair with the blue light of the roof | bodies at last, but gold shoulders read as bare skin, the cone gives the outline of a bowling pin and the hair turns into a blue cap | changed |
| PE-02 | real shoulders | a bar from joint to joint (0.158 m each side, radius 0.060) and a low muscle to the neck; yoke in a lighter navy with a thin gold line; roof light on hair without colour; shade under the chin and on the neck; one free chair, because five are on the court | a bench of players in warm-up tops, also at phone size | kept, small changes |
| PE-03 | neck still a little long, a grey head among the players | joints 1.4 cm higher, hair of the players only from the dark half of the list | natural | **kept, `people: 1`** |
| PE-04 | the same people in the stands of the finishes (frames 505, 694, 882, 920, 985) | rows with fingers and necks also get shoulders and the lower hairline | photographers and first rows read as people behind the boards; nothing in the stands wins the eye from the ball | kept |
| PE-05 | hair cut to 3 mm (men 23 and 14) reads as a cap: black up to a drawn line at the nape (frames 80, 505, 920) | the colour of the scalp mixed into the hair shells: 34 to 15 %, then 28 to 13 % with a greyer scalp, then only where the fade begins (62 to 5 % by coverage) | softer line at the nape, but the crown turns brown and a darker patch shows in the middle of the back of the head; at phone size the difference is not seen | discarded, open: it needs thinner shells and a real gradient of length at the nape |
| PE-06 | the same line at the nape | the hair painted on the skin under the shells 42 % denser; then also as dark as the shells | the first changes nothing that can be seen, the second turns the crown blue-black with a patch; the line stays, so it is not in the shader: the step is in the painted map (`gev2/athletes/tex/layers_buzz.png`, red channel) | discarded; next time start from the map: a gradient of 2 to 3 cm at the nape and over the ears |

Cost: about 800 more vertices per person in the first five rows and on the benches. Time per frame: not measured on a quiet machine. The shot of the reel that shows both benches (frames 123 to 179) took 6.7 s per frame before and 7.8 to 8.4 s after, with other tests running beside both.
