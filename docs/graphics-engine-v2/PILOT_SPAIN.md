# Reel piloto: Spain pick and roll con Signature V2

**Propuesta del 23 de diciembre de 2026. No está aprobada ni empezada.** Sirve para contestar una sola pregunta: ¿el motor nuevo funciona en un reel de verdad, con voz, subtítulos y sonido?
Se entrega sin publicar, al lado del reel de Spain del 15 de noviembre.

## Guion (inglés, una sola toma de Nathaniel)
> Two screens. One lob. First screen: on the ball. Second screen: on the big man's back. Now he's stuck, and your roller is all alone. Throw it up! He never sees it coming. Screen the big, too.

Son 37 palabras, unos 14 s de voz. Las etiquetas de interpretación se ponen al generar, según `produccion/E2A_NARRATION_STANDARD.md`.

| Segundo | Imagen (ya existe en Signature V2 V002) | Voz |
|---|---|---|
| 0 a 2 | el base empieza la jugada, con la sala detrás | Two screens. One lob. |
| 2 a 4 | primer bloqueo, desde arriba | First screen: on the ball. |
| 4 a 6 | segundo bloqueo, de cerca | Second screen: on the big man's back. |
| 6 a 9,3 | la lectura: el pívot rival se queda enganchado | Now he's stuck, and your roller is all alone. |
| 9,3 a 13,5 | lob y mate | Throw it up! (después, música: menos de 2,9 s sin voz) |
| 13,5 a 16 | el segundo bloqueo otra vez, desde el otro lado | He never sees it coming. |
| 16 a 18 | cierre con el logo | Screen the big, too. |

**Versión de prueba para Instagram**, muy distinta: empieza por el mate, con la frase "Everybody guards the ball screen. Nobody guards this one." al principio de la misma toma, otra música, subtítulos arriba y otro orden de planos.

## Qué hay que decidir antes
1. Color del ataque. Recomiendo blanco: la jugada acaba en la zona azul (`GUIA_DE_USO.md` §3, lámina 12).
2. La duda 2 del entrenador (`NEXT_ACTIONS.md`): la finalización tiene un defensor a 0,7 m y la esquina débil está más libre. ¿Se enseña así?

## Qué hay que hacer
1. Corregir lo que el jurado vio en esta jugada: D22 (X1 casi quieto tras el mate, X2 cortado por el borde), D27 (piernas rígidas al empezar, zancada de X5) y D28 (el segundo bloqueo sin balón ni jugador que continúa).
2. Voz en una toma, transcripción real para comprobarla y subtítulos blancos con sus tiempos (`cues` del montaje, `EDIT.md`).
3. Ajustar los planos a la voz: es cambiar segundos en un archivo. El exportador repite solo los fotogramas que cambian.
4. Sonido con la biblioteca de E2A (`tools/audio/e2a_sound_events.py`), -14 LUFS, control `e2a_audio_gate.py`.
5. Portada, versión de prueba y los dos controles: el de la cadena actual (`CLAUDE.md` §5) y `tools/gev2/qc/run.py`.

## Qué cuesta
- **Créditos de ElevenLabs:** unos 160 la voz y unos 150 las comprobaciones con transcripción. Es una estimación con lo que gastaron los tres últimos reels (de 8 a 10 créditos por segundo de voz, de 5 a 6 por segundo transcrito). El precio exacto se pide antes de generar y se enseña al propietario.
- **Máquina:** unos 22 minutos por exportación completa de 18 s; las repeticiones parciales, menos.
- **Dinero:** 0 €.

## Cómo se sabe si ha funcionado
- El propietario lo prefiere, o no, al reel de noviembre, viéndolos seguidos en el móvil.
- Un entrenador no encuentra errores en la jugada.
- Pasa los controles de audio, subtítulos, cuerpos, balón y cámara sin ningún FAIL.
- Queda anotado cuánto se ha tardado en total, para compararlo con un reel del motor actual.

Si no convence, el motor sigue en su rama y no cambia nada de lo que ya se publica.
