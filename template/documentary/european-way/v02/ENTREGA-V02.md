# E2A — THE EUROPEAN WAY · "THE NBA'S EUROPEAN SECRET" — V02 (7–8 Dec 2026)

**Estado: entregado, NO publicado.** Nada programado en Metricool. V01 se conserva intacto (composición `EuropeanWay`, máster en `media/manual/european-way-v01-2026-12-07.mp4`).

## 1. Archivos
- Máster V02: `E2A_THE_EUROPEAN_WAY_NBA_DOCUMENTARY_V02.mp4` (1080x1920, 30 fps, H.264 + AAC 256k, 57.9 s) — gancho **B** (señal STOP).
- Trial V02: `E2A_THE_EUROPEAN_WAY_NBA_DOCUMENTARY_V02_TRIAL.mp4` — misma toma; gancho **A** (tipografía roja con punch-in), zoom 3 %, +8 % saturación, +5 % contraste, EQ suave de voz, reencode. Sirve a la vez de test A/B del gancho.
- Comparación de ganchos: `hook_test_A_typography.mp4`, `hook_test_B_octagon.mp4` (0–3.2 s, 540p).
- Antes/después: `V01_vs_V02_side_by_side.mp4` (540p, V01 izquierda, V02 derecha, audio V02) + `contact_V01_vs_V02.jpg`.
- Portada: `E2A_THE_EUROPEAN_WAY_V02_cover.jpg` · Subtítulos: `E2A_THE_EUROPEAN_WAY_NBA_DOCUMENTARY_V02.en.srt` (texto igual que V01: misma narración).
- Fuentes de fotos y licencias: `PHOTO_SOURCES.md` + `photos-provenance.json`. Activos (fotos, recortes, logo NBA): `../01_ASSETS/`.
- Proyecto editable (repo media, rama `claude/project-thread-58uy08`):
  `template/src/documentary/EuropeanWayV02.tsx` (composición `EuropeanWayV02`), `template/src/documentary/ewKit.tsx` (kit reutilizable),
  `template/documentary/european-way/_audio-ew-v02.sh` + `_sfx-ew-v02.py`, `template/tactical/episodes/european-way/_gen-ew-3d-v02.py`,
  props `template/public/european-way-v2/props-v02.json` / `props-v02-trial.json`.
  Render: `npx remotion render src/index.ts EuropeanWayV02 out.mp4 --props=public/european-way-v2/props-v02.json --gl=swangle --concurrency=4 --crf=18 --audio-codec=aac --audio-bitrate=256k`
  (antes: `bash documentary/european-way/_audio-ew-v02.sh` y el render 3D `Tactical3D` con `public/european-way-v2/ew3d-v02-props.json` → `public/european-way-v2/ew3d-v02.mp4`).

## 2. Auditoría V01 → V02, escena por escena
| Tiempo | Problema en V01 | Solución en V02 |
|---|---|---|
| 0–3.1 gancho | STOP blanco, poco agresivo; fondo 3D borroso plano | STOP **rojo** (único rojo del vídeo). Probados A (tipografía punch-in + barra roja) y B (octógono que gira, golpea y se transforma en la banda de la palabra). Elegido **B** para el máster (más reconocible y distinto en el feed); A va en el trial. Fondo: plano bajo de nuestra arena 3D con rampa de velocidad (0.25× → 1.15× → 0.4×), recorte 132 %, desenfoque, viñeta, destello rojo y sacudida de 0.2 s en el golpe. Sin logo antes del gancho. |
| 3.1–10.4 MVP | Placas de texto sin caras | **Línea temporal de retratos reales** 2019→2024 (Giannis, Giannis, Jokić, Jokić, Embiid, Jokić): carril dorado, años, banderas; en "European-born" las 5 europeas se doran y Embiid pasa a gris con "NOT EUROPEAN-BORN" (neutral). Contador 5/6 y 5 iconos de premio en "MVP awards". |
| 10.4–13.8 Giannis / Jokić | Resaltado de filas | Dos **spotlights** con transiciones distintas: Giannis entra desde la izquierda sobre azul griego (2× · 2019 · 2020), Jokić con barrido diagonal desde la derecha (3× · 2021 · 2022 · 2024), paralaje del nombre de fondo. |
| 13.8–18.5 los 70 | 70 estático + arcos | **Contador animado 0→70**, logo oficial NBA con entrada, "OPENING-NIGHT ROSTERS · SEASON 2026–27", 4 caras reconocibles sobre sus países (Eslovenia, Serbia, Grecia, Francia), arcos hacia la NBA y **barras de tres temporadas verificadas: 61 (2024–25), 71 récord (2025–26), 70 (2026–27)**. |
| 18.5–20.4 pregunta | OK | Se mantiene (tipografía), sobre el mapa. |
| 20.4–28.9 Luka | Línea de tiempo de texto sobre el mapa | **4 planos**: (1) retrato "LUKA DONČIĆ / FROM MADRID TO THE NBA"; (2) zoom a España/Madrid + "REAL MADRID" (texto, sin escudo) + **13 · JOINS THE YOUTH SYSTEM · 2012**; (3) foto real con el Real Madrid + **16 · FIRST-TEAM DEBUT · 2015** (cantera ≠ debut, separado); (4) "BEFORE THE [NBA]" → EuroLeague MVP 2018 (+ campeón, MVP Final Four) → Luka con Dallas "NBA · DRAFT 2018". Rastreador fijo arriba: MADRID → EUROPEAN SUCCESS → NBA. |
| 29.0–35.2 Jokić / Giannis / Wemby | Tres diapositivas de mapa iguales | Tres transiciones distintas: **bandas de la bandera serbia** (horizontal), **bandas griegas** (sentido contrario), **paneles franceses verticales** que caen. Spotlight con foto, bandera, país, club, dato (draft 41.º 2014 / 15.º 2013) y **mapa en círculo** (Belgrado, Atenas). Wembanyama: **retrato vertical a toda altura** + fichas NANTERRE 2019–21 · ASVEL 2021–22 · METROPOLITANS 92 2022–23. |
| 35.2–37.6 | Mapa con 4 pines | 4 tiras verticales (Luka, Jokić, Giannis, Wemby + banderas) "DIFFERENT JOURNEYS"; en "look at the skills" se abren como puertas sobre la pista 3D. No se afirma que sigan el mismo método: solo que comparten habilidades. |
| 37.6–45.5 3D | Un solo plano maestro, jugadores pequeños | **3 planos**: READ (alto/ancho, push-in, anillo sobre la ayuda X2, ruta del drive, línea de pase que viaja al abierto), MOVE (plano de seguimiento bajo, **flecha 3D progresiva** sobre el corte real de O4), DECISION (plano bajo "de defensa" con grada, anillo sobre X3, **pase extra que viaja** O4→O3 y zona abierta en la esquina). Remapeo: el pase extra sale justo en "the extra pass". Rótulos 01/02/03 con subtítulo y barra de progreso. Misma jugada validada (test-play 29/29). |
| 45.5–51.0 Alemania | Bandera + 2 tarjetas con la misma copa | Mapa → **foto real** (Dennis Schröder con Alemania, ago. 2023) → **WORLD CHAMPIONS 2023 · FIBA BASKETBALL WORLD CUP** (icono de globo) y **EUROPEAN CHAMPIONS 2025 · FIBA EUROBASKET** (icono de copa): iconos distintos y genéricos, no réplicas. |
| 51.0–53.4 | Arcos Europa → NBA | **Logo NBA** grande con entrada + "THE BIGGEST STAGE" + arcos desde 6 ciudades. |
| 53.4–55.9 | — | **Montaje rápido** (7 cortes de 0.36 s con destello): Luka, Jokić, Giannis, Wembanyama, pista 3D, Alemania, mapa de Europa + "EUROPE HELPS / BUILD THE STARS". |
| 55.9–57.9 | Logo estático | "LEARN THE / EUROPEAN WAY" con impulso + logo E2A 2026 que entra con escala; en los últimos 0.45 s vuelve la arena borrosa del primer fotograma → **loop casi perfecto** hacia el STOP. |

## 3. Changelog técnico
- Nueva composición `EuropeanWayV02` (V01 sin cambios de render; solo se exportaron sus helpers).
- Nuevo kit `ewKit.tsx` (ver §4). Bandera de Eslovenia con escudo simplificado (sin escudo se confundía con otra bandera).
- 3D: `_gen-ew-3d-v02.py` (3 planos con cámaras resueltas por `tactical_framing.fit_orbit` + `master_keys`, yaw drift + push-in, remap del plano 3). Overlays: `ring`, `route`, `passLane` con `travel`, `arrow3d`, `openSpace`.
- Fotos: descarga desde la API de Commons con comprobación de licencia, recorte de fondo con rembg (modelos locales), limpieza de restos (componente mayor), sin reescalado de vídeo 540p.
- Audio: misma toma Nathaniel y misma base musical de V01; **nuevo stem de SFX con 15 eventos (V01: 19)**, sin alfombras de whoosh; −14.6 LUFS, pico real −1.3 dBTP. 0 créditos ElevenLabs.
- Subtítulos: mismo sistema (números en dígitos); ocultos en gancho, pregunta, "different journeys" y montaje final (el texto en pantalla ya lo dice).
- Créditos de foto en pantalla en cada plano con foto.

## 4. Componentes reutilizables (`template/src/documentary/ewKit.tsx`)
`StopHook` (A/B) · `PlayerCut` (recorte con paralaje y luz de borde) · `PortraitCard` (cronologías) · `SpotText` + composición Spotlight (bandera, país, nombre, club, dato, `MapInset`) · `LeagueMark` (logo oficial sin modificar, entrada) · `FlagSweep` (transición por país) · `PathTracker` (A → B → C con logo) · `AwardIcon` / `GlobeTrophy` / `CupTrophy` · `PhotoCredit` · `FlagX`. En `EuropeanWayV02.tsx`: `MapInset`, contador de datos con barras de temporadas, montaje final y cierre en loop. 3D: patrón de 3 planos READ/MOVE/DECISION en `_gen-ew-3d-v02.py`.

## 5. Revisión de hechos (sin cambios en la narración)
- "European-born" (nacidos en Europa) ≠ nacionalidad ≠ selección ≠ club formador: Embiid (nacido en Camerún, francés desde 2022) se muestra neutral, fuera de los 5.
- Luka: entra en la cantera del Real Madrid a los 13 (2012) y debuta con el primer equipo a los 16 (30 abr 2015): mostrados por separado.
- 70 europeos = noche inaugural 2026–27; 71 en 2025–26 (récord); **61 en 2024–25** (nota oficial NBA 22 oct 2024, verificada por búsqueda; nba.com bloqueado desde la nube).
- Alemania: Mundial FIBA 2023 y EuroBasket 2025 (trofeos distintos, iconos genéricos).

## 6. Derechos (leer)
- Fotos: Wikimedia Commons, CC BY / CC BY-SA, autor y licencia verificados uno a uno, crédito en pantalla (`PHOTO_SOURCES.md`). La licencia cubre el copyright del fotógrafo, **no los derechos de imagen de los jugadores**: uso editorial; no usar en anuncios pagados.
- Logo NBA: archivo que subiste el 24 nov, sin modificar, uso editorial sin sugerir patrocinio. **Permiso para redes no confirmado** (igual que en los reels EuroLeague vs NBA). Real Madrid solo como texto.
- Nada generado por IA, ninguna imagen fotorrealista inventada, ningún clip de retransmisión.
- Las fotos y el logo no se suben al repo público (gitignore); los másters V02 van solo a la carpeta privada del proyecto.

## 7. Paquete social (BORRADOR — no publicar sin OK)
- Título Shorts: **The NBA Has a European Secret… 🇪🇺🏀 #Shorts**
- Caption IG/TikTok: igual que V01 + línea de créditos:
  From 2019 to 2024, European-born players won 5 of the 6 NBA MVP awards. 🏆 And 70 Europeans were on NBA opening-night rosters in 2026–27.
  Different paths — Madrid, Belgrade, Athens, Paris — same habits: read the game, move without the ball, make the right decision.
  Who's the best European-developed player you've ever watched? 👇
  #EuropeanBasketball #NBA #BasketballIQ #Jokic #Giannis #LukaDoncic #Wembanyama #E2ASports
  Photos: Erik Drost (CC BY 2.0), Sakhalinio (CC BY-SA 4.0), Thomas S (CC BY-SA 2.0), Daiei Onoguchi (CC BY 4.0), All-Pro Reels (CC BY-SA 2.0), Sandro Halank (CC BY-SA 4.0), via Wikimedia Commons. Not affiliated with or endorsed by the NBA.

## 8. QA
Ver `QA-V02.md`.
