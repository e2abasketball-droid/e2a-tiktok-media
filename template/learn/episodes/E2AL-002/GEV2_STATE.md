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
- [ ] Cuerpos gev2 (tools/gev2/bodies.py) de las 15 jugadas: errores de balón 0, solapes 0
- [ ] Puente 001 integrado; borrador + hoja de fotogramas
- [ ] Render completo learn 1920x1080 (V3 del motor si está congelado y mejor)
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
