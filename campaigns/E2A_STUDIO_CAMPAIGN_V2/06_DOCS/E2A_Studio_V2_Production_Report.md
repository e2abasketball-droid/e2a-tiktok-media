# E2A CREATIVE STUDIO V2 · MAKE YOUR GAME SEEN · Informe de producción

17 dic 2026. Rediseño completo desde cero (no retoque de V1). **Nada publicado ni programado.** V1 sigue intacto en `E2A_STUDIO_CAMPAIGN/`.

## 1. Qué se entrega

| Carpeta | Contenido |
|---|---|
| `01_REELS` | `E2A_Studio_A_Make_Them_Stop_V2.mp4` (39,0 s), `E2A_Studio_B_70000_Reasons_V2.mp4` (34,5 s), `E2A_Studio_C_Built_Different_V2.mp4` (32,4 s): candidatas publicables (música original ElevenLabs, Curry en 3D). Para cada una: `_Music_Free_Clean_Master` (solo voz) e `_INTERNAL_REFERENCE_NBA_FOOTAGE_MUSIC_NOT_CLEARED` (canción de referencia + imágenes reales NBA del Curry; marcada en pantalla, NUNCA publicar). `A_..._TRIAL_VARIANT` (zoom 3 %, grade, EQ de voz, misma toma). SRT de A/B/C. |
| `02_STORIES` | 8 Stories + Story 09 de encuesta (zona y 1150-1550 vacía para la encuesta nativa de Instagram; sin stickers falsos). Solo música + titulares. |
| `03_V1_VS_V2` | Fotogramas V1 (arriba) vs V2 (abajo) de A, B y C. |
| `04_LOOP_PREVIEWS` | Final → inicio repetido dos veces para comprobar el loop. |
| `05_AUDIO_STEMS` | Narración colocada, música referencia / original (con y sin ducking), mezclas, `loudness.json`. FLAC. |
| `06_DOCS` | Este informe, manifiesto de derechos, manifiesto de assets, timelines por pieza, QC, guiones, análisis musical. |
| `07_BRAND_IDENTITIES` | Vallencourt, Vertex, Meridian: escudo, monograma, logotipo (claro y oscuro) en SVG + PNG, y tablero. |
| `08_STYLE_FRAMES` | Los 16 style frames del brief sacados del render final + tablero. |

## 2. Recuperación de vídeos obligatorios

| Obligatorio | Estado | Fuente usada |
|---|---|---|
| Europa vs Laietà "1922" | RECUPERADO con limitación | La copia WhatsApp que enviaste (576×1024, reescalada a 1080×1920). **No encontré el export original en alta**: los 37 MOV subidos hoy a Drive son material bruto 4K del Palau Municipal d'Esports (Badalona, 14 dic), no de Laietà, y el conector de Drive solo descarga 10 MB por archivo. Si me pasas el export original, se cambia el archivo y se vuelve a renderizar sin tocar el montaje. |
| Tres ejercicios de fuerza | RECUPERADO | `gym.mov` de Drive (1440×2560), el montaje final con gráficos originales. |
| Curry Elevator Screen | RECUPERADO | Versión comercial: plano 3D limpio de la reconstrucción E2A (sin imágenes NBA). Versión interna: V2 con imágenes reales NBA + análisis E2A. |
| Animaciones tácticas | RECUPERADO | Miami Action (cenital), 1-3-1 Zone, Twirl, Hide in Games, Elevator 3D. |
| 3D premium | RECUPERADO + NUEVO | Spurs Hammer V3 (reconstrucción limpia), Twirl V2 cámara de jugador. Nuevo: mismos planos renderizados con las equipaciones y el escudo en pista de los clubes ficticios. No hay material de Unreal en el proyecto. |
| Storytelling | PARCIAL | The European Way (documental NBA) en tarjetas de galería y perfil. **No encontré proyectos de Giannis, Kobe ni hermanos Gasol** en Drive ni en la carpeta del proyecto. Luka EP02 existe pero es casi todo imagen de atleta: no lo uso en piezas comerciales. |

## 3. Concepto y estructura

Recorrido NUESTRO CONTENIDO → CAPACIDADES → PRUEBA DE AUDIENCIA → TU CLUB → TU IDENTIDAD → TU CONTENIDO.

- **Apertura**: el reel real de Laietà dentro de un post de Instagram recreado (perfil E2A, iconos dibujados por E2A, sin logo de Instagram). Likes que suben hasta **213 (cifra real verificada)**, 27 comentarios y 47 compartidos reales. La cámara entra en la pantalla (perspectiva, parallax de la interfaz, desenfoque de movimiento en el pico) justo en el drop de la música (2,0 s).
- **Transiciones motivadas**: entrada a la pantalla; color → blanco y negro ("great sport doesn't automatically become great content") → color con barrido de línea dorada al 3D ("that's where we come in"); barrido de línea real → análisis; máscara 3D; líneas de pista que se dibujan y convergen en el escudo del club; misma jugada 3D con equipación E2A que cambia a la del club; retorno circular: el post del club conceptual se encoge en el feed y el feed hace scroll hasta el post de Laietà = primer fotograma.
- **A** (oportunidad para el cliente): Laietà → entrenamiento → archivo 1922 → 3D → Curry → galería de formatos → perfil (70,3K seguidores verificados) → Vallencourt (escudo + cambio de equipación) → Vertex → Meridian + CTA → loop "ask yourself… / What if this was your content?".
- **B** (autoridad): abre en el post real dentro del feed, recorrido 1922 → atletas → análisis → 3D → galería de 6 formatos → Vertex → Meridian + CTA → loop "you understand why… / Seventy thousand people didn't follow us by accident."
- **C** (posibilidades): "like this? / Or this? / Or even this?" cada una en un beat, ráfaga de formatos, galería, Meridian (escudo + equipación), Vallencourt matchday, Vertex training con el CTA hablado ("Your sport. Your identity. Our creativity.") → loop.
- **CTA**: YOUR SPORT. YOUR IDENTITY. OUR CREATIVITY. · WORK WITH E2A · DM "CONTENT", siempre sobre contenido de club ficticio en reproducción, antes del loop. Sin cierre negro ni logo estático.

## 4. Voz y música

- Narrador estándar Nathaniel (eleven_v4, 1 toma por reel, tags por frase, sin ajustes de voz). Tomas nuevas: A 360,5 + B 304,5 + C 196 = **861 créditos**. Música original reutilizada de V1 (0 créditos nuevos).
- La toma se coloca en bloques de frase cortados en silencios medidos (nunca dentro de una palabra) para que la música respire en las transiciones clave. STT local de las tres narraciones: texto completo y sin cortes; última frase correcta en las tres. En B, el final "why" enlaza en la toma con la "s" de "Seventy" y queda un resto de sibilante; en loop encaja con el inicio, pero escúchalo.
- Música editada a la rejilla real de 105,6 BPM; el drop cae en la entrada a la pantalla. Ducking por sidechain, −14 LUFS, TP ≤ −1,5. Sin sonidos de bote ni de notificaciones.

## 5. Clubes ficticios

VALLENCOURT BASKETBALL CLUB (navy, marfil, oro apagado; escudo con columnata arquitectónica), VERTEX HOOPS ACADEMY (negro, lima eléctrico, blanco; monograma geométrico), MERIDIAN BASKETBALL (burdeos, marfil cálido, carbón; emblema circular con meridiano). Siempre con la etiqueta CONCEPT / FICTIONAL CLUB, usuarios ficticios (`vallencourt.bc`, `vertex.hoops`, `meridian.basketball`), sin presentarlos como clientes. Búsqueda web: sin conflictos para Vallencourt ni Vertex Hoops Academy; "Meridian" es un nombre genérico (institutos de EE. UU., patrocinador Meridianbet): riesgo bajo para un concepto etiquetado.

## 6. QC

Ver `E2A_Studio_V2_Quality_Control.json`: H.264 1080×1920 30 fps, −14 LUFS ±1, true peak ≤ −1, segmentos negros, STT de inicio y de los últimos 10 s de los masters. **Comprobaciones por señal: no he podido escuchar las mezclas; hace falta tu escucha.**

## 7. Comparativa V1 vs V2 (honesta)

- V2 gana: apertura con contenido real de E2A en contexto social, mucha más variedad de formatos, prueba de audiencia real en vez de contador, identidades de club completas con aplicación real (pista, equipación, social), loop visual y sonoro, sin fondos navy estáticos ni logo suelto.
- V1 era mejor en: legibilidad del primer titular (texto grande inmediato); V2 confía en el subtítulo y en el post. Y V1 duraba algo más en cada plano; V2 es más rápido y puede pedir un segundo visionado.
- Límite real de V2: la calidad del reel de Laietà (copia de WhatsApp) se nota a pantalla completa.

## 8. Pendiente antes de publicar

1. Tu revisión y escucha (y elegir A/B/C).
2. Export original en alta del reel de Laietà.
3. Consentimiento por escrito de los dos jugadores del reel de gimnasio.
4. Confirmar términos comerciales del plan de ElevenLabs.
5. Revisar las tarjetas de The European Way (fotos de atletas y marca NBA en algunos fotogramas posteriores).
6. Las versiones INTERNAL no se publican nunca.
