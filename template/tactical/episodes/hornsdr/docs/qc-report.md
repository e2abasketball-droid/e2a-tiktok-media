# Informe QC (V1, 2026-12-01)

## Baloncesto — `tools/hornsdr_validate.py`: PASS 81 / 2 WARN / 0 FAIL
Dos ramas con el mismo inicio (divergencia owner 3,058 s; decisión 2,75 s). HORNS en el primer fotograma (O1 arriba, O4/O5 en los codos, O2/O3 en las esquinas). Bloqueo de O5 a X1, X1 persigue, X5 sube a contener, O5 continúa, O4 sale y arrastra a X4. Lectura A: X2 se queda → pase pocket (línea abierta) y bandeja. Lectura B: X2 marca al rodador → la esquina se abre DESPUÉS de que X2 se va (`x2_left_corner` 3,17 s antes que `corner_open` 3,34 s) → pase por encima viable, recepción y tiro. WARN: aceleración de O1 14,8 m/s² (límite 20). `test-play`: 15/15 y 16/16.

## Motor — `scripts/qc-tactical3d.mts`: 25/27
Las dos no-PASS son de diseño: duración genérica 30–40 s (el vídeo dura 50,87 s porque la toma es esa, sin relleno) y el salto de cámara del corte de bucle en 50,2 s (el último segundo rebobina hasta el fotograma 0 del gancho). Pies sin deslizar (0,0 mm), cámara nunca detrás del tablero, jugadores destacados dentro del encuadre.

## Textos — `scripts/qc-bounds.mts`: PASS (509 fotogramas, 3.096 cajas, 0 violaciones)
Subtítulos, pestañas READ 01/02, sellos, pines, títulos y Tactical Snapshot dentro de la zona segura de Reels/TikTok/Shorts. (El primer render se corrigió por esto: subtítulos a y=1340 y pestañas a y=232.)

## Vídeo — `scripts/qc-video.py`: PASS · `qc-floor-flicker.py`: 1.523 fotogramas, 0 malos, 0 parpadeos, 0 caídas
Aviso esperado: corte en 50,2 s = transición de bucle.

## Audio
Master: −14,8 LUFS, LRA 2,7, pico real −1,8 dBTP. Trial: −14,7 LUFS, −1,8 dBTP (misma toma, EQ de voz). Sin botes de balón, sin SFX. Música propia (ver `licencia-musica.md`).

## Archivos finales
| Archivo | Formato | Duración | Notas |
|---|---|---|---|
| e2a-horns-defensive-reads-v1-social.mp4 | 1080×1920, 30 fps, H.264 CRF 23, AAC 48 kHz 256k | 50,87 s | SSIM 0,98 frente al render CRF 18 (CRF 23 para caber en el almacenamiento del proyecto) |
| e2a-horns-defensive-reads-v1-trial.mp4 | igual | 50,87 s | zoom 3 %, grado, EQ de voz; SSIM 0,63 frente al master |

## Limitaciones conocidas
- 50,9 s en vez de 55–62 s: el brief pedía no rellenar; la toma de Nathaniel dura eso.
- El pin "TRAILS" aparece ~0,3 s después de la palabra (solo se muestra cuando el validador confirma que X1 persigue).
- "STAYS HOME" se apoya en `x2_home` (X2 en su sitio) hasta que el validador confirma `x2_stays`.
- Sin CTA "DM US CONTENT": el cierre del dueño está fijado en FOLLOW E2A.
