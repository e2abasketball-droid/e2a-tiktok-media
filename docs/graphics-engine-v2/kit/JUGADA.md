# Una jugada, un archivo

Un archivo JSON describe la jugada entera y una orden hace el resto. No hace falta programar nada para una jugada nueva.

```
python3 tools/gev2/play21.py docs/graphics-engine-v2/kit/jugada.json --out /tmp/gev2/jugada
```

| Opción | Para qué |
|---|---|
| `--check` | Solo lee el archivo y dice qué hay que cambiar |
| `--until play` / `bodies` / `edit` / `film` | Parar después de ese paso |
| `--option NOMBRE` | Hacer la segunda opción del mismo archivo |
| `--draft` (por defecto) / `--final` | Borrador a media medida o película entera |
| `--force` | Calcular todo otra vez |
| `--bodies CARPETA` | Usar cuerpos ya calculados de esta misma jugada en vez de calcularlos (los copia y los comprueba igual; si no son de esta jugada, se para) |
| `--bundle CARPETA` | Usar un paquete ya hecho que lleve los cuerpos de esta jugada |
| `--export "--range 0-89"` | Opciones para el exportador. Con un trozo no se pasan los jueces de la imagen: necesitan la película entera |

Se para en el primer fallo de verdad y lo dice en una frase («El bloqueo de O5 a X1 es falta: tiene que estar quieto antes del contacto»). Guarda cada paso: si solo cambias un texto,
no vuelve a calcular los cuerpos. En la carpeta quedan `informe.md` (pasos, segundos, fallos y avisos), `jugada.txt` (medidas), `planos.txt` (qué plano enseña qué segundos de la jugada),
`camaras.txt` (qué cámaras se han probado y por qué se ha quedado cada una), `edit.json` y la película. Si falla una comprobación de la jugada, `desde-arriba.png` enseña la pista vista desde arriba en ese
momento, con quien falla en rojo: se mira en un segundo y no hace falta dibujar la película.
La jugada queda en `template/tactical/plays/<id>.json`, disponible para las demás herramientas. Nunca pisa una jugada que no salió del mismo archivo.

## Apartados

Medidas en metros. La canasta está en (0, 1.575); `y` crece hacia el medio campo; `x` va de -7.5 a 7.5 y en positivo es la izquierda del entrenador que mira a canasta.

| Apartado | Qué lleva |
|---|---|
| `name`, `id`, `idea`, `teaches`, `mistakes` | Nombre, identificador (`gev2-...`), concepto, qué enseña, errores típicos |
| `seconds` | Duración de la jugada, de 3 a 14 |
| `possession` | `ball` (quién empieza con el balón), `shotClock` (segundos de posesión al empezar), `hands` (`{"O2": "R"}`: con qué mano bota) |
| `players` | O1 a O5 con `at` (sitio de salida) y `role`; X1 a X5 con `guards` (a quién defienden) |
| `defence` | Qué hace la defensa: `ball_screen` (drop, switch, hedge, show, blitz, ice), `on_ball` (over, under, ice), `help` (X4, auto, none), `closeout`, `hug`, `delay`... Lista completa al principio de `tools/gev2/tactics/defense.py`. La defensa no se dibuja: reacciona |
| `actions` | Lo que hace el ataque, en orden: `screen`, `use`, `roll`, `pop`, `cut`, `drive`, `dribble`, `lift`, `fill`, `relocate`, `pass`, `handoff`, `shoot`, `pullup`, `layup`, `dunk`. Cada una con `id`, quién (`who`) y su camino (`path`) |
| `timing.start` | Cuándo empieza cada acción: un número o una señal de otra (`"pnr.set+0.22"`, `"max(help+0.95, drive.end-0.06)"`) |
| `checks` | Lo que tiene que ser verdad, con metros: `{"open": "O4", "at": "shot.release", "min": 2.0}`. Si no se cumple, se para |
| `moments` | Nombres de los momentos clave |
| `options` | Segundas opciones: desde qué acción (`from`) cambia la jugada, qué hace entonces la defensa y qué hace el ataque |
| `look` | `style` (looks.json), `light` (luces.json), `kits` (equipaciones.json), `court` (colores y madera de la pista) |
| `camera` | `profile`: `social` (cerca) o `tactical` (arriba, sala tranquila); `seconds`: jugada más repetición, sin la tarjeta final de 1,5 s (de 5 a 30); `format`: `reel` por defecto; `view`, `replayView`, `replay`: ver «La película» |
| `effects` | `auto` (los elige de lo que pasa en la jugada, uno por plano), `none`, o una lista |
| `texts` | `kicker`, `hook` (una o dos líneas), `lines` (frases que salen en una señal de la jugada: `{"at": "use.end-0.2", "text": "..."}`; con `"in": "play"` o `"replay"` se decide dónde), `closing` (hasta unas 24 letras: la tarjeta dura 1,5 s) |
| `music` | Una pista de `music/cinematic/library.json` (`cine-01`...) o `none`. Sin ella, la del perfil |

## La película

La orden monta siempre lo mismo, y por eso se entiende a la primera:

1. **La jugada entera, una vez y a velocidad real**, desde la cámara que mejor la lee. El gancho ocupa los primeros 1,6 s. Si ninguna cámara la sigue entera sin fallos, un solo corte limpio, justo después de una recepción.
2. **Una repetición marcada (`REPLAY`) del momento que decide**: despacio, con una sola parada (1,15 s como mucho), un efecto y una o dos frases.
3. **La tarjeta final**, 1,5 s. No cuenta como repetición.

| Clave de `camera` | Qué hace |
|---|---|
| `seconds` | Se cumple con medio segundo de margen, o la orden dice en una frase por qué no («pediste 24 s, pero la jugada entera dura...») |
| `replay` | Dónde se para el tiempo: un nombre de `moments` o una marca (`"kick.release-0.1"`). Sin ella lo elige: primero la ayuda que deja solo al que recibe el último pase |
| `view` | La única cámara para la jugada (`elevated`, `tacticalWing`, `tacticalMain`...). Sin ella se prueban varias y gana la que tiene menos fallos y menos jugadores pequeños |
| `replayView` | Lo mismo para la repetición |

Las frases se colocan solas donde no tapan una cara, el balón ni el aro. Si una no cabe, el informe dice cuál.

## Marcas: a qué se puede esperar

Valen en `timing`, `at`, `moments`, `checks` y `camera.replay`, con sumas y restas (`"pnr.set+0.22"`), `min(...)` y `max(...)`. `jugada.txt` y `template/tactical/plays/<id>.json` (`marks`) llevan las de tu jugada con su segundo.

| De qué | Marcas |
|---|---|
| Toda la jugada | `start`, `end` |
| Un movimiento (`cut`, `drive`, `lift`, `fill`, `roll`, `pop`...) | `<id>.start`, `<id>.end` |
| Un bloqueo | `<id>.start`, `<id>.set` (ya está quieto), `<id>.use`, `<id>.shoulder` y `contact.<id>`. `<id>.end` existe al acabar, pero no sirve en `timing`: depende de quién lo usa |
| Usar el bloqueo (`use`) | `<id>.start`, `<id>.shoulder` (hombro con hombro), `<id>.end` |
| Pase | `<id>.release`, `<id>.catch`; para la defensa, `pass.O5` (el pase que va a O5) |
| Tiro | `<id>.release`, `<id>.make` |
| Defensa | `beat`, `beat.O1` (han superado al defensor de O1); `help`, `help.X4`, `help.set`; `tag`, `tag.X4` (toca al que continúa) |
| Tuyas | Los nombres de `moments` |

Una marca de la defensa solo existe si la defensa hace eso en tu jugada. Si no, la orden dice qué acción se queda esperando.

## Lo que más confunde

- **`"exit": "roll"` en un bloqueo** avisa a la defensa de que el bloqueador va a continuar: así el defensor bajo puede ir a tocarlo *antes* del pase. Sin ella nadie ayuda hasta que el balón sale.
- **`at` en un defensor** es su sitio de salida. Sin ella el motor lo coloca según a quién defiende y dónde está el balón, que casi siempre es lo que quieres. Después reacciona igual en los dos casos.
- **`arc` en un pase por encima** solo cuenta en las comprobaciones de la jugada (a qué altura pasa sobre un defensor). En la película la altura la pone la gravedad: sube `1,23 x T²` metros sobre la
  línea entre las manos, con `T` los segundos de vuelo. 0,5 s son 0,3 m; 0,7 s son 0,6 m; 0,9 s son 1 m. Para un pase más alto, hazlo más lento.
- **`hands` obliga** a empezar botando con esa mano. Si el jugador lleva el balón por el otro lado, el balón tiene que saltar de una mano a otra y la orden se para y lo dice: quita `hands` o añade un `cross`.
- **Quien recibe tiene que ver el balón**: si el último punto de su camino lo deja de espaldas al que pasa, el balón le entra por la espalda. Haz que el último tramo mire al pasador.
- **`seconds` corto**: si la jugada acaba antes de que caiga el tiro, la orden dice a cuánto hay que subirlo.
- **Cuerpos que se tocan**: `"clear": 0.85` en `use` separa más al que usa el bloqueo del que lo pone (metros entre los dos; sin ella, 0,66).

## Claves nuevas de la V2.1

Valen en este archivo y en los escenarios de `tools/gev2/tactics/scenarios/`. Sin ellas todo sale como en la V2.

| Dónde | Clave | Qué hace |
|---|---|---|
| jugada | `shotClock` | Reloj de posesión al empezar. La escena enseña `ceil(shotClock - t)` |
| jugada | `hands` | Mano con la que bota cada uno al empezar |
| `dribble`, `drive`, `use` | `cross` | Cambio de mano: un momento o una lista (`"drive.start+0.02"`) |
| `screen` | `angle` | Grados por detrás del hombro del defensor: de 30 a 45 es un bloqueo en ángulo |
| `dunk` | `make` | Momento en que el balón pasa por el aro; el salto y la carrera salen solos |
| defensa | `meet` | La ayuda elige un sitio en la línea de la entrada y llega estos segundos antes que el balón |
| defensa | `braking` | Frenada en m/s² (`help`, `closeout`): más alta, corre hasta el último metro |
| defensa | `rotate: "x-out"` | Tras el pase, el siguiente sale al balón y el que ayudó va al otro tirador |
| defensa | `recover` | Tiempo que el que ha ayudado tarda en darse la vuelta |
| defensa | `trail` | El defensor bloqueado por la espalda queda a estos metros del que corta |
| defensa | `hip`, `tag_gap` | Sitio del defensor superado cuando ya hay ayuda; distancia de quien toca al pívot que continúa |
| `checks` | `moves` | Los que no llevan el balón se mueven: `{"moves": ["O1", "O3"], "from": "drive.start", "to": "kick.catch", "min": 1.0}` |

Ejemplos: `jugada.json` (bloqueo directo; segunda opción `te-persigue`), `jugada-2.json` (entrar y sacar a la esquina; cámara táctica, otra equipación, otra pista) y `jugada-blitz-a.json` y `jugada-blitz-b.json`
(dos al balón y pase corto al que continúa, a un lado y al otro).

En ordenadores compartidos, `GEV2_CPU="<orden>"` pone los cálculos largos en la cola de esa orden. Las imágenes esperan siempre a `tools/gev2/lock.sh`.
Que no haya fallos no es una aprobación: hay que mirar la película.
