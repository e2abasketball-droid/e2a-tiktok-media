# Destroy the 2-3 zone · Baseline backscreen dive — V3 (2 dic 2026)

**Único cambio respecto al V2:** el base (O1) ya no corre con el balón en las manos tras recibir el último pase de la introducción. Recibe, bota enseguida y ataca botando hasta la recogida para el pase picado, igual que en el V1.

## Causa raíz (motor, no síntoma)
- La jugada ya tenía el bote vivo programado desde la recepción (3,925 s → 12,75 s).
- El fallo estaba en el compilador de brazos del motor V3.3 (`src/t3d/realism-v3-3/library33.ts`). Cada recepción añade la secuencia reach → give → pocket (+0,42 s). Esa clave «pocket» quedaba DESPUÉS de la clave «dribble», que empieza en el mismo instante.
- Resultado: los brazos, y con ellos el balón, se quedaban en el pecho hasta la recogida (unos 8,8 s de jugada). En el V1 no había recepción (O1 empezaba con balón), por eso el V1 botaba bien.
- Corrección: si una recepción va directa a un bote vivo, la secuencia es reach → give → dribble a +0,1 s, sin «pocket». Solo afecta a recepciones seguidas de bote en el mismo instante, que antes eran justo el fallo.

## Qué cambia y qué no
- Fotogramas 0–104 y 417–1358 copiados del V2, sin tocar. Los fotogramas 105–416 se han re-renderizado con la misma jugada, cámaras, gráficos y subtítulos.
- PSNR contra el V2: ≥ 44 dB antes de la recepción y desde el rebobinado (13,9 s); de media 40 dB en el tramo corregido.
- Audio copiado bit a bit (MD5 f9c8c31a…, idéntico a V1 y V2): misma voz, música y mezcla.
- 1.359 fotogramas, 1080×1920, 30 fps, 45,4 s.
- Sin cambios en el gancho, la voz, la jugada, las flechas, los gráficos, el CTA ni la duración.

## Revisión
- Bote visible y rítmico mientras O1 sube a la parte alta (7,4–10,9 s) y en el plano del bucle de 4 (10,9–13,9 s); en el V2 llevaba el balón en el pecho.
- Entre la recepción (3,9 s) y el inicio de su movimiento (7,5 s), O1 bota parado; en ese plano general el balón queda tapado por su cuerpo, igual que en el V1 aprobado.
- Transición al rebobinado «SAME MOMENT · BACK LINE» sin salto (mismo corte que el V2).
- Vídeo completo revisado.

## Archivos
- `e2a-23-baseline-backscreen-dive-v3-master.mp4`
- `comparacion-v2-v3-entrada.mp4` (V2 a la izquierda, V3 a la derecha, 3,5–12,9 s, sin audio)
- El V2 se conserva.

No publicado ni programado.
