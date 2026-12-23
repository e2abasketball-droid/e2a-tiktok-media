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
| `--bundle CARPETA` | Usar un paquete ya hecho que lleve los cuerpos de esta jugada |
| `--export "--range 0-89"` | Opciones para el exportador. Con un trozo no se pasan los jueces de la imagen: necesitan la película entera |

Se para en el primer fallo de verdad y lo dice en una frase («El bloqueo de O5 a X1 es falta: tiene que estar quieto antes del contacto»). Guarda cada paso: si solo cambias un texto,
no vuelve a calcular los cuerpos. En la carpeta quedan `informe.md` (pasos, segundos, fallos y avisos), `jugada.txt` (medidas), `edit.json` y la película.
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
| `camera` | `profile`: `social` (cerca, planos cortos) o `tactical` (arriba, sala tranquila); `seconds`: duración sin la tarjeta final; `format`: `reel` por defecto |
| `effects` | `auto` (los elige de lo que pasa en la jugada, uno por plano), `none`, o una lista |
| `texts` | `kicker`, `hook` (una o dos líneas), `lines` (frases que salen en una señal de la jugada: `{"at": "use.end-0.2", "text": "..."}`), `closing` |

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

Ejemplos: `jugada.json` (bloqueo directo; segunda opción `te-persigue`) y `jugada-2.json` (entrar y sacar a la esquina; cámara táctica, otra equipación, otra pista).

En ordenadores compartidos, `GEV2_CPU="<orden>"` pone los cálculos largos en la cola de esa orden. Las imágenes esperan siempre a `tools/gev2/lock.sh`.
Que no haya fallos no es una aprobación: hay que mirar la película.
