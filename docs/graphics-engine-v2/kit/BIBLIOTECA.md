# Biblioteca del Graphics Engine V2.1

Una página para elegir sin leer código. "Recomendado" = lo que mejor ha salido en las comparaciones de la V2.1; **la aprobación es del propietario y todavía no la ha dado**. Todo lo de la V2 sigue existiendo con su nombre.

| Pieza | Recomendado | También hay | Dónde |
|---|---|---|---|
| **Estilo completo** (pista, sala, luz, color, ropa) | `socialV21` para reels y ganchos; `tacticalV21` para explicar | `signatureV2`, `cinematic3d`, `tacticalPro` y ocho estilos de prueba | `kit/looks.json`, `template/src/gev2/styles.ts` |
| **Luz** | `socialV21`, `tacticalV21` | 15 de la V2; `noirRim` y `theatre` solo para portadas: esconden caras | `kit/luces.json`, `lights.ts` |
| **Color** | el del estilo | 12 | `post.ts` (`GRADES`) |
| **Jugadores** | doce personas (`c1` a `c12`) sobre cinco cuerpos: base, escolta, alero, ala-pívot y pívot. El dorsal y la cara no cambian en toda la película | acabado `semi`; `stylised` y `realistic` son pruebas | `cast.ts`, `template/public/gev2/athletes/` |
| **Piel, pelo, ojos** | los números de `semi` | cada número se puede cambiar para un retrato | `skin.ts`, `hair.ts`, `face.ts`, `ATHLETES_V2.md` |
| **Equipaciones** | `navy` contra `white` | `gold`, `ice`, `charcoal`, `whiteGold`, `midnight`, `black`, `cobalt`; `lab` (gris, sin equipo) | `kit/equipaciones.json`, `kits.ts` |
| **Tela que se mueve** | bajo del pantalón y de la camiseta, calculado con los cuerpos | sin tela, para pruebas rápidas | `tools/gev2/motion/cloth.py` |
| **Pista** | la del estilo: arce mate y reflejo con tope del 30 % | 12 maderas | `Court.tsx` (`WOODS`) |
| **Pabellón** | `gameHall` (social), `teachingHall` (táctica) | 9 | `Arena.tsx` (`ARENAS`) |
| **Movimiento** | todo por defecto: bote natural, defensa con hábitos por jugador, bloqueos con peso, mate con carga y caída | `--rhythm authored` devuelve el bote de la V2 | `tools/gev2/motion/`, `tools/gev2/ball/`, `MOTION_V2.md`, `BALL_V2.md` |
| **Tiro** | una mano con guía, tres estilos repartidos entre los jugadores | | `motion/shotform.py` |
| **Red y aro** | la red elige sola entre cinco finales (limpio, tablero, mate, bandeja, aro y dentro) | | `ball/net.py` |
| **Cámaras** | `tacticalMain`, `tacticalMainClose`, `tacticalWing` para explicar; `socialLow`, `socialTrack`, `socialDribble`, `socialRim` para lucir | 24 en total; si no se pide ninguna, el programa prueba varias y se queda con la que tiene menos fallos | `kit/camaras.json`, `CAMERA.md` |
| **Gráficos en la pista** | uno por parada: `closeoutDistance`, `openShooter`, `helpCommit`, `passWindow`, `playerRing` | 26 | `VFX.md`, `template/src/gev2/vfx/catalogue.ts` |
| **Cortes** | corte limpio en la jugada; `focusShift` o `freezeFlash` para la repetición, que siempre lleva escrito REPLAY | 14 | `EDIT.md` |
| **Jueces** | todos, siempre: `play21.py` los llama solo | | `kit/JUECES.md` |
| **Calidad del dibujo** | `reel` para todo lo que se enseña; `borrador` para mirar movimiento | `CINEMATIC_GL` solo para una portada o un congelado: cuesta unas diez veces más | `kit/exportar.json`, `RENDER_CORE.md` §5 |
| **Una jugada nueva** | copiar `kit/jugada.json` y cambiarla | `jugada-2.json`, `jugada-blitz-a.json`, `jugada-blitz-b.json` | `kit/JUGADA.md` |

## Jugadas listas

| Jugada | Identificador | Estado |
|---|---|---|
| Spain pick and roll con mate | `gev2-spain-dunk-b` | la de la película; un antebrazo roza 0,07 s |
| Drive & Kick con dos pases | `gev2-rotation-b` | la de la película; cinco saltitos cortos |
| Uno contra uno | `gev2-iso-b` | sin avisos |
| Dos contra uno sobre el balón, continuación corta, triple | `gev2-jugada-blitz-a`, `gev2-jugada-blitz-b` | de la prueba de esfuerzo; sin película final |
| Bloqueo, triple de esquina, bloqueo por debajo | `gev2-jugada-bloqueo`, `gev2-jugada-esquina`, `gev2-under` | de las pruebas del programa |
| `gev2-spain`, `gev2-spain-dunk`, `gev2-rotation`, `gev2-iso`, `gev2-hammer`, `gev2-zone23` | | **solo para comparar con la V2**: conservan fallos (`STATUS_V21.md`, E05) |

## Reglas que ahorran repetir
1. Primero la jugada y sus comprobaciones (segundos); después los cuerpos (minutos); al final el dibujo (un segundo y medio por fotograma).
2. Un cambio de luz o de piel se mira **al lado de la V2**, con todos los tonos de piel, antes de dibujar una película.
3. Un solo gráfico por idea. Los metros van en su línea. El rojo es solo para el error de la defensa.
4. Si un juez dice FAIL, está mal la jugada o la frase, no el juez.
5. Antes de probar una idea, buscarla en `EXPERIMENT_LOG_V21.md`: 112 ya no funcionaron.
