# E2AL-002 · rehecho con Graphics Engine V2.1/V3 (estado)

Hilo: "Rehacer Learn 002: defensa zona 2-3" (23 dic 2026). Rama media: claude/project-thread-9muv3u (base motor ea4muq 15b62b8c).
Objetivo: misma lección, misma toma de voz (V6, 0 créditos), mismas jugadas/correcciones; imagen nueva con el motor gev2.

## Entradas (V6, traídas de claude/project-thread-7g3j35 bed2a0c6)
- props: template/learn/episodes/E2AL-002/e2al002.props.json (47 planos, 15 jugadas, 88 rótulos, 403.2 s)
- jugadas: template/tactical/plays/e2al2-*.json (12) + e2al-c6-{c-highpost,b-drive,f-skip} (iguales en ambas ramas)
- mix: template/public/e2al002/mix.final.m4a -> decodificar a mix.final.wav (gitignored):
  ffmpeg -i template/public/e2al002/mix.final.m4a -c:a pcm_s24le template/public/e2al002/mix.final.wav
- Puente compartido (hilo Learn 001): rama claude/project-thread-76rupw, tools/gev2/learn/bridge.py <props> --mix <wav> --out <dir>

## Pasos
- [x] Entradas V6 en la rama
- [x] Cuerpos gev2 de las 15 jugadas con PIVOT LOCK (commit 2975cfde, GEV2_PIVOT_LOCK=1): errores de balón 15 -> 1 (queda c5-bad: balón 3,5 cm en el tablero 2 fotogramas)
- [x] e2al2-full: fin del bote de O2 13,723 -> 13,803 s (archivo de jugada Y props; plays.py NO actualizado: si se regenera, repetir) = sin TRAVEL de 3 pasos en el tiro del cap. 8
- [x] Puente 001 (dd456010) integrado: rama rebasada encima. Uso: GEV2_PIVOT_LOCK=1 python3 tools/gev2/learn/bridge.py template/learn/episodes/E2AL-002/e2al002.props.json --out /tmp/e002 --mix template/public/e2al002/mix.final.wav; luego poner shot.again en los 47 planos de /tmp/e002/edit.json (lint replay) si el puente aún no lo hace; /tmp/e002/run.sh --step 30
- [x] Hoja V2.1 (/tmp/e002, step 30) revisada: OK
- [x] Rama rebasada sobre 76rupw 4f101459 (V3 congelado + pivot lock + again en el puente). Bridge V3: --out /tmp/e002v3; 15 jugadas, 1 error de balón (c5-bad tablero), 0 solapes; pins dibujados. V3 vs V2.1 mismo aspecto, mejor movimiento: se renderiza en V3.
- [ ] Render completo: bash /tmp/e002v3/run.sh (reanudable; fotogramas en /tmp/e002v3/video.mp4.frames). Si la máquina cambia: rehacer bridge con el mismo commit y relanzar.
- [ ] QC: -14 LUFS ±1, TP <= -1, subtítulos blancos, sin bote, 1 pantalla
- [ ] e2a-learn-masters: rama claude/project-thread-9muv3u, PR (no sustituir el máster actual)

## Cuerpos gev2 (15b62b8c, 23 dic 23:55Z)
Comando: cd template; OMP_NUM_THREADS=1 python3 ../tools/gev2/bodies.py <ids> --out /tmp/e2al2gev/anim --jobs 3 (pip install scipy antes).
Solapes 0 salvo e2al2-m-double (5 fr). Errores de balón finales: 15 en 9 jugadas; 14 son TRAVEL de la etapa M2 (poseedor parado que replanta el pie de pivote 0,25-0,52 m), 1 PENETRATION tablero (c5-bad 5,57 s).
```
e2al2-rot final ball errors 2
e2al2-sc final ball errors 1
e2al2-overload final ball errors 3
e2al2-c5-bad final ball errors 2
e2al2-c5-good final ball errors 1
e2al2-reb final ball errors 1
e2al2-m-nobox final ball errors 0
e2al2-m-static final ball errors 0
e2al2-m-double final ball errors 0
e2al2-m-hp-good final ball errors 0
e2al2-full final ball errors 2
e2al-c6-c-highpost final ball errors 0
e2al-c6-b-drive final ball errors 1
e2al-c6-f-skip final ball errors 0
e2al2-hp final ball errors 2
```
Defecto conocido del motor (MOTION_V2.md §6). Preguntado al hilo 001 si se corrige en motor/puente (común a los 30 Learn).
