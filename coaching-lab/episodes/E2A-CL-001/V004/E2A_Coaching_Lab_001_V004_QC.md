# I · Control de calidad · Coaching Lab 001 V004

**Qué se ha inspeccionado de verdad.** Claude ha mirado fotogramas del render final: tiras de los 22 planos (cada 0,3 s en la pista de entrenamiento, cada 0,13 s en la arena), los 40 fotogramas seguidos del pase (32,20–33,50, sacados del máster) y, en la transición, el pase y la bandeja del 2 contra 1, uno de cada uno o dos. Claude **no puede ver el vídeo a velocidad normal ni oírlo**. El audio se ha medido. Falta que una persona lo vea y lo escuche entero, y que un entrenador revise el ejercicio.

## Comprobaciones automáticas sobre el máster
| Control | Resultado |
|---|---|
| Formato | H.264, 1080×1920, 30 fps, 1.482 fotogramas, 49,4 s, 14,2 Mbps; AAC 48 kHz |
| Sonoridad | −14,0 LUFS, pico real −2,1 dBTP |
| Control de audio (`e2a_audio_gate.py`) | sin fallos; un aviso (un efecto queda por debajo del margen recomendado respecto a la voz). La última palabra acaba en 47,42 s, nada se corta |
| Fotogramas dañados (`odd_frames.py`, nuevo) | ninguno en 1.482 |
| Continuidad del balón y de los cuerpos (`judge_continuity.py`, nuevo) | 0 fallos, 6 avisos. La V003 da 6 fallos |
| Reglas del ejercicio (`cl001v4_validate.py`) | 27 de 27 |
| Cuerpos que se atraviesan | 0 |
| Cambios bruscos de brillo | como mucho 1 por segundo (límite 3) |
| Imagen y sonido (`run.py --final`) | correctos |
| **Balón, táctica, baloncesto, cámara y gráficos (`run.py --final`)** | **siguen dando fallos**; están declarados abajo |
| Tipos del motor | sin errores |
| Pruebas del motor | 9 fallan, todas por cambios anteriores a esta versión; la única que rompió la V004 está corregida |

## Defectos encontrados y corregidos en esta versión
| Dónde | Defecto | Arreglo |
|---|---|---|
| Jugada del pase | el balón saltaba a 28 m/s después del segundo pase | #5 sale antes y el pase dura lo que debe |
| 2 contra 1 | el balón saltaba a 30 m/s en la recepción | otra carrera para #5 |
| Error y corrección | en la primera prueba los jugadores salían más pequeños que en la V003 | cámara más cerca |
| 0–4,9 | el público casi no se veía | más luz en la grada y menos desenfoque |
| 5,2–5,9 | 49 fotogramas en blanco por falta de memoria durante el render | repetidos; de ahí sale el detector nuevo |
| 25,2–28,5 | #1 y su aro rojo quedaban cortados por el borde | otra cámara con margen |
| 46–49,4 | el entrenador salía del cuadro y volvía | movimiento de cámara más corto |

## Límites que quedan
- **13,3 s:** el entrenador da el balón 0,6 m por dentro de la banda, detrás del medio campo. Sale de la pista en cuanto #1 lo recibe.
- **Entrenador de cerca (14–16, 24, 36 y 46 s):** la ropa inferior se lee como pantalón corto sobre mallas, no como pantalón largo. La cara y las manos son sencillas.
- **32,4–32,6:** el balón pasa por delante de #4 en la imagen. No lo toca.
- **43,1:** el pase del 2 contra 1 sale muy cerca de los brazos de #1 (el juez mide 9 cm). Un defensor real podría tocarlo.
- **35,1 y 41,7–44,6:** el juez marca siete arranques o frenadas secos de #1, #2 y #3. En los fotogramas no se ve salto.
- **9,3:** el entrenador mueve el pie de pivote 28 cm antes de dar el balón.
- **18,5 y 24,2:** dos rótulos duran 0,88 s, menos de lo recomendado, porque siguen a la voz.
- **5,0 y 46,0:** los títulos llevan placa. El juez no la admite; se ha puesto a propósito para que se lean sobre las ventanas.
- **25,2–28,5:** jugadores pequeños (11 % del alto), porque hay que ver a los cinco a la vez.
- **47,6:** los pies del entrenador rozan el borde inferior durante el movimiento de cámara.
- El balón no se ve cuando el sujeto es una persona (los dos defensores, el entrenador, #1 volviendo, el grupo siguiente).
- Los avisos de «fuera de la pista» y «cámara en la grada» son del juez, que solo conoce medio campo y pabellones con grada.
- El público es 3D sencillo: se mueve y reacciona, pero no aguanta un primer plano.
- El motor es propio (three.js). No hay proyecto de Unreal Engine.
