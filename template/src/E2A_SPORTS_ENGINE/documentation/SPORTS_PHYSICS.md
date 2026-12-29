# Física de la bola

`core/physics/ball.ts` (común) y `sports/padel/physics.ts` (pista y golpes). Determinista: RK4 a 1/600 s, sin reloj ni azar. Todo se calcula antes de dibujar.

## Verificado con pruebas (`tests/physics.test.ts`, 23 reglas)
Son pruebas **del cálculo**, no mediciones en pista.
- Vuelo sin aire igual a la solución exacta; error del paso en un globo: 0,055 mm.
- Rebote desde 2,54 m sobre suelo duro: 1,41 m (el reglamento pide 1,35–1,45 m).
- Ningún contacto crea energía (2.400 casos). 300 tiros de hasta 216 km/h sin atravesar superficies.
- El liftado baja y sale rápido; el cortado flota y sale lento. Los 11 golpes caen en su objetivo.

## Tomado de literatura de tenis, no medido en pádel
Resistencia (Cd 0,55) y ajuste de Magnus.

## Aproximado, elegido por plausibilidad
Restitución y fricción de césped, cristal, malla y red; pérdida de efecto en el aire; velocidades y revoluciones de los 11 golpes. **No presentar estos números como datos de rendimiento real.** Si un vídeo muestra km/h o rpm, antes hay que medirlos.

## Golpes
flat, topspin, backspin, sidespin, lob, volley, bandeja, vibora, smash, chiquita, bajada. Cada uno: origen, destino, tiempo, efecto. `playShot` busca la velocidad inicial que llega al destino. Hoy son vuelos de bola; solo saque, resto, volea y error tienen animación de jugador.

## Jugada del piloto
Usa el vuelo aprobado de `tools/padel/ball.py`, **sin Magnus**. La rotación visible (`sports/padel/spin.ts`) nace de un efecto supuesto por golpe y cambia en cada bote.
