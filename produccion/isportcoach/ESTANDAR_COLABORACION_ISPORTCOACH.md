# E2A × iSPORTCOACH — Estándar reutilizable de la colaboración (v2, 29 dic 2026)

Plantillas para todos los vídeos de baloncesto 3D de la colaboración. Nació con el prototipo 001 «El arte de crear ventajas»
(V001 28 dic, V002 29 dic). Prototipo privado: nada se publica sin orden explícita del propietario.

## 1. Dos formatos, dos montajes (nunca el mismo montaje recortado)
| | SOCIAL 9:16 (Reels/TikTok/Shorts) | EDUCATIVO 16:9 |
|---|---|---|
| Duración | la que dé el guion a ritmo enérgico (≈ 24–35 s); nunca se inserta silencio | ≈ 40–45 s |
| Voz | toma nueva propia, frases cortas, energía | toma pedagógica (puede ser la de V001) |
| Gancho | acción en el frame 0, voz antes de 0,25 s, título integrado en la acción, sin intro corporativa | casa + posesión, título encima |
| Ritmo | estímulo nuevo cada 1–3 s, sin zooms aleatorios | planos más largos, una idea por plano |
| Subtítulos | grupos cortos, palabras clave en naranja con contorno navy, zona segura (69 % alto) | blancos sobrios, máxima legibilidad |
| Cierre | «ENTIENDE EL JUEGO. MEJORA TU JUEGO.» sobre la última acción, logo ≤ 1,1 s, apto para bucle | tarjeta blanca corta (≈ 2,4 s) |

Código: `tools/gev2/pieces/isportcoach_social.py` (social) y `isportcoach.py --landscape` (educativo, con las opciones V002 del story:
`brand`, `overrides`, `drill`, `pivot`, `moving_shift`, `court`). Capa 2D: `isportcoach_overlay.py` (`plan.style = social2` → estilo social).

## 2. Plantilla de narración
- Español nativo, voz Jaime (ElevenLabs `yUBiFsgmyIvzo44axZ87`, override registrado `narrator_override`). Una toma por vídeo, nunca regenerar.
- Estructura social: gancho (una frase-tesis) → acción (bloqueo) → consecuencia (short roll) → lectura (ayuda) → técnica (RECIBE · ORIENTA · DECIDE) → regreso al partido → frase de cierre.
- Las palabras describen lo que se ve en ese momento (anclar planos a frases únicas de varias palabras del STT real).
- STT real (Scribe) de la toma y de los últimos 10 s del master.

## 3. Plantilla de cámaras (yaw, pitch, fov)
- Broadcast elevado `[24, 54, 30]`; bloqueo cercano `[-38, 79, 30]`; altura jugador / hombro `[38, 70, 30]`; cenital `[0, 8–10, 36–38]` encuadrado con
  todos los jugadores de la lectura + aro (`top()` en social); técnica: lateral `[-75, 78, 30]`, pies `[-118, 58, 30]`, sobre el hombro `[40, 66, 32]`.
- Cámara lenta solo con propósito (contacto del bloqueo, recepción, pie de pivote, salida del pase).

## 4. Match cut partido → entrenamiento (firma E2A)
- `worldShift` en movimiento: los dos planos comparten cámara y reloj continuo (misma velocidad en las claves del solape).
- El entrenamiento conserva solo el ejercicio: pasador, bloqueador, cortador y su defensor (el pase va a un objetivo real).
- Vuelta al partido mientras el balón vuela (solape corto, 12 frames en social).

## 5. Análisis táctico
- Ataque naranja `#E25E00`, defensa petróleo `#03465F`, línea de pase blanca discontinua. Máximo 2 gráficos a la vez, uno por idea.
- Resaltado progresivo: ruta → contacto → ayuda comprometida → espacio libre → pase.

## 6. Marca
- Identidad del cliente: azul, naranja, blanco, logo, logo en camiseta. `brand = isportcoachV2`: cinta LED y vallas más sobrias, público neutro
  variado (sin todo naranja), palabras laterales del suelo apagadas. Firma E2A solo como «3D Educational Concept — E2A Sports».
- El logo del cliente está en `.gitignore` (`template/scripts/isportcoach-brand-assets.sh`).

## 7. Sonido
- Voz siempre primero (música 15–17,7 dB por debajo mientras se habla), sin intro musical.
- Capa de cancha (`template/public/sfx/e2a/11_court/`, ElevenLabs SFX generados para E2A): ambiente de pabellón en el partido, tono de sala en
  el entrenamiento, ovación en la canasta, contacto del bloqueo, recepción, zapatillas. `court_layer()` en `isportcoach_social_audio.py`.
- **Sin botes de balón** (regla permanente del propietario) salvo orden expresa para un vídeo concreto.
- −14 LUFS ±1, TP ≤ −1 dBTP, `e2a_audio_gate.py` + escucha humana.

## 8. QC obligatorio
1. Jugada: `scenario.py` → `bodies.py` → `ball/validate.py` (0 errores, apoyos LEGAL, sin balón imposible).
2. Lint del montaje (`gev2-export.mjs --lint`): 0 FAIL.
3. Render de prueba PREVIEW + hoja de contactos + revisión frame a frame (recepción, pivote, salida del pase, red, match cut, encuadre cenital).
4. Masters: `odd_frames.py` antes de codificar (máx. 2 navegadores), sonoridad, STT de los últimos 10 s, md5 decodificado en la entrega.
