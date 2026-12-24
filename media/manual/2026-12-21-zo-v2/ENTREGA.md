# E2A Zone Overload · V002 (corrección defensiva + audio) · NO PUBLICADO

Encargo del propietario, 21 dic: corregir solo el movimiento ofensivo de O1, el movimiento defensivo del defensor bajo izquierdo (X3) y el volumen de la música. Todo lo demás es igual que en V001: hook, títulos, narración, personajes, pista, cámaras, transiciones, final y CTA. Duración 38,6 s.

## Archivos
- `E2A_Zone_Overload_V002_MASTER.mp4`: 1080×1920, 30 fps, H.264 20 Mbps, AAC 320k (la misma exportación que V001).
- `E2A_Zone_Overload_V002_CLEAN.mp4`: sin subtítulos.
- `E2A_Zone_Overload_V002_COMPARACION_TRAYECTORIAS.png`: vista cenital de V001 y V002 con las trayectorias de O1 y X3.
- `E2A_Zone_Overload_V002_ANTES_DESPUES_FOTOGRAMAS.jpg`: el vídeo a 10,4, 11,6, 12,6 y 13,6 s en V001 y en V002.
- `E2A_Zone_Overload_V002_CONTACT_SHEET.jpg`, `E2A_Zone_Overload_V002_MASTER.srt` (la narración no cambia), `qc_audio_gate.md`.
- V001 se conserva sin tocar en `/mnt/project-files/tactical-studio/E2A_ZONE_OVERLOAD/V001/`.

## Cambios
1. **O1**: usa el bloqueo step-up y ataca en vertical, ligeramente en diagonal hacia el aro. Ya no abre hacia la banda y para unos 2,8 m antes, a la altura del poste bajo alto (y 5,0 m; en V001 llegaba a y 2,2 m). Frena de forma progresiva y mantiene el bote vivo frente al defensor hasta el pase de pique al corte de O3.
2. **X3 (defensor bajo)**: arranca desde su sitio de la 2-3 cuando O1 supera la primera línea. Sale hacia delante, directo al balón (1,08 m, casi vertical), y se planta entre O1 y el aro a unos 1,07 m. Hace los primeros pasos explosivos y después pasos cortos defensivos: flexionado, pecho hacia O1, brazos activos y frenada progresiva. Ya no se desliza hacia la banda.
3. **Dependientes**: O4 bloquea un poco más a la derecha (PIN_MID -0,6) para que X5 no tape el pase. El timing de bloqueos, corte, pase, recepción y bandeja es el mismo que en V001 (corte 3,97, pase 4,99, recepción 5,61). La segunda lectura (X3 se queda) usa la misma trayectoria nueva de O1 y termina en tiro tras bote.
4. **Gráficos**: la flecha cian de X3 va ahora hacia delante. LOW DEFENDER, los círculos, las coberturas y el espacio liberado se han movido a las nuevas posiciones (3D anclado al jugador, sin parpadeo).
5. **Música**: la misma canción, edición y automatización, a **−4 dB** respecto a V001. El margen voz/música pasa de 12,4 a 16,4 LU. Se mantienen la subida suave en las pausas y en el final.

## QC
- Validadores: zo_validate 55/55 y test-play 30/30 (aceleraciones, solapes, carril de pase, bloqueos legales). X3 avanza ≥ 0,8 m hacia delante y queda más cerca del aro que O1. Carril de pase: X3 a 0,72 m y X5 a 0,91 m.
- Orientación revisada en tomas cercanas: X3 tiene el pecho hacia O1 durante y después del paso.
- Parpadeo del suelo: 0 fotogramas malos en 1158.
- Audio: −14,1 LUFS, TP −1,9 dBTP, gate PASS. La voz es bit a bit la misma toma (sha aa27d9b4…).
- STT real (Scribe) de los últimos 10 s del master: coincide exactamente con el guion.
- Créditos: 55 (solo el STT). Voz y música sin regenerar.
- Pendiente: escucha humana y revisión del entrenador.

## Nota
La carpeta compartida del proyecto (`/mnt/project-files`) rechazó escrituras ("No space left on device"), así que esta entrega va en la rama `claude/project-thread-cjfmqm` del repo de media.
