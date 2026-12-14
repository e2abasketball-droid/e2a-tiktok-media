# E2AL-056 V2 — cambios (auditoría C-056-1..3, 14 dic 2026)

Base: e2a-tiktok-media rama claude/project-thread-kzgpog desde zefx9f e79daabd (054 V2, reglas SYS compartidas) + cherry-pick del commit final del V1 787f3c4c (faltaba en la fuente auditada d15e600; con él, los props del V1 se reproducen idénticos). Misma voz, mismo audio V1 (copia del flujo AAC).

| Punto | Cambio | Resultado |
|---|---|---|
| C-056-1 07-lowman (P4) | 'BACKDOOR!' (llamada de X4) y 'STEPS IN FRONT' se muestran uno detrás de otro (SYS-3): la llamada se dibuja a mano hasta 0,35 s antes del paso al frente | BACKDOOR! 1,45–2,60 s del plano, STEPS IN FRONT 2,72–4,33 s; 0 solapes del mismo jugador (qc/C-056-1_lowman_check.jpg) |
| C-056-3 pases (P3) | tope SYS-2 de playkit al regenerar plays.py: solo cambian e2al56-mnorecover (11-7a) y e2al56-g3 (12-g3): vuelo 1,19 → 0,78 s | apex 3,3–3,45 → 2,45 / 2,48 m; la edición se adapta sola (repetición del juego 3 un poco más larga) |
| C-056-2 mezcla (P4) | sin cambios, pendiente de escucha del dueño | audio V1 idéntico bit a bit |

Validadores: validate_dho 378/381 (2 errores enseñados + hedge O5 2,96 s en la zona con la regla de margen 2,8 s; three_sec_audit 0 rachas > 3 s), pass_apex 25 pases, máx. 2,48 m, ball_contact 0. Duración, cortes y SRT idénticos al V1 (360,132 s).
Sin tocar (fuera de la auditoría, ya en el V1): test-play marca 2 pases cortos suaves (5,7–5,8 m/s) y los tiros contestados de los juegos 1 y 2 (a propósito); ballgrip marca un salto del balón en el handoff a 2,29 s en hedge/g3/mnorecover.
