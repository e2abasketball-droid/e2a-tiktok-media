# QA — THE EUROPEAN WAY V02 (export revisado en movimiento, 8 dic 2026)

Comprobado sobre el MP4 final (no sobre stills sueltos): hoja de contacto a 2 fps de los 57.9 s, dos previews completos a 270p revisados
con correcciones entre pasadas, y fotogramas a resolución completa de los puntos críticos.

| Control | Resultado |
|---|---|
| Formato | 1080x1920, 30 fps, H.264 + AAC 256k, 57.87 s ✅ |
| Loudness máster | −14.6 LUFS integrado, pico real −1.3 dBTP (WAV de mezcla), LRA 2.8 ✅ (norma −14 ±1, TP ≤ −1) |
| Loudness trial | −14.8 LUFS ✅ |
| Trial distinto | SSIM 0.81 frente al máster (gancho A en lugar de B, zoom 3 %, color, EQ de voz, nitidez, reencode) ✅ |
| Fotogramas negros / huecos | `blackdetect` sin resultados ✅ |
| Voz | misma toma Nathaniel de V01, 0 créditos nuevos ✅ |
| SFX | 15 eventos, solo impact/whoosh/tick/whip/bass_hit; sin botes, chirridos, aro ni público ✅ |
| Rojo | solo en STOP (señal, banda y destello del gancho) ✅ |
| Logo antes del gancho | ninguno ✅ |
| Subtítulos | 130/130 palabras sincronizadas (mismas marcas Scribe), números en dígitos, nunca dentro de logos ✅ |
| Créditos de foto | en pantalla en cada plano con foto ✅ |
| Hechos | 5/6 European-born (Embiid neutral), 13 cantera / 16 debut, EuroLeague MVP 2018, 61/71/70, Mundial 2023 y EuroBasket 2025 ✅ |
| 3D | misma jugada validada (test-play 29/29); 3 planos revisados fotograma a fotograma; el pase extra sale en "the extra pass" ✅ |
| TypeScript | `tsc --noEmit` sin errores en las composiciones ✅ |
| V01 | render intacto (solo se exportaron helpers), máster V01 sin tocar ✅ |

Correcciones hechas durante la QA: solapes de texto sobre Jokić, Giannis y Wembanyama (degradados laterales y recortes más pequeños), mapa del
segmento 70 subido para no chocar con las barras, "13" sin contraste (oro sobre oro → blanco en panel), texto de "EuroLeague MVP" sobre la cara
de Luka (subido), plano vacío en "Before the NBA" (añadido "BEFORE THE [NBA] · EUROPE CAME FIRST"), tiras de "Different journeys" que no se
abrían del todo, fondo rojizo en el montaje (rojo reservado a STOP), bandera de Eslovenia sin escudo (se confundía con otra), cámara del plano
MOVE detrás del tablero (rehecha), plano MOVE y DECISION demasiado cenitales (rehechos).

Limitaciones conocidas:
- El plano MOVE (corte) es cercano y rápido: se lee la flecha y el corte, pero no se ve la pista entera.
- El loop no es perfecto al fotograma: el final funde a la misma arena borrosa del fotograma 0, así que el salto a STOP es suave pero no idéntico.
- La acentuación de Ć en Anton queda algo a la derecha (diseño de la fuente).
- Permiso del logo NBA para redes sin confirmar; derechos de imagen de jugadores no cubiertos por las licencias CC (uso editorial).
- La foto de Alemania es de un amistoso (ago. 2023, previo al Mundial), con pie de foto honesto; no hay foto libre del equipo campeón en Commons a la vista.
