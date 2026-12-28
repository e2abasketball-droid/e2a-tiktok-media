# E2A Learn — reglas de calidad del balón, la táctica y la edición

> Anexo del motor de **[MASTER_PROMPT.md](MASTER_PROMPT.md) v2.0** (28 dic 2026). Sigue vigente; donde no coincida manda el
> MASTER PROMPT. Cambio v2: la **regla 4 (mano protectora)** queda subordinada a la regla E2A de mano de bote
> (`tools/hand_rule.py`: penetración a la izquierda = mano izquierda, a la derecha = derecha; protección cuando no
> penetra de lado). Todas las auditorías de abajo siguen y además corren dentro de `tools/learn_rules/gate.py`.

Origen: revisión del propietario de E2AL-003 *Spain Pick and Roll* (9 dic 2026), sumada a las de E2AL-001 y E2AL-002.
Cada regla tiene un **detector** (auditoría que encuentra el error y no edita nada) y una **prevención** (la opción
opt-in que lo evita al generar la jugada). Ninguna cambia los valores por defecto del motor: los vídeos ya terminados
se renderizan exactamente igual.

## Errores encontrados en V1 y su causa

| Minuto V1 | Error visto | Causa real | Arreglo |
|---|---|---|---|
| 0:44, 0:48, 2:18 | el balón se escapa de las manos al recibir; avanza sin botar | el bote empezaba **en el mismo fotograma de la recepción**: el balón tocaba el suelo 0,25 s después del contacto, detrás del cuerpo que todavía giraba. Además `layup()` frenaba a un receptor que venía corriendo (límite de aceleración desde parado) y le metía un "bote" de 1 s sobre 1,2 m | `secure_catches` + aproximación en carrera |
| 2:26 | recibe de espaldas al aro y tira girando | el tirador del pop llegaba a su sitio **después** del pase, corriendo hacia fuera (de espaldas al aro: −150°) | llega asentado antes del pase; acción `shotready` (cara al aro); a la suelta queda a 8° |
| 2:54 | el pase atraviesa a un compañero; la zona está saturada | pase picado a través del bloqueador; el bloqueador, su defensor y el rodador a menos de 1,6 m | rediseño: X5 atrapado por encima del bloqueo, pase **bombeado** a la espalda del bloqueador, rodador por la mitad izquierda (≥ 1,4 m del bloqueo) |
| 3:12 | recepción y bandeja sin control | bote en la recepción (como 0:44) y el plano se cortaba en la suelta | recepción asegurada; el plano llega hasta la canasta |
| 3:17 | pase al *slip* | pase picado largo | **bombeado** con carga por encima de la cabeza (recoge el bote antes de lanzar) |
| 3:26, cap. 8 | *short roll* demasiado cerca de la ayuda | recepción en x = −0,15 m, a 1,2–1,4 m de X2 | *short roll* en la mitad derecha (x ≈ +0,75 m); la ayuda a ≥ 2 m; el bloqueo de O2 fuera de la trayectoria del bombeado |
| cap. 7 | errores poco identificables sin audio | solo un badge pequeño "MISTAKE" | sello `verdict` grande: **MISTAKE #1–#8** (rojo, ✕) y **CORRECT EXECUTION** (dorado, ✓) |
| varios | mano de bote del lado del defensor | sin regla de mano | mano protectora + **cruce** cuando el defensor cambia de lado (bloqueo directo) |

## Reglas (detector → prevención)

1. **Nadie bota en el fotograma de la recepción.** `ballhandling_audit.py` regla **CATCH** →
   `playkit.secure_catches()` (opt-in `play.secure_catch = SECURE_CATCH`): 0,3 s con el balón en las dos manos
   (bolsillo del pecho) y luego el bote, que el motor saca desde el bolsillo por delante del tronco.
2. **Recepción en carrera → bandeja:** gather + 2 pasos; recepción → despegue ≤ 2,4 m sin bote (regla **LAYUP**).
   Con `secure_catch`, `layup()` mantiene la velocidad del receptor (curva de Bézier con la tangente de la carrera:
   sin frenazo ni pico de aceleración) y solo bota si de verdad hace falta.
3. **Recepción en movimiento → bote:** el balón sale antes del segundo paso (≤ 0,9 m, FIBA 25.2.1) (regla **TRAVEL**).
4. **Mano protectora** (regla **HAND**, ahora con cruces): `playkit.auto_cross()` empieza el bote con la mano contraria
   al defensor y cruza cuando el defensor cambia de lado; `dribble_to(t, hand=±1)` la fija a mano y `hand='engine'`
   deja el bote clásico (cuando el cuerpo gira mucho, el bote "con mano" sigue al giro y latiguea).
5. **Tirador listo:** recibe un *catch-and-shoot* mirando al aro. `mankit` (`p.shot_ready = True`) añade la acción
   `shotready` (cara al aro) de 0,3 s antes de la recepción a la suelta; el motor 2D tiene la misma opción
   (`play.shotReady`). El tirador debe **llegar parado** a su sitio antes del pase.
6. **Ningún pase atraviesa un cuerpo.** `ball_contact_audit.mts` (de E2AL-002): CONTACT / INTERCEPT = error;
   NEAR por encima de 2,4 m = bombeado legítimo. Si el pase cruza a un jugador: bombeado (`style='overhead'`,
   `arc` 3,0–3,4, con recogida antes de lanzar) o mover al jugador, nunca "picado a través".
7. **Spacing ofensivo.** `learn/tools/spacing_audit.py` (nuevo): **CLOSE** (dos atacantes < 2 m durante ≥ 0,3 s fuera
   de un bloqueo), **PAINT** (≥ 3 atacantes en la zona ≥ 0,4 s), **CROWD** (en la recepción, un segundo defensor
   —no el suyo, contando los cambios— a < 1,6 m). En V1 marcaba exactamente drop, hedge y g3; en V2, 0 en las
   jugadas correctas (solo en los errores que se enseñan a propósito).
8. **Errores enseñados sin errores de animación.** Un "pase forzado" es una **intercepción** (el defensor recibe),
   no un balón que atraviesa al defensor.
9. **Common Mistakes:** `verdict` `MISTAKE #N` al empezar cada error y `CORRECT EXECUTION` al empezar la solución,
   sin pausas añadidas; se entiende sin audio.
10. **Cada plano de finalización llega hasta la canasta** (el balón entra antes del corte).
11. **Reglas compartidas `playkit.ball_rules()` (revisión 004–012, 9 dic).** Todas las jugadas Learn pasan por ellas
    al escribirse (en orden): `secure_catches` (bote mínimo 0,55 s), `no_catch_carry` (recepción o **rebote** en
    carrera y después balón en las manos: ≤ 1,2 m antes de pase/tiro/final, ≤ 1,9 m antes del primer bote; si no,
    recepción segura + bote), `auto_hands` + `auto_cross` (incluye la ayuda que llega en los últimos botes),
    `merge_dribbles` (un solo bote vivo, sin coger y volver a botar = dobles), `pullup_gather` (el bote acaba ≥ 0,5 s
    antes del tiro o la bandeja), `no_carry` (después de botar, ≤ 1,9 m con el balón en las manos) y `clear_lanes`
    (defensor del pasador o en un pase corto: paso lateral suave fuera de la línea, comprobado contra choques,
    aceleraciones y trampas; si no cabe, o hay alguien en mitad del vuelo: **pase bombeado**).
12. **El reboteador llega antes que el balón.** Atraparlo a mitad de carrera = pasos (E2AL-012). Fija la recepción
    del rebote en la llegada (`catch = max(rim + x, llegada − 0,1)`) o acorta el desplazamiento.
13. **Pasa y después corre.** El corte después del pase empieza en la suelta, no antes (E2AL-006 p1).
14. **Salir de una trampa:** pivota (≤ 0,45 m) para abrir el ángulo antes del pase atrás; nunca un picado entre las
    piernas del trampeador. El defensor que "se compromete" en un 2c1 sube al balón y deja libre la línea al cortador.
15. **Auditoría de sujeción en el render v33:** `npx tsx learn/tools/ballgrip_audit.mts <jugadas>` (LOOSE, SNAP > 7 m/s,
    SIDE, STUCK). SNAP ≤ 8 m/s en un tiro precipitado se acepta tras revisar el primer plano.
16. **Errores comunes:** `verdict` `MISTAKE #N` + `THE RIGHT WAY` en 004–012 (sin cambiar guion, tiempos ni cortes).
17. **Finta de tiro (E2AL-020).** Acción `{type: 'fake', face: 'rim', from, to}` + `play.shotFake = true` (opt-in del
    motor v33, `library33.ts`): los brazos suben a `set` (balón a la frente) y vuelven a `triple`. Sin el flag no
    cambia nada. Las acciones extra con la misma prioridad se resuelven por orden: el `face_rim` previo debe acabar
    en el inicio de la finta. El defensor "pica" (salto/contest) después del inicio de la finta, nunca antes.
18. **Ayuda que llega tarde en la penetración por el centro:** `auto_cross(min_run=0.3)` para cambiar la mano del
    bote lejos del ayudante; el bote de una penetración que acaba en tiro dura ≥ 1,6 s (SHORT).

## Bloqueos escalonados (E2AL-030, kit `learn/lib/stagger.py`)

- **El defensor se calcula, no se dibuja.** `STPlay.chase()` sigue al cortador con dirección tangente alrededor de
  cada bloqueador, choca en el contacto (`bump`), frena y nunca baja de 0,66 m con un rival ni de 0,84 m con un
  compañero. Los bloqueos se registran con `commit_screens()` (contacto o fallo según la distancia real).
- **Curls = arcos.** Un curl a ~5 m/s necesita radio ≥ 1,3 m para quedar ≤ 22 m/s² en `test-play`; las esquinas de la
  ruta dan picos aunque el suavizado las esconda en `validate_man`.
- **Bandeja intacta.** `write()` suaviza todas las pistas pero devuelve al tirador de la bandeja su pista exacta desde
  0,55 s antes del despegue (los apoyos no se mueven).
- **Defensor bloqueado.** `validate_man` exime de «defensa activa» durante 1,8 s (y < 6 m) al defensor que acaba de
  recibir un bloqueo con contacto.
- **Etiquetas de dos bloqueadores alineados:** la segunda bajo los pies (`'z': 0, 'dy': 78`), nunca dos encima.
- Resultado E2AL-030: man 198/198, manejo 0, contacto 0, agarre 0, motor 237/238 (el fallo es el bloqueo en
  movimiento que enseña el error #3).
19. **Bloqueos indirectos (E2AL-022): `learn/lib/screenkit.py`.** Defensores con cuerpo físico alrededor de un
    bloqueo legal (`route`: repulsión blanda + suelo duro 0,69 m rival / 0,84 m compañero, zona lenta en el bloqueo,
    frenada hacia su hombre); `set_screen` deja al bloqueador quieto y mide el contacto (`finish`). Los cortes del
    tirador (`cut`) se re-temporizan por la curvatura del camino (v ≤ √(8·r), |dv/dt| ≤ 7, perfil suavizado): un curl
    alrededor del bloqueo se corre más lento que una salida recta y el spline del render no se pasa (test-play antes
    47–68 m/s², después ≤ 22). Primera ruta de cada defensor: empieza EN su objetivo (sin tirón al inicio del clip).
20. **Pases limpios del defensor del balón:** el defensor del pasador se coloca a 1,2 m, sombreado hacia el lado
    contrario al pase del clip (`x1_spot` en E2AL-022/plays.py); carril ≥ 0,6 m en test-play.

## Cómo comprobar una jugada nueva

```bash
python3 learn/tools/ballhandling_audit.py tactical/plays/<ep>-*.json   # CATCH TRAVEL HAND SHORT LAYUP POCKET
npx tsx learn/tools/ball_contact_audit.mts tactical/plays/<ep>-*.json   # balón contra los 10 jugadores
python3 learn/tools/spacing_audit.py tactical/plays/<ep>-*.json         # CLOSE PAINT CROWD
npx tsx learn/tools/ballgrip_audit.mts tactical/plays/<ep>-*.json      # balón en las manos del render v33
python3 learn/lib/validate_man.py tactical/plays/<ep>-*.json            # (hombre a hombre) bloqueos, defensa activa
npx tsx scripts/test-play.mts tactical/plays/<ep>-*.json                # motor: velocidades, carriles, tiros abiertos
npx tsx learn/tools/closeup.mts <props> <out> <shot> <player> vt0 vt1   # fotos en primer plano para revisar a ojo
```

Resultado E2AL-003 V2: ball-handling 0/20, contacto 0 CONTACT/INTERCEPT, man 259/259, motor 283/285 (los dos
fallos son los errores enseñados: bloqueo en movimiento y pase interceptado).

### Integración de las reglas compartidas (2026-12-09, commit de 004-012 2ea2269)
- E2AL-003 usa `ball_rules` (secure catch 0,3 s + bote mínimo 0,55 s + pull-up gather 0,5 s + crossovers en v33).
- Con el bote mínimo de 0,55 s los botes cortos del short roll (hedge / g3) pasaban a balón retenido = TRAVEL:
  el bote se alargó a 3,55 s y el tiro / pase se retrasó (hedge tiro 4,05; g3 pase T+3,75), con X5 y X4 retrasados para
  que el tirador siga abierto (test-play ≥ 1,8 m).
- `ballgrip_audit` marca SNAP 7,8 m/s (umbral 7) en el hedge a 3,59 s: es la recogida del bote (balón sube del suelo al
  pecho), revisada en close-up fotograma a fotograma (closeup.mts 209,25–209,85 s): movimiento continuo, aceptado.
