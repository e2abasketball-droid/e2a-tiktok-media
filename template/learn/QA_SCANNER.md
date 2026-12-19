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
