# E2A Learn QA scanner (`learn/tools/learn_qa.py`)

Fase 2 del Master Prompt "E2A Learn Autonomous Development V001" (19 dic 2026). **Detecta, nunca edita.**

## Qué hace
Lee el `e2alNNN.props.json` de un episodio (ya contiene las jugadas, el montaje, los gráficos, los rótulos y las
palabras de la voz) y devuelve un informe con los **segundos exactos del máster** de cada posible problema.
Recorre cada plano fotograma a fotograma, convierte el tiempo de vídeo en tiempo de jugada con su `remap` y solo
informa de lo que se ve en pantalla (congelados, cámaras lentas y repeticiones incluidos).

```
cd template
python3 learn/tools/learn_qa.py learn/episodes/E2AL-007/e2al007.props.json --md qa.md --json qa.json --min-sev warn
```
Tarda < 1 s por episodio. Código de salida 1 si hay algún `error` de confianza `high` (sirve de puerta antes de renderizar).
No necesita los ficheros `tactical/plays/*.json` (usa las jugadas embebidas en el props).

## Cómo leer cada hallazgo
- `severity`: error / warn / info.
- `confidence`: high / medium / low. **Con confianza baja nunca se modifica una jugada solo por la detección.**
- `judge`: `auto` = el detector basta para confirmarlo · `coach` = necesita criterio de entrenador (puede ser un
  error enseñado a propósito, p. ej. las jugadas `m-*` / "MISTAKE").

## Detectores
| Código | Qué detecta | Juez |
|---|---|---|
| B-GAP / B-OVERLAP | el balón no es de nadie (desaparece/flota) o lo tienen dos a la vez | auto |
| B-CHAIN | posesión incoherente (pase a X pero lo recibe Y; tira quien no tenía el balón) | auto |
| B-PASS-SLOW / B-PASS-FAST | pase que flota (< 4 m/s en > 3 m, sin bombear) o irreal (> 17 m/s) | auto |
| B-PASS-BODY | pase no bombeado que pasa a < 0,45 m de un tercer jugador a mitad de vuelo (2D; confirmar con `ball_contact_audit.mts`) | auto |
| B-CARRY | recorre > 2,2 m con el balón en las manos sin botar (pasos; ojo: el sacador de fondo puede correr) | coach |
| B-CATCH-DRIBBLE | bota en el mismo fotograma de la recepción (regla CATCH) | auto |
| B-SHOT-TIME / B-LAYUP-FAR | vuelo de tiro/bandeja poco realista, bandeja desde > 3,2 m | auto |
| A-SPEED / A-ACCEL / A-TELEPORT | velocidad > 8 m/s, cambio de ritmo > 18 m/s² sostenido, saltos de posición | auto |
| A-TURN | cambio de rumbo > 110° en 0,25 s a > 3,5 m/s | auto |
| A-OVERLAP | dos cuerpos a < 0,42 m (rivales) / 0,50 m (compañeros): se atraviesan | auto |
| A-BACKWARDS | corre de espaldas a su objetivo de mirada (atacante > 3,8 m/s, defensor > 4,6 m/s; en v33 el defensor que esprinta de espaldas se ve "sentado") | coach |
| A-OOB | fuera de la pista sin ser el sacador | coach |
| T-CLAIM-OPEN | la narración/guion dice "open" (claims del generador) y el jugador tiene un defensor más cerca del mínimo | auto |
| T-3SEC | atacante > 3,05 s seguidos en la zona antes del primer tiro (misma regla que `lane3s_audit.py`) | coach |
| T-CLOSE / T-PAINT | dos atacantes < 2 m sin bloqueo / 3+ atacantes en la zona | coach |
| T-BALLGUARD | en individual, el defensor asignado lejos de su hombre con balón cerca del aro | coach |
| T-CORNERS | penetración con las dos esquinas vacías | coach |
| T-ARROW-PASS | flecha de pase que dibuja un pase que no ocurre | auto |
| T-ARROW-ROUTE / T-ARROW-IDEA | flecha de ruta separada > 1,6 m del recorrido real / flecha ilustrativa (el jugador no se mueve) | auto / coach |
| T-SCREEN-MARK | marca de bloqueo sin acción de bloqueo en la jugada | coach |
| E-REMAP-BAD / E-FLASH-SHOT | remap mal formado (plano congelado entero) / plano < 0,25 s | auto |
| E-FROZEN-END / E-FREEZE / E-REWIND | jugada terminada en pantalla / pausa (info: las pizarras quietas son normales en Learn) / tiempo hacia atrás | auto / coach |
| S-CAP-SHORT / S-CAP-OVERLAP / S-CAP-LONG | rótulo más corto que SYS-7 (palabras/3,3 + 0,6 s), dos rótulos a la vez, > 42 caracteres | auto |
| S-WORD-DUP / S-PHRASE-DUP | palabra repetida / frase de 4 palabras repetida en < 12 s (indicio de empalme o toma reiniciada; la alineación TTS no es STT) | auto / coach |
| S-VOICE-GAP / S-VOICE-PAST-END | > 4 s sin voz (info) / voz más allá del final | auto |

No cubierto (necesita el motor 3D v33 con `tsx`): piernas y pies (`leg_audit33.mts`), sujeción del balón
(`ballgrip_audit.mts`), contacto 3D (`ball_contact_audit.mts`), altura de pases (`pass_apex_audit.mts`).
Audio real: `splice_edge_audit.py` y STT (Fase 3).

## Validación (19 dic 2026)
Ejecutado sobre los 60 props de la auditoría (rama `mgxks2`, versiones V1) y sobre los 60 de las versiones vigentes
(la rama de cada última PR de másteres):
- **E2AL-056 V1:** detecta `E-REMAP-BAD` en 5:13.7 (plano `12-g1-replay`, 9,1 s congelado) y `E-FLASH-SHOT` (0,19 s) en 5:13.5:
  es el fallo del commit 787f3c4c que faltaba en la base. En la V2 vigente: 0.
- **C-048-1 (O2 4,36 s bajo el aro):** detectado en V1 (4,4 s) y 0 en la V2. **C-052-1:** detectado en V1, 0 en la V2.
- SYS-7 (rótulos cortos): 364 → 55. SYS-1 (3 segundos): 707 → 23.
- `T-3SEC` coincide con `lane3s_audit.py` en 029, 011, 017 y 048.
- **Aviso sobre `lane3s_audit.py`:** si no encuentra `tactical/plays/<id>.json` en la copia de trabajo, salta la jugada y
  da "0 stays" sin avisar. `learn_qa.py` no tiene ese problema.

Umbrales en el diccionario `TH` del script (calibrados en 007 V4; los kits usan ≈16 m/s² en frenadas de closeout).

## V2 (20 dic 2026, noche V002)
- **T-3SEC conforme a FIBA art. 26**: solo cuenta con control de balón vivo en pista delantera (y < 14 m); el poseedor
  que bota queda exento (26.1.2); si el centro del cuerpo no pasa de 0,30 m dentro de la línea (`lane3_edge`), baja a
  info/baja confianza (no se puede decidir con el centro del cuerpo); y solo es aviso si el espectador **ve** más de
  3,05 s seguidos en tiempo de jugada (cadenas de planos de la misma jugada sin salto de tiempo).
  Resultado en los 60 másteres actuales: de 23 avisos (13 jugadas) a **2 apariciones de 1 jugada** (E2AL-004
  `level-good`, O5 3,1 s, 2:41.8 y 2:46.2; confirmado a la vista: QC_EVIDENCE/E2AL-004_level-good_3s_2m41-2m55.png).
  Las regresiones históricas siguen detectadas en V1: 048 (18), 052 (4), 029 (8), 011 (5).
- **S-CAP-OVERLAP**: dos rótulos en posiciones distintas (`pos: 'top'` frente a abajo) no chocan -> info. El aviso de
  057 5:38.3 era falso (comprobado en E2ALearn.tsx de la rama 5h2vm7: top 150 px / bottom 112 px).
- **A-BACKWARDS** pasa a info/no verificable: `face` es una pista que el motor 3D reinterpreta; se decide con motion_audit33.
- **Veredicto** por hallazgo: `confirmado` (auto + alta), `sospecha` (entrenador o media), `no_verificable` (baja);
  `falso_positivo` solo tras revisión humana.
- **FILE** (`--mp4`): F-CORRUPT, F-TRACKS, F-FORMAT (1920x1080, 30 fps, h264), F-AV-LEN, F-DURATION (±0,25 s frente al
  props), F-LOUDNESS (−14 ±1 LUFS), F-TRUEPEAK (≤ −1 dBTP), F-SILENCE (< −45 dB durante ≥ 3 s), F-BLACK (≥ 0,5 s negro
  fuera de la entrada y los últimos 2,5 s). Probado en el máster real de 004 V6: 0 avisos, −14.9 LUFS, TP −1.7, 45 s.
- **CSV** (`--csv`) y agregado `docs/e2a-learn/qa/_ALL_FINDINGS.csv` (warn+error de los 60).
- **Pruebas**: `python3 -m unittest template/learn/tools/tests/test_learn_qa.py -v` = 27 pruebas (fixtures limpio frente
  a un defecto, regresiones de 002/010/017/045/056/057, casos límite: tiro, corte de cámara, línea, campo trasero, MP4
  sintéticos con negro, silencio, resolución, duración y archivo corrupto). Resultado: OK.

Totales actuales (60 másteres, warn+error): 151 = 55 S-CAP-SHORT confirmados (SYS-7, decisión del propietario
pendiente), 29 S-PHRASE-DUP sospecha (frases repetidas en < 12 s: la mayoría son repeticiones didácticas; sin STT no
se confirma), 23 A-ACCEL, 19 T-ARROW-ROUTE, 13 T-SCREEN-MARK, 5 B-CARRY, 2 T-3SEC, 2 A-TURN, 2 A-OOB, 1 T-PAINT (sospecha).
Antes (V1 del escáner): 621 warn+ con 470 A-BACKWARDS de baja confianza.

### V2.1 (20 dic 2026)
- `B-CARRY`: si el poseedor está todo el tiempo detrás de una línea de fondo (y < 0 o y > 28) antes del saque, baja a
  info/low ("legal tras canasta, FIBA art. 17"). Los 5 avisos de 006 (1:17.0), 026 (1:37.9) y 055 (0:48.6, 1:06.3, 4:24.0)
  eran el sacador O4 moviéndose detrás de la línea de fondo en salidas de presión: falsos positivos. Tests: 29 OK
  (`test_carry_in_court`, `test_inbounder_runs_end_line`). Vigentes: 146 avisos warn+ (55 confirmados, 91 sospecha).
