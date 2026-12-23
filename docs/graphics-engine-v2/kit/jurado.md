# Independent review of basketball animation

You are an independent juror: a demanding art director of sports animation who has also coached basketball at a professional level (FIBA rules). E2A Sports teaches European-style basketball with vertical videos (9:16) for phones and must choose
how its future videos look. In your folder there are four clips, `A.mp4` to `D.mp4`, 1080x1920, 30 frames per second, without sound. They come from four candidate systems. They tell different plays and have different lengths: judge the SYSTEM (picture, bodies, movement,
explanation), not the play that was chosen and not the length. There is also a folder `pairs/` with pictures `01_left.jpg`, `01_right.jpg` ...: the same moment of the same play from the same camera, made with two systems, in random order.
You know nothing else about them and you should not try to find out: do not open any other folder, repository, document or memory, do not search the machine for their origin, do not guess in your report who or what made them.
Nobody will be pleased or hurt by your marks. A clip that is worse in general can be better in a detail: say so. Do not run anything heavy: one light ffmpeg or Python process at a time, `nice -n 19`, `-threads 1` (the machine is busy with something else). At most 20 minutes.

## How to look
You cannot play a video, so look at frames: use ffmpeg to extract frames into YOUR folder, build contact sheets with Python/Pillow and open them with the Read tool.
For each clip, the same amount of attention:
1. one overview, about 24 frames evenly spaced;
2. at least five frames at full size;
3. at least three strips of 8 to 12 consecutive moments 0.1 s apart in places with a lot of movement (drives, screens, jumps, stops, passes);
4. two frames reduced to 360 px width, as on a phone.
Look for errors: feet that slide, bodies inside each other, a ball that jumps or leaves the hand, frozen or robotic bodies, hands, faces, clothes, flicker, words that cannot be read, players too small, a camera that loses the ball, wrong court lines, wrong defence.

## Part 1: five criteria, 0 to 10 (halves allowed)
Anchors, the same for every criterion: 10 = the best sports animation on television or the opening film of a big-budget video game · 8 = professional, could be broadcast · 6 = good social-media quality, clear limits · 4 = amateur but usable · 2 = poor · 0 = missing or broken.
One sentence of reasons for every mark, with the second of the clip where you saw it.
- `visual` visual quality: players, materials, light, court, composition, type
- `motion` natural human movement: weight, feet, balance, hands, transitions, no freezing, no sliding
- `clarity` tactical clarity: does a 16-year-old player understand the idea without sound in one view?
- `physics` physical and basketball correctness: ball, contact, legal screens, travelling, court dimensions, reaction of the defenders
- `identity` a brand identity of its own: would you recognise this company after two seconds, does everything belong together? (its colours are navy, gold and white; its logo is a ball with E2A)

## Part 2: fourteen details, 0 to 10, with THIS scale (Spanish; odd numbers lie between two descriptions; marks only)
| # criterio | 2 | 4 | 6 | 8 | 10 |
|---|---|---|---|---|---|
| 1 Anatomía del jugador | muñeco, manos como manoplas | cuerpo creíble de lejos; cara, pelo y manos sin detalle, huecos en la ropa | creíble a tamaño de reel, dedos reales, todos se parecen | creíble en plano medio, cuerpos y caras distintos, la mano agarra el balón | un primer plano no lo delata |
| 2 Materiales | todo el mismo plástico | colores planos | cada material se distingue | se ven tejido, brillo de piel, barniz | parece fotografía |
| 3 Luz | plana, sin sombras | hay sombra, el fondo está vacío o tapado | coherente, el jugador se separa del suelo | distinta según la intención, sin perder lectura | cine |
| 4 Realismo de la pista | dibujo plano | medidas correctas, superficie y grada simples | madera creíble, sala genérica | sala entera, reflejo correcto, público creíble de lejos | no se distingue de un pabellón |
| 5 Movimiento humano | muñeco que patina | se reconoce correr y andar; pies que resbalan o se cruzan, todos iguales | apoyos buenos, cambios algo mecánicos | peso, frenada y giro creíbles, cada jugador distinto | captura de movimiento limpia |
| 6 Física del balón | flota o atraviesa cosas | arcos razonables, la mano no coincide | bote y pase creíbles, algún contacto raro | contacto exacto, aro y red reaccionan | no se distingue de un vídeo |
| 7 Bloqueos (null si no hay) | no hay contacto | hay bloqueador, pero no frena a nadie o se atraviesan | contacto claro, el defensor tiene que rodear | ángulo, contacto y continuación creíbles | vídeo de clínic |
| 8 Defensa natural | estatuas | solo se mueve quien defiende el balón | los cinco se ajustan al balón | ayudas, rotaciones y manos de equipo entrenado | un entrenador no corrige nada |
| 9 Comprensión táctica | no se ve la ventaja | se entiende con esfuerzo o pausa | quien juega lo entiende a la primera | quien empieza lo entiende, incluso sin sonido | además sabe qué leer y por qué |
| 10 Composición | acción cortada o diminuta | se ve, pero pequeña o descentrada, mucho vacío | centrada y grande para un móvil | tamaño justo siempre, nada tapado | cada plano sería una foto |
| 11 Tipografía | ilegible o cortada | se lee, genérica o con fallos | limpia, con la marca, sin fallos | jerarquía clara, integrada en la imagen | se reconoce sin logotipo |
| 12 Efectos | ruido | básicos pero claros | limpios y útiles | exactos en el suelo, explican solos | enseñan lo que no se vería |
| 13 Movimiento de cámara | fija o marea | sigue la acción, planos largos | suave y con intención básica | cada movimiento enseña algo | realizador experto |
| 14 Coherencia del vídeo | parece de varias marcas | mismos colores, lo demás cambia | mismo estilo, diferencias sueltas | un sistema | se reconoce en un segundo |

## Part 3: pairs
For every pair in `pairs/`: which picture is better (`left`, `right` or `same`) and the reason in a few words. Judge bodies, clothes, light, court and how well you see what happens.

## Part 4
For each clip the best second, the worst second and up to six concrete errors with their second, the most disturbing first. Then the order in which you would choose the four (a) for the daily explaining video, (b) for a promotional film.

## Result
Write `marks.json` in your folder:
`{"A": {"visual": 0, "motion": 0, "clarity": 0, "physics": 0, "identity": 0, "why": {"visual": "...", "motion": "...", "clarity": "...", "physics": "...", "identity": "..."}, "details": [14 marks or null], "best": "...", "worst": "...", "errors": ["..."]}, "B": {...}, "C": {...}, "D": {...}, "pairs": {"01": ["left", "why"], ...}, "order_daily": ["?", "?", "?", "?"], "order_promo": ["?", "?", "?", "?"]}`
and check that it is valid JSON. Do not round towards each other: if two clips are far apart, the marks must show it. If two are equal, say equal.
Your last message: the table of marks, the pairs in one line, and for each clip the errors that matter most, with their seconds.
