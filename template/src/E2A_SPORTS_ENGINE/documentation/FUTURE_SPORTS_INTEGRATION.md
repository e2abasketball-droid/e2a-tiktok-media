# Añadir un deporte

`sports/<deporte>/index.ts` cumple `SportModule` (`core/scene/SportModule.ts`). Baloncesto, tenis y fútbol ya tienen medidas de campo y bola, y su lista `todo`. Una película con un deporte sin construir se detiene con un mensaje claro.

1. **Campo** a escala real y sus líneas (`TurfField` o suelo).
2. **Colisiones**: superficies con `sweep`.
3. **Material**: aro, raqueta, portería.
4. **Golpes** o tiros, con sus pruebas.
5. **Cuerpos y animación**: jugada precalculada con el formato `*.anim.json`.
6. **Mundo**: `World.ts` es hoy el mundo de pádel. Al construir el segundo deporte, separar lo común (entorno, luz, cámara, post) de lo propio (pista, palas, contactos).
7. Cambiar `status` a `complete`.

Ya sirven tal cual: materiales, luces, cámaras, física, gráficos, marca, calidad y render. Los entornos están dimensionados para una pista de 20×10 m.
Baloncesto sigue en su línea de producción (gev2) hasta que el propietario apruebe el cambio.
