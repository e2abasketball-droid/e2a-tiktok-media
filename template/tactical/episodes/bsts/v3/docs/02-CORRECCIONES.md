# BSTS V3 · 02 · Correcciones aplicadas

Jugada nueva `tactical/specs/_gen-bsts-v3.py` → `plays/bsts-v3.json` (V1 `bsts.json` y V2 `bsts-v2.json` intactas).

## Primer pase (target-aware passing, cuerpo completo)
- O1 se coloca antes en su punto de pase (3,1, 9,55) y el receptor en el ala (5,3, 7,6): pase de ~3 m, no 1,9 m.
- Bote → **recogida al bolsillo 0,45 s antes del pase** (gather) → **paso hacia el pase** (0,3 m en dirección a O4) → pase de pecho.
- Una sola orden `face O4` continua desde el inicio hasta el mano a mano (se eliminó el hueco de 0,4 s en la suelta).
- Se eliminó la deriva lateral de O1: sigue a su pase.
- Resultado: tronco 8° (16° 0,2 s antes) y **caderas/pies 0° / 0° / 5°** respecto a O4 (V2: 21° tronco, 58–63° piernas).
  qc-realism: desaparecen los picos de muñeca previos al pase y el balón dentro del brazo.

## O4 · STATIONARY_HANDOFF_HOLDER
- O4 recibe **en el mismo punto del mano a mano** (HO = punto de recepción), fija los pies y espera en postura activa
  (el rig mantiene ajustes pequeños de pie y tronco, no es una estatua). **Sin bote, sin desplazamiento**.
- Balón: `hold` en bolsillo desde la recepción → presentación → entrega `handoff` (fotograma de transferencia con un solo dueño).
- O4 solo se va **después** de la entrega (clear-out sin balón hacia la izquierda).
- Contrato escrito en la jugada (`contracts.stationaryHolder`) y validado: desplazamiento ≤ 0,15 m, velocidad ≤ 0,35 m/s,
  nada de movimiento > 0,5 m/s hasta 0,05 s después de la entrega → **PASS**.

## O1 · llegada, recogida y salida legal explosiva
- O1 llega sin balón a 2,3 m/s, recoge en el mano a mano, primer bote 0,16 s después de la entrega (balón en el suelo a 0,37 s),
  2 botes, pico 4,29 m/s (+1,4 m/s), parada deportiva en 0,63 s y lista para pasar (sin volver a botar).

## X1 y defensa
- X1 con Defensive Recovery V3: siempre por el lado del aro de O1 (proyección mín. 0,72), separación estabilizada 1,1–1,28 m,
  recupera en 0,2 s, sin quedarse quieto, sin atravesar cuerpos.
- X4 en ayuda (sag a 4,25, 6,5) durante el mano a mano en lugar de amontonarse encima de O4.
- Los 5 defensores: nunca quietos ≥ 0,8 s en juego vivo (gates) ni > 1,5 s (validador).

## Lo que NO se cambió a propósito
- Pantallas, corte, lob y finalización: la misma jugada validada en V2 (bloqueo ciego, X5 de espaldas, ayuda tarde, bandeja).
  La sincronía pantalla → corte se ajustó **en la edición**, no en el baloncesto (brief).
- Voz: la toma V2 se reutiliza tal cual (0 créditos).
