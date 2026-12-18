# E2A Creative Studio — A "Make Them Stop" V4 · informe

**Estado: entregado SIN PUBLICAR.** Master 1080×1920, 30 fps, 34,3 s, H.264 + AAC estéreo 48 kHz, −14,5 LUFS, TP ≤ −2 dBTP.
V1, V2, V3 y los originales no se han tocado.

## Estructura (timeline real)
| s | Sección | Qué se ve |
|---|---|---|
| 0–3,27 | Hook | El reel se reproduce desde el fotograma 1 dentro de una interfaz Reels mínima (logo E2A, usuario, vídeo, me gusta, enviados, reposts). Contadores exactamente con la tabla del brief (0 → 1.284 / 138 / 62 en 2,5 s), pulsos de icono en cada paso, etiqueta ILLUSTRATIVE FIGURES. La cámara entra en el reel (2,55–3,27 s) y la interfaz desaparece en el golpe de música. |
| 3,27–6,51 | 01 Cinematic Storytelling | Laietà en 4K: presentador hablando a cámara bajo la placa del club, presentador con balón en la pista. Formato propio: bandas de cine, viñeta, gradación cálida. |
| 6,51–9,75 | 02 Athlete Content | Entrada al pabellón, tiro (Australia) con indicación técnica, bote entre conos. Barridos con desenfoque de movimiento. |
| 9,75–12,99 | Storytelling + atleta | Lanzamiento a canasta en Laietà; catch & shoot a cámara lenta (0,6×). |
| 12,99–14,90 | 03 Real-Game Analysis | 1v1 real propio → congelado 0,5 s, foco en el jugador clave (resto desaturado), aro dorado en el balón, trayectoria → la jugada continúa → línea de escaneo que convierte lo real en 3D a altura de jugador. |
| 14,90–16,23 | 04 Advanced 3D | Cámara cenital con HUD de cámara. |
| 16,23–19,98 | Prueba social | 12 reels reales de E2A en una cuadrícula en perspectiva que se mueve → se aplana en el perfil (50 · 70.3K · 104, cifra animada) → "70,000+ PEOPLE FOLLOW E2A". |
| 19,98–27,00 | **E2A → NORTHGATE** | Misma acción 3D continua: empuje de cámara → cámara lenta → línea que barre la pista en "Your colours" (parquet oscuro, zona roja, escudo central, gradas, LED rojo) → segunda línea en "Your players" (equipaciones rojo/negro) → "Your identity": marcador, gráficos tácticos Northgate, cambio a cámara baja → la pieza termina como post social de northgate.bc. |
| 27,00–29,95 | Vertex Performance | Revelado del logo y dos piezas de fuerza producidas como Vertex (título, indicación, repeticiones/cronómetro, progreso). |
| 29,95–34,30 | Cierre | Cuatro producciones distintas (Laietà, análisis, Northgate, Vertex) convergen en el logo E2A → YOUR SPORT. / YOUR IDENTITY. / OUR CREATIVITY. → DM US "CONTENT" → el cierre se encoge hasta la tarjeta Reels del fotograma 0 (bucle conceptual, sin repetir metraje). |

## V3 → V4 por criterio (evaluación interna honesta)
| Criterio | V3 | V4 |
|---|---|---|
| Hook | Tarjeta Reels + Sagrada con textos 1922 encima | Tarjeta Reels con deporte real limpio, contadores con la tabla exacta, entrada de cámara en el golpe |
| Material | Sagrada repetida, foto B/N, portería, planos débiles | Sin Sagrada, sin foto B/N, sin portería; Laietà en 4K recortado, entrenamiento real de Australia, gym |
| Subtítulos antiguos | Parches de desenfoque sobre subtítulos quemados | Recortes por encima de los subtítulos quemados: **0 palabras antiguas** |
| Diferenciación de formatos | Etiquetas iguales para todo | 4 lenguajes visuales (cine / datos de atleta / congelado + foco / HUD 3D) |
| Análisis real | 3D mientras se hablaba de partidos reales | Jugada real → congelado → continuación → transición a 3D |
| Seguidores | Muro estático | Cuadrícula en movimiento → perfil → cifra central |
| Personalización | Logo de club parecido a E2A | Northgate rojo/carbón: materiales 3D re-renderizados (parquet, pintura, gradas, LED, equipaciones) sincronizados palabra a palabra |
| Transición negra ~24 s | Sí | 0 fotogramas negros (blackdetect ≥ 0,03 s) |
| Subtítulos | Palabras en dorado | Estándar E2A blanco puro |
| Cierre | Tarjeta estática | Convergencia de producciones + CTA + enlace al fotograma 0 |
| Música | Pista lineal | Recortada: golpe en la entrada de cámara, subida en "Your colours", golpe final y cola natural |

## QC (ver `04_QC/E2A_Studio_V4_Quality_Control.json`)
- Formato h264 1080×1920 30/1, AAC 48 kHz estéreo: PASS. Duración 34,3 s (objetivo 32–35).
- Sonoridad MASTER −14,5 LUFS / TP −2,0 · MUSIC_FREE −14,6 / −2,0: PASS (−14 ±1, TP ≤ −1).
- Negros: 0 segmentos (umbral 0,03 s). Transiciones revisadas fotograma a fotograma (hoja `04_QC/V4_transiciones_frame_a_frame.jpg`).
- STT local del master completo = guion completo, incluido el final "DM us the word content".
- 3 iteraciones internas: (1) 3 fotogramas negros en barridos/entrada Vertex, brillo quemado en un clip, subtítulo del cierre pisando el CTA, número estático; (2) parche de grado Northgate más profundo, etiquetas reubicadas; (3) entradas de Vertex y cierre sin huecos.
- **Limitación:** Claude no puede escuchar. No hay prueba de escucha humana: la mezcla está medida, no oída. Escuchar sobre todo el empalme musical en 23,0 s y el final 32,9–34,3 s.
- Sin sonido: todo el mensaje se entiende por subtítulos + títulos. Tamaño móvil: textos clave ≥ 40 px a 1080, dentro de márgenes seguros de IG (no hay texto crítico en los 200 px superiores ni bajo 1600 px, salvo la tarjeta del bucle final).

## Pendiente del dueño
Escuchar A4a vs A4b; licencia de E2A_Hammer_Action_Music.wav (si no, usar MUSIC_FREE); consentimientos de jugadores (gym, Australia); condiciones comerciales ElevenLabs; archivo de Sagrada Familia en máxima resolución (V4 no lo necesita).
