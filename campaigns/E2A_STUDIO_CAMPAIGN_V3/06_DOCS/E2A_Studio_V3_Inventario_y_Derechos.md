# E2A Studio V3 — Inventario de fuentes y derechos

Fecha: 18 dic 2026. Estado: **INTERNO, NO PUBLICADO**. Nada de esto concede licencias: donde no hay evidencia, se marca "no verificado".
Los puntos de entrada/salida exactos de cada plano están en `cue_sheets/{A,B,C}_V3_cue_sheet.md` (columna "in" = segundo de la fuente).

## 1. Vídeo

| Fuente (ruta en el proyecto) | Resolución / fps / duración | Uso en V3 | Derechos |
|---|---|---|---|
| `/mnt/project-files/Reel_1_E2A_V2 2.mp4` (= `Reel_1_E2A_V2.mp4`, idéntico byte a byte) | 2160×3840 · 30 · 36.57 s | Documental Europa–Laietà 1922 (apertura IG + planos documentales). Reducido a 1080×1920 (lanczos, sin reescalado hacia arriba) → `studio3/clips/laieta4k.mp4` | Producción propia de E2A. **Foto de archivo 1922 (s 26–27 de la fuente): derechos no verificados.** Escudos de clubes en cartel Laietà: pedir OK al club. Presentadores: consentimiento propio supuesto, no documentado. |
| `studio2/clips/gym.mp4` (reel de fuerza, Marcos/Adrià) | 1080×1920 · 30 · 36.2 s | Entrenamiento (drop split 12.0–13.9, sled push 19.0–21.0, bosu 28.4–30, IN GAME 22–26) | Producción propia. **Consentimiento escrito de los dos jugadores: pendiente.** Los rótulos quemados del reel original se cubren con un desenfoque suave donde nuestros subtítulos los sustituyen. |
| `studio2/clips/elev_clean.mp4` | 1080×1920 · 30 · 20.2 s | Análisis con congelado + flecha + círculo (versión comercial) | Recreación 3D propia (motor E2A). Libre. |
| `studio2/clips/miami.mp4`, `hammer.mp4`, `pf1/3/4/6/7.mp4` | 1080×1920 · 30 | Tácticas, 3D, muro de prueba social | Renders 3D propios de E2A. `pf3`, `miami` llevan subtítulos quemados → tapados con desenfoque. |
| `studio3/clips/val_hero.mp4` | 1080×1920 · 30 · 3.67 s | Club conceptual Vallencourt (pista con escudo, equipaciones) | Render 3D nuevo, propio. |
| `studio3/clips/curry_INTERNAL.mp4` ← `/mnt/project-files/Grabación de pantalla 2026-12-13 184135.mp4` (1838×976, corte 28.8–34.0) | 1080×1920 (pad) · 30 · 5.2 s | **Solo versiones INTERNAL** | **Imágenes NBA/retransmisión sin licencia. Nunca en comercial.** Las versiones internas llevan banner fijo "DO NOT PUBLISH". |
| `studio2/clips/triangle.mp4` | — | **Retirado en V3** (lleva quemado "INTERNAL PREVIEW · UNLICENSED NBA FOOTAGE" y fotos de agencia de Jordan) | — |

## 2. Audio

| Fuente | Datos | Derechos |
|---|---|---|
| `E2A_Hammer_Action_Music.wav` (subido 18 dic, 2 copias idénticas, sha256 9f509418…feea8b) | 70.889 s · 44.1 kHz · ≈148 BPM; frase cada 3.24 s; 4 cortes de 0.1 s (fuente 7.58, 14.08, 20.55, 30.3); final abrupto a 70.89 s | **Licencia NO verificada.** El propio event map dice "extracted intact from supplied video; not verified as music-only". Por eso cada vídeo se entrega también **SIN MÚSICA**. No afirmar que hay licencia. |
| Narración Nathaniel (ElevenLabs, voz 9rR45HW0vcBmpCbkc4m9, eleven_v4), 6 tomas (A1 A2 B1 B2 C1 C2), 1.662 créditos | Ver `E2A_Studio_V3_Voces.md` | Generada con la cuenta E2A. **Revisar términos comerciales del plan ElevenLabs antes de pautar anuncios.** |
| Efectos de sonido | Ninguno (no hay botes de balón ni whooshes) | — |

## 3. Datos y marcas

- **70.3K seguidores**: captura del dueño, 17 dic 2026 21:24Z (perfil: 50 publicaciones, 70.3K seguidores, 104 seguidos). Es la única cifra real que aparece; se rotula "Instagram followers as of 17 Dec 2026".
- **Contador de la apertura** (likes 0→1.284, envíos, reposts): **ilustrativo**, rotulado "ILLUSTRATIVE ENGAGEMENT". Cifras reales del reel 1922: 213 likes, 27 comentarios, 47 compartidos.
- **Vallencourt BC** y **Vertex Training**: clubes **ficticios** creados para V3, siempre rotulados "CONCEPT DESIGN". No son clientes. Comprobación de nombres: no se ha hecho búsqueda de marcas registradas.
- Logo E2A 2026 oficial.

## 4. Bloqueos antes de cualquier uso público
1. Licencia de la música Hammer (o usar el master sin música + música licenciada).
2. Consentimiento escrito de los jugadores del reel de gimnasio.
3. Derechos de la foto de archivo de 1922 y OK de los clubes por los escudos.
4. Términos comerciales de ElevenLabs.
5. Las versiones INTERNAL (NBA) no se publican nunca.
