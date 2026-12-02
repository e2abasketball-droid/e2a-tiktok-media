# Defensive Masterclass — Parte 1 V2 · Informe técnico

Brief del propietario: 2026-12-02 09:51Z, "CRITICAL 3D REALISM UPGRADE + SOUNDTRACK REDESIGN".

Lo que se mantiene igual que en V1:
- la estructura, las 7 escenas y los cortes;
- la composición maestra única;
- la toma de Nathaniel: la misma, sin regenerar, sin estirar y sin cambio de tono.

Estado: **NO publicado ni programado**. V1 (master, trial y props) no se ha tocado.

## 1. Cómo se reproduce

| Pieza | Comando / archivo |
|---|---|
| Jugadas V2 | `python3 tactical/specs/_gen-dm1.py --v2` → `tactical/plays/dm1-*.json` + `episodes/dm1/plays-qc.json` |
| Episodio V2 | `python3 tactical/episodes/_gen-dm1.py --v2 --out tactical/episodes/dm1/props-v2.json --voice dm1/mix-v2.wav` (validador de escenas PASS) |
| Composición editable | `DefensiveMasterclassPart1V2` en `src/Root.tsx` (V1 sigue en `DefensiveMasterclassPart1`) |
| Música | `python3 ../tools/audio/dm_masterclass_score.py --plan tactical/episodes/dm1/music-plan-v2.json --out public/dm1/music-v2.wav` |
| Mezcla | `scripts/voice-dynamics.py --voice public/dm1/voice.wav ... --music public/dm1/music-v2.wav --music-gain -3 --preserve --mix-lufs -14` → `public/dm1/mix-v2.wav` |
| Tests A–D | `DM1_V1_PLAYS=<jugadas V1> python3 tactical/episodes/dm1/diag/_diag.py {A,B,C,D} {v1,v2} out.json` + render `Tactical3DV2` |

Los props V1 incluyen sus jugadas dentro del propio archivo, así que V1 sigue siendo reproducible aunque `tactical/plays/` contenga ya las jugadas V2.

## 2. Cambios en el motor (todos opt-in; los valores globales no cambian)

| Cambio | Archivo | Activación | Estado |
|---|---|---|---|
| Biblioteca de poses de mano: neutral, abierta defensiva, línea de pase, contest, reach y grip, con mezcla continua. Límites anatómicos: MCP −0,05..1,45; PIP ≤ 1,25·MCP + 0,3 (anti-garra); pulgar 0..1,0; muñeca −0,45..0,35. Asimetría natural derecha/izquierda. Solo el poseedor agarra el balón; el resultado del solver de agarre también pasa por los límites. | `src/t3d/handPoses.ts`, `realism-v3/athleteV3.ts` | `episode.athleteFix.hands` | implementado, probado (test A), reutilizable |
| Capas de ropa: el bajo de la camiseta gana el test de profundidad al pantalón (sesgo de profundidad proporcional al peso del bajo); el pantalón oscila 1/3 y sin giro ni aleteo. | `SkinnedAthlete.tsx`, `realism-v3-3/scene33.ts` | `athleteFix.garment` | implementado, probado (test B), reutilizable |
| Pie rígido sobre el pivote: el pie de la malla toma el pitch y el yaw del motor, y el punto que está en el suelo (bola del pie al levantar el talón, talón en el apoyo de talón, mezcla en plano) se coloca exactamente en el pivote del motor; el tobillo se resuelve desde ahí. | `skelclip.ts` (`bonesFromPose`) | `athleteFix.feet` | implementado, probado (test D + QC), reutilizable |
| Suelo cinema sin reflejo: `meshPhysicalMaterial` con rugosidad 0,93, `specularIntensity` 0,35 y envMap 0,22. | `Court3D.tsx` | `athleteFix.floor` | implementado, verificado en el máster |
| Arco de cadera: radio 0,42 m, por fuera de la cadera de la malla, con test de profundidad (el cuerpo tapa la parte trasera y el arco ya no corta el torso). Sigue la pelvis de la pose. | `defense3d.tsx` | `athleteFix.overlay` | implementado |
| Brazos libres evitan otros cuerpos: cápsulas de las poses crudas de los demás jugadores; el objetivo de la mano se recoge hacia el hombro por bisección, de forma determinista y continua en el tiempo. | `choreo.ts`, `rig.ts` | `play.armAvoid` | implementado, probado (QC + test C), reutilizable |
| El bote no atraviesa las piernas del jugador que bota: el balón se desplaza hacia fuera lo justo para librar muslo y espinilla, y la mano lo sigue. | `choreo.ts` | `play.ballAvoid` | implementado, probado (QC), reutilizable |
| Congelado final claro: grade "bright" y una banda navy suave solo detrás del texto (33–70 % de la altura) en lugar de velar todo el cuadro. | `Tactical3D.tsx` | `episode.freezeLook`, `scrim.band` | implementado |
| Separación por cápsulas en la coreografía: distancia mínima entre pelvis de 0,86 m (0,97 m en el hook y en t1-close tras el primer paso; 0,72 m en el planteamiento de "too close"). Entrada y salida suaves. Los apoyos se mueven con el offset de su aterrizaje. | `tactical/specs/_dm1_lib.py` (`separate`) | `--v2` | implementado, reutilizable para coreografías 1v1 |
| Balón del gather y del tiro delante del pecho (0,42–0,44 m) en lugar de dentro del tronco. | `_gen-dm1.py` | `--v2` | implementado |
| QC nuevos: colisión entre jugadores sobre huesos resueltos (`scripts/qc-dm-collide.mts`) y contacto del pie (`scripts/qc-dm-feet.mts`). | `scripts/` | — | reutilizables |

## 3. QC numérico V1 → V2 (mismas jugadas, mismo motor de medida)

Detalle por jugada: `tactical/episodes/dm1/qc-v2/collision-feet-v1-vs-v2.json`.

| Métrica | V1 | V2 |
|---|---|---|
| Colisión jugador-jugador: jugadas que fallan (de 12) | 8 | **0** |
| Penetración máxima entre cuerpos | 0,176 m | **0,036 m** (contacto brazo-pecho en lunge, por debajo del umbral) |
| Frames con penetración del núcleo (torso/cabeza/pelvis/muslos) > 3 cm | 56 | **0** |
| Pie apoyado flotando (máx.) | 0,087 m | **0,000 m** |
| Frames de pie apoyado flotando > 1,5 cm | hasta 93 por jugador y jugada | **0** |
| Suela bajo el suelo (mín.) | −0,012 m | **0,000 m** |
| Deslizamiento del punto de apoyo | 0,018 m | **0,000 m** |
| Balón dentro del cuerpo del poseedor (máx.) | 0,192 m (muslo) | **0,041 m** (antebrazo de la mano que bota: contacto) |
| Umbrales de los validadores existentes | — | sin cambios (no se ha relajado ninguno) |

## 4. Tests de diagnóstico A–E

Fila superior V1, fila inferior V2; mismas jugadas, cámaras y tiempos. Archivos en `/mnt/project-files/tactical-studio/defensive-masterclass-p1/v2/comparisons/`.

- **A, manos** (Fix 03: línea de pase y contest; cámaras de frente, lateral y 0,4×). Las garras de V1 pasan a mano abierta o relajada según el brazo, con el pulgar separado.
- **B, ropa** (Fix 04: agachada, cambio de postura, rotación; cámaras lateral, trasera y 3/4). Desaparecen los parches blancos dentados de la cintura.
- **C, colisión** (1v1 final 71–75 s, contain, hook, Fix 04, Fix 01). Los cuerpos ya no se funden.
- **D, pies** (Fix 05 chop a 1× y 0,4×, lunge, contain). El zapato ya no flota antes del impulso ni tras el apoyo de talón; el talón se despega sobre la bola del pie fija.
- **E, música.** `test-E-mezcla-v2.mp3` y `banda-sonora-v2-sin-voz.mp3`.

## 5. Limitaciones (honestas)

- **Caras y ojos:** sin cambios. La malla V3.2 (MakeHuman) no tiene ojos ni párpados separados que se puedan mejorar sin regenerar el personaje. Queda como trabajo del personaje, no de este episodio.
- **Ropa:** la cintura mejora mucho en los tests B y en la mayoría de planos. En el máster aún quedan pequeños picos blancos del pantalón a través de la camiseta en algunos planos laterales del defensor (p. ej. 44–50 s y la congelación final). La causa es la cinturilla del pantalón, que asoma por encima del bajo, donde el sesgo de profundidad del bajo ya no actúa. El siguiente paso (V2.1) es meter la cinturilla bajo la camiseta, desplazando sus vértices hacia dentro: requiere otro render de unos 40 min. En agachadas muy profundas, los bajos del pantalón aún se abren un poco. No hay tela física, como pedía el brief.
- **Dedos:** el rig solo tiene 3 huesos de dedo por mano. Los cuatro dedos se mueven juntos, por eso la biblioteca trabaja con poses de mano completas y no con dedos individuales.
- **Contactos menores aceptados:**
  - el balón en la mano que bota toca el antebrazo (unos 3–4 cm de la cápsula);
  - en t5-lunge, el antebrazo del defensor roza el pecho del atacante durante 0,1 s (3,6 cm).
- **Transferencia de peso:** se ha mejorado mediante el apoyo correcto (rodar sobre la bola del pie, apoyo de talón con el pie en el suelo). No se ha reescrito la dinámica de la pelvis del V1, que ya pasaba el QC de aceleración del validador.
- **Renderers alternativos:** no se han probado. Todos los defectos tenían causa y arreglo dentro del renderer actual (v33 + malla V3.2), así que no hacía falta cambiar de renderer.

## 6. QC del máster V2

Archivos:
- máster: `e2a-defensive-masterclass-part1-v2.mp4`;
- trial: `e2a-defensive-masterclass-part1-v2-trial.mp4`.

Formato: 1080×1920, 30 fps CFR, 2.364 frames, 78,800 s, H.264 CRF 20, AAC 48 kHz.

| Comprobación | Resultado |
|---|---|
| Sonoridad del máster | −14,7 LUFS integrado, −1,2 dBTP, LRA 4,4 |
| Sonoridad del trial | −15,0 LUFS, −1,4 dBTP (con limitador de pico verdadero tras el EQ del trial) |
| Trial frente al máster | SSIM 0,667; misma toma de voz |
| Parpadeo del suelo (`qc-floor-flicker.py`) | 0 frames malos; 0 parpadeos en el congelado final |
| blackdetect / freezedetect | sin negros; sin congelados no intencionados |
| Validador de escenas (`--v2`) | PASS: 7 escenas, 23 planos, ninguna palabra cortada |
| Antes/después en los tiempos del brief | `comparisons/antes-despues-*.jpg` (0,9 · 9,5 · 17,5 · 29 · 36,5 · 38,5 · 44,5 · 49 · 54 · 72 · 73,6 · 76,5 s) |
| Ball-bounce, whooshes, impactos | ninguno |
