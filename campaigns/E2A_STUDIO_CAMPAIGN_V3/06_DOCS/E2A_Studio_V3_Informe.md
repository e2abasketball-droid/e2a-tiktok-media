# E2A Creative Studio V3 — Informe de producción

Fecha: 18 dic 2026 · Estado: **masters listos para revisión del dueño, NO PUBLICADOS, sin mensajes a clientes.**
Brief: `E2A_Studio_Master_Prompt_V3.md` (subido por el dueño el 18 dic, 01:48 Madrid). V1 y V2 no se han tocado.

## 1. Entregables

| Versión | Hook | Duración | Toma | Master | Sin música | Interno (NBA) |
|---|---|---|---|---|---|---|
| A · Make Them Stop | "What makes you stop scrolling?" | 33.0 s | A1 | ✓ | ✓ | ✓ |
| B · 70,000 Reasons | "Seventy thousand people didn't follow us by accident." | 31.2 s | B2 | ✓ | ✓ | ✓ |
| C · Built Different | "Your club shouldn't look like every other club." | 30.0 s | C2 | ✓ | ✓ | ✓ |

- **MASTER** = música Hammer exacta (licencia NO verificada). **MUSIC_FREE** = mismo montaje, solo voz: la versión segura hasta tener la licencia.
- **INTERNAL_REFERENCE_NBA_FOOTAGE** = el análisis usa el clip real de Curry (sin licencia) con banner "DO NOT PUBLISH". Nunca publicar.
- 1080×1920, 30 fps, H.264 (CRF 18 master / 20 sin música / 22 interno), yuv420p, faststart, AAC 48 kHz 256 kbps.

Carpetas: `01_MASTERS` · `02_AUDIO` (voz limpia, música duckeada, mezcla, sin música en FLAC + las 6 tomas) · `03_BRANDS` (logos SVG/PNG, mono, iconos, wordmarks, paleta, 2 aplicaciones por club) · `04_QC` · `05_CONTACT_SHEETS` (código de tiempo + fuente por plano) · `06_DOCS` (este informe, inventario y derechos, voces y música, cue sheets) · `07_EDITABLE` (props Remotion = timeline editable y reproducible, plan de audio).

## 2. Qué cambia respecto a V2
- **Música**: la pista Hammer exacta (entrada 1.15 s); cortes en la rejilla de 3.24 s y en los 4 "stops" de la pista.
- **Laietà en 4K original** (`Reel_1_E2A_V2 2.mp4`, 2160×3840) reducido a 1080×1920: adiós a la copia de WhatsApp 576×1024.
- **Un solo ciclo**: sin loop ni vuelta al feed; final en tarjeta CTA con golpe musical.
- **Apertura tipo Reels** con contador ilustrativo (likes 0→1.284 en ≈2.5 s, envíos y reposts independientes), rotulado "ILLUSTRATIVE ENGAGEMENT". B pasa a la cifra real 70.3K; C empuja hacia proceso/marca.
- **Análisis**: congelado 0.4–0.5 s con un círculo y una flecha sobre la recreación 3D (comercial).
- **2 clubes conceptuales** (antes 3), con sistema de identidad completo: Vallencourt BC (escudo V/C, navy + oro cálido + marfil, tres calles) y Vertex Training (V-progreso, grafito + lima + blanco).
- **Voz**: 2 interpretaciones Nathaniel por guion; se eligió una por medición (el dueño debe escuchar).
- **Subtítulos** en unidades de 2–6 palabras, máx. 2 líneas, oro solo en una palabra de énfasis.

## 3. Iteración (hecha, no solo propuesta)
Primer render completo → revisión de hojas de contacto → correcciones → segundo render de los 6 vídeos:
1. El revelado de Vallencourt fundía a negro 0.12 s → eliminado.
2. Títulos y subtítulos quemados en los clips fuente (MIAMI ACTION, HIT THE ROLLER, COVER THE SIDES, CREATE SPACE, "Sided Sled Push"…) chocaban con nuestras etiquetas → nuevos puntos de entrada limpios y un desenfoque suave sobre los rótulos que nuestros subtítulos sustituyen.
3. El clip Triangle llevaba quemado "INTERNAL PREVIEW · UNLICENSED NBA FOOTAGE" (y fotos de agencia de Jordan) → retirado de todas las versiones.
4. Contador del plano Vertex "PROGRAM" chocaba con el recuadro "alternative" del reel → contador solo en "SLED PUSH".
5. Subtítulos largos (hasta 10 palabras) → divididos en unidades de 2–6 palabras.
6. Contador de la apertura B 2.3 s → 2.45 s (brief 2.4–2.8 s).
7. Sin música a −15.1 LUFS → +0.6 dB (−14.5 LUFS, TP −1.4).

## 4. QC — 13 puntos (medido; ver `04_QC/E2A_Studio_V3_Quality_Control.json`)
| # | Criterio | Resultado |
|---|---|---|
| 1 | Formato 1080×1920 · 30 fps · H.264 yuv420p · faststart · AAC 48 kHz 256k | PASS (9/9 archivos) |
| 2 | Duraciones A 33–35 / B 31–34 / C 30–33 s | PASS (33.0 / 31.2 / 30.0) |
| 3 | Un solo ciclo, sin loop ni vuelta al feed | PASS |
| 4 | Apertura Reels + contador 2.4–2.8 s rotulado ilustrativo | PASS (A 2.5 · B 2.45 · C 2.5 s) |
| 5 | Laietà desde original HD/4K, sin reescalar hacia arriba | PASS |
| 6 | Análisis: congelado 0.25–0.55 s, una flecha, un círculo | PASS (A 0.5 · B 0.5 · C 0.4 s) |
| 7 | Sin metraje NBA en comerciales | PASS (solo en INTERNAL, con banner) |
| 8 | Prueba social solo con dato verificado (70.3K, 17 dic) | PASS |
| 9 | Clubes conceptuales ≤3, rotulados "Concept design" | PASS (2) |
| 10 | Voz Nathaniel, 2 interpretaciones, guion íntegro (STT) | PASS (STT inicio y final de los 9 archivos) |
| 11 | Mezcla −14/−16 LUFS, ≤ −1 dBTP, música 12–18 dB bajo voz, sin botes ni whooshes | PASS (master −14.5/−14.6 LUFS, TP −2.0; voz +16–17 dB) |
| 12 | Zonas seguras (120 px lados, 200 arriba, 320 abajo) y subtítulos 2–6 palabras | PASS (revisado en hojas de contacto) |
| 13 | CTA DM "CONTENT" legible ≥2 s + golpe musical final | PASS con matiz: CTA visible 3.8–4.3 s; la lectura tras la última palabra es 1.5–2.3 s (brief 0.8–1.3 s) porque el golpe final cae en el siguiente tiempo fuerte y se respetan las duraciones mínimas |

Sin frames negros > 0.25 s en ningún archivo. **No he escuchado nada**: la mezcla está medida, falta la escucha del dueño.

## 5. Comparación V2 → V3 (nota propia sobre 10, no son datos de audiencia)
| Criterio | V2 | V3 | Motivo |
|---|---|---|---|
| Gancho (primeros 3 s) | 6 | 8 | UI Reels más grande + contador vivo + pregunta directa |
| Calidad de imagen documental | 4 | 8 | 4K original en vez de WhatsApp 576×1024 |
| Ritmo / montaje a música | 6 | 8 | Cortes en la rejilla 148 BPM y en los stops |
| Claridad del mensaje B2B | 6 | 8 | Un guion por ángulo, CTA único |
| Identidad de clubes conceptuales | 5 | 8 | Sistema completo (logo, icono, mono, paleta, 2 aplicaciones) |
| Limpieza visual (texto sobre texto) | 5 | 7 | Rótulos quemados tapados; quedan algunos rótulos del reel fuente ("IN GAME", "alternative") |
| Subtítulos | 6 | 8 | 2–6 palabras, un énfasis |
| Mezcla de audio | 7 | 8 | Ducking con sidechain, voz +16 dB |
| Final / CTA | 6 | 8 | Un solo ciclo, tarjeta clara |
| Riesgo de derechos | 4 | 6 | Versión sin música + NBA solo interno; música y consentimientos siguen pendientes |

## 6. Limitaciones conocidas
- Desenfoques sobre rótulos quemados: discretos, pero se ven como una zona suave del suelo en planos de gimnasio.
- Plano Vallencourt "matchday": el texto "MATCHDAY · HOME" queda pegado al tablero 3D.
- La toma elegida en cada versión se decidió por medición, no por escucha.
- El revelado Vertex de B mantiene de fondo (10 %) el gimnasio desenfocado.

## 7. Antes de publicar (bloqueos)
Licencia Hammer · consentimiento de los dos jugadores del gimnasio · foto 1922 y escudos · términos ElevenLabs · nunca las versiones INTERNAL. Detalle en `E2A_Studio_V3_Inventario_y_Derechos.md`.

Código: rama `claude/project-thread-9f1gpo` (repo e2a-tiktok-media): `template/src/studio/v3/StudioV3.tsx` (composición `StudioV3`), `campaigns/E2A_STUDIO_CAMPAIGN_V3/tools` (gen_v3, mix_v3, mux_v3.sh, qc_v3, contact_v3). Opt-ins nuevos del motor 3D: kit `vallencourt3`, `courtLook.logoY/logoW`.
