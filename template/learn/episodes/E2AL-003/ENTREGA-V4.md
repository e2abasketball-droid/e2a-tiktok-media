# E2AL-003 The Spain Pick and Roll — V4 (revisión del propietario, 15 dic 2026)

**Estado:** entregado, NO publicado. Máster en `e2a-learn-masters`, PR #110 (sustituye al V3 en `e2al-003/`).
- Archivo: `E2AL-003_The-Spain-Pick-and-Roll_16x9_1080p_master_V4.mp4`
- sha256 `5a636ab46981b74977359a5cdd24d0f53e8e5d0dcd35a6bb46adfab655de61da` (verificado desde un clon limpio)
- 1920×1080, 30 fps, 10452 fotogramas, 348,4 s, H.264 CRF 16
- Audio: el del V3 copiado sin recodificar (md5 del flujo idéntico). Misma toma de Nathaniel, 0 créditos.
- −14,8 LUFS, pico real −1,5 dBTP, LRA 3,9 LU; 0 negros, 0 congelados, 0 parpadeos de un fotograma.
- El V3 sigue en el historial de git y en la copia de Drive.

## Los 4 errores
| # | Momento | Estado | Causa raíz | Solución |
|---|---|---|---|---|
| 01 | 0:06, 0:20 | Corregido | El motor V3.3 orientaba siempre al atacante según su trayectoria: en los pasos lentos de amago y en el bote de retroceso daba la espalda al aro. | Opción `v33faceUp` del motor: el que tiene el balón lejos del aro y a ritmo lento se desplaza lateralmente o de espaldas manteniendo el pecho al aro; en carrera rápida abre el pecho hacia el aro. |
| 02 | 0:48 | Corregido | A O5 se le asignaba automáticamente una animación antigua enlatada (`screen-roll`) que no seguía su trayectoria ni el balón: el balón le pasaba de largo y volvía, y giraba antes de tirar. Además el punto de la bandeja estaba debajo/detrás del aro. | `v33autoClip=false` (O5 lo dibuja su propio cuerpo V3.3, sincronizado con el balón) y bandejas terminadas delante del aro en r1, c5-drop, c5-switch/g2 y c5-slip. |
| 03 | 2:50 | Corregido | Un disco blanco de "espacio libre" (destino del pase) pasaba por debajo de X2 mientras se decía "Deep Drop". | Disco eliminado. El único círculo blanco es el de X5, junto a la etiqueta DEEP DROP y sincronizado con la narración. |
| 04 | 4:21 | Corregido | Misma causa que el 02: la animación enlatada seguía rodando más allá de la parada y saltaba de vuelta. | Con su cuerpo V3.3, O5 frena y se queda dentro del círculo STOPS EARLY. |

## Errores repetidos encontrados y corregidos
Auditoría por fotograma de las 20 jugadas (`learn/tools/motion_audit33.mts`, nueva): **38 defectos en V3 → 0 en V4**.
- Orientación de espaldas al aro (FACE): 19 jugadas.
- O5 dibujado por la animación antigua (PLAN, origen de 02 y 04): 17 jugadas.
- Giro brusco entre recepción y tiro (SPIN): 2 jugadas (c5-switch y g2).
También comprueba deriva, saltos, balón que pasa de largo, recepción y balón fuera de la mano: 0 en V4.
Otras comprobaciones: validate_man 299/299, ball-handling 0, 3 segundos 20 PASS, rótulos que tapan el balón 0, saltos de edición 0.

## Revisión visual (render real)
- 0:06, 0:20, 0:48, 2:50 y 4:21 a resolución completa.
- Vídeo completo a 1 fotograma por segundo (349 fotogramas).
- Todas las finalizaciones de O5 a 5 fps: 0:45–0:51, 2:15–2:21, 2:52–3:01, 3:06–3:14, 3:15–3:20, 5:07–5:11, 5:13–5:19.
- No es una revisión fotograma a fotograma de los 10452 fotogramas: el resto lo cubren las auditorías automáticas.

## Limitaciones / pendiente
- Rótulos superiores (p. ej. "SLIPS", "SEALS") quedan a veces sobre el tablero, como en V3 (no se tocaron).
- Tras la bandeja de 05-drop, O5 se queda bajo el aro mientras se explica "if he stays deep" (la jugada termina ahí, como en V3).
- Los cambios de motor son opcionales (no cambian el resultado por defecto de otros vídeos). El hilo de 004 reutiliza la misma corrección.

## Archivos
- Aquí: `stills/antes_despues_*.jpg` (V3 izquierda, V4 derecha), dos hojas de finalizaciones a 5 fps, `E2AL-003_contact_sheet_V4.jpg`, `E2AL-003_spain-pick-and-roll.en.V4.srt` (igual que V3: mismo audio), `qc/` (probe, loudness, auditorías V3/V4).
- Código (e2a-tiktok-media, rama `claude/project-thread-e72xs3`): f84af62f (motor: `compile33.ts`, `library33.ts`, `player3d.ts`, `motion_audit33.mts`), 1b6a5017 (jugadas, edición y herramientas de E2AL-003).
