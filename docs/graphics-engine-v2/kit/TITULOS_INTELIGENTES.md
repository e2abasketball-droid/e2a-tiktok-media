# Titulares inteligentes y render en dos pasadas (V3, 24 dic 2026)

Origen: brief del dueño "2-3 ZONE HIGH POST REMASTER V002 · OPTIMIZED TYPOGRAPHY & VISUAL CLARITY". Los titulares de la V001 eran
demasiado grandes y tapaban la canasta, el tablero y a los jugadores.

## 1. Colocación inteligente (`tools/gev2/pieces/placement.py`)
Para cada titular marcado con `auto`, la herramienta mira **todos los fotogramas** en los que está en pantalla, con la cámara de cada plano,
y protege:
- jugadores (todos, o la lista `protect`), con 14 px de aire;
- balón y su trayectoria (la unión de los fotogramas cubre el vuelo);
- canasta: tablero, aro, red y marcador de posesión;
- gráficos del suelo activos (aros, pases, glow, ghost route, distancias, palabras);
- subtítulos, indicador de lecturas, logo y CTA, y los titulares ya colocados.

Elige **un sitio y un tamaño por ventana** (no se mueve ni cambia de tamaño dentro del plano). Si no cabe, aplica el orden del dueño:
1. más pequeño → 2. sin márgenes de placa → 3. otra zona libre → 4. menos tiempo en pantalla → 5. etiqueta compacta (`fallback`) → 6. se retira.
El informe (`--report`) dice qué decidió en cada titular. `--audit edit.json` revisa cualquier montaje fotograma a fotograma.

Geometría: `scripts/gev2-cam.mts geo` (`src/gev2/cam/geo.ts`, ahora con `rim` y `paint`).

```bash
python3 tools/gev2/pieces/highpost_titles_v2.py edit.json titles.json     # ejemplo: titulares del reel poste alto
GEV2_ANIM=/tmp/hp/anim python3 tools/gev2/pieces/placement.py titles.json placed.json --report placement.json
GEV2_ANIM=/tmp/hp/anim python3 tools/gev2/pieces/placement.py placed.json --audit
```

## 2. Capas nuevas (`template/src/gev2/edit/reel.tsx`)
- `headline`: 1-2 líneas condensadas blanco/dorado; placa navy discreta con línea dorada fina (o sin placa: `plate:false`); entra con
  máscara, sale hacia arriba; **sin oscurecer la imagen**. `x`, `y`, `size` los pone placement.py.
- `chips`: fila de etiquetas pequeñas (número dorado + palabra) que entran una a una (recap).
- `tracker` acepta `scale`, `w`, `align` (versión compacta). Todo opt-in: los vídeos anteriores no cambian.

## 3. Dos pasadas (`tools/gev2/pieces/overlay.sh`)
1. **Plate**: el montaje con `"layers": []` (3D + gráficos del suelo), una vez, en ULTRA.
2. **Titulares**: el mismo montaje con `"pass": "overlay"` → PNG transparentes (~0,1 s por fotograma, sin 3D).
3. ffmpeg los une y copia el audio aprobado sin tocarlo.
Cambiar un titular cuesta minutos, no una hora de render.
