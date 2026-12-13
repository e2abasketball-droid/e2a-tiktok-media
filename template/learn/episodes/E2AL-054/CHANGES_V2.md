# E2AL-054 V2 — cambios (auditoría C-054-1..2, 13 dic 2026)

Base: rama claude/project-thread-zefx9f desde mgxks2 ea4fd0a2 (reglas SYS compartidas de la 017). Misma voz, mismo audio V1 (copia del flujo AAC).

| Punto | Cambio | Resultado |
|---|---|---|
| C-054-1 m6-nodeep (P2) | arc 4.6 → 4.0 (tope SYS-2 pista completa) y saque 2.15 → 1.8 s. Con arc 3.8 a 2.15 s el balón volaba a 17.6 m/s | apex renderizado 5.75 → 3.41 m; 15.4 m/s en 18.4 m (test-play marca > 14, misma excepción que 019 V2); el receptor sigue solo (defensor más cerca 3.6 m, D5 6.6 m) |
| C-054-1 m4-lost | arc 4.2 → 3.6 | 3.93 → 2.91 m |
| C-054-1 m5-gamble | tope de pase de playkit (SYS-2) | 3.12 → 2.95 m |
| SYS-1 3 segundos | c8-half O5 poste x 2.4 → 2.8 (fuera de la zona); g3-wrong la penetración termina en y 6.3 y la bandeja arranca ahí | three_sec_audit 2 rachas → 0; validate 210/210 |
| SYS-7 / SYS-3 | bloques de tiempo de lectura y de rótulos que no tapan el balón en _gen (como 017); 6 rótulos acortados; 2 rótulos suben arriba (193.97, 203.33) | 4 destellos de corrección del repaso de errores (262–276 s) siguen por debajo del tiempo de lectura: los marca la voz |
| C-054-2 mezcla (P4) | sin cambios: audio V1 idéntico (voz 9.35 dB sobre música), pendiente de escucha del dueño | −14 LUFS se mantiene |

Validadores: validate 210/210, validate_pb 0 fallos, three_sec 0, test-play 334/336 (2 = el saque largo de m6), ball_contact 0, ballgrip 0, ballhandling 2 SHORT (m4/m6: 1.43 y 1.65 m por bote en carrera, límite de playkit.layup), pass_apex máx 3.41 m. Duración y cortes idénticos (359.984 s).
