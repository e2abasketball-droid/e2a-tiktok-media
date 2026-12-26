# Una acción, varias respuestas: hacer otro reel como el Zone Offense

Formato del "Zone Offense Remaster" (23 de diciembre de 2026): la misma jugada hasta un instante, y a partir de ahí dos o tres respuestas de la defensa, cada una con su castigo. Sirve para cualquier acción
con lecturas: bloqueo directo contra cambio, ayuda o contención; carretón; salida de banda; ataque contra 2-3 o 3-2. **Todo lo propio de un vídeo está en un archivo**; el resto (momentos, personas en el
encuadre, distancias, cámaras, marcas en el suelo) sale de la jugada y de los cuerpos.

Ejemplo completo: `tools/gev2/pieces/stories/zone-212-two-screens.json` y sus palabras `zone-212-two-screens.words.json`.

## Todo en una orden
Con la jugada validada (paso 1) y la historia escrita:
```bash
python3 tools/gev2/pieces/make_reel.py historia.json --voice toma.flac --out /tmp/reel                          # vista previa a media resolución, unos 10 minutos de dibujo para 40 s
python3 tools/gev2/pieces/make_reel.py historia.json --voice toma.flac --out /tmp/reel --profile PRODUCTION     # el archivo para publicar, unos 35 minutos (ULTRA, unos 90)
```
Calcula los cuerpos (y los pasa al otro lado si la historia lleva `flip`), hace el sonido y su control, escribe el montaje con el aspecto V3, lo dibuja, pasa el control final y deja `REEL.md` con los tiempos y los avisos. La misma
orden sigue donde estaba después de un corte o de un cambio en la historia: solo repite lo que ha cambiado. `--until edit` para antes de dibujar, para mirar fotogramas sueltos. `--plays` y `--end` valen igual que abajo, y lo que va
detrás de `--` pasa al exportador. No genera voz ni publica nada.

## Pasos, uno a uno
```bash
# 1. la jugada: una base común y una ampliación por respuesta (TACTICS_V2.md, "One play, several reads")
for k in cut three inside; do python3 tools/gev2/tactics/scenario.py tools/gev2/tactics/scenarios/<id>-$k.json --out template/tactical/plays && python3 tools/gev2/tactics/intel.py <id>-$k; done
# 2. los cuerpos (de 80 a 170 s por jugada; las tres a la vez caben)
python3 tools/gev2/bodies.py template/tactical/plays/<id>-cut.json --out $GEV2_ANIM
# 3. la historia: revisarla sin dibujar nada (segundos), y escribir el montaje
python3 tools/gev2/pieces/reads.py historia.json --check
python3 tools/gev2/pieces/reads.py historia.json --out master.json --srt master.srt          # --end follow, --clean para las otras versiones
# 4. el sonido (1 minuto) y su control
python3 tools/gev2/pieces/reads_audio.py historia.json --voice toma.flac --out audio && python3 tools/audio/e2a_audio_gate.py --events audio/sfx/events.resolved.json --music audio/bed.wav --mix audio/mix.wav
# 5. mirar unas cuantas imágenes, y dibujar
cd template && GEV2_ATHLETES=/none GEV2_SEQ=/none scripts/gev2-bundle.sh /tmp/bundle
python3 ../tools/gev2/edit_frames.py master.json hoja.jpg --frames 0,60,110,200,330,440,520 --cols 7 --serve /tmp/bundle
node scripts/gev2-export.mjs master.json reel.mp4 --preset reel --serve /tmp/bundle            # se repite la orden si se corta; con --keep solo dibuja lo que cambia
```

## El archivo de la historia
| Clave | Qué es |
|---|---|
| `words` | archivo con las palabras de la voz y sus segundos `[{"word","start","end"}]`, en el tiempo de la película |
| `side` | 1 si el balón va hacia la derecha de la imagen, -1 si va hacia la izquierda: gira todas las cámaras |
| `kits` | equipación de ataque y defensa |
| `cast` | quién tiene el balón, quién bloquea, quién recibe los bloqueos y quién es el hombre del medio |
| `reads` | las respuestas, en el orden en que se explican. La primera es también la jugada del gancho y del planteamiento |
| `reads[].kind` | `comes` = un defensor sale y deja algo libre (`who` = quién, `start` = marca de la jugada en la que empieza el castigo); `stays` = nadie sale y el del balón tira |
| `reads[].with` | las tres personas que cuentan en esa respuesta: la cámara entra hacia ellas y los demás bajan de luz |
| `reads[].room` | dónde se pinta el espacio: `left` = el sitio que deja el defensor; `catch` = donde llega el balón |
| `reads[].say` | palabra de la voz en la que se marca al defensor y palabra en la que se marca el espacio. `["two", 6.3]` = el primer "two" después del segundo 6,3 |
| `reads[].tab`, `title`, `recap` | texto del contador, título del final y palabra del resumen (`*así*` en dorado) |
| `reads[].finish`, `again` | ángulos de la canasta y de su repetición: giro (0 = desde medio campo) y altura (90 = a la altura de los ojos, menos = desde arriba) |
| `say` | palabras del planteamiento; `free` = segundo de la película en el que el base queda libre |
| `hook`, `promise`, `subs`, `end` | textos. `end` puede tener varias tarjetas finales; `--end nombre` elige |
| `sound` | toma de voz (`cut_at` y `gap` abren una pausa si hace falta), pista de música y cuánto queda por debajo de la voz |
| `cut` | primer fotograma de cada plano. Es la única tabla que se ajusta a mano: cada plano empieza donde lo pide la voz |

**Variantes.** Una historia puede partir de otra que está al lado: `{"base": "zone-212-two-screens.json", "id": "...", "hook": {"yaw": [-46, -44]}}`. Solo se escribe lo que cambia (los objetos
se mezclan, las listas se sustituyen enteras). `hook.yaw` es el lado desde el que se ve al que lleva el balón: en la primera imagen el balón tiene que estar libre del cuerpo (lo comprueba
`run.py --final`). `--plays <carpeta>` monta la misma historia sobre jugadas vueltas a generar sin tocar las aprobadas.
`tiers` da a un plano una calidad de dibujo propia, por ejemplo `{"tiers": {"hook": "ULTRA_ADAPT"}}` (de 4 a 8 subfotogramas en el arranque, donde el jugador llena la imagen); gana sobre la del exportador.

**La versión trial** (norma de E2A: muy distinta, no solo otro color). Ejemplo completo: `stories/zone-212-two-screens-trial.json`, 25 líneas. Cambia el gancho, el arranque, el lado de la jugada, las equipaciones, las cámaras,
la música y la tarjeta final; la voz es la misma toma (el gancho B se grabó con ella) y el baloncesto es el mismo, así que no hay nada nuevo que validar.
| Clave | Qué hace |
|---|---|
| `flip: true` | usa las jugadas en espejo y gira todas las cámaras. Antes: `python3 tools/gev2/motion/flip.py <jugadas> --anim $GEV2_ANIM --out /tmp/anim_flip` (menos de 20 s por jugada) |
| `opening: "answers"` | otro arranque: el base sale de los bloqueos hacia la cámara (`within`), la zona entera vista desde arriba (`above`) y un destello de cada canasta (`flash1`, `flash2`…) |
| `read: {"cut": {...}}` | cambia algo de una sola respuesta (por ejemplo `finish`, `again` o `flash`) sin repetir la lista |
| `high` | giro, altura y lente de la cámara alta: `wide`, `screens`, `read` |
| `hook.within` | giro, altura, lente y segundo de partida del primer plano |
| `cut` | con otro arranque la tabla se escribe entera; la suma de lo que cambia es la diferencia entre las dos voces |
```bash
python3 tools/gev2/motion/flip.py gev2-z212-cut gev2-z212-three gev2-z212-inside --anim $GEV2_ANIM --plays template/tactical/plays/v3 --out /tmp/anim_flip
T=tools/gev2/pieces/stories/zone-212-two-screens-trial.json; export GEV2_ANIM=/tmp/anim_flip
python3 tools/gev2/pieces/reads_audio.py $T --plays /tmp/anim_flip/plays --voice voice-B.flac --out /tmp/audio_trial
python3 tools/gev2/pieces/reads.py $T --plays /tmp/anim_flip/plays --end follow --mix /tmp/audio_trial/mix.wav --out /tmp/trial.json --srt /tmp/trial.srt
```

## Lo que se cumple solo
- La cámara alta está en el mismo sitio en todas las decisiones y no cambia de lado: lo único distinto es la defensa.
- Nunca más de dos marcas a la vez; dorado para el ataque, rojo solo para el defensor que regala la ventaja, azul claro para los demás.
- `--check` avisa si las jugadas no son la misma hasta la decisión, si hay un defensor a menos de 1,5 m del que termina, si la voz calla más de 2,9 s o si un subtítulo no cabe.

## Lo que hay que mirar siempre
- La tabla `cut` y las palabras: con otra voz, hay que escribirlas de nuevo.
- Los ángulos de `finish` y `again`: que el que termina se vea limpio y que ningún defensor tape el balón.
- `python3 tools/gev2/qc/run.py --spec master.json --out qc` y, después de dibujar, el vídeo entero.
- El formato está pensado para dos bloqueos y un hombre en el medio. Con otra acción (sin bloqueadores, contraataque) hay que tocar `setup()` y `promise()` en `reads.py`.
