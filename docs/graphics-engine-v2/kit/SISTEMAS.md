# Los sistemas de E2A, uno por uno

Los nombres son los del encargo del 23 de diciembre; la columna "Dónde vive" es la pieza real, para no duplicar nada. **Solo** = actúa en cualquier jugada nueva sin pedirlo.
**A mano** = hay que elegirlo o escribirlo. Todo lo que se añadió en la V3 se puede apagar (última columna) y entonces sale lo de la V2.1.

| Sistema | Dónde vive | Cómo se usa | ¿Solo? | Vuelta atrás |
|---|---|---|---|---|
| **Character Library** | `src/gev2/cast.ts`, `public/gev2/athletes/`, `tools/gev2/athletes/` | doce personas (`c1` a `c12`) sobre cinco cuerpos; dorsal y cara fijos en toda la película | Solo | `cast` del montaje |
| **Skin System** | `src/gev2/skin.ts`, `hair.ts`, `face.ts` | acabado `semi`: piel, barba, labios, dientes, mirada. Músculo que trabaja y pelo con forma: `body: {"muscle": 1, "hair": 1}` | Solo; músculo y pelo, con `upgrade.py --look v3` | `SKIN.semi`, `GAZE.spread`; quitar `body` |
| **Uniform System** | `kits.ts`, `cloth.ts`, `wrinkles.ts`, `tools/gev2/motion/cloth.py` | doce equipaciones, `kits: {"O": "white", "X": "navy"}`; el bajo del pantalón y de la camiseta se mueve. Pliegues que nacen de la postura (brazo arriba, giro, rodilla levantada): `body: {"wrinkle": 1}` | Solo; el color a mano; los pliegues, con `upgrade.py --look v3` | `kit/equipaciones.json`; quitar `body` |
| **Basketball Physics** | `tools/gev2/ball/`, `src/gev2/ball/net.ts` | vuelo, bote, giro y cinco finales de red salen de la jugada | Solo | `--rhythm authored` |
| **Hand Contact System** | `tools/gev2/motion/{contacts,handpose,touch}.py`, `src/gev2/hands.ts` | la mano se coloca sobre el balón y los dedos no entran en él | Solo | `GIVE=0` en `handpose.py` |
| **Locomotion System** | `tools/gev2/motion/{engine,plan,compile,plant,legroom,swingfold,armswing}.py` | carrera, frenada, cambios de dirección; el pie plantado se queda quieto. Brazos que se mueven contra las piernas: `GEV2_ARMSWING=1` al calcular la jugada | Solo; los brazos, a mano | `GEV2_PLANT=0` |
| **Defensive Movement** | `tools/gev2/motion/{behave,guard,slide,screening}.py`, esquemas en `tools/gev2/tactics` | defensa individual, ayudas y zona (`zone212`) que reaccionan al balón | Solo; el esquema, a mano | — |
| **Shooting System** | `motion/shotform.py`, `motion/flight.py`, `"rise": {}` en la jugada | tiro con guía; bandeja en carrera, caída con gravedad, brazos que bajan con el cuerpo | Solo, salvo `rise` | `GEV2_SETTLE=0`, `GEV2_FALL=0` |
| **Passing System** | `tools/gev2/passes.py`, `ball/refit.py` | pecho, picado, por arriba y globo; velocidad y línea comprobadas | Solo | — |
| **Lighting Presets** | `src/gev2/styles.ts` (`LIGHTING`), `kit/luces.json` | A a F del encargo: `broadcastV3`, `cinematic3d`, `socialV21`, `hyperrealV3`, `tacticalV21`, `hybridV3` | A mano: `style` del plano | — |
| **Arena System** | `Arena.tsx`, `ball/stand.ts`, `kit/escenario.json` | versión limpia (`calm`) para explicar y la completa para lucir; canasta profesional `hoop: "pro"`; banquillos con chaqueta de calentamiento y primeras filas con hombros, `people: 1` | A mano: `upgrade.py --look v3` | sin `--look` |
| **Parquet** | `Court.tsx`, `tools/gev2/pieces/looks.json` | arce en placas, focos discretos en el barniz; medidas FIBA comprobadas con `qc/scale.py` | A mano: `upgrade.py --look v3` | sin `--look` |
| **Tactical Camera** | `src/gev2/cam/`, `tools/gev2/follow.py`, `pieces/reads.py` | encuadre que mantiene dentro a quien importa y deja sitio al texto | Solo dentro de una historia | `kit/camaras.json` |
| **Cinematic Camera** | `cam/presets.ts`, `cam/director.ts` | `socialLow`, `socialTrack`, `socialRim`; las finalizaciones de una historia | A mano o por la historia | — |
| **Mirror System** | `tools/gev2/motion/flip.py`, `flip: true` en una historia | cualquier jugada hacia el otro lado, exacta y sin volver a calcular los cuerpos (19 s): versiones trial, lecciones "por los dos lados" | A mano | borrar los archivos `-flip` |
| **Graphics Overlay System** | `src/gev2/vfx/`, `src/gev2/edit/` | 26 gráficos de pista y los títulos, subtítulos y tarjeta final | Solo dentro de una historia | — |
| **Render Profiles** | `src/gev2/edit/profiles.json` | `gev2-export.mjs --profile PREVIEW`, `PRODUCTION` o `ULTRA` | A mano | — |
| **Quality Control** | `tools/gev2/qc/run.py --final` | una orden, unos 20 s por reel (`kit/JUECES.md`) | A mano, siempre antes de entregar | — |

## Lo que cambia en cada perfil

| Perfil | Para qué | Qué cambia | Segundos por imagen (1080 × 1920, 4 núcleos, sin tarjeta gráfica) | Memoria |
|---|---|---|---|---|
| **PREVIEW** | táctica, posiciones y movimiento | mitad de tamaño, sin desenfoque de fondo ni sombras de contacto | 0,47 plano cercano, 0,57 plano general | 3,9 GB |
| **PRODUCTION** | los vídeos de cada día: Instagram, TikTok, E2A Learn | tamaño real, luces, sombras y reflejos completos | 1,5 cercano, 1,8 general | 4,7 GB |
| **ULTRA** | presentaciones, anuncios, vídeos especiales | todo dibujado 1,5 veces más grande y reducido; desenfoque de movimiento real en los planos cercanos (`role: hero`), los tácticos quedan nítidos | 5,7 cercano, 4,0 general | 4,5 GB |

Medido el 24 de diciembre de 2026 en la nube, con los planos 300 y 500 del reel Zone Offense. Un reel de 40 s son 1.200 imágenes: unos 10 minutos en PREVIEW, 35 en PRODUCTION y 85 en ULTRA (la versión trial, 1.087 imágenes, tardó 72 minutos). En un giro de cámara muy rápido, `"tier": "ULTRA_ADAPT"` en ese plano quita las copias (9 a 10,5 s por imagen). La máquina dibuja una película a la vez (`tools/gev2/lock.sh`). Si se corta, sigue donde estaba; si cambia un plano, solo se vuelve a dibujar ese plano; si cambia un subtítulo o se acorta el final, solo esos segundos.
