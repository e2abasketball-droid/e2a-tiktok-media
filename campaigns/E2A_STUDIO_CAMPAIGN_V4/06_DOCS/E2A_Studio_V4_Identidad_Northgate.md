# NORTHGATE BASKETBALL CLUB — identidad conceptual (V4)

**Club ficticio, diseño conceptual.** Se etiqueta siempre como "CONCEPT DESIGN · FICTIONAL CLUB". No representa a ningún club real.

## Paleta (sin azul ni dorado)
| Uso | Color | HEX |
|---|---|---|
| Rojo intenso (principal) | rojo | `#C8102E` |
| Rojo profundo (sombras, tono diagonal del escudo) | rojo oscuro | `#8E0B20` |
| Negro carbón | carbón | `#151517` |
| Blanco roto | off-white | `#F3EEE4` |

## Tipografía
- Titulares: **Big Shoulders Display 900** (condensada deportiva, OFL).
- Apoyo: **Antonio 700** (OFL). Ambas en `template/public/fonts/studio4/`.

## Piezas (SVG + PNG en `05_BRANDS/northgate/`)
- `northgate_crest` (+ `_mono`): escudo original. Campo rojo con diagonal en rojo profundo, puerta de castillo negra (dos torres almenadas, aspilleras, muralla, rastrillo en arco = "gate"), estrella polar blanca de 4 puntas ("north"), banda carbón con NORTHGATE / BC.
- `northgate_icon` (+ `_mono`): icono cuadrado redondeado con puerta + estrella (avatar, marcador).
- `northgate_monogram`: "N" roja sobre placa carbón con estrella.
- `northgate_wordmark` / `_light`: NORTHGATE + regla roja + BASKETBALL CLUB.

## Aplicaciones en el vídeo
- **Equipación local**: camiseta roja `#C8102E`, ribetes y pantalón carbón, número blanco roto con contorno carbón, calcetines rojos (motor 3D, `kitSet: 'northgate'`).
- **Equipación visitante**: blanco roto con ribetes y números rojos (`kitSet: 'northgate_away'`, incluida en el motor; no aparece en el master). En el vídeo, el rival viste pizarra `#5B6068`.
- **Pista**: parquet oscuro "ebony" (material distinto, no un filtro), zona roja, líneas blanco roto, escudo en el círculo central, gradas carbón-rojo, cinta LED roja (`courtLook.floor: 'ebony'`, `episode.brand: 'northgate'`).
- **Gráficos tácticos**: elipse roja en el suelo, trayectoria discontinua blanco roto, etiqueta roja "NGT 1 · DRIVE" en Big Shoulders.
- **Marcador**: icono + NGT rojo + resultado blanco roto + cuarto en carbón.
- **Pieza social terminada**: post de `northgate.bc` con banda MATCHDAY 12 / HOME.
- Portadas, posts y elementos de pabellón: misma paleta y tipografías (ver paleta y piezas).

## Cómo se aplica en el motor (opt-in, no cambia valores por defecto)
`episode.brand: 'northgate'`, `episode.courtLogoSrc: 'studio4/brands/northgate_crest.png'`, `play.kitSet: 'northgate'`,
`play.courtLook: {paint: 'rgba(168,10,34,0.96)', floor: 'ebony', ink: 'rgba(243,238,228,0.95)', matte: 1, logoFlip: true}`.
Configs exactas: `07_3D/R0..R3*.json`.
