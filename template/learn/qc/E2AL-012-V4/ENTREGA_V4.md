# E2AL-012 «The 3-2 Zone Defense» — V4 (20 dic 2026)

Máster: `E2AL-012_The-3-2-Zone-Defense_16x9_1080p_master_V4.mp4` · 7:46 (466,17 s, 13.985 fotogramas, 1080p30) ·
-14,8 LUFS, pico -1,4 dBFS · sha256 2c55d185df8a011d61cc9f4c907d3f908bbf1f9eff9076de696a65b61c74b4d8 (la copia en la carpeta puede llevar caja C2PA y otro sha).
NO PUBLICADO. Se mantiene el proyecto original (V3): solo cambian 2:45–3:24 y 6:41–6:57; el resto del vídeo es la V3 copiada sin recodificar.

## 1. 3:10 High post
- Durante el pase X1 cierra la línea balón–receptor (llega por el lado del aro del carril de pase, mano en la línea).
- Al recibir, X1 presiona entre el poste alto y el aro (~0,9 m, de cara a él): protege el acceso al aro.
- Los dos aleros cierran a los codos en posición de ayuda (etiquetas READY TO HELP); los bajos se quedan en casa.
- Lectura «Drive»: si O5 gana ventaja, X3 salta a la ayuda y para el balón; pase a su hombre (O2) y X1 hace el X-OUT; X3 cae dentro.
- Narración nueva (Nathaniel, un parche de 69 créditos): «If it gets in, X1 pressures and protects the rim. The wings are ready to help.» y «Drive? The wing helps. X-out.» Rótulo: «X1 BETWEEN THE BALL AND THE RIM / the wings are ready to help».

## 2. 6:55 Esquina → short corner (posesión 2, a velocidad real y en repetición)
- X4 sale al receptor del short corner y le disputa el tiro; X3 rota a proteger el aro (y coge el rebote); X5 se queda con el tirador de la esquina.
- X1 cubre la zona del ala que deja X3; X2 sostiene el lado débil. Etiquetas: OUT TO THE SHORT CORNER → STAYS IN THE CORNER, PROTECTS THE RIM.

## 3. 7:42 Cierre
- «E2A Learn. More than a game.» = audio exacto del VÍDEO 1 (voz reconstruida del proyecto de E2AL-001; su mezcla coincide con el máster V7). No se generó nada nuevo.
- La frase arranca 30 ms después del corte a la pantalla final (459,12 s).
- Pista estándar para todos los Learn con problemas de cierre: `E2A_LEARN/OUTRO_ESTANDAR/` y en el repo `template/public/learn/outro/` + herramienta `learn/tools/outro_standard.py`.

## Control de calidad
- Reglas tácticas del episodio 138/138 (nuevas: X1 cierra la línea, X1 lado del aro, aleros listos, X-out, X4/X3/X5 en el short corner). Validador 312/314 (los 2 fallos son de jugadas «error» y ya estaban en la V3). 3 segundos: 0.
- STT real (Scribe) de 3:04–3:23 y del final: texto exacto, sin palabras duplicadas ni pausas largas.
- Diferencia de fotogramas V3↔V4 solo en 185–203 s y 405–417 s. Fotogramas de control en `qc/`.

Código: rama `claude/project-thread-vzmecj` del repo e2a-tiktok-media. Créditos ElevenLabs: 69 (voz) + 166 (STT).
