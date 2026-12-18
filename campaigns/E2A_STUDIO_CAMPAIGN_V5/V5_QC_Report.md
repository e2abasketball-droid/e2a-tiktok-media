# E2A Studio A · "Make Them Stop" V5 · Informe QC

Fecha: 18 dic 2026. Estado: **NO PUBLICADO** (revisión del dueño pendiente).

## 1. Especificaciones (ffprobe del máster)
| Campo | Valor |
|---|---|
| Archivo | `01_MASTERS/E2A_Studio_A_Make_Them_Stop_V5_MASTER.mp4` (+ `_MUSIC_FREE.mp4`) |
| Vídeo | H.264, 1080×1920, 30 fps, píxel 1:1, yuv420p, BT.709, CRF 17, ≈13.7 Mbps, faststart |
| Audio | AAC 256 kbps, 48 kHz, estéreo |
| Duración | 33.20 s (una sola pasada, sin bucle duplicado) |
| Sonoridad | máster −14.6 LUFS integrado, pico real −2.0 dBTP; música-free −14.6 LUFS, −2.0 dBTP |
| Negros | 0 segmentos (umbral 0.03, ≥ 0.05 s). Se corrigió un destello negro de 2 fotogramas al entrar el CTA (30.2 s) |
| Transcripción (Whisper local) | Guion completo y en orden, de "What makes you stop scrolling?" a "DM us the word content". Últimos 10 s: "…We understand your sport. We bring it to life. DM us the word content." |

## 2. Planos reales V3 restaurados (fuente, entrada y encuadre de V3)
Todos los clips reales son 1080×1920 nativos y se muestran 1:1: sin zoom, recorte, estiramiento, auto-reframe ni parches de desenfoque. Los transforms del vídeo real están bloqueados; solo se animan UI, gráficos, máscaras y 3D.

| V5 | Fuente | Entrada | Uso |
|---|---|---|---|
| 0.00–3.27 | laieta4k (Sagrada, fundador con balón) | 0.0 | Apertura dentro de la tarjeta de reel (misma geometría V3: 940×1671, 0.87) |
| 3.27–5.00 | laieta4k (Barcelona 1922) | 3.27 | Documental |
| 5.00–6.40 | **laieta4k (fundadores hablando en la pista)** | **15.0** | **Única sustitución** (antes: foto B/N 1922, laieta4k@25.7) |
| 6.40–8.13 | gym (IN GAME 1v1) | 22.2 | Entrenamiento |
| 8.13–9.75 | laieta4k (cartel c.e. laietà, fundadores) | 8.2 | |
| 9.75–11.25 | laieta4k (pista / portería) | 18.1 | Storytelling |
| 11.25–12.46 | gym (vídeo de fuerza, split KB) | 12.0 | Athlete training |
| 12.46–14.30 | elev_clean (Elevator, congelado + círculo + flecha) | 12.0 | Game analysis |
| 14.30–15.20 | hammer | 2.0 | 3D animation |
| 15.20–16.23 | miami | 14.95 | Tactics |
| 16.23–19.75 | muro de 6 publicaciones reales V3 | igual V3 (gym 32.6 en vez de 33.0: el clip termina a 36.2 s) | Prueba social |
| 26.35–27.35 | gym (sled push) | 19.2 | Identidad alternativa rápida (Vertex) |
| 27.35–28.20 | gym | 24.0 | |
| 28.20–29.15 | laieta4k (lanzamiento de balón) | 34.3 | |
| 29.15–30.20 | hammer | 11.4 | |

Comparación de escala y encuadre (`04_QC/escala_encuadre_V3_vs_V5.json`): diferencia media 0.5–1.0 sobre 255 en los planos protegidos (mismo fotograma, misma escala y posición; solo códec). En la apertura es 3.0 por la interfaz, no por el vídeo.

## 3. La única sustitución
Foto en blanco y negro 1922 → plano en color de los dos fundadores hablando a cámara en la pista (laieta4k 15.0–16.4 s, 1.4 s). Es de la misma producción Europa vs Laietà y distinto de la apertura (prioridad 1 del brief).
Limitación: lleva subtítulos quemados del reel original ("was played", "Europa's"). No existe original limpio: solo el 4K "Reel_1_E2A_V2 2.mp4", con los mismos subtítulos. Siguiendo el brief, no se tapan con zoom, recorte ni desenfoque. Lo mismo pasa con "IN GAME", "Sided Sled Push", "alternative" y "Defense trailing?" de otros clips V3; V3 los ocultaba con desenfoque y V5 no.

## 4. Efectos y diseño
- Apertura: tarjeta con marco fino y dos trazos dorados. El hook "WHAT MAKES YOU STOP SCROLLING?" entra palabra a palabra con la voz, abajo a la izquierda (no tapa la Sagrada, la cara, el balón ni los textos quemados).
- Contador: likes 0→10,000 por la tabla del brief (curva monótona, cifras tabulares, anchos reservados), sends 620 y reposts 201. Pulsos en 1K, 5K y 10K. Se sostiene 10,000 unos 10 fotogramas.
- Salida de la interfaz: la cabecera sube, el rail sale a la derecha, el hook sale a la izquierda y el marco se borra con máscara. Corte limpio a Barcelona, sin zoom, con un trazo dorado que cruza el corte.
- Transiciones: línea dorada fina (Barcelona → fundadores, entrenamiento → análisis) y máscara a 3D. Etiquetas cortas y cinéticas en las palabras clave.
- Prueba social: el muro V3 se convierte en un panel propio "70,000+ FOLLOWERS · @e2a_basketball" con contador y puntos de actividad (distinto del contador del reel).
- Transformación: ver §5.
- Destellos de 2–3 fotogramas solo al completar el barrido y en el corte a cámara de jugador.
- Sin HUD de cámara, timecodes falsos, humo, neón, glitch ni lluvia de corazones.

## 5. Transformación E2A → Northgate (concepto)
Se hicieron 4 renders 3D nuevos (`03_3D`, misma jugada, cámaras y tiempos sincronizados):
- W0 E2A y W2 Northgate: plano amplio de retransmisión, la misma cámara y el mismo movimiento.
- P3: cámara de jugador sobre el tirador.
- O2: cenital.

Escudo central reducido (2.3 m frente a 3.4 m en V4). Los materiales son re-renders reales, no tintados: parquet, zona, gradas, cinta LED, equipaciones, rival y escudo.

| V5 | Beat |
|---|---|
| 19.75–21.2 | Before: entorno E2A en acción |
| 21.2–22.05 | Build: una línea dorada recorre el parquet |
| 22.35–22.95 | Hero: un único barrido de línea de pista revela todo a la vez |
| 23.16 | "YOUR COLOURS" a pantalla completa |
| 23.75 | Corte a cámara de jugador: recepción y tiro con la equipación nueva, "YOUR PLAYERS" |
| 25.15 | Cenital con anillo y ruta, más el rótulo "NORTHGATE GAME BREAKDOWN · YOUR IDENTITY · CLUB CONCEPT · ILLUSTRATIVE" (sin marcador inventado) |
| 26.35 | Demo rápida de segunda identidad (Vertex Performance) sobre el clip V3 de fuerza, sin cartela estática |

Etiqueta "CLUB CONCEPT · FICTIONAL IDENTITY" durante la transformación y el resultado.

## 6. Narración, música y cierre
- Voz Nathaniel, toma A4a (la de V4, sin regenerar, 0 créditos). Mismos bloques que V4; el último va 0.3 s más tarde para que respire.
- Subtítulos E2A blancos, de 2–6 palabras. Sin subtítulo en las tres frases "Your…" (las cubre la tipografía cinética) ni en el CTA.
- CTA único desde 30.2 s hasta el final: DM US "CONTENT" + @e2a_basketball (logo E2A pequeño).
- Música: E2A_Hammer_Action_Music.wav recortada por transientes, igual que en V4. El golpe de frase cae en "Your colours" (23.16 s). El cierre es un golpe a 32.55 s (0.19 s tras "content") con caída natural hasta 33.2 s: 0.84 s de cola, sin corte seco ni repetición.
- Música unos 10 dB bajo la voz, con ducking por sidechain (ataque 80 ms, liberación 350 ms). 12 efectos de la librería E2A y ningún bote de balón.
- **Licencia de la música SIN VERIFICAR**: por eso se entrega también `_MUSIC_FREE.mp4`.

## 7. Origen de las cifras
- Contador de la apertura: valores ILUSTRATIVOS de la tabla del brief V5, etiquetados "ILLUSTRATIVE ENGAGEMENT". No son métricas de esa publicación.
- 70,000+ FOLLOWERS: verificado, 70.3K seguidores de @e2a_basketball (captura del dueño, 17 dic 2026).

## 8. Pendiente / limitaciones
- El dueño debe escuchar la mezcla: está medida, no escuchada por mí. Puntos a revisar: empalme musical a 23.0 s y cierre a 32.4–33.2 s.
- Licencia de la música Hammer.
- Consentimientos de los jugadores del vídeo de gimnasio.
- Términos comerciales de ElevenLabs.
- Permiso de los clubes por los escudos quemados en el reel Laietà.
- Subtítulos quemados en los clips V3 (ver §3).
- "COLOURS" roza el borde del tablero en el plano amplio. Revisado en móvil: legible.
- Northgate y Vertex son marcas ficticias creadas por E2A, presentadas como concepto.
