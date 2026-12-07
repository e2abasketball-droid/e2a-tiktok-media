# E2A Blind Pig Action V02 — informe de entrega (7 dic 2026)

**Estado:** entregado y **sin publicar**. No hay nada programado.

**Formato:** 23,8 s, 1080×1920, 30 fps, H.264/AAC.
- Audio: −14,9 LUFS, LRA 3,1, pico −1,8 dBTP.
- Trial: −15,2 LUFS, SSIM 0,64.

**Archivos en `media/manual/`:**
- `blind-pig-v02-2026-12-07.mp4` (máster)
- `-trial.mp4`
- `-cover.jpg`
- `.srt`
- este informe

**Rama:** `claude/project-thread-92imxi`. La V01b no se toca.

## 1. Auditoría (resumen)

| Área | Problema en la V01b | Gravedad | Solución en la V02 |
|---|---|---|---|
| Recursos | En el proyecto no hay ningún proyecto de Unreal ni la biblioteca de ~758 animaciones (se han buscado .uproject, .uasset, .fbx y .bvh en el repo y en los archivos del proyecto). | Limitación | Se usa nuestro motor Remotion + three.js (v33, turnSteps, catchV2). |
| Voz | El corte de pausas dejaba mudos todos los segmentos menos el primero (`-ss` de salida + fade). | **Crítica** | Se recorta con `atrim` dentro del filtro. V01b corregida en las mismas rutas. Nueva comprobación: silencedetect sobre voice.wav. |
| Narrativa | Una sola idea por plano no se cumplía: nombre de la jugada, explicación y recap seguidos. | Alta | Problema → lectura → solución → ejecución → premio → idea final, con 7 planos. |
| Cámara | Casi todo con la misma cámara elevada a −16°/40°. | Alta | 6 cámaras con función distinta, todas desde la misma mitad de pista (no se invierte izquierda/derecha). |
| Gráficos | Etiquetas y rutas estáticas, varias a la vez. | Media | Aparición progresiva y ligada al jugador o al suelo, con 2–3 elementos como máximo. |
| Tipografía | Subtítulos en mayúsculas compitiendo con chips y títulos. | Media | Tres niveles: título, chip y subtítulo por frase en minúsculas. |
| Música | drive_a, percusiva y entrecortada. | Media | cine_a (taiko + cuerdas), con un único silencio intencionado de 0,4 s antes de "One cut". |
| Baloncesto | No se veía el error de pelear el pase. | Media | Nueva fase en la jugada: O2 pelea dos veces y X2 mantiene la línea. |

## 2. Estructura de la V02 (cámara y gráficos)

1. **Gancho (0–3,8 s), cámara media en el ala.**
   - X2 vive en la línea de pase.
   - Aparecen el anillo rojo, la línea roja y el chip DENIED.
   - En "Perfect." la imagen se congela, la cámara empuja, se aplica una viñeta sobre X2 y aparece un pulso dorado en el espacio de detrás (el gancho de curiosidad).
2. **Error (3,8–6,2 s), plano desde detrás del base.**
   - O2 vuelve a pelear y X2 le cierra.
   - La X roja va anclada sobre la línea de pase.
   - Título STOP FIGHTING FOR THE PASS.
3. **Lectura (6,2–10,2 s), congelado mientras la cámara sube al plano general.** Los elementos aparecen uno a uno:
   - caderas de X2;
   - línea negada (OVERPLAY);
   - espacio de detrás, como pasillo dorado que sigue a X2 (SPACE BEHIND);
   - anillo sobre O4, el compañero del poste alto.
4. **Poste alto (10,2–12,1 s), plano general.**
   - Flecha 3D progresiva en el flash de O4.
   - Trayectoria del pase de O1 a O4.
   - Chip HIGH POST.
5. **Corte (12,1–14,8 s), cámara de seguimiento sobre O2 y X2 en cámara lenta.**
   - Flecha dorada progresiva que se consume bajo los pies.
   - Reacción tardía de X2 en rojo.
   - Chip BACKDOOR.
6. **Premio (14,8–18,2 s), ángulo bajo de finalización con la canasta en plano.**
   - Pase picado con trayectoria dorada y recepción en carrera.
   - Bandeja a velocidad casi real y brillo en el aro.
7. **Idea final (18,2–23,8 s), repetición a velocidad real con gráficos mínimos.**
   - DENIAL / HIGH POST / BACKDOOR se construye a la vez que la jugada.
   - Logo pequeño.
   - Rebobinado de 0,55 s hasta el primer plano, para el bucle.

## 3. Mejoras de animación aplicadas (lo que se ha hecho de verdad)

**Jugada nueva `blindpig-v02`**
- Fase de pelea con dos tirones de O2 y X2 en negación espejo.
- Todo lo demás es la posesión de referencia MSU–Duke.
- Validadores:
  - test-play: 24/24 más claims;
  - qc-catch: PASS (vuelo → contacto → asegurado continuo);
  - qc-contact: 0 FAIL (balón en manos 0,038 m, la mano del bote toca el balón en cada bote);
  - qc-players3d: PASS (seek = playback).
- Siguen activos, sin cambios en el motor: corte a 5,6 m/s, X2 gira con 0,28 s de latencia, X4 sigue a 1,5 m, turnSteps (sin cadera girando sobre pies bloqueados) y catchV2.
- **No** se ha creado un sistema de animación nuevo: el motor actual no tiene blending de biblioteca externa ni motion warping. No se ha inventado nada que no exista.

## 4. Componentes reutilizables (probados en este vídeo)

- **Generador `_gen-blind-pig-v02-reel.py`** como plantilla de 6 escenas:
  - `orbit()` para encuadres;
  - `scaled()` para empujes de cámara;
  - gramática de cámaras B/POV/A/C/D/E con yaw −40…+30.
  - Nota: pitch = ángulo desde la vertical (cuanto mayor, más plano).
- **Patrón de revelado progresivo** en congelado: hipMark → passLane → openLane → anillo del compañero.
- **Idea final progresiva** con títulos encadenados (`hold`), sin flechas de fuente.
- **Final en bucle:** remap con rebobinado más la cámara del gancho.
- **Subtítulos** `subtitleCase: sentence` + bloque por frase con solo las palabras clave en dorado.
- **Audio:**
  - `_voice-v02.py` mete huecos de 0,4 s como máximo con fades de 12 ms y recorte con atrim;
  - `_audio-v02.sh` usa `TRACK=cine_a`.

## 5. Control de calidad (realizado)

- **Técnico:** 714 fotogramas, 23,8 s, 1080×1920 a 30 fps y audio −14,9 LUFS / −1,8 dBTP, todo verificado con ffprobe y ebur128.
- **Voz:** completa, comprobada por energía frente a la toma original (−24,2 frente a −23,8 dB RMS) y con silencedetect.
- **Visual:** se han revisado 31 fotogramas repartidos por el vídeo y 5 más tras las correcciones.
  - Corregido: faltaba la X roja en la escena del error (aparecía demasiado tarde).
  - Corregido: el plano del base era demasiado abierto.
  - Corregido: el logo final caía sobre un jugador.
- **Táctico:**
  - la negación es correcta;
  - la entrada al poste alto llega después de la negación;
  - O2 apoya cuando O4 ya tiene el balón;
  - O4 está de cara al corte;
  - el pase picado sale por el lado libre;
  - la ayuda débil (X3, X5) se mueve, pero llega tarde.

## 6. Limitaciones

- No hay Unreal ni biblioteca de 758 animaciones; las mejoras de locomoción están limitadas al motor actual.
- En el gancho, X2 hace una zancada amplia mientras sigue a O2 (el defensor en stance mientras se mueve). Es aceptable, pero no es perfecto.
- La duración, 23,8 s, sale por la toma (Nathaniel habla rápido). No se ha estirado.
- El almacenamiento del proyecto está lleno, así que los entregables están en el repo y no en la biblioteca.

## 7. Paquete social

- **Título para Shorts:** "Your Defender Won't Let You Catch It? Perfect. 🏀 #backdoor"
- **Caption IG/TikTok:** "Denied on the wing? Stop fighting for the pass. 🛑 Move it to the high post and attack the space behind him. One cut. One pass. Easy finish. Save this for practice 👇 #basketball #basketballcoach #basketballIQ #backdoor #blindpig #E2ASports"
- **Portada:** congelado del gancho con DENIED, la línea roja y X2 marcado.
