# E2A Blind Pig Action V03: pase de precisión (7–8 dic 2026)

**Estado:** entregado y **sin publicar**.

**Formato:** 23,8 s (714 fotogramas), 1080×1920 a 30 fps, H.264/AAC. Audio a −14,9 LUFS con pico de −1,8 dBTP.

**Trial:** −15,2 LUFS, SSIM 0,65.

**Voz:** la misma toma de la V02. **0 créditos.**

La V02 se conserva íntegra: archivos y generadores `_gen-blindpig-v02.py` y `_gen-blind-pig-v02-reel.py`.

## Causa del "congelado" en el segundo 14

Se inspeccionaron el remap y la jugada. La causa es una **sincronización incorrecta entre narración y animación en el montaje de Remotion**. No era ningún fotograma duplicado ni ningún fallo del motor.

- En la V02, el plano BACKDOOR (12,13–14,78 s) tenía que llenar 2,65 s de voz con solo 0,575 s de jugada (4,205 → 4,78). Iba al **0,22×**.
- Además, el corte real no empezaba hasta la marca 4,415, es decir, en el segundo 13,1. Durante el primer segundo el alero apenas se movía y la flecha ya estaba entera.
- El corte entero de la jugada (del apoyo a la recepción) solo duraba unos 1,1 s, así que no había acción suficiente para esa frase.
- A los 14,78 s se cortaba a otra cámara (yaw −28° → +26°, pitch 50 → 66) y la jugada daba un salto.

## Corrección

1. **Jugada `blindpig-v03`:**
   - Tras la recepción de O4, O2 da un **amago hacia el balón** (vende la negación).
   - X2 muerde y sube por encima.
   - O2 apoya el pie de arriba y corta.
   - Son unos 0,5 s más de acción real, y es la lectura que pide el guion.
   - Todo lo anterior a la recepción es idéntico a la V02.
   - Validadores: 24/24, qc-catch, qc-contact y qc-players3d sin fallos.
2. **Plano del corte continuo:**
   - Va de 0,31× a 0,42× y a 0,62×: amago, apoyo a cámara lenta y corte acelerando.
   - Termina con el corte al ~60 %.
3. **Plano del premio:**
   - Empieza **en el mismo instante de la jugada y con la misma cámara** con que acaba el corte.
   - La cámara se queda quieta 0,1 s y luego gira en 1,6 s (con suavizado) hasta el ángulo bajo de finalización, mientras O2 sigue corriendo.
   - No hay corte de cámara ni fundido.
4. **Flecha:**
   - Empieza a dibujarse cuando O2 arranca, con la punta justo delante de él, y se va consumiendo bajo sus pies.
   - Continúa en el plano siguiente hasta la recepción.
   - La reacción de X2 se ve en rojo desde su giro.
5. **Pase:** en "One pass" el balón está en el aire. La recepción y la bandeja ocurren en "An easy finish".

## Otras mejoras

- **X2 en el gancho:** mira a O2 sin la postura de defensa mientras se desliza, que provocaba la zancada abierta. La postura de defensa vuelve en la negación.
- **Final de la lectura:** en vez de una pausa muerta de 0,7 s, hay un empuje lento de cámara.

## Control de calidad realizado

- **Dos renders de diagnóstico** del tramo 11,8–18,7 s, a media resolución, revisados cada 0,2 s. El segundo se hizo tras alargar el movimiento de cámara.
- **Análisis de movimiento fotograma a fotograma** del vídeo final:
  - En 12–16 s no hay ningún fotograma estático (diferencia mínima 0,52, media 4,44).
  - Las únicas pausas son las intencionadas: el congelado de la lectura (6,3–10,0 s, con cámara en movimiento) y la pausa de 0,2 s antes del rebobinado.
- **25 fotogramas del vídeo final revisados a mano:** gancho, error, lectura, poste alto, corte, transición, pase, recepción, bandeja, repetición y bucle.
- **Comprobaciones técnicas:** 714 fotogramas, 30 fps, 1080×1920, sonoridad y pico verificados con ffprobe y ebur128.
- **Subtítulos:** las mismas palabras y tiempos que la voz.

## Limitaciones

- Sigue sin haber Unreal ni la biblioteca de 758 animaciones; el motor es el mismo.
- Al rebobinar hasta el primer plano, el balón cruza la imagen unos fotogramas. Es intencionado y dura menos de 0,5 s.
