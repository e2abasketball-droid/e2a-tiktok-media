# V00 — Informe de errores detectados y corregidos en el vídeo original

Original auditado: Two screens V3 publicado el 4 dic (Metricool 452800409), `media/manual/two-screens-three-ways-v3-2026-12-04.mp4`
(36,97 s, commit c0a6317, rama `claude/project-thread-unp1er`). Copia intacta conservada en el repo (mismo archivo) y en la entrega como
`V00_Original_UNMODIFIED.mp4`.

Método: revisión de fotogramas a 3 fps (112 fotogramas, hojas de contacto), validador táctico de la jugada (`tools/tsfw_validate.py`),
validador de control de balón (`tools/e2a_ball_control.py`, estándar del 11 dic), QC de recepciones (`scripts/qc-catch.mts`), QC del motor
(`scripts/qc-tactical3d.mts`), y comprobación de las reglas permanentes (subtítulos blancos, −14 LUFS, sin bote de balón).

## A. Errores de jugada / animación (corregidos en `tactical/specs/_gen-tsfw3.py`)

| # | Lectura | Error detectado | Medida antes | Corrección | Medida después |
|---|---|---|---|---|---|
| A1 | 1 Corte | O1 pasa de pique al cortador sin girar el cuerpo hacia él (pase "de espaldas") | cuerpo a 62° del objetivo (límite 40°) — `PASS_ORIENTATION` FAIL | O1 se orienta a O3 0,5 s antes del pase | 8/8 PASS |
| A2 | 1 Corte | O3 recibe con el balón casi pegado al tronco y una mano por detrás del cuerpo | balón 0,06 m delante del tronco, mano −0,08 m (mín. 0,15 m) | el corte termina en el punto de recepción, pecho al pasador, y después dos pasos de recogida legales (0,85 m) hasta la bandeja | balón 0,25 m delante, ambas manos delante |
| A3 | 3 Interior | O5 recibe el pase bombeado POR DETRÁS del cuerpo mientras corre hacia el aro | balón −0,19 m (detrás del tronco), salto de balón 12,7 cm/fotograma | la continuación termina en el punto de recepción mirando al pasador; pase bombeado más alto y más lento (arco 3,6 m, 0,75 s) | balón 0,26 m delante; continuidad ≤ 10 cm |
| A4 | 3 Interior | Dedos de O5 a 49,7 mm del balón al recibir (motor: máx. 40 mm) | FAIL en `qc-tactical3d` | mismo arreglo que A3 | PASS |
| A5 | 2 Triple | X2 rodea el bloqueo de O5 con un giro brusco | aceleración 14,4 m/s² (WARN) | trayectoria redondeada por debajo de O5 sin tocarle | 0 WARN, cuerpos ≥ 0,5 m |
| A6 | 1 Corte | Al ajustar el pase, la línea quedaba al alcance de X3 | — | X3 cierra al lado del balón del carril (sigue comprometido con O1) | pase OPEN |

Validador táctico de las tres lecturas: corte 44/44, triple 39/39, interior 44/44 PASS, 0 WARN; punto de decisión común
idéntico en las tres (Δ 46,8 mm). La jugada no cambia de naturaleza: mismas posiciones, mismos bloqueos, mismas tres lecturas.

## B. Errores de edición / gráficos (corregidos en `tactical/episodes/_gen-tsfw-v00.py`)

| # | Momento | Error | Corrección |
|---|---|---|---|
| B1 | todo el vídeo | Subtítulos en mayúsculas con palabras en dorado palabra a palabra (estándar anterior; la regla del 11 dic exige blanco mínimo) | Estándar E2A Minimal White (blanco, sin caja, sin palabras de color, frase completa con fundido de 0,1 s) |
| B2 | 0,7–2,5 s | Rótulo ZONE DEFENSE encima del tablero | subido a la franja de grada (y 205) |
| B3 | 3,3–4,4 / 15,7 / 22,7 / 27,3 / 31,3 s | 2 SCREENS, CUT BEHIND, OPEN THREE, ATTACK THE PAINT y los del resumen tapaban el tablero/aro | todos a y 340, por debajo de las pestañas 1-2-3 (en y 290 se solapaban con ellas: visto en el QC del primer render y corregido) |
| B4 | 4,4–6,1 s | 3 WAYS TO SCORE (128 px) pegado al borde izquierdo y al aro | 112 px, más alto, dentro de la zona segura |
| B5 | 6,1–7,9 s | "Watch the two screeners": 1,9 s de plano totalmente estático | acercamiento lento de cámara hacia los dos bloqueadores |
| B6 | todo | Subtítulos sobre jugadores en algunos planos (y 1340) | y 1420 (dentro de la zona segura inferior de IG/TikTok) |
| B7 | 32,8–37 s | Logo final encima del tablero | logo sobre la pista con velo un poco más oscuro |
| B8 | 34,8–37 s | (se mantiene) CTA del original «VIDEOS LIKE OURS FOR YOUR CLUB? DM ‘CONTENT’» | reaplicado igual con `tools/apply_content_cta.py` (audio copiado bit a bit) |

## C. Comprobado y correcto (sin cambios)
- Cinco atacantes y cinco defensores en una 2-1-2 coherente; bloqueos legales (bloqueadores parados desde 1,95 s); O1 ataca solo después.
- Sin teletransportes: velocidad del balón ≤ 26 m/s y ningún jugador por encima del límite de su tipo de movimiento.
- Sin sonido de bote de balón (SFX sintéticos: pulsos de bloqueo, revelaciones, impacto final). Voz original intacta (toma lIJLJ5PN5tZhcHOqUYYT, 0 créditos).
- Narración y subtítulos sincronizados con los tiempos de palabra reales de la toma.

## D. Defectos residuales conocidos
- El logo central de la pista se ve en espejo desde la cámara de media pista (es el suelo del motor; ya ocurría en el original).
- `qc-catch`: en las dos recepciones la segunda mano queda a 7–9 cm del balón (umbral interno 6 cm). Es el IK de manos del motor; no se
  aprecia a tamaño de móvil. No se ha tocado el motor (regla: no cambiar defaults de producción sin el dueño).
