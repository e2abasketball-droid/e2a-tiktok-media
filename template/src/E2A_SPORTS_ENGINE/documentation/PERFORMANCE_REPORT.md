# Informe de rendimiento (medido el 2026-12-29)

**Aquí no hay GPU.** Todo se midió en un contenedor en la nube: 4 hilos de un Xeon a 2,30 GHz, 15 GB, WebGL por CPU (SwiftShader). **No se ha
medido nada en la RTX 4070 Laptop ni la VRAM**; estos segundos no sirven para predecir los de ese PC.

## Comparación limpia
Máquina libre, un trabajo a la vez, 1920x1080, los mismos 45 fotogramas de la película educativa (130-144, 750-764, 1300-1314), una pasada por fila.
«s/fotograma» no incluye el arranque. Memoria: máximo de navegador y Node juntos (PSS, muestreo cada 2 s aprox.).

| Motor y calidad | Procesos | Arranque s | s/fotograma | Total s | RAM MB |
|---|---|---|---|---|---|
| Anterior (V2, PRODUCTION) | 1 | 24,0 | 2,69 | 144 | 1716 |
| PREVIEW | 1 | 23,8 | 1,20 | 78 | 1531 |
| STANDARD | 1 | 29,4 | 3,23 | 172 | 1765 |
| ULTRA | 1 | 32,2 | 6,24 | 309 | 1903 |
| CINEMATIC | 1 | 55,1 | 20,75 | 970 | 2058 |
| ULTRA | 2 | 42,5 | 8,0-8,3 por proceso | 228 | 3610 |

- **El motor nuevo no es más rápido que el anterior a calidad de entrega:** ULTRA cuesta 2,3 veces más por fotograma y STANDARD 1,2 veces más.
  A cambio dibuja reflejos en cristal, fibras, fieltro y escenarios que antes no existían.
- PREVIEW cuesta menos de la mitad que el anterior. Es la calidad para probar cámaras y tiempos.
- Dos procesos ahorran un 26 % del tiempo total en estos 45 fotogramas. En una película entera el arranque pesa menos.

## Qué dibuja cada calidad (mediana / máximo, mismos 45 fotogramas)
| Calidad | Llamadas de dibujo | Triángulos | Texturas | Programas | Heap JS MB |
|---|---|---|---|---|---|
| PREVIEW | 363 / 447 | 1,62 M / 1,87 M | 86 / 87 | 87 / 111 | 239 |
| STANDARD | 540 / 689 | 2,74 M / 3,56 M | 98 / 99 | 94 / 119 | 239 |
| ULTRA | 933 / 968 | 4,56 M / 5,05 M | 99 / 100 | 95 / 120 | 254 |
| CINEMATIC | 2384 / 3263 | 12,64 M / 13,34 M | 100 / 101 | 95 / 120 | 269 |

Suma de todas las pasadas del fotograma: sombras, espejo y subfotogramas del desenfoque. El motor anterior no registra estos datos.

## Películas completas (ULTRA, 2 procesos)
| Película | Fotogramas | Llamadas mediana / máx. | Triángulos mediana / máx. | Errores del navegador |
|---|---|---|---|---|
| Vertical 1080x1920 | 1338 | 800 / 3101 | 3,95 M / 14,9 M | 0 |
| Horizontal 1920x1080 | 1512 | 837 / 1155 | 3,95 M / 5,30 M | 0 |
| Demo 1920x1080 | 600 | 630 / 1460 | 2,85 M / 5,49 M | 0 |

El vertical salió a 3,26 s de reloj por fotograma. Las otras dos se hicieron en varias tandas, con otros trabajos a la vez: no se da su tiempo total.

## Sin medir
VRAM (WebGL no la da), RTX 4070, Windows, temperatura y consumo, y variación entre pasadas repetidas.

## Repetirlo en el PC de referencia (desde `template/`)
1. `node scripts/e2a-engine.mjs gpu` tiene que nombrar la RTX 4070, no un rasterizador por CPU.
2. `node scripts/e2a-engine.mjs bundle`
3. `node scripts/e2a-engine.mjs render pelicula.json salida --quality ULTRA --frames 130-144,750-764,1300-1314`: el tiempo sale por pantalla y
   `salida/stats.jsonl` guarda ms, llamadas, triángulos y memoria de cada fotograma.
4. VRAM: `nvidia-smi --query-gpu=memory.used --format=csv -l 1` durante el render.
