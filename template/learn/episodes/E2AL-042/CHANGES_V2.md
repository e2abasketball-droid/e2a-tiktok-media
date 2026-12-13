# E2AL-042 V2 · CHANGES (13 Dec 2026)

**Estado:** entregado, SIN PUBLICAR. Máster en e2a-learn-masters PR #92 (sustituye al V1; no fusionar sin OK del propietario).
https://github.com/e2abasketball-droid/e2a-learn-masters/pull/92

## Correcciones
- **C-042-1 (P1, 3 segundos):** el poste alto está ahora en la línea de tiros libres (0, 6.05), encima de la zona, en todas las jugadas de poste alto (00-five, 02-up, 05-*, 07-five, 10-g1, 10-r1). O1 y O5 ya no arrancan dentro de la zona (g2, tslip, swclean, cross). Auditoría 3 s (zona FIBA + pie): 11 rachas > 3 s en V1 → 0 en V2.
- **C-042-2 (P3, 09-4a):** el poste alto "estático" (ejemplo malo) está quieto en la línea de tiros libres, fuera de la zona: sin estancia de 3 s. X5 delante de él.
- **C-042-3 (P4, SYS-7):** tiempo de lectura (palabras / 3,3 + 0,6 s) en todos los rótulos: 13 rótulos acortados o fusionados; SYS-3: 1 rótulo pasa arriba para no tapar el balón.

## QC
- validate_tri 580/580 · test-play 519/519 · contacto balón-cuerpo 0 · ballgrip 0 · ballhandling 0 · ápice máximo de pase 2,62 m (límite 3,4).
- Vídeo 1920×1080, 30 fps, 10.155 fotogramas, 338,5 s (mismos cortes que V1). Audio V1 copiado sin recodificar (idéntico bit a bit): −14,5 LUFS, pico −2,4 dBFS.
- Negro 0 · congelado solo en la tarjeta final (332,6 s, igual que V1) · SRT 89 subtítulos.
- sha256 V2: `fa265667db189336a6ddc351c415b00e523d453fa4e8715390d2454e83da2ef3`
- Código: e2a-tiktok-media rama `claude/project-thread-o8sto0`. Informes en `qc/`.
