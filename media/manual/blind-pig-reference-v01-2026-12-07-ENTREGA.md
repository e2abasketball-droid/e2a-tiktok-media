# E2A_BLIND_PIG_REFERENCE_ACCURATE_V01 — Entrega (7 dic 2026)

Estado: **ENTREGADO, SIN PUBLICAR**. Nada programado en Metricool.

## 1. Posesión elegida y tiempos
Referencia `ScreenRecording_12-07-2026 01-05-50_1.mp4` (Drive 1Aotp8i778fJiwXc-XS4LAyVVn5ajnFTh), 4 clips. Máster = clip 2 (MSU–Duke), **16.0–25.9 s**.

## 2. Por qué
Es la más limpia de las cuatro. Se ve el corte entero y no hay bloqueo que lo confunda. El bloqueo escalonado previo (9–15 s) queda fuera.

## 3. Secuencia exacta reproducida
1. O1 con balón en el slot derecho.
2. X2 niega a O2 en el ala.
3. O4 flashea del poste bajo al poste alto.
4. O1 pasa a O4, que recibe y se gira.
5. O2 vende hacia fuera, apoya (plant) y corta backdoor por detrás de X2.
6. O4 da un pase picado y O2 hace la bandeja.

En el partido real el pase backdoor no llegó a darse (solo aparece telestrado). Como elegiste, aquí se da el pase y se termina en bandeja (supuesto S1). Detalle en `01_REFERENCE/RECONSTRUCTION_SHEET.md`.

## 4. Reutilización
La producción de Blind Pig del 20 nov **no se ha tocado**. Su jugada no se reutiliza porque O1 estaba en el slot contrario.
Sí se reutiliza:
- el motor qy77tc;
- catchV2;
- turnSteps;
- la Tactical Master Camera de Box Elevator V3.

La jugada nueva es `blindpig-ref-a`.

## 5. Guion final (Nathaniel, 1 toma, 549 cr)
"STOP fighting for the pass! When your defender denies you, punish him with this. This is the Blind Pig Action. Watch the defender denying the wing. Instead of forcing the pass, move the ball to the high post. Now watch the cutter. He plants, changes direction, and attacks behind his defender. The high post reads the cut and finds him at the rim. Wide open. Don't fight the denial. Read it. Go backdoor."

## 6. Correcciones de animación
- **X1:** desplazado hacia la banda para que la línea de pase O1→O4 sea limpia (antes pasaba a 0,31 m).
- **X4:** ahora persigue a 1,5 m tras la recepción; antes iba pegado a O4.
- **Velocidad del corte:** fijada en 5,6 m/s (realista).
- **Cámara del backdoor:** más cerrada sobre O2/X2.
- **Anillo rojo de X2:** se quita mientras X2 se mueve, porque se desalineaba de los pies. Se mantiene la ruta roja.

## 7. Validación de apoyos y defensa
Validadores en verde:
- test-play: 24/24;
- qc-catch: PASS;
- qc-contact: PASS, holgura mínima 0,142 m;
- qc-players3d: PASS;
- parpadeo del suelo: 0.

He revisado a resolución completa los fotogramas clave: negación, recepción en poste alto, apoyo, corte, pase, bandeja, recap y los dos empalmes.

## 8. Bloqueos
**Ninguno.** No hay bloqueos inventados ni en la referencia ni en la animación.

## 9. Duración
31,3 s (1080×1920, 30 fps, H.264/AAC). Sonido: −14,9 LUFS, pico −1,8 dBTP. Trial: −15,2 LUFS, SSIM 0,64.

## 10. Ruta del MP4
Almacenamiento del proyecto lleno: MP4, trial, portada y SRT en el repo e2a-tiktok-media, rama claude/project-thread-92imxi, media/manual/blind-pig-reference-v01-2026-12-07{,-trial}.mp4 (commit 6ab806d).

## 11. Proyecto editable
Repositorio e2a-tiktok-media, rama `claude/project-thread-92imxi` (commit fd12321).
- Jugada: `template/tactical/specs/_gen-blindpig-ref.py`
- Episodio: `template/tactical/episodes/_gen-blind-pig-ref-reel.py`
- Audio y voz: `template/tactical/episodes/blind-pig-ref/`

## 12. Problemas pendientes
- Dura 31 s en vez de 35–45 s: es el ritmo natural de la toma y no se ha estirado.
- La flecha del título del recap se ve algo pequeña.
- En el hook, el anillo rojo de X2 queda unos centímetros por delante de sus pies.
- La portada lleva el subtítulo "WHEN YOUR DEFENDER" quemado.

## 13. Título YouTube Shorts
STOP Fighting for the Pass: The Blind Pig Backdoor 🏀

## 14. Caption de Instagram
Your defender is denying you? Stop fighting for the ball. 🛑
Move it to the high post, plant, and go backdoor. That's the Blind Pig Action. 🐷🏀
Save it for your next practice and tag your point guard. 👇
#basketball #basketballcoach #basketballIQ #backdoor #blindpig #E2ASports

## 15. Portada
Fotograma congelado del hook: título "STOP FIGHTING FOR THE PASS", carril rojo y X roja sobre la negación (`_cover.jpg`).
