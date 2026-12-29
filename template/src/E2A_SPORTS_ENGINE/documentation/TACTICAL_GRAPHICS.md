# Gráficos tácticos

**Continuo = ocurrió. Discontinuo = podría ocurrir.** Color primario = quien actúa; color de señal = quien defiende; blanco = neutro.

| `k` | Qué enseña |
|---|---|
| `trail`, `arc` | trayectoria real de la bola |
| `flight` | vuelo hipotético calculado por la física |
| `options` | decisión: alternativas discontinuas y la elegida al final, continua |
| `compare` | expectativa (discontinua, sin cristal) y realidad |
| `impact`, `bounce`, `hit` | punto exacto de contacto con ondas |
| `spin` | eje y sentido del efecto |
| `ghost` | dónde estaba, estará o debería estar un jugador |
| `heat` | tiempo en cada zona, calculado de sus posiciones reales |
| `ring`, `move` | jugador señalado, desplazamiento |
| `zone`, `gap`, `angle`, `doubt`, `line`, `text`, `label` | zonas, huecos, ángulos, dudas y rótulos |

## Reglas
1. Una idea cada vez. Máximo de familias a la vez: social 2, educativo 3 (`tactical.maxTogether`); lo comprueba `tests/film.test.ts`. El resumen final acumula a propósito.
2. Leen la profundidad: jugadores y red tapan lo que queda detrás. Van pegados al suelo para no cubrir pies ni bola.
3. Se entienden sin sonido: forma y tipo de línea dicen lo mismo que el color.
4. Sin porcentajes ni datos que no existan.
5. Decidir es parar: congelar la jugada con `time`, enseñar `options` y reanudar.
