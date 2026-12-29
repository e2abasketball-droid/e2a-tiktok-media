# Control de calidad

Compilar no es terminar. Orden para cada película:

1. **Datos:** `E2A_FILMS=<carpeta> node src/E2A_SPORTS_ENGINE/tests/run.mjs film` (tiempos, cámaras, familias de gráficos a la vez).
2. **Física:** `... run.mjs physics`.
3. **Animación (pádel):** `tools/padel/qc002.py`: pies fijos, agarre, codos y rodillas, pala fuera del cuerpo, contactos, red y cristal.
4. **Encuadre y texto:** `tools/e2a_engine/qc.py view|text` (usa la cámara del motor; los de `tools/padel` no conocen `keep` ni la curva nueva).
5. **Vista previa:** 2 fotogramas por plano (`tools/e2a_engine/stills.py`), mirar todos.
6. **Máster:** `tools/e2a_engine/qc.py frames` (bola visible donde dice la jugada, logo, luz, fotogramas negros o cortados) y `finish.py` (formato, saltos, congelados, volumen).
7. **Ojos:** cada contacto, cada bote, cada corte y cada transición a tamaño real; social, además, a tamaño de móvil.
8. **Oído:** escuchar el máster entero.
9. **Antes / después:** el mismo fotograma y el mismo encuadre.

Fallos ya vistos: césped de primer plano más oscuro que el resto; flechas de hueco hacia atrás; logo blanco sobre placa blanca; pista cortada en vista cenital 16:9; tres ideas a la vez en móvil.
