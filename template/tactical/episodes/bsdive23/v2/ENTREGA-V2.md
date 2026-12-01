# ENTREGA V2 — DESTROY THE 2-3 ZONE: BASELINE BACKSCREEN DIVE (2026-12-02)

Estado: entregado, **NO publicado ni programado**. V1 se conserva intacto.

Único cambio: en la apertura los atacantes se pasan el balón siguiendo la flecha roja de V1.
- Flecha 1 (O1→O3, aparece a 0,55 s): pase de pecho O1→O3, suelta a 0,55 s, recepción a 0,92 s (13,3 m/s).
- Flecha 2 (O3→O4, aparece a 0,95 s): O3 recibe y suelta a 0,98 s, O4 recibe a 1,38 s (12,9 m/s).
- O4 aguanta mientras se ven las flechas; luego el balón vuelve O4→O3 (2,95→3,38 s) y O3→O1 (3,45→3,93 s), sin flecha, para que O1 tenga el balón como en V1.
- O1 retoma el bote con la misma cadencia y fase que V1 (clave opcional `clockFrom` del motor): desde 4,3 s el balón es idéntico a V1 (< 2 mm).

Lo que NO cambia: audio (stream copiado bit a bit, mismo MD5), duración 45,43 s, 1.359 fotogramas, 1080×1920, 30 fps, gráficos, flechas, cámaras, subtítulos, CTA.
Fotogramas 0–416 re-renderizados; desde el 417 (el rebobinado "SAME MOMENT · BACK LINE" que ya existía en V1) es el metraje original de V1 (PSNR ≥ 42,6 dB, solo ruido de re-encode, CRF 20 como V1).

QA: test-play 28/28 (carriles de pase abiertos ≥ 1,8 m de cualquier defensor, velocidades 10–13 m/s, receptor parado al recibir, un solo balón, sin teletransportes).
Nota: los defensores y atacantes giran el cuerpo hacia el balón mientras circula (orientación automática del motor); sus posiciones no cambian.
