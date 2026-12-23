# Registro de experimentos: noche del 23 de diciembre de 2026

> The 390 experiments of V2.1 are in `EXPERIMENT_LOG_V21.md`. Read "Descartado" in both before trying an idea again.

**Para qué sirve.** Aquí está cada prueba con sentido de esta noche, también las que salieron mal. Quien siga trabajando (persona o Claude) mira primero aquí para no repetirla.

**Cómo se lee**
- *Se ve*: lo que se aprecia en la imagen, a ojo. *Se midió*: número con su medidor. "Sin dato" = nadie lo midió.
- *Coste*: solo si un archivo lo dice.
- *Decisión*: **Aprobado para continuar**, **Prometedor**, **Necesita mejoras**, **Descartado** o **Bloqueado**.
  "Aprobado para continuar" quiere decir que el equipo sigue por ahí. **No es la aprobación del propietario** ni permiso para publicar.
- *Prueba*: siete letras y cifras (`5aa7f79`) son un cambio guardado en el repositorio (`git show 5aa7f79`). Una ruta es una imagen dentro de `/tmp/gev2/out/`; hay una copia
  reducida de todas en `/tmp/gev2/out/bench/proof/`. Esa carpeta desaparece con la máquina: ver `NEXT_ACTIONS.md`.
- Un cambio de un número que nadie miró **no** es un experimento y no se cuenta.
- *Ola 3*: las filas que nombran una rama `gev2/w3-...` salen de la guía de esa rama tal como estaba a las 05:46 UTC del 23 de diciembre, no de una prueba repetida aquí, salvo donde se dice.
- *Ola 4* (06:26 a 07:40 UTC): filas de los informes finales de sus siete líneas; las imágenes están en `/tmp/gev2/out/w4<línea>/`. Las filas cuya prueba es "informe de la línea" son cosas que alguien probó, vio fallar y no guardó en imagen.
- *Después del jurado* (09:07 a 09:22 UTC): MOV-48 a MOV-50, CAM-31, TRN-17, TRN-18, QC-16 y QC-17. Son las correcciones de las versiones V002. QC-18 es de las 09:45.

## Cuántas pruebas hay, contadas sin adornos
| Grupo | Objetivo del propietario | Filas aquí | Variantes distintas vistas en imagen | Aprobado para continuar | Prometedor | Necesita mejoras | Descartado | Bloqueado |
|---|---|---|---|---|---|---|---|---|
| ART · direcciones de arte | 8 | 19 | 11 estilos completos (el resto son textos) | 7 | 3 | 3 | 6 | 0 |
| PLY · personajes | 12 | 30 | 12 personajes y 5 cuerpos | 19 | 2 | 1 | 8 | 0 |
| LGT · luces | 12 | 20 | 15 luces, 14 con números | 6 | 4 | 2 | 8 | 0 |
| MAT · materiales | 10 | 18 | 10 maderas y 10 tratamientos de color, con números | 6 | 4 | 2 | 6 | 0 |
| ENV · pistas y pabellones | 8 | 16 | 9 salas | 3 | 3 | 3 | 7 | 0 |
| CAM · cámaras | 12 | 31 | 12 planos y 2 cámaras a mano (`bench/kit_camaras.jpg`) | 14 | 6 | 2 | 8 | 1 |
| FX · efectos tácticos | 20 | 42 | 24 efectos en un momento real | 17 | 9 | 3 | 13 | 0 |
| MOV · movimiento corporal | 15 | 50 | ver filas | 21 | 5 | 3 | 20 | 1 |
| BAL · física del balón | 15 | 19 | ver filas | 14 | 0 | 1 | 3 | 1 |
| TRN · transiciones | 12 | 18 | 14 transiciones | 8 | 8 | 1 | 1 | 0 |
| QC · control y herramientas | - | 18 | ver filas | 17 | 1 | 0 | 0 | 0 |
| CYC · Cycles y Unreal | - | 12 | ver filas | 4 | 3 | 1 | 2 | 2 |
| **Total** | **124** | **293** | | **136** | **48** | **22** | **82** | **5** |

Los diez grupos del propietario tienen al menos tantas filas como pedía. Honestidad sobre lo que falta:
- **Las 14 luces, los 11 estilos, las 10 maderas y los 10 tratamientos de color tienen números.** Luces y estilos se midieron dos veces: la segunda, con la ropa definitiva (`LOOK.md` §6 y §8). Las filas de abajo guardan los primeros números.
- **Los primeros planos de materiales** se han dibujado en la hoja 04 (camiseta, piel, zapatilla, balón, red y suelo). Las maderas y pinturas sueltas, una por una, no: no cuentan como experimento.
- **Un número alto no es un estilo bueno**: mide si la camiseta y el balón se separan del suelo. Lo demás es opinión de quien miró.
- **Los personajes se han visto de pie y a media distancia**, no uno por uno en juego.
- **Las transiciones se han visto en tres fotogramas cada una**; en movimiento solo se ha visto la pieza de demostración.
- **MOV y BAL** son decisiones de un sistema, no variantes de un catálogo: cada fila es algo que se probó y se midió o se vio fallar.

## ART · Direcciones de arte
Misma jugada, mismo instante, misma cámara; cambia todo el estilo (suelo, sala, luz, ropa, color). Cifras: distancia de color al suelo, atacante / defensor / balón, y parte de la imagen en negro cerrado;
límites de trabajo 18 y 25. Los 11 estilos salen de una sola pasada con las manos, las zapatillas y la grada nuevas (`LOOK.md` §8 en la rama `gev2/w3-fix`, `c2fdf9f`).

| Id | Hipótesis | Configuración | Se ve | Se midió / coste | Problema o lección | Decisión | Prueba |
|---|---|---|---|---|---|---|---|
| ART-01 | madera miel y sala oscura = imagen de marca | `signature` | cálido, elegante; manchas de focos en el suelo | 55/57/24; 2,1 % en negro | el balón queda bajo el límite y se pierde detalle en lo oscuro | Descartado (lo sustituye ART-09) | `render/sheet_styles_tactical.jpg` |
| ART-02 | menos color = más cine | `cinematic` | suelo apagado, defensa de azul noche | 32/16/25 | se queda a medias: ni dramático ni claro; la defensa no pasa el límite en ninguna versión | Descartado (lo sustituye ART-10) | `render/sheet_styles_tactical.jpg` |
| ART-03 | sala vacía = más atención a la jugada | `tacticalStudio` | muy claro, tablas grises | 51/58/38, ningún límite roto | algo frío; la peor parte del contorno azul en 11 (ART-11: 20) | Descartado (lo sustituye ART-11) | `render/sheet_styles_tactical.jpg` |
| ART-04 | suelo gris oscuro para vídeos "de élite" | `darkElite` | distinto y serio, oro y blanco destacan | 51/49/38 | sin color el balón queda en 5: solo se ve por su color | Prometedor | `render/sheet_styles_tactical.jpg` |
| ART-05 | laboratorio blanco para explicar | `whiteLab` | limpio, parece una pizarra | 51/61/48 con la defensa de oro: el mejor balón y los mejores contornos (con defensa blanca, 17,9) | líneas y gráficos pasan a azul marino; el blanco de defensa no sirve ahí (se usa oro) | Necesita mejoras | `render/sheet_styles_tactical.jpg` |
| ART-06 | aspecto de retransmisión | `hybridBroadcast` | claro, azul vivo, muy legible | 60/52/33 | se parece a cualquier televisión; con `signatureV2`, la sala con público más segura para una jugada | Prometedor | `render/sheet_styles_tactical.jpg` |
| ART-07 | pista de cristal azul para un inicio | `nightGlass` | el más espectacular, reflejos largos | 60/50/39; sin color el balón queda en 2 | los reflejos compiten con los gráficos: para dos segundos, no para enseñar | Prometedor | `render/sheet_styles_tactical.jpg` |
| ART-08 | hora dorada para cerrar | `goldenHour` | todo naranja | 34/14/24 | ni la defensa ni el balón pasan el límite | Necesita mejoras | `render/sheet_styles_tactical.jpg` |
| ART-09 | casa E2A para el reel diario | `signatureV2` | cálido, sala viva, sin manchas en el suelo | 48/55/28; 0,44 % en negro; parpadeo PASS (0,30 % de píxeles) | en gris (sin color) el balón queda en 9,5 | Aprobado para continuar | `look/proof_2_finals.jpg` |
| ART-10 | una sola luz fuerte para ganchos y finales | `cinematic3d` | madera ahumada, sombras largas, blanco-oro contra cobalto | 55/29/28; 0,10 %; parpadeo PASS (0,35 %) | la peor parte del contorno azul baja a 8: no sirve para explicar | Aprobado para continuar | `look/proof_2_finals.jpg` |
| ART-11 | nada compite con la explicación | `tacticalPro` | luz pareja, sala tranquila | 57/54/37; 0,03 %; ningún límite roto; parpadeo PASS (0,27 %) | poco ambiente para un gancho | Aprobado para continuar | `look/proof_3_legibility.jpg` |
| ART-12 | palabras apoyadas en la pista | World Type | el texto parece pintado en el suelo o colgado del techo | revisor: ángulo, tamaño y tiempo de lectura | al cruzar el tablero no se leía: ahora queda debajo del cristal | Aprobado para continuar | `edit2/sheet_world.jpg`, `ed7561a` |
| ART-13 | subtítulo blanco sin caja sobre madera clara | sombra más suave y más densa | se lee sin caja, como pide el estándar | contraste junto a la letra de 3,3 a 4,3 | la primera sombra era dura y se veía sucia | Aprobado para continuar | `8987e50` |
| ART-14 | misma frase en la valla y en el suelo | MORE THAN A GAME dos veces | parece un error | - | valla MORE THAN A GAME, suelo E2A BASKETBALL | Descartado | `LOOK.md` §9 |
| ART-15 | el estilo nuevo se lee mejor que el del motor actual | `signatureV2` contra el motor antiguo, mismas jugadas, segundos y cámaras: dos planos tácticos y siete cercanos | mejor sala, cuerpos y ropa; en la bandeja, el atacante azul se pierde contra la valla azul | desde lejos, ataque 41 (antes 29), balón 32 (29); de cerca, ataque / defensa / balón 28 / 40 / 51 (antes 49 / 55 / 62) | lo nuevo no gana en todo: con zona, valla y grada azules, el ataque de azul sobra. Probar el ataque de blanco (`e2a-blanco` en el kit) | Necesita mejoras | `compare/sheet_light.jpg`, `compare/sheet_movement.jpg` |
| ART-16 | los once estilos se comparan mejor en movimiento | `pieces/styles_film.py`: los mismos 3 s de Spain, misma cámara, corte cada 6 golpes de música | ninguno sale roto; cada sala se reconoce en un segundo | 1007 fotogramas, 33,6 s; `--lint` 0 avisos | cámara con coordenadas escritas a mano: corta al que bota; cámara libre: oscila a 4 m/s | Aprobado para continuar | `w4compare/film/final_check.jpg`, `02b287e` |
| ART-17 | la palabra SPAIN tiene que leerse en el primer fotograma | letras de pie detrás de los jugadores, a la altura de la grada | portada legible a 360 px, las cabezas tapan solo el tercio bajo | letras entre el 7 y el 26 % de la altura | en el suelo o en las vallas: tapada o cortada | Aprobado para continuar | `w4sig/slots/c5/f00000.jpg`, `d4833e6` |
| ART-18 | una portada más clara llama más | aspecto "light" en el gancho de Signature | plano, sin profundidad | - | la sala oscura da el contraste de la palabra | Descartado | informe de la línea sig |
| ART-19 | la ropa blanca enseña mejor el tejido | equipación blanca en el capítulo Materiales | una mancha crema, el logotipo desaparece | - | materiales se enseñan con azul marino | Descartado | informe de la línea show |

## PLY · Jugadores
| Id | Hipótesis | Configuración | Se ve | Se midió / coste | Problema o lección | Decisión | Prueba |
|---|---|---|---|---|---|---|---|
| PLY-01 | cinco cuerpos hacen un equipo creíble | base, escolta, alero, ala-pívot, pívot | se distinguen base y pívot de un vistazo | 1,88 a 2,13 m; 23.895 a 26.779 triángulos | todos adultos y hombres; un equipo femenino necesita su propio molde | Aprobado para continuar | `athletes/03_profiles.jpg` |
| PLY-02 | reutilizar la mano del modelo base | dedos doblados hacia un lado | garras | 87 triángulos por mano | la mano se nota aunque sea pequeña | Descartado | `athletes/hands_1.jpg` |
| PLY-03 | dedos colocados uno a uno sobre el balón | cuatro formas: agarre, abierta, muñeca, puño | la mano rodea el balón | unos 1.100 triángulos por mano; piel dentro del balón como mucho 1,2 mm | uñas pintadas; al botar todavía parece un poco garra | Aprobado para continuar | `athletes/hands_final.jpg` |
| PLY-04 | personaje c1, base | pelo de punta, cinta dorada, perilla | reconocible de espaldas por la cinta | - | - | Aprobado para continuar | `athletes/s_cast.jpg` |
| PLY-05 | c2, escolta | piel clara, rizo oscuro, barba corta | natural | - | - | Aprobado para continuar | `athletes/s_cast.jpg` |
| PLY-06 | c3, alero | piel media, pelo corto, manga dorada | la manga lo identifica | - | - | Aprobado para continuar | `athletes/s_cast.jpg` |
| PLY-07 | c4, ala-pívot | piel oscura, barba, rodilleras | fuerte, distinto | - | en salas oscuras la cara pierde detalle | Aprobado para continuar | `athletes/s_cast.jpg` |
| PLY-08 | c5, pívot | pelo afro, muñequeras | el más alto, se ve | - | - | Aprobado para continuar | `athletes/s_cast.jpg` |
| PLY-09 | c6, escolta | piel clara, pelo corto negro | correcto, algo genérico | - | parecido a c2 de lejos | Aprobado para continuar | `athletes/s_cast.jpg` |
| PLY-10 | c7, pívot | barba castaña, rodillera | reconocible | - | - | Aprobado para continuar | `athletes/s_cast.jpg` |
| PLY-11 | c8, ala-pívot | cabeza rapada, barba, manga | el más distinto | - | - | Aprobado para continuar | `athletes/s_cast.jpg` |
| PLY-12 | c9, escolta | trenzas y cinta azul | se reconoce de espaldas | - | - | Aprobado para continuar | `athletes/s_cast.jpg` |
| PLY-13 | c10, base | pelirrojo con gafas | el más fácil de seguir | - | - | Aprobado para continuar | `athletes/s_cast.jpg` |
| PLY-14 | c11, alero | moño, bigote fino | reconocible | - | - | Aprobado para continuar | `athletes/s_cast.jpg` |
| PLY-15 | c12, base | pelo plano alto | reconocible | - | - | Aprobado para continuar | `athletes/s_cast.jpg` |
| PLY-16 | acabado realista | piel y tela con brillo bajo | el más natural | +0 (es el normal) | - | Aprobado para continuar | `athletes/s_finishes.jpg` |
| PLY-17 | acabado semi | brillo suave, menos detalle | entre dibujo y foto | sin dato | al principio no compilaba (falta de una capa en el material) | Prometedor | `athletes/s_finishes.jpg`, `86317cc` |
| PLY-18 | acabado estilizado | formas más planas | para una serie de dibujo | sin dato | igual que PLY-17 | Prometedor | `athletes/s_finishes.jpg` |
| PLY-19 | más brillo = piel más viva | brillo alto por defecto | plástico | - | el brillo delata el 3D antes que nada | Descartado | `2472e28`, `4edf253` |
| PLY-20 | nariz más rosa en caras claras | tinte en la nariz | payaso | - | - | Descartado | `c015778` |
| PLY-21 | piel completa debajo del pantalón | cuerpo sin recortar | salía piel en posturas muy abiertas | - | recortar lo que nunca se ve | Descartado | `f7586a3` |
| PLY-22 | el dorsal se tiene que leer en un móvil | números 16 % más anchos, contorno fino | legible en plano medio | 10,3 a 17,9 px de alto a 360 px | con contorno grueso los números de dos cifras se cerraban | Aprobado para continuar | `athletes/s_phone.png`, `5e9db11` |
| PLY-23 | zapatilla con franjas | tres líneas paralelas | muy parecida a una marca real | - | no se puede publicar así: se rehace en la ola 3 | Necesita mejoras | `w3/s_spain.jpg` |
| PLY-24 | versión ligera para jugadores lejanos | 6.082 a 7.030 triángulos | igual hasta unos 350 px de alto | - | muescas en los tirantes de cerca | Aprobado para continuar | `athletes/08_accessories_lod.jpg` |
| PLY-25 | azul un poco más claro para verse en la zona azul | `navyPro`, `midnightPro` | no se nota | 18,9 frente a 18,8 | era el suelo, no la camiseta (ver MAT-17) | Descartado | `LOOK.md` §5 |
| PLY-26 | el final de la camiseta no se ve bajo la goma | borde metido dentro del pantalón por geometría | cintura limpia | visible en 241 de 720 vistas antes, 0 de 720 ahora; sin agujeros nuevos | - | Aprobado para continuar | `w4details/proof1_lineup.jpg`, `1db2b2a` |
| PLY-27 | el pantalón deja de parecer un tubo pintado | pliegues suaves, dobladillo con interior oscuro, costuras, goma plana fruncida | a 2,2 m parece tela | unos 3.600 triángulos más por cuerpo | el coste por debajo del 5 % no está demostrado (máquina cargada) | Aprobado para continuar | `w4details/proof1_lineup.jpg` |
| PLY-28 | una goma más barata | goma con la mitad de columnas o con bordes suavizados | el pantalón asoma por la goma | - | - | Descartado | informe de la línea details |
| PLY-29 | pliegues solo con mapa de relieve en el jugador lejano | sin geometría | desaparecen | - | de lejos solo cuenta la silueta | Descartado | informe de la línea details |
| PLY-30 | un pliegue fuerte en la entrepierna | arruga marcada en estrella | parece una cremallera | - | - | Descartado | informe de la línea details |

## LGT · Luces
Mismo fotograma de `gev2-spain` con el estilo `signatureV2`; solo cambia la luz. Números = distancia de color al suelo, atacante / defensor / balón (más es mejor; límite de trabajo 18, balón 25).
Las 14 luces salen de una sola pasada con las manos, las zapatillas y la grada nuevas (`c2fdf9f`). Ninguna quema el blanco; en todas, el azul delante de una sala oscura
es la pareja débil a ras de pista (13 a 26). Medidas otra vez con la ropa definitiva a las 08:01 UTC (LGT-20): los números al día están en `LOOK.md` §6.

| Id | Hipótesis | Configuración | Se ve | Se midió / coste | Problema o lección | Decisión | Prueba |
|---|---|---|---|---|---|---|---|
| LGT-01 | luz de la casa: clave desde la izquierda, contra dorada | `signatureV2` | cuerpos con volumen, sin manchas | 48/55/28; 0,4 % en negro | - | Aprobado para continuar | `look/proof_4_lights.jpg` |
| LGT-02 | una luz clave y sombras largas | `cinematic3d` | dramática; la sombra dibuja el movimiento | 49/50/23 | el azul baja a 19 a ras de pista y el balón no llega sobre madera clara: necesita su suelo y su ropa (ART-10) | Aprobado para continuar | `look/proof_4_lights.jpg` |
| LGT-03 | luz pareja en toda la pista | `tacticalPro` | igual en la esquina que en la zona | 53/56/30 | con público deja la grada negra (5,7 %): solo en su sala tranquila | Aprobado para continuar | `look/proof_4_lights.jpg` |
| LGT-04 | primera luz de marca | `signature` | más oscura | 50/53/27 | dos puntos más en azul, dos menos en blanco, algo más de negro (0,7 %): no aporta nada propio | Descartado (sustituida por LGT-01) | `look/proof_4_lights.jpg` |
| LGT-05 | luz de televisión | `arenaBroadcast` | la más clara | 56/50/33: el mejor azul | menos ambiente | Prometedor | `look/proof_4_lights.jpg` |
| LGT-06 | teatro: grada negra, pista encendida | `theatre` | cálida, jugadores legibles | 51/54/23 | parecida a LGT-02 sin sus sombras; el balón no llega sobre madera clara | Prometedor | `render/sheet_lights_hero.jpg` |
| LGT-07 | lo mismo en blanco neutro | `eliteCool` | fría y limpia | 41/55/31; el contorno que antes se pierde es el mejor de todas (29) | la suplente de LGT-01 cuando se quiera más fría | Prometedor | `render/sheet_lights_hero.jpg` |
| LGT-08 | sol bajo | `goldenHour` | todo naranja | 50/55/25 (24,8); 7,2 % en negro | el balón pierde su color | Necesita mejoras | `render/sheet_lights_hero.jpg` |
| LGT-09 | estudio suave | `studioSoft` | correcta, sin carácter | 54/55/30; 5,6 % en negro | casi los números de LGT-03 y ningún motivo para cambiar | Descartado | `render/sheet_lights_hero.jpg` |
| LGT-10 | laboratorio | `whiteLab` | negros levantados, plana | 50/52/30 | solo tiene sentido con su suelo blanco | Necesita mejoras | `render/sheet_lights_hero.jpg` |
| LGT-11 | solo siluetas | `noirRim` | impacto fuerte | 33/35/14; 11,4 % en negro | caras y dorsales desaparecen: un segundo de gancho, nunca una jugada | Prometedor | `render/sheet_lights_hero.jpg` |
| LGT-12 | luz de día por ventanas | `daylight` | sombras de tres metros en el suelo | 50/54/34: el mejor balón | las sombras compiten con las líneas y los gráficos | Descartado | `bench/kit_luces.jpg` |
| LGT-13 | pabellón de barrio, cuatro focos | `fourPoint` | varias sombras débiles por jugador | 50/50/28 | las sombras se cruzan y ensucian | Descartado | `bench/kit_luces.jpg` |
| LGT-14 | corporativa | `corporate` | neutra | 51/54/29 | sin carácter | Descartado | `bench/kit_luces.jpg` |
| LGT-15 | muchos focos reflejados como puntos | lámparas como objetos en el espejo del suelo | bolas de luz por toda la pista | manchas de +11,2 a +0,6 tras el cambio | el fallo que más se veía en la primera ola; ahora el foco se reparte en el barniz | Descartado (resuelto) | `look/proof_1_varnish_before_after.jpg` |
| LGT-16 | retratos de "día de prensa" | luz `mediaDay`: fondo casi negro, clave cálida a 45 grados, dos contraluces, luz en los ojos | el capítulo más flojo pasa a ser el mejor: cinco cuerpos distintos, número gigante detrás | - | el grupo ocupa solo el 36 % de la altura: manda el ancho | Aprobado para continuar | `w4show/proof_1_players.jpg`, `a3c3bbf` |
| LGT-17 | retratos con la luz del estudio táctico | `tacticalPro`, cortina azul | caras que desaparecen, aspecto de maniquí | - | la luz que explica no es la luz que presenta | Descartado | fotogramas de la dirección, 06:23 |
| LGT-18 | empezar en negro crea expectación | primer segundo casi negro en Cinematic y en el showcase | en un móvil es una pantalla vacía | - | ahora el fotograma 0 enseña dos siluetas encendidas y el suelo brillante | Descartado | `w4cine/final.jpg`, `1097217` |
| LGT-19 | el hombro del primer plano no debe ser una mancha clara | bandera de sombra (`flag`) en la luz de la sala | cara del defensor limpia | brillo de la esquina 107 -> 2,5 (de 255) | mover la luz principal oscurecía la cara y el hombro seguía claro | Aprobado para continuar | `w4cine/shoulder.jpg` |
| LGT-20 | ¿la ropa definitiva cambia la elección de la luz? | las 14 luces y los 11 estilos otra vez, mismo fotograma, con la ropa final | ninguna decisión cambia | `signatureV2` 47/51/28, `cinematic3d` 54/24/29, `tacticalPro` 59/51/39; las que más bajan en ataque: `theatre` 51 → 40 y `noirRim` 33 → 24 | `eliteCool` pierde su ventaja (contorno 29 → 19). Medir otra vez siempre que cambie la ropa | Aprobado para continuar | `legibility.py`, 07:54 a 08:01 |

## MAT · Materiales
Cifras de las diez maderas: atacante / defensor / balón, mismo fotograma, solo cambia el suelo, a media medida (`LOOK.md` §7 en la rama `gev2/w3-fix`): se comparan entre ellas, no con las otras tablas.

| Id | Hipótesis | Configuración | Se ve | Se midió / coste | Problema o lección | Decisión | Prueba |
|---|---|---|---|---|---|---|---|
| MAT-01 | arce miel | `honeyMaple` | cálido, muy naranja | 43/52/27 | las camisetas destacan más que en ningún otro, el balón menos que en ninguno | Descartado (lo sustituye MAT-08) | `render/sheet_floors_tactical.jpg` |
| MAT-02 | roble | `naturalOak` | natural | 39/44/31 | - | Prometedor | `render/sheet_floors_tactical.jpg` |
| MAT-03 | nogal | `darkWalnut` | elegante, reflejos fuertes | 26/47/35 | el azul marino se hunde | Necesita mejoras | `render/sheet_floors_tactical.jpg` |
| MAT-04 | fresno | `ash` | gris arena | 36/44/34 | poco cálido para la marca | Prometedor | `render/sheet_floors_tactical.jpg` |
| MAT-05 | blanco | `whiteLab` | pizarra | 36/42/42; el contorno blanco baja a 9 | líneas y gráficos en azul marino | Necesita mejoras | `render/sheet_floors_tactical.jpg` |
| MAT-06 | gris carbón | `charcoal` | serio, el oro destaca | 24/47/42; el contorno azul baja a 8 | pide ataque claro | Prometedor | `render/sheet_floors_tactical.jpg` |
| MAT-07 | cristal azul | `navyGlass` | espectacular | 25/52/45: el mejor balón | reflejos encima de los gráficos | Prometedor | `render/sheet_floors_tactical.jpg` |
| MAT-08 | arce claro, un paso más oscuro que las líneas | `clearMaple` | luminoso, líneas blancas nítidas | 41/47/29 | - | Aprobado para continuar | `look/proof_kits_maple.jpg` |
| MAT-09 | roble ahumado | `smokedOak` | cine | 34/46/30; balón de 24 a 27 en su estilo con el brillo de cuero | pide equipación clara | Aprobado para continuar | `look/proof_2_finals.jpg` |
| MAT-10 | arce mate para explicar | `mattMaple` | sin reflejos que molesten | 40/43/33 | - | Aprobado para continuar | `look/proof_2_finals.jpg` |
| MAT-11 | arce tan claro como las líneas | `#DFBB8C` | las líneas desaparecen | - | un paso más oscuro | Descartado | `LOOK.md` §9 |
| MAT-12 | espejo igual de fuerte en todos los ángulos | 2,4 veces lo físico | se lee la valla en el suelo | texto de 40,5 a 13,1 al corregir | el reflejo tiene que crecer solo a ras de suelo | Descartado (resuelto) | `look/varnish_before_after.jpg` |
| MAT-13 | espejo completo en la franja pintada | franja azul de fondo | texto al revés sobre el rótulo | - | 30 % desde arriba, completo a ras de pista | Descartado (resuelto) | `look/crop_apron.jpg` |
| MAT-14 | otro tono de cuero para el balón | siete tonos | no se vieron todos | calculado sobre los fotogramas | mejor en un suelo, peor en otro | Descartado | `LOOK.md` §9 |
| MAT-15 | brillo de cuero en el balón | `light.ball` | mejor en madera oscura | en gris, de 1 a 5 en oscuro; en arce de 7,5 a 2,7 | solo en `cinematic3d` | Aprobado para continuar (solo ahí) | `598ebfd` |
| MAT-16 | zona azul más oscura para la explicación | `#143E68` | el azul de los jugadores se pierde | peor parte de la silueta 8,7 en vez de 19,3 | - | Descartado | `LOOK.md` §9 |
| MAT-17 | zona más clara y luz que sigue al jugador | `#0C3D6D` y `court.halo` | el azul se separa y la zona sigue siendo azul marino | de 18,8 a 28,4 | cambiar el suelo funcionó, cambiar la ropa no (PLY-25) | Aprobado para continuar | `668a389` |
| MAT-18 | diez tratamientos de color cambian el ambiente sin perder lectura | `grade`, los diez sobre el mismo fotograma | cambian mucho menos que las luces | atacante 41 a 55, defensor 51 a 61, balón 24 a 30; solo `heritage` rompe un límite (balón 24) | el color final da el ambiente, no la separación: esa la dan el suelo, la luz y la ropa | Aprobado para continuar | `LOOK.md` §7 en `c2fdf9f` |

## ENV · Pistas y pabellones
| Id | Hipótesis | Configuración | Se ve | Se midió / coste | Problema o lección | Decisión | Prueba |
|---|---|---|---|---|---|---|---|
| ENV-01 | pabellón lleno | `proArena` | ambiente, vallas doradas | - | reflejos de texto en la zona (corregidos después) | Descartado (lo sustituye ENV-07) | `render/sheet_arenas_wide.jpg` |
| ENV-02 | pabellón en plata | `darkArena` | más frío | - | no aporta frente a ENV-01 | Descartado | `render/sheet_arenas_wide.jpg` |
| ENV-03 | estudio con dos tubos de luz | `tacticalStudio` | tranquilo | - | - | Prometedor | `render/sheet_arenas_wide.jpg` |
| ENV-04 | sin sala | `minimal` | la jugada sola | - | vacío: parece sin terminar | Descartado | `render/sheet_arenas_wide.jpg` |
| ENV-05 | sala blanca de lamas | `whiteLab` | limpia | - | las lamas vibran al mover la cámara (a ojo) | Necesita mejoras | `render/sheet_arenas_wide.jpg` |
| ENV-06 | sala de madera | `corporate` | cálida | - | parece un auditorio | Necesita mejoras | `render/sheet_arenas_wide.jpg` |
| ENV-07 | la casa E2A: túnel, mesa, banderas, cubo | `homeCourt` | se reconoce el lugar | suelo y sala nuevos: +4 % de tiempo por fotograma | - | Aprobado para continuar | `look/proof_5_house_other_views.jpg` |
| ENV-08 | la misma casa de noche | `nightHouse` | la grada se apaga | - | - | Aprobado para continuar | `look/proof_2_finals.jpg` |
| ENV-09 | sala de pizarra azul | `drawingRoom` | nada distrae | - | - | Aprobado para continuar | `look/proof_2_finals.jpg` |
| ENV-10 | marco dorado grueso en el túnel | muy brillante | el ojo va al túnel y no al balón | - | fino y oscuro | Descartado (resuelto) | `LOOK.md` §9 |
| ENV-11 | muchos móviles encendidos en la grada | puntos de luz | parecen ruido | - | pocos y tenues | Descartado (resuelto) | `LOOK.md` §9 |
| ENV-12 | costuras de balón gigantes alrededor del logo central | radio 7 m y 5,2 m | se confunden con líneas de la jugada; a 5,2 m, una mancha | - | solo como opción para planos cenitales | Descartado | `LOOK.md` §9 |
| ENV-13 | público de cuerpos sencillos | muñecos iguales sentados | de lejos vale; en primer plano son muñecos repetidos | - | se mejora en ENV-14 | Necesita mejoras | `w3/s_spain.jpg`, `look/crowd.jpg` |
| ENV-14 | público en grupos, no en filas | de una a cinco personas que comparten colores, nueve posturas, 19 a 24 % de asientos vacíos, un 4 % de pie, nada más brillante que las camisetas | ya no hay filas iguales; muy de cerca siguen siendo muñecos sencillos | 2,14 a 2,25 millones de triángulos con la casa llena (antes 2,17 a 2,33); parpadeo de la grada sola 0,098 % (antes 0,097); en un barrido de cámara nada vibra. Tiempo por fotograma: sin dato fiable | la cara y el pelo solo aparecen cuando la cabeza pasa de unos 8 píxeles: así no vibran | Prometedor | hoja 05 de `athletes/` en `gev2/w3-fix` (`c2fdf9f`) |
| ENV-15 | la primera fila deja de parecer de muñecos | mandíbula, orejas, manos planas, mangas; filas 0 a 2 un 38 % más oscuras | no distrae en el fondo | triángulos de la grada +1,7 % | muy de cerca y nítidos siguen siendo sencillos | Prometedor | `w4details/proof4_crowd.jpg` |
| ENV-16 | cabezas más redondas en la grada | 14 segmentos por cabeza | apenas se nota | pasa el límite de triángulos | - | Descartado | informe de la línea details |

## CAM · Cámaras
Todas vistas en la misma jugada (`gev2-under`; `alongPass` en `gev2-hammer`). El programa elige ángulo, distancia y lente; la persona elige el plano.

| Id | Hipótesis | Configuración | Se ve | Se midió / coste | Problema o lección | Decisión | Prueba |
|---|---|---|---|---|---|---|---|
| CAM-01 | plano principal para enseñar | `elevated` | cinco jugadores que importan, aro arriba | balón y cuerpos enteros 100 % (cámara fija: 26 a 85 y 17 a 91 %) | la acción queda arriba y sobra madera abajo | Aprobado para continuar | `bench/kit_camaras.jpg` |
| CAM-02 | dónde estamos | `halfCourt` | diez jugadores diminutos | jugadores 6 a 8 % de alto en 9:16 | solo un segundo de situación | Prometedor | `bench/kit_camaras.jpg` |
| CAM-03 | caminos desde arriba | `aerial` | pizarra | - | jugadores muy pequeños: mejor en 16:9 | Prometedor | `bench/kit_camaras.jpg` |
| CAM-04 | a ras de pista desde la banda | `sideline` | mucha fuerza | - | un cuerpo puede tapar el bloqueo | Prometedor | `bench/kit_camaras.jpg` |
| CAM-05 | contraplano desde el fondo | `baseline` | en este instante el defensor tapa todo | - | cambia el lado de la jugada: hay que permitirlo a mano (`cam.allow`) | Necesita mejoras | `bench/kit_camaras.jpg` |
| CAM-06 | lo que ve el atacante | `behindAttacker` | defensor, bloqueo y aro a la vez | balón 100 %, tapado 4 % | la mejor segunda cámara de la noche (a ojo) | Aprobado para continuar | `bench/kit_camaras.jpg` |
| CAM-07 | un pase largo cabe en vertical | `alongPass` | pasador grande, receptor al fondo | con otra cámara, jugadores de 9 a 14 % | alguien muy grande en primer término | Prometedor | `bench/kit_camaras.jpg` |
| CAM-08 | el contacto del bloqueo | `screenDetail` | los dos cuerpos y el balón | jugadores 41 a 45 % de alto | - | Aprobado para continuar | `bench/kit_camaras.jpg` |
| CAM-09 | pies del que puntea o bloquea | `feetDetail` | pies claros, caras cortadas a veces | - | enseña cualquier defecto de los pies | Prometedor | `bench/kit_camaras.jpg` |
| CAM-10 | la mano y el balón | `ballDetail` | balón centrado | - | queda más lejos de lo que promete el nombre | Necesita mejoras | `bench/kit_camaras.jpg` |
| CAM-11 | entrada de grúa | `intro` | llega al plano táctico exacto | - | necesita unos 2 s | Prometedor | `bench/kit_camaras.jpg` |
| CAM-12 | repetición que rodea el momento | `replay` | tres cuartos, buena para el "por qué" | - | - | Aprobado para continuar | `bench/kit_camaras.jpg` |
| CAM-13 | cámara fija de siempre | orbital, 13,5 m, 58 grados | correcta, jugadores pequeños | balón en pantalla 26 a 85 % | sirve de referencia | Descartado (como plano principal) | `bench/kit_camaras.jpg` |
| CAM-14 | una cámara quieta por idea con saltos de medio segundo | primera versión del director de efectos | tirones | 15,8 alturas/s² (límite 1,4); con el encuadre calculado, 0,7 | nunca saltar: que la misma cámara siga la lista de jugadores | Descartado | `VFX.md` §10 |
| CAM-15 | corte automático sin revisión | primera versión del director | alguien enorme en primer término en algunos planos | - | ahora revisa sus propios planos y prueba otra cámara | Descartado (resuelto) | `96f2e65`, `1d4cdc4` |
| CAM-16 | si no caben, alejarse | plano más abierto | jugadores demasiado pequeños | - | mejor mostrar menos jugadores que alejarse | Descartado (resuelto) | `bf1c004` |
| CAM-17 | pase de lado a lado en vertical | `gev2-hammer`, `gev2-rotation` | jugadores al 9 a 14 % mientras vuela el balón | - | no hay cámara que lo arregle en 9:16: usar `alongPass` o cortar antes del pase | Bloqueado (límite del formato) | `CAMERA.md` |
| CAM-18 | cortar justo en el contacto del bloqueo | primera versión de la pieza del kit | no se entiende quién choca | el revisor da FAIL `cut-contact` | cortar 0,2 s antes: la pieza pasó a 0 fallos | Descartado (resuelto) | `kit/receta.json` |
| CAM-19 | el director automático enseña más grande a quien importa | 15 planos de cinco jugadas contra las dos reglas de encuadre de los últimos reels | - | altura media de los jugadores que importan 26,1 % (antes 10,1 % / 18,4 %); cuerpo entero dentro 100 %; balón en pantalla 90 % (antes 98 % / 80 %) | en los planos de detalle el balón queda fuera: el plano de antes y el de después tienen que decir dónde está | Aprobado para continuar | `COMPARISON.md` §2 |
| CAM-20 | bajar la acción en el cuadro táctico: menos madera vacía | `aim`: el centro de los que importan al 52 % de la altura; antes, al centro de la zona segura (46 %) | jugadores del mismo tamaño, menos suelo vacío debajo | bajo el último pie, director automático: spain 39 → 34 %, hammer 34 → 29, zone23 42 → 36, iso 37 → 33, rotation 39 → 34; avisos de tirón en 55 planos, 6 → 8 | mejor, no resuelto: sigue vacío un tercio de la imagen. Aro, balón y subtítulo mandan sobre este deseo | Aprobado para continuar | ola 3, `gev2/w3-sig`, `CAMERA.md` |
| CAM-21 | ver ritmo, cámaras y palabras en movimiento antes de dibujar | figuras sencillas con las cámaras exactas y el sonido terminado: `gev2-cam.mts previs edit.json move.mp4`, `tools/gev2/edit_motion.py` | se entiende la historia; no hay materiales, luz ni gráficos de suelo | 55 s de película en unos 60 s, sin cola | el ritmo y el tiempo de lectura ya están bien o mal aquí | Aprobado para continuar | ola 3, `gev2/w3-sig` y `gev2/w3-show`, `EDIT.md` |
| CAM-22 | el bloqueo se ve de lado y a la altura del pecho | cámara a 4,3 a 5,1 m, el golpe en el centro del plano a un cuarto de velocidad | se ven los dos pechos y las dos caras | jugadores 25 % más altos que antes en el plano táctico | no cabe a 2,6 a 3,2 m: manda el ancho de la pareja | Aprobado para continuar | `w4sig/slots/c4.jpg` |
| CAM-23 | el mate merece un segundo ángulo | desde debajo del aro, 1,0 s, más lento | la imagen más fuerte de la noche | - | en las bandejas la cámara se mete en una valla: solo para el mate | Aprobado para continuar | `w4sig/slots/c4.jpg` |
| CAM-24 | la penetración desde un lado y baja | 75 grados respecto a su camino | se ve el paso por encima de la cadera del defensor | - | a 40 y 58 grados hay brazos delante; de frente parece que camina | Aprobado para continuar | `w4cine/s7.jpg` |
| CAM-25 | tiro tras bote visto desde atrás | -14, +25 y -45 grados | balón detrás de la cabeza, ayuda tapada, aro fuera | - | se eligió el ángulo con el balón libre junto a la cabeza | Descartado | informe de la línea cine |
| CAM-26 | abrir Tactical Pro desde el techo | diez jugadores vistos de arriba con la pregunta WHO IS OPEN? | nadie puede responder: son diez puntos | - | la portada es ahora la decisión congelada, de cerca | Descartado | `w4tac/p2_cover.jpg`, `7ea36a4` |
| CAM-27 | penetración desde justo detrás | eje del atacante | la espalda tapa el balón | balón tapado el 89 % del tiempo; con un paso al lado, visible del 11 al 57 % | - | Descartado | `w4tac/p3_drive.jpg` |
| CAM-28 | bloqueo Hammer desde la línea de fondo | 3,3 m en el momento del golpe | las dos caras visibles | - | desde el medio campo: espaldas y una cara negra | Aprobado para continuar | `w4show/proof_3_play.jpg` |
| CAM-29 | el marcador de 24 entra entero o no entra | plano táctico de Signature: lente más larga de 1 en 1 % hasta sacarlo del cuadro (`clock_whole`) | el borde ya no corta un número brillante; jugadores más grandes | marcador cortado: de 60 fotogramas a 0; base de 25 a 28 % de la altura, bloqueador de 29 a 32 % | subir la cámara enseñaba el marcador, pero alejaba la acción | Aprobado para continuar | `test_the_edge_never_cuts_the_shot_clock` |
| CAM-30 | lo mismo cuando solo se corta un rato | plano largo de Tactical Pro: la cámara mira hacia arriba lo que falta, con medio segundo de entrada y de salida (`clock_lift`) | el marcador se ve entero, el movimiento no se nota | 0,16 m como máximo, entre 2,2 y 5,3 s; cortado: de 45 fotogramas a 0 | con la lente se cambiaba el tamaño de todos por un detalle | Aprobado para continuar | `65596c4` |
| CAM-31 | que se vea al defensor mientras el atacante le cruza por delante (lo señalaron los tres jurados) | `read(off=…)` en `cinematic.py`: de -70 a +110 grados al lado de la línea al aro | desde detrás, la espalda del atacante lo tapa; de lado se ven los dos cuerpos y cómo se inclina | parte del defensor a la vista, media y mínimo: 0 grados 0,74 y 0,28; 40 grados 0,71 y 0,31; 80 grados **0,99 y 0,89** | el aro sale del plano | Aprobado para continuar | `a341fda`, `jurado__defensor_a_la_vista.jpg` |

## FX · Efectos tácticos
Cada uno en un momento real de una jugada y con la intensidad normal. Todos en `vfx/proof/1_effects_24.jpg`; en el móvil, `vfx/proof/4_phone_360px.jpg`.

| Id | Efecto y para qué | Se ve | Se midió | Problema o lección | Decisión |
|---|---|---|---|---|---|
| FX-01 | `playerRing`: quién tiene el balón | anillo dorado limpio | el anillo no parpadea al botar (prueba) | - | Aprobado para continuar |
| FX-02 | `spot`: mirar solo aquí | foco de luz, el resto se apaga | - | funciona porque **quita** luz al resto | Aprobado para continuar |
| FX-03 | `route`: camino recorrido | línea dorada en el suelo | - | - | Aprobado para continuar |
| FX-04 | `ghostRoute`: camino que podría tomar | línea a trazos | - | se distingue bien del real | Aprobado para continuar |
| FX-05 | `passWindow`: hueco para el pase | pasillo claro | - | desde lejos, texto pequeño | Prometedor |
| FX-06 | `laneReveal`: camino libre al aro | pasillo con flechas | error 0,007 m en 31 ventanas | - | Aprobado para continuar |
| FX-07 | `screenImpact`: choque del bloqueo | ondas y palabra SCREEN | - | fuerte: una vez por vídeo | Aprobado para continuar |
| FX-08 | `helpCommit`: quién ayuda y a quién deja | dos anillos y línea | - | - | Aprobado para continuar |
| FX-09 | `rotationChain`: orden de las ayudas | números 1 y 2 en el suelo | - | - | Aprobado para continuar |
| FX-10 | `doubleTeam`: dos contra el balón | anillo y línea al hombre libre | - | - | Aprobado para continuar |
| FX-11 | `mismatch`: bajito contra alto | dos anillos y palabra | - | ninguna jugada terminada tiene ese hecho: ejemplo aproximado | Prometedor |
| FX-12 | `weakSide`: lado débil | media pista iluminada | - | - | Aprobado para continuar |
| FX-13 | `emptyCorner`: esquina vacía | esquinas de un marco | - | - | Aprobado para continuar |
| FX-14 | `closeoutDistance`: metros que faltan | regla con metros | error 6 mm en 9 recepciones | - | Aprobado para continuar |
| FX-15 | `spacingGrid`: distancias entre atacantes | líneas con cifras | - | muchos números a la vez en 9:16 | Necesita mejoras |
| FX-16 | `advantagePulse`: ha ganado | pulso y BEATEN | - | - | Aprobado para continuar |
| FX-17 | `openShooter`: segundos libre | columna de luz y segundos | error 5 ms en 9 recepciones | - | Aprobado para continuar |
| FX-18 | `freeSpace`: espacio que domina | mancha con borde | - | forma rara para un principiante | Prometedor |
| FX-19 | `superiority`: superioridad numérica | triángulo y OVERLOAD | - | mucho dibujo | Prometedor |
| FX-20 | `ballSide`: lado fuerte | media pista iluminada | - | igual que FX-12 al revés | Prometedor |
| FX-21 | `shotArc`: trayectoria del tiro | arco dorado | - | - | Aprobado para continuar |
| FX-22 | `ballTrail`: por dónde va el balón | estela blanca corta | - | - | Aprobado para continuar |
| FX-23 | `breakdownChain`: qué error vino primero | cadena de pasos | - | de lejos las palabras se pisan y se cortan | Necesita mejoras |
| FX-24 | `decisionTree`: dos opciones, una elegida | arcos con nombre | - | de esquina a esquina no cabe en 9:16 | Necesita mejoras |
| FX-25 | color plano dentro de las zonas | marrón sobre azul, halos sucios en madera | - | luz proporcional, no pintura | Descartado |
| FX-26 | señalar un lado solo con más luz | no se nota sobre arce miel | - | hay que quitar luz al resto | Descartado |
| FX-27 | centro del anillo = media de los pies | el anillo saltaba hasta un metro | - | pie en el aire guardado como 0: ahora manda la cadera | Descartado (resuelto) |
| FX-28 | flecha en el suelo y arco para el mismo pase | dos dibujos para una idea | - | en el suelo solo queda una sombra fina | Descartado (resuelto) |
| FX-29 | apagar la sala al 62 % | parecía apagada la luz | - | 60 % en pista y 55 % en grada sigue siendo un pabellón | Descartado (resuelto) |
| FX-30 | cifras del suelo siempre de 0,38 m | 43 px de cerca y 25 px desde 23 m | mínimo ahora 34 px | el tamaño depende de la cámara | Descartado (resuelto) |
| FX-31 | contar primero la lección escrita en la jugada | en Spain explicaba dos bloqueos y se saltaba la ventaja | - | por defecto: bloqueo, ventaja, decisión, final | Descartado (resuelto) |
| FX-32 | `breakdownChain`: cada palabra busca sitio junto a su número (ola 3, `gev2/w3-tac`, `VFX.md`) | ya no pisa número, palabra ni cuerpo | probado con cuatro causas a dos metros y tres direcciones de cámara | si el número queda fuera del cuadro, el paso se pierde: tiene que sostenerlo la cámara | Prometedor |
| FX-33 | `chase`: una rotación contada como un entrenador: orden, camino corrido y metros que faltan (ola 3, `gev2/w3-tac`) | - | - | para cada pase después de una ayuda | Prometedor |
| FX-34 | `room`: disco de suelo libre que encoge mientras llegan (ola 3, `gev2/w3-tac`) | - | - | en la recepción, después de una ayuda | Prometedor |
| FX-35 | decisión de esquina a esquina: parar el tiempo, viajar al lado débil y mirar a lo largo del pase (ola 3, `gev2/w3-tac`) | el hombre libre, grande y delante; el aro sigue en la imagen | desde medio campo los jugadores miden el 8,6 % de la altura | sustituye al árbol desde lejos (FX-24) | Prometedor |
| FX-36 | la distancia es la idea de la película: una sola cifra grande, en un sitio fijo buscado por programa, cifras de ancho igual, unidad en minúscula (ola 4) | 7,3 m; 3,6 a 1,3 m; 3,0 m en la recepción: se entiende sin sonido | 80 a 89 px de altura; coincide con el archivo de la jugada (3,59 y 3,01) | prueba: `w4tac/p4_metres.jpg` | Aprobado para continuar |
| FX-37 | numerar a los defensores que rotan: fichas 2 y 3 sobre ellos (ola 4) | se leen como dorsales | - | prueba: informe de la línea tac | Descartado |
| FX-38 | un cronómetro en la recepción: 0,4 s en el suelo (ola 4) | segunda idea a la vez | - | una idea cada vez; prueba: informe de la línea tac | Descartado |
| FX-39 | la cifra viaja con la línea: cifra en el centro del tramo (ola 4) | acaba debajo de los pies | - | prueba: informe de la línea tac | Descartado |
| FX-40 | resumen con todas las líneas a la vez: ayuda, pases y rotaciones juntos (ola 4) | demasiado para 2,5 s | - | ahora paso a paso con la música y la frase al final; prueba: `w4tac/p1_story.jpg` | Descartado |
| FX-41 | dos opciones en la congelación de Spain: LOB y CORNER (ola 4) | para que quepa la esquina todos bajan al 14 % de altura | con una sola opción, 20 % | una opción bien vista enseña más que dos lejos; prueba: informe de la línea sig | Descartado |
| FX-42 | etiquetas de jugador en el estilo retransmisión: como `callout`, sobre la cabeza y a los pies (ola 4) | tercer gráfico, ilegible | `--lint` FAIL | valen las etiquetas de escena con su línea; prueba: informe de la línea compare | Descartado |

Pruebas de FX-25 a FX-31: `VFX.md` §10.

## MOV · Movimiento de los cuerpos
| Id | Hipótesis | Configuración | Se ve | Se midió / coste | Problema o lección | Decisión | Prueba |
|---|---|---|---|---|---|---|---|
| MOV-01 | movimiento humano real en vez de fórmulas | trozos de captura de movimiento (CMU, libre) elegidos para seguir cada camino | carrera y frenada con peso | patinazos 6 a 14 por jugada → 0; 4 a 10 s de cálculo | la captura casi no tiene bloqueos ni punteos | Aprobado para continuar | `motion/cmp_attack.jpg` |
| MOV-02 | un pie apoyado no se mueve | bloqueo del pie en el suelo | apoyos firmes | máximo 13 a 26 cm → 1,0 a 1,8 | - | Aprobado para continuar | `motion/cmp_defence.jpg` |
| MOV-03 | uniones sin tirón entre trozos | inercia de cadera y giro | sin saltos | aceleración de cadera 139 → 43 m/s² en Spain; en hammer empeora, 34 → 55 | mejor en tres de cinco jugadas, igual en una, peor en una | Aprobado para continuar | `4bfc5e9` |
| MOV-04 | pies que se cruzan delatan el muñeco | hueco mínimo entre pies y espinillas | piernas separadas | 150 a 886 fotogramas → 0 a 7 | - | Aprobado para continuar | `5f2be24` |
| MOV-05 | dos compañeros no pueden moverse igual | fases y posturas distintas | se rompe el efecto copia | copias 0,36 a 0,53 del tiempo → 0,00 a 0,16 | - | Aprobado para continuar | `33864da` |
| MOV-06 | el que espera también respira | peso de un pie a otro | equipo vivo | congelado 5 a 12 s → 0 a 0,5 | si un gráfico necesita calma, estorba | Aprobado para continuar | `7046f03` |
| MOV-07 | el que bota se sienta más | caderas abajo, brazo de guardia | postura de base | caderas de 0,84-0,91 a 0,81-0,84 de su altura | - | Aprobado para continuar | `bodies/mesh_stance.jpg` |
| MOV-08 | puntear con la mano arriba | salto vertical y mano alta | por fin defiende el tiro | mano de -24 cm a +54 cm respecto al hombro | - | Aprobado para continuar | `bodies/mesh_contest.jpg` |
| MOV-09 | el segundo brazo ayuda a puntear | brazo abierto a un lado | se mete en el tirador | - | los dos brazos suben junto al cuerpo | Descartado | `MOTION_V2.md` §6 |
| MOV-10 | el bloqueado toca al bloqueador | mano hacia él | la mano acaba detrás de su propia espalda | - | recoge el brazo | Descartado | `MOTION_V2.md` §6 |
| MOV-11 | brazos del bloqueado altos | codos fuera | parece un pájaro | - | manos en las costillas | Descartado | `MOTION_V2.md` §6 |
| MOV-12 | mover una mano en línea recta | de una postura a otra | atraviesa el pecho y da un latigazo | - | la mano pasa por un punto junto al hombro | Descartado | `MOTION_V2.md` §6 |
| MOV-13 | bloqueador que llega antes | mover solo su camino | llega aún más tarde | - | necesita un momento quieto, no otro camino | Descartado | `MOTION_V2.md` §6 |
| MOV-14 | bloqueador sujeto hasta el final | quieto y suelto de golpe | cadera que gira de golpe | 1.300 grados/s | sale con el defensor bloqueado | Descartado | `MOTION_V2.md` §6 |
| MOV-15 | bloqueador que frena en un fotograma | parada seca | golpe visible | 90 a 121 m/s² en dos jugadas nuevas | parada suave de varios fotogramas | Descartado (resuelto) | `c9b426b` |
| MOV-16 | manos listas detrás de la espalda para el pase | brazo por detrás | atraviesa el tronco | - | manos delante, arriba hasta recibir | Descartado | `bb7f03a` |
| MOV-17 | el pasador termina el paso antes de soltar | paso adelantado | pasos en la regla FIBA | - | paso y pase van juntos | Descartado | `MOTION_V2.md` §6 |
| MOV-18 | sitio para caer al que tira | 0,98 m delante | no hay choque al caer | con 1,04 m aparece un patinazo de 2,9 cm | 0,98 es el máximo que aguantan diez jugadas | Aprobado para continuar | `6369c97` |
| MOV-19 | rodilla alta en la bandeja | rodilla de impulso | entrada creíble | de 26 a 45 cm bajo la cadera a 9 a 17 | - | Aprobado para continuar | `bodies/mesh_finish.jpg` |
| MOV-20 | balón siempre junto a la cadera | tirón constante | balón dentro del muslo | 5 y 11 cm en una jugada nueva | se suelta cuando pasa la pierna; queda un caso | Necesita mejoras | `88f18ac` |
| MOV-21 | probar en doce jugadas que no se usaron al construir | mismo comando | mejor o igual en la mayoría | fallos por jugada en la guía | algo peor en cinco de las doce (`v4-horns-twist` la que más) | Prometedor | `MOTION_V2.md` §6 |
| MOV-22 | mate | se resuelve como bandeja | no es un mate | - | hace falta su propia solución: ver MOV-29 (a dos manos); a una mano sigue así | Bloqueado (a una mano) | `MOTION_V2.md` §7 |
| MOV-23 | defensor que corre hacia atrás a tope | andar de espaldas | raro a gran velocidad | - | se gira y corre | Descartado (resuelto) | `ab884ae` |
| MOV-24 | defensa que reacciona a balón y hombre | caminos con tiempo de reacción | cinco defensores vivos | se mueven 5, 5, 5, 4 y 5 de 5 (antes 2, 2, 5, 1, 5); reacción 0,17 a 0,27 s | el entrenador tiene que decidir seis detalles | Aprobado para continuar | `tactics/gev2-spain.jpg` |
| MOV-25 | "el tiro tras bote queda libre" contra defensa en `drop` | primer escenario del kit | parecía libre | defensor a 0,87 m; con cinco caminos distintos, 1,34 a 1,62 (hace falta 1,8) | la frase era falsa: se cambió la jugada, no el control | Descartado | `kit/escenario.json` |
| MOV-26 | pasar por debajo del bloqueo deja el triple | `gev2-under` | se ve por qué está libre | 2,09 m; 13 de 13 comprobaciones; 0,6 s | la primera versión (2,15 m) tenía tres cuerpos que se atravesaban, hasta 16 cm: ver MOV-27 | Aprobado para continuar | `tactics/gev2-under.jpg` |
| MOV-27 | que nadie atraviese a nadie en un bloqueo, moviendo solo el escenario | 19 variantes del camino, el sitio, el segundo y la continuación del bloqueador | la limpia se ve igual que las demás | 1 de 19 sin FAIL; queda un aviso de 10 cm durante 0,05 s | el otro camino de llegada quita un fallo; los otros dos dependen de centímetros, porque el defensor bloqueado gira con el brazo abierto. A mano no se puede repetir en cada jugada: hay que arreglar el brazo en `behave.py` | Necesita mejoras | `kit/escenario.json` |
| MOV-28 | captura real y manos nuevas = cuerpos más naturales | las cinco jugadas, motor antiguo contra nuevo | manos arriba al puntear, donde antes colgaban | mano al puntear +51 a +54 cm (antes -14 a -24); palma dentro del balón 3 fotogramas (antes 121). Más brusco: muñecas 1,4 a 3,3 veces, cadera más fuerte en cuatro de cinco jugadas (37 a 52 m/s², antes 27 a 53) | un brazo que colgaba quieto daba un número bonito: el número solo no dice si se ve peor. Falta mirarlo a velocidad real con alguien de fuera | Necesita mejoras | `compare/sheet_movement.jpg`, `COMPARISON.md` §2 |
| MOV-29 | mate a dos manos con cuerpo y balón propios | `"dunk": true, "hands": 2`; `motion/dunk.py`; `gev2-spain-dunk` | - | sube 0,91 m, despega a 4,05 m/s, balón a 3,20 m, 1,19 s en el aire con el colgarse (jugador de 2,06 m); palmas a 1,2 cm del balón | solo ese mate, saltando con un pie y de frente; antes de usarlo con alguien más bajo hay que leer `dunk.report.json` | Prometedor | ola 3, `gev2/w3-bodies`, `MOTION_V2.md` §6b |
| MOV-30 | el mate sale del cuerpo de una mano del motor antiguo | añadir el segundo brazo | el brazo atraviesa la cabeza | - | hace falta su propio cuerpo | Descartado | ola 3, `gev2/w3-bodies`, `MOTION_V2.md` §6b |
| MOV-31 | manos y zapatillas fuera de los demás jugadores | `motion/contacts.py`: la mano vuelve hacia las propias costillas en un cuarto de segundo | se conserva un contacto ligero de 1 a 3 cm | miembros dentro de otro cuerpo en las cinco jugadas, FAIL y avisos: 3 y 7 → 0 y 0 | una mano con el balón no se mueve nunca | Aprobado para continuar | ola 3, `gev2/w3-bodies`, `MOTION_V2.md` §6b (tabla) |
| MOV-32 | sacar la mano por el camino más corto a la superficie | perpendicular al cuerpo, o una dirección fija | acaba detrás del otro hombre | quedan 9 a 16 cm dentro | hacia las propias costillas (MOV-31) | Descartado | ola 3, `gev2/w3-bodies`, `MOTION_V2.md` §6b |
| MOV-33 | muñecas que un brazo humano puede hacer | el 62 % del giro va al antebrazo; más de 105 grados de giro u 85 de flexión se sustituye | - | fotogramas con más de 70 grados entre mano y antebrazo en `gev2-spain`: 311 → 0 (102 a 182 en las otras cuatro → 0) | cortar el giro en un tope no sirve: salta al pasar por 180 grados (17 huesos rápidos en una jugada) | Aprobado para continuar | ola 3, `gev2/w3-bodies`, `MOTION_V2.md` §6b |
| MOV-34 | jugadores que esperan y están vivos | `motion/life.py`: respiración, hombros, codos, muñecas y dedos, cada uno a su ritmo | - | tronco 2 grados, brazos 3 a 5, dedos 9 a 14 | con la mitad no se ve a 2,5 m; en la mano que bota, la palma se separa del balón | Prometedor | ola 3, `gev2/w3-bodies`, `MOTION_V2.md` §6b |
| MOV-35 | bandeja con la mano de fuera | palma encima y detrás del balón, dedos hacia el aro | - | antebrazo girado de 0 a 105 grados | desde debajo del balón, el antebrazo tendría que girar 175: descartado | Prometedor | ola 3, `gev2/w3-bodies`, `MOTION_V2.md` §6b |
| MOV-36 | más sitio entre defensores para que no se toquen | 0,86 m como mínimo | - | 27 fotogramas de cruce en otro sitio | vale 0,66; solo `gev2-zone23` usa 0,78 | Descartado | ola 3, `gev2/w3-bodies`, `MOTION_V2.md` §6b |
| MOV-37 | diez jugadores de pie para una apertura | `gev2-lineup` (fila) y `gev2-lineup-wedge` (cuña), con captura real de cinco personas | - | 0 patinazos de más de 2 cm; la cadera del que más se mueve recorre 18 cm en 9 s | en triángulo de bolos la última fila no se ve | Prometedor | ola 3, `gev2/w3-bodies`, `MOTION_V2.md` §6b |
| MOV-38 | un tiro empieza con los dos pies en el suelo | último pie de la bandeja y ambos pies del tiro apoyados hasta que el cuerpo sube | - | antes el bloqueo de pies los dejaba 8 cm en el aire; ahora separados 0,19 a 0,33 m, centrados bajo el tirador | bajar los pies sin ensanchar la base: una zapatilla encima de la otra (tobillos a 9 cm) | Aprobado para continuar | ola 3, `gev2/w3-bodies`, `b6e465a` |
| MOV-39 | un bloqueo tiene que tocar | distancia entre pieles (`motion/touch.py`) y camino del defensor doblado hacia el bloqueador (`motion/screening.py`) | el defensor choca, frena por el cuerpo que tiene delante y rodea | hueco entre troncos 33,7 -> -0,4 cm (Spain ciego), 11,1 -> -0,8 cm (directo), 23,7 -> -0,9 cm (Hammer); 0 cuerpos atravesados | en `gev2-under` solo tocan cadera y muslo (9 cm entre troncos) | Aprobado para continuar | `w4contact/engine_ball_after.jpg`, `9e02db6` |
| MOV-40 | resolver el contacto con el brazo, o antes de fijar los pies | dos versiones | brazos hundidos o pies que patinan | - | el contacto va después de los pies y con el tronco | Descartado | informe de la línea contact |
| MOV-41 | inclinar siempre 15 grados al que choca | valor fijo | parece que se cae | - | cede 3 cm y 4,5 grados, y vuelve | Descartado | informe de la línea contact |
| MOV-42 | la mano del defensor en el pecho del bloqueador, o alta | dos poses | se tapa su propia cara | - | brazo bajo por delante | Descartado | informe de la línea contact |
| MOV-43 | suavizar el choque en 2,5 fotogramas | desplazamiento corto | tirón | 71 m/s2 en la cadera | - | Descartado | informe de la línea contact |
| MOV-44 | la mano relajada no atraviesa el pantalón | `motion/clearance.py`: gira todo el brazo desde el hombro | manos fuera de la tela | fotogramas con la mano más de 5 mm dentro: 28 a 32 % -> 0 a 3,4 %; patinazos, balón y contactos iguales | los puños de quien bloquea siguen dentro de su propia ropa | Aprobado para continuar | `w4details/proof2_game.jpg` |
| MOV-45 | sacar del todo los brazos cruzados del que bloquea | giro libre | un brazo recto a lo largo del defensor: parece bloqueo ilegal | - | límite de 8 grados; con 13 no se gana nada | Descartado | informe de la línea details |
| MOV-46 | empujar más lejos la mano atrapada en una espalda | hasta 30 cm, en la dirección "lejos de su columna" | arreglada en una jugada, igual de mal en la otra | mano 14 cm dentro del tronco en `gev2-spain-dunk`, 2,55 s | la mano cruza de un lado a otro de la columna: los dos empujones se anulan | Descartado | sin imagen; lo encontró el control del vídeo final de Signature |
| MOV-47 | buscar la salida más corta para esa mano | `contacts.py`: 26 direcciones y 6 longitudes durante todo el contacto; gana la que tiene sitio con menos recorrido | la mano pasa por delante o por encima, no por dentro | fallos del control 1 -> 0 en `gev2-spain` y `gev2-spain-dunk`; en otras cuatro jugadas no cambia ni un fotograma | solo mueve brazos sin balón; prueba automática `test_a_man_who_walks_right_through_a_hand_does_not_keep_it_inside` | Aprobado para continuar | fotogramas 77 a 150 de Signature V2 |
| MOV-48 | que la zapatilla no se doble como goma en el aire (jurado, primer plano de los pies) | `contacts.py swing_toes`: la curva que deja el empuje se quita hasta donde permite el suelo | la suela queda recta; al empujar y al caer sigue doblada | fotogramas en el aire con más de 20 grados: `gev2-iso` 909 -> 82, `gev2-spain-dunk` 1.188 -> 80, `gev2-rotation` 1.413 -> 87; ninguna punta baja del suelo | el primer intento (margen de altura y mínimo de los fotogramas vecinos) solo llegaba a 570 y 713 | Aprobado para continuar | `a341fda` |
| MOV-49 | que dos defensores no salten como uno solo (jurado, mate) | `plan.py second_later`: el que está más lejos despega 0,13 s después | uno ya está arriba con las dos manos cuando el otro despega con una | prueba automática `test_two_men_do_not_jump_like_one` | siguen siendo dos punteos parecidos | Aprobado para continuar | `a341fda`, `jurado__dos_saltos.jpg` |
| MOV-50 | que el defensor que llega tarde llegue tarde (jurado, el error más grave) | `coverage.closeout`: metros a los que se queda; 1,7 para X4 en `gev2-rotation`, y pase y tiro 0,06 s antes | el tirador tiene sitio para caer y el texto "The second one is late." es verdad | distancia al tirador: al recibir 3,0 -> 3,3 m; al soltar 1,3 -> 1,9; después 0,9 -> 1,6 | darle más tiempo de reacción (0,25 s) cambiaba la ayuda y acababa otra vez a 0,9 m | Aprobado para continuar | `a341fda`, `jurado__llega_tarde.jpg` |

## BAL · Física del balón
| Id | Hipótesis | Configuración | Se ve | Se midió / coste | Problema o lección | Decisión | Prueba |
|---|---|---|---|---|---|---|---|
| BAL-01 | el vuelo se calcula, no se dibuja | gravedad exacta en pases y tiros | arcos naturales | error medio de gravedad 0,5 a 2,2 → 0,0 m/s²; aceleración lateral hasta 24 → 0 | sin resistencia del aire | Aprobado para continuar | `ball/strips/lab_skip.png` |
| BAL-02 | cada bote pierde energía como un balón real | rebote 0,76 a 0,81 de la velocidad | ritmo creíble | antes 0,80 a 0,91 (botaba de más) | - | Aprobado para continuar | `ball/strips/spain_dribble.png` |
| BAL-03 | la mano toca el balón cuando lo controla | palma llevada al balón | contacto real | hueco 95 %: 2,0 a 2,7 cm → 1,2 (contacto) | corrige la muñeca hasta 25 cm en el peor caso: codo alto dos o tres fotogramas | Aprobado para continuar | `ball/strips/spain_hands_dribble.png` |
| BAL-04 | la palma gira como una mano humana | giro continuo | sin latigazos | giros de más de 25 grados por fotograma: 8 a 15 → 0 a 1 | - | Aprobado para continuar | `7a5775b` |
| BAL-05 | mano y balón comparten velocidad al recibir | la mano cede | recepción blanda | salto de velocidad 12,5 → 2,9 m/s | - | Aprobado para continuar | `2297e08` |
| BAL-06 | el balón no atraviesa las piernas | búsqueda de un bote que las libra | bote limpio | dentro de un cuerpo: 9,2 → 1,1 cm en la peor jugada | en dos jugadas nuevas sigue rozando | Aprobado para continuar | `35fa74b` |
| BAL-07 | bandeja que entra limpia | vuelo de 0,50 s o más | cruza el aro por dentro | balón dentro del aro: hasta 9,9 → 0 cm | las bandejas muy cortas de las jugadas antiguas se retrasan un poco | Aprobado para continuar | `ball/strips/spain_finish.png` |
| BAL-08 | la red reacciona | red con masa y freno | se mueve y vuelve | - | la primera daba una patada hacia atrás | Aprobado para continuar | `71f9f35` |
| BAL-09 | fallo que sale del hierro de verdad | rebote en el aro y fallos buscados uno a uno | rebotes creíbles | - | si el reboteador espera justo debajo, el balón cruza el hierro | Aprobado para continuar | `aa8d29e` |
| BAL-10 | cambio de mano: uno por bote | regla | cambios limpios | - | - | Aprobado para continuar | `33a576d` |
| BAL-11 | si recoger el balón son pasos, volver al gesto antiguo | regla FIBA sobre los pies finales | se evita la mayoría | 170 → 12 errores en 15 jugadas; 8 de los 12 son pasos | los pies mandan: el balón solo no lo arregla | Aprobado para continuar | `65f8ac8` |
| BAL-12 | soltar el tiro donde la mano sube | punto de salida sigue el salto | a veces la mano ya bajaba | - | solo si la palma de verdad cae: dos cambios en dos minutos | Descartado (resuelto) | `33dcf64` |
| BAL-13 | el balón sigue a una mano que no llega | balón acercado al alcance | - | - | mejor mover el balón que romper el brazo | Aprobado para continuar | `52a1976` |
| BAL-14 | juez del balón | 21 defectos metidos a propósito y 15 escenas legales | - | 21 de 21 detectados, 0 falsas alarmas | "acompañar el balón" (carry) no tiene prueba propia | Aprobado para continuar | `BALL_V2.md` §6 |
| BAL-15 | mate con el sistema de la bandeja | `dunk` = bandeja a tabla | balón dentro del hierro | 6,8 cm y 0,3 s tarde | necesita su propio cálculo: ola 3 | Bloqueado (en marcha) | `BALL_V2.md` §10 |
| BAL-16 | pase a través de un cuerpo | solo se avisa | el balón roza una cabeza | 3 cm en una jugada | no se dobla el pase: se corrige la jugada | Necesita mejoras | `BALL_V2.md` §10 |
| BAL-17 | corte a canasta con el pasador detrás | primer corte de la zona | el balón da la vuelta al cuerpo | 21,8 m/s → 12,7 al mover el corte 0,2 m | medir la velocidad del balón en cada corte nuevo | Descartado (resuelto) | `5e3bd35` |
| BAL-18 | un pase bombeado de verdad | suelta delante de X5, por encima de su mano, el pívot lo coge en el salto | se lee LOB sin la etiqueta | 0,58 -> 1,03 s; altura máxima 2,07 -> 3,54 m; 2,97 m sobre X5; recepción a 2,48 m | la mano de X5 llega arriba 0,1 s después del balón | Aprobado para continuar | `w4sig/z5.jpg`, `9e02db6` |
| BAL-19 | lob más corto, o recepción con saltito suave | 0,95 s; salto suavizado; manos subidas del todo | el pívot flota o el balón queda a 10 cm de las manos | - | necesita un salto de verdad | Descartado | informe de la línea contact |

## TRN · Transiciones
Tres momentos de cada una en `edit2/sheet_transitions.jpg`. Coste medido: 2,7 s por fotograma a media resolución, frente a 0,8 de un plano normal, porque se dibujan dos escenas.

| Id | Transición | Razón para usarla | Se ve | Problema o lección | Decisión |
|---|---|---|---|---|---|
| TRN-01 | `goldSweep` | la misma acción, un paso más | barrido dorado limpio | - | Aprobado para continuar |
| TRN-02 | `navyCurtain` | capítulo nuevo o cierre | telón azul con logotipo | probada en la pieza del kit | Aprobado para continuar |
| TRN-03 | `courtLine` | la acción cambia de zona | la línea de tres abre la imagen | - | Aprobado para continuar |
| TRN-04 | `ballMatch` | mismo balón, otro ángulo | elegante | el balón tiene que estar en los dos planos; el revisor avisa | Prometedor |
| TRN-05 | `whip` | mismo momento, otro lugar | latigazo borroso | corta y con motivo, o marea | Prometedor |
| TRN-06 | `depthPush` | del todo al detalle | entra en la imagen | - | Aprobado para continuar |
| TRN-07 | `focusShift` | cambia la idea, no el sitio | desenfoque suave | - | Aprobado para continuar |
| TRN-08 | `freezeFlash` | recuerda esta imagen | destello claro | una por pieza | Prometedor |
| TRN-09 | `jersey` | presenta a un jugador | por dentro de su dorsal | solo si el vídeo va de ese jugador | Prometedor |
| TRN-10 | `typeWipe` | un titular pasa página | palabra que empuja | - | Prometedor |
| TRN-11 | `playerMask` | lo que ve este jugador | silueta dorada que se abre | rara en el primer tercio | Prometedor |
| TRN-12 | `woodGrain` | pasa el tiempo | tablas que se colocan | sobre la grada parece un fallo de imagen | Necesita mejoras |
| TRN-13 | `perspective` | corte en acción, otra cámara | giro del plano | - | Prometedor |
| TRN-14 | `speedRamp` | tiempo muerto | acelera, salta, aterriza | - | Prometedor |
| TRN-15 | primeras versiones de `whip`, `ballMatch` y `depthPush` | - | costuras y dobles imágenes | se calcula 10 a 28 veces dentro de cada fotograma | Descartado (resuelto), `8d7d9b4` |
| TRN-16 | el logotipo viene impreso en el azul que sube (`logoAt`) | ningún fotograma vacío antes del logotipo (ola 4) | continuo; de 0,5 s de azul vacío a menos de 0,2 s | prueba: `d4833e6` | Aprobado para continuar |
| TRN-17 | el reloj no vuelve atrás en un corte | el plano de la lectura empieza donde acaba el del bloqueo (`signature.py`); solo repiten el mate y la repetición | el pasador ya no salta dos veces; de 0,28 s repetidos a 0 | prueba automática `test_the_clock_never_runs_back_at_a_cut` | Aprobado para continuar |
| TRN-18 | la primera frase del Cinematic, sobre las cabezas | altura 0,782 (sobre las zapatillas) contra 0,215 (sobre lo oscuro) | abajo se mezcla con las piernas; arriba se lee desde el primer medio segundo | `a341fda` | Aprobado para continuar |

## QC · Control de calidad y herramientas
| Id | Hipótesis | Configuración | Resultado | Problema o lección | Decisión | Prueba |
|---|---|---|---|---|---|---|
| QC-01 | dibujar con otro programa de imagen acelera | lavapipe en vez de SwiftShader | 2 a 3 veces más rápido, misma imagen (0,1 %) | - | Aprobado para continuar | `45b7809`, `lock.sh` |
| QC-02 | un solo turno de máquina para todos | cerrojo `lock.sh` | nadie se queda sin memoria | un trabajo cortado se quedaba con el turno: arreglado | Aprobado para continuar | `b4e7722` |
| QC-03 | medir parpadeos | cámara quieta, 8 fotogramas | 0,315 % (antes 0,327) PASS | si la cámara se mueve no sirve | Aprobado para continuar | `cda6dff` |
| QC-04 | medir destellos | brillo de 60 zonas | letras en movimiento contaban como destello | ahora solo cuenta si casi toda la pantalla va en la misma dirección | Aprobado para continuar | `8cc0ff2` |
| QC-05 | una orden para todos los jueces | `qc/run.py` | cuerpos, balón, táctica, cámara, gráficos, imagen | no lee texto en la imagen ni juzga si algo parece natural | Aprobado para continuar | `d2ab582` |
| QC-06 | ver el montaje sin dibujarlo | `edit_block.py` | cajas de cámaras, cuerpos y textos en 2 s | - | Aprobado para continuar | `20dc575` |
| QC-07 | exportar por trozos | segmentos con el primer fotograma repetido | se puede parar y seguir | mezclaba dos versiones del montaje: ahora se niega | Aprobado para continuar | `1cb926e`, `570f5b9` |
| QC-08 | comprobar los materiales sin navegador | compilador aparte | encontró dos acabados que no compilaban | - | Aprobado para continuar | `669756e` |
| QC-09 | todas las pruebas juntas | un solo proceso | se paraba: dos archivos con el mismo nombre | nombres completos (`gev2.ball`) y una prueba que lo vigila | Aprobado para continuar | `5ca187f` |
| QC-10 | el control de la jugada para una frase falsa | escenario con defensa en `drop` | FAIL correcto (ver MOV-25) | cuando un control dice FAIL se corrige la jugada, no el control | Aprobado para continuar | `bench/step.log` |
| QC-11 | los cuerpos se rehacen iguales desde el repositorio | `bodies.py --all` en una carpeta vacía, comparado con los archivos de la noche | 8 de 10 idénticos; `spain-a-roll-ss` y `hammer-a-skip-ss` salían con 5 errores de balón en vez de 0 | la orden no decía el modo del motor antiguo en jugadas que no lo indican. Corregido: 10 de 10 idénticos byte a byte, 71 s | Aprobado para continuar | `3d078bd` |
| QC-12 | la receta del kit sirve para otra jugada | `gev2-hammer`: otro `play`, tres tramos de tiempo, tres `key`, jugadores y textos | primera prueba: 2 FAIL (corte con el pase en el aire) y un aviso de lectura; segunda: 0 FAIL | todo se vio antes de dibujar. El plano alto deja a los jugadores al 12 a 15 % | Aprobado para continuar | `bench/hammer_block.png` |
| QC-13 | al corregir un montaje no hace falta dibujarlo todo otra vez | el exportador compara montajes y repite solo los fotogramas afectados; `--step 14` da una hoja, `--step 2` medio borrador | cada pasada aprovecha las imágenes de la anterior | con otro empaquetado se niega a mezclar imágenes viejas y nuevas | Aprobado para continuar | ola 3, `gev2/w3-show`, `EDIT.md` |
| QC-14 | medir el hueco de cada bloqueo | el juez de baloncesto da la distancia entre troncos y cuánto tiempo se tocan | - | prueba positiva y negativa en `test_gev2_screens.py` | - | Aprobado para continuar | `9e02db6` |
| QC-15 | avisar cuando una comparación usa imágenes viejas | `compare.py` compara la jugada guardada con la actual (`stale`) | - | detectó 110 imágenes del motor antiguo de la jugada anterior | - | Aprobado para continuar | `a3c3bbf` |
| QC-16 | jurado a ciegas | `jury.py`: tres agentes de IA, cuatro vídeos sin nombre y 42 parejas de imágenes | encontró más de una docena de errores que ningún control automático ve (contradicciones entre texto e imagen, espejos, saltos repetidos); siete están corregidos en las V002 | notas 6,65 / 6,07 / 6,23 frente a 4,88; en las 42 parejas ganó lo nuevo | miran fotogramas, no movimiento; unos 794.000 tokens | Aprobado para continuar | `0971d51` |
| QC-17 | saber qué fotogramas hay que repetir cuando se recalcula una jugada | `redraw.py` mira los dos cuerpos con la cámara de cada fotograma | - | 0,4 s por película; 258 de 510 en Cinematic y 257 de 540 en Signature | el exportador solo ve cambios en el montaje | Aprobado para continuar | `a341fda` |
| QC-18 | pases de render para otro editor (equipos, un color por jugador, profundidad) | `passes.py` escribe el mismo montaje con otro dibujo: misma cámara, mismo segundo | siluetas limpias, también cuando un jugador tapa a otro | los tres pases coinciden con la película en el fotograma comprobado; una sola pasada de dibujo, sin sombras, espejo ni desenfoque | los gráficos tácticos, las sombras y la luz no se separan: viven dentro de la imagen (`EDIT.md` §6). Ninguna pieza de la noche los usa todavía | Prometedor | `pases_de_render.jpg` |

## CYC · Cycles (render de fotografía) y Unreal
| Id | Hipótesis | Configuración | Se ve | Se midió / coste | Problema o lección | Decisión | Prueba |
|---|---|---|---|---|---|---|---|
| CYC-01 | portada con luz real | 1080 x 1920, 12 muestras, sin desenfoque | piel, contacto y barniz mejores | 118 a 120 s por imagen | a tamaño de móvil casi no se nota | Aprobado para continuar (portadas) | `cycles/cy_iso.jpg` |
| CYC-02 | clip corto con luz real | 720 x 1280, 16 muestras | - | 44 s por fotograma; 24 fotogramas = 18 min | condición puesta antes: menos de 20 s. No se cumplió y no se hizo | Bloqueado (hace falta tarjeta gráfica) | `CYCLES.md` §3 |
| CYC-03 | cuántas muestras bastan | 8, 16, 32, 64 y 128 | 8 vale, 16 casi igual que 128 | 37,0 / 38,2 / 39,5 / 40,2 dB | pagar más no se ve | Aprobado para continuar | `cycles/kneeS.7.jpg` |
| CYC-04 | más píxeles con menos muestras | imagen 1,5 veces mayor, 4 muestras | peor | 79 % del detalle con el mismo coste | - | Descartado | `CYCLES.md` §3 |
| CYC-05 | la foto encaja con el vídeo | mismo fotograma en los dos | encajan | diferencia mediana 0,09 y 0,21 px | una esquina del tablero salía negra: corregido, imagen no repetida | Aprobado para continuar | `cycles/ov_iso.jpg` |
| CYC-06 | un segundo de cine desde una sola foto | `hold.py`, cada cuerpo en su capa | cámara que entra 0,28 m | 2 min de turno y unos 2 s por fotograma | detrás de un cuerpo no hay nada: mancha suave | Prometedor | `cycles/hold_sheet.jpg` |
| CYC-07 | portada con el nivel intermedio | `CINEMATIC_GL` | contornos suaves, caras movidas | 37 a 73 s | el obturador emborrona una cara rápida | Necesita mejoras | `CYCLES.md` §4 |
| CYC-08 | llevar cuerpos a otros programas | USD y FBX | - | 18 MB y 30 MB; error 0,016 y 0,018 mm | la ropa, la pista y los gráficos no viajan | Prometedor | `1083938` |
| CYC-09 | lo mismo con Alembic | una malla por fotograma | - | 2.181 MB, sin esqueleto | cien veces más grande | Descartado | `CYCLES.md` §3 |
| CYC-10 | Unreal Engine | solo análisis | - | sin dato | el PC del propietario no está conectado; no se ha probado nada en Unreal | Bloqueado | `CYCLES.md` §6 |
| CYC-11 | la foto con los 12 personajes de ahora | portada del kit, 540 x 960, 8 y 12 muestras | primero no salía; después, calvos y con gafas negras; ahora como en el motor | 11 s y 35 s de dibujo | el lector esperaba una cara con nombre y el reparto da una mezcla; el pelo propio y el cristal seguían reglas viejas. Las tres cosas usan ya la regla del motor | Aprobado para continuar | `bench/portada_cyc2.jpg` |
| CYC-12 | obturador real solo donde se nota | `cinematic.py --shutter`: 64 imágenes (penetración, tiro y red) | estela de verdad en manos y balón | 12 s por imagen a mitad de tamaño con la máquina cargada | la zapatilla de atrás enseña pasos separados | Prometedor | `w4cine/shutter.jpg` |

## Las diez lecciones que más tiempo ahorran
1. **El suelo antes que la ropa.** El azul marino no se veía en la zona azul: aclarar la camiseta no sirvió, aclarar la pintura sí (PLY-25, MAT-17).
2. **Para señalar, quitar luz al resto.** Añadir color encima ensucia la madera (FX-25, FX-26).
3. **Todo punto brillante que se repite parece ruido**: focos en el suelo, móviles en la grada (LGT-15, ENV-11).
4. **Una mano nunca va en línea recta** de un sitio a otro: atraviesa el pecho (MOV-12).
5. **Quien bloquea necesita un momento quieto**, no un camino más corto (MOV-13, MOV-14).
6. **Si no caben todos, se quitan jugadores; no se aleja la cámara** (CAM-16).
7. **Nunca cortar en el contacto del bloqueo** (CAM-18).
8. **Si el control dice FAIL, la frase o la jugada están mal**, no el control (MOV-25, QC-10).
9. **El brillo de más es lo primero que delata el 3D** (PLY-19).
10. **La foto cara solo se paga donde se mira despacio**: portada y momento congelado (CYC-01, CYC-06).
