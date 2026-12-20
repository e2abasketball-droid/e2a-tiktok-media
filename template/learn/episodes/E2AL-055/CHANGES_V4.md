# E2AL-055 · V4 · Correcciones del propietario (20 dic 2026)

**No publicado. Pendiente de revisión.** Integra también los rótulos SYS-7 de la V3 (carpeta V3_SYS7, capa de rótulos idéntica).

## Archivo
- `E2AL-055_Press-Break-Using-the-Inbounder_16x9_1080p_master_V4.mp4` — 10.688 fotogramas, 356,357 s (= V2), 1080p30 H.264.
- sha256 antes de subir: `16cbf86f5ceb4a31f67358c27bc9c207be3b58d4e7f88f3e7df35674a48fbd0f` (la carpeta del proyecto puede añadir una caja C2PA y cambiar el sha; los fotogramas no cambian).
- Audio: flujo AAC del máster V2 copiado bit a bit (md5 795ca83c226ced780ee4b72e25c416b6). −14,9 LUFS, pico −2,8 dBFS. Misma voz Nathaniel, 0 créditos.
- SRT: el de V2 (la narración no cambia).

## 1. Piernas de los defensores (4:03–4:07, 5:02, 5:10–5:12 y todo el vídeo)
- Las 22 jugadas usan el arreglo de piernas del motor (v33legs, el mismo del Learn 006 V4): sin pies plantados detrás de la cadera (caídas), sin giros de 180° en cada desplazamiento, pie de apoyo que pivota.
- El defensor que ya ha llegado a su sitio se queda en postura defensiva estable: el balanceo de 0,4 m cada 0,5 s pasa a un ligero cambio de peso de 0,12 m cada 1,4 s.
- Auditoría de piernas (tiempo de jugada que se ve en el vídeo): V2 757 defectos → V4 265. En "standing in the passing lane" (4:03–4:07) y posesión 2 (5:02, 5:10–5:12): 0 caídas, 0 hundimientos, 0 giros, 0 torsiones. Lo que queda en todo el vídeo son cruces de pies cortos (1–4 fotogramas) y algún deslizamiento de un fotograma.
- Comparación: `qc/piernas_V2_vs_V3.jpg` (arriba V2: defensores en el suelo; abajo: postura estable).

## 2. Inbounder después del bloqueo
- Jugada del bloqueo al jugador con balón (07 "legal screen", 07 "ball", 08 man-to-man, posesión 3 en vivo y repetición): el inbounder bloquea, el del balón ataca hacia el medio y el inbounder se abre hacia atrás y hacia la banda que ha quedado libre (de 3,0/23,8 a 5,9/22,9 m), a ~6 m del que penetra, con línea de pase limpia. En la posesión 3 sigue de apoyo por ese mismo lado.
- Gráficos: flecha discontinua dorada de su apertura y rótulo "POPS BACK TO THE OPEN SIDE" (07 y repetición de la posesión 3).
- Narración: ya decía "pops back as the outlet" sin hablar del centro, así que encaja sin cambios.
- El bloqueo para otro receptor (07 "receiver") no cambia: ahí el del balón no penetra.

## Validación
- validate 219/220 (igual que V2), inbounder FIBA 133/133, 2-2-1 36/36, man 82/83, test-play 418/418.
- validate_pb "defensa activa": 13 avisos NUEVOS a propósito: la regla antigua pedía que ningún defensor se quedara quieto; la orden de hoy es que se quede estable.
- Fotogramas del máster: `qc/master_V4_stills.jpg`.

## Código
- Repo de medios, rama `claude/project-thread-49m3xk` (desde V2 tf1cdn). No se ha subido nada a e2a-learn-masters (aviso del coordinador).
