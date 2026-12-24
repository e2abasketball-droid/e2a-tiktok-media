# E2AL-003 The Spain Pick and Roll — rehecho con el Graphics Engine nuevo (V2.1 → V3)

Encargo (propietario, 23 dic 2026 23:38Z): rehacer los Learn 1–30 con los gráficos nuevos. Hilo «Rehacer Learn 003: Spain pick and roll».
Lectura: misma lección, misma toma de voz, mismas jugadas y correcciones del V4; imagen nueva. **No se regenera la voz. No se publica.**

## Estado (actualizar en cada paso)
- [x] Base: V4 (máster sha256 `5a636ab4…`, 10452 fotogramas, 30 fps, 348,4 s), verificado desde LFS del repo `e2a-learn-masters`.
- [x] Episodio V4 copiado a esta rama (`e2al003.props.json` = V4, blob `b85b71f3`; la rama del motor traía uno anterior, `3d09762b`: **no usarlo**).
- [x] Audio: el del V4 (AAC mono 48 kHz) se reutiliza por copia de flujo en el mux final; para el puente, `mix.final.wav` decodificado de ese AAC (no se versiona, `public/e2al003/*.wav` está en .gitignore).
- [ ] Puente Learn → motor nuevo: lo construye el hilo de Learn 001 (`tools/gev2/learn/bridge.py <props.json> --mix <mix.wav> --out <dir>`, rama `claude/project-thread-76rupw`). Esperando commit.
- [ ] Render de prueba (planos clave) + QC.
- [ ] Render completo (V3 del motor si está congelada y es mejor; si no, V2.1).
- [ ] Mux con el audio del V4, QC final, PR en `e2a-learn-masters` (rama `claude/project-thread-qmmkr5`).

## Cómo rehacer el material de entrada en una máquina nueva
```bash
git lfs pull --include="e2al-003/*"          # en e2a-learn-masters
M=e2al-003/E2AL-003_The-Spain-Pick-and-Roll_16x9_1080p_master_V4.mp4
ffmpeg -i $M -vn -c:a copy v4_audio.m4a                         # para el mux final (audio idéntico al V4)
ffmpeg -i $M -vn -c:a pcm_s24le -ar 48000 mix.final.wav         # para el puente / Remotion
```

## Qué hay que vigilar en la imagen nueva (correcciones del propietario que no pueden volver)
- V4-01: el que bota lejos del aro y despacio mantiene el pecho al aro (0:06, 0:20).
- V4-02/04: O5 lo dibuja su propio cuerpo, sincronizado con el balón; frena dentro del círculo STOPS EARLY (0:48, 4:21).
- Bandejas terminadas delante del aro (r1, c5-drop, c5-switch/g2, c5-slip).
- V4-03: en DEEP DROP el único círculo blanco es el de X5 (2:50).
- V3: regla de 3 segundos (O2 espera fuera de la zona en c5-drop), pases sin parábola rara (pass_cap), rótulos que no tapan balón ni al que bota.
- Reglas permanentes: esquinas ocupadas y ajustes sin balón (spacing 20 dic), ayudas que avanzan hacia el balón (21 dic), una pantalla un foco (nada de pantalla partida), sin sonido de bote, −14 LUFS ±1 / pico ≤ −1 dBTP, outro estándar de Learn 001 si el cierre falla.
- Pendiente heredado: algunos rótulos superiores («SLIPS», «SEALS») caen sobre el tablero.

## Capítulos, planos y tiempos (del props V4)
| Cap. | Título | Desde |
|---|---|---|
| 1 | UNDERSTANDING THE SPAIN PICK AND ROLL | 0:13.92 |
| 2 | POSITIONING & SPACING | 0:51.26 |
| 3 | TIMING & EXECUTION | 1:22.24 |
| 4 | THE THREE MAIN READS | 2:04.14 |
| 5 | ATTACKING DIFFERENT COVERAGES | 2:43.76 |
| 6 | THE OTHER TWO PLAYERS | 3:31.36 |
| 7 | COMMON MISTAKES | 3:51.84 |
| 8 | COMPLETE GAME SITUATIONS | 4:46.04 |

| Plano | Desde | Jugada | Cámaras |
|---|---|---|---|
| 00-intro | 0:00.00 | e2al3-r1 | 2 |
| 01-normal | 0:13.92 | e2al3-r1 | 2 |
| 01-roles | 0:31.35 | e2al3-r1 | 2 |
| 01-live | 0:45.29 | e2al3-r1 | 2 |
| 02-top | 0:51.26 | e2al3-r1 | 2 |
| 02-spots | 1:03.81 | e2al3-r1 | 2 |
| 02-bad | 1:11.39 | e2al3-c2-bad | 2 |
| 03-steps | 1:22.24 | e2al3-r1 | 3 |
| 03-pop | 1:42.05 | e2al3-r1 | 2 |
| 03-rule | 1:45.90 | e2al3-r1 | 2 |
| 03-early | 1:50.73 | e2al3-c3-early | 2 |
| 03-late | 1:58.33 | e2al3-c3-late | 2 |
| 04-start | 2:04.14 | e2al3-r1 | 2 |
| 04-r1 | 2:10.51 | e2al3-r1 | 2 |
| 04-r2 | 2:20.73 | e2al3-r2 | 2 |
| 04-r3 | 2:28.23 | e2al3-r3 | 2 |
| 04-recap | 2:38.61 | e2al3-r1 | 2 |
| 05-drop | 2:43.76 | e2al3-c5-drop | 2 |
| 05-switch | 3:01.31 | e2al3-c5-switch | 3 |
| 05-slip | 3:14.01 | e2al3-c5-slip | 2 |
| 05-hedge | 3:19.97 | e2al3-c5-hedge | 2 |
| 06-wide | 3:31.36 | e2al3-c6-help | 2 |
| 06-help | 3:40.71 | e2al3-c6-help | 2 |
| 06-five | 3:48.49 | e2al3-g1 | 2 |
| 07-start | 3:51.84 | e2al3-m-angle | 2 |
| 07-m1 | 3:55.33 | e2al3-m-angle | 2 |
| 07-c1 | 3:58.88 | e2al3-r1 | 2 |
| 07-m2 | 4:02.19 | e2al3-c2-bad | 2 |
| 07-c2 | 4:05.10 | e2al3-r1 | 2 |
| 07-m3 | 4:07.24 | e2al3-c3-late | 2 |
| 07-c3 | 4:10.12 | e2al3-r1 | 2 |
| 07-m4 | 4:13.55 | e2al3-m-norelocate | 2 |
| 07-c4 | 4:17.58 | e2al3-r2 | 2 |
| 07-m5 | 4:20.24 | e2al3-m-rollstop | 2 |
| 07-c5 | 4:23.44 | e2al3-r1 | 2 |
| 07-m6 | 4:26.02 | e2al3-m-predetermine | 2 |
| 07-c6 | 4:30.34 | e2al3-r2 | 2 |
| 07-m7 | 4:33.09 | e2al3-m-moving | 2 |
| 07-c7 | 4:37.24 | e2al3-r1 | 2 |
| 07-m8 | 4:40.27 | e2al3-m-static | 2 |
| 07-c8 | 4:43.18 | e2al3-c6-help | 2 |
| 08-g1-live | 4:46.04 | e2al3-g1 | 2 |
| 08-g1-replay | 4:56.93 | e2al3-g1 | 2 |
| 08-g2-live | 5:04.99 | e2al3-g2 | 2 |
| 08-g2-replay | 5:11.19 | e2al3-g2 | 2 |
| 08-g3-live | 5:19.09 | e2al3-g3 | 2 |
| 08-g3-replay | 5:25.59 | e2al3-g3 | 2 |
| 09-summary | 5:33.96 | e2al3-r1 | 2 |
| 10-end | 5:41.67 | e2al3-r1 | 2 |

Uso de jugadas: e2al3-r1 ×19, e2al3-r2 ×3, e2al3-c6-help ×3, e2al3-g1 ×3, e2al3-c2-bad ×2, e2al3-c3-late ×2, e2al3-m-angle ×2, e2al3-g2 ×2, e2al3-g3 ×2, e2al3-c3-early ×1, e2al3-r3 ×1, e2al3-c5-drop ×1, e2al3-c5-switch ×1, e2al3-c5-slip ×1, e2al3-c5-hedge ×1, e2al3-m-norelocate ×1, e2al3-m-rollstop ×1, e2al3-m-predetermine ×1, e2al3-m-moving ×1, e2al3-m-static ×1

Overlays learn[]: 106 (intro 1, point 4, chapter 8, caption 47, badge 17, verdict 16, summary 1, outro 1, tag 8, legend 1, bug 1, progress 1)

## Prueba de cuerpos en el motor nuevo (23 dic ~00:10Z, rama del motor 15b62b8c = V2.1+)
`OMP_NUM_THREADS=1 python3 tools/gev2/bodies.py <e2al3-*> --out /tmp/e3anim --jobs 4` (hace falta `pip install scipy`). Las jugadas Learn entran tal cual: 20/20 cocinadas en 4,5 min.
- Limpias (0 errores de balón, 0 cuerpos solapados): c2-bad, c3-late, c5-drop, c6-help, m-angle, m-moving, r1, r3.
- Solapes leves: c3-early 2, c5-hedge 2, c5-switch 2 fotogramas. Solapes a revisar: g1 20, r2 16, g2 6, g3 6 (contacto del bloqueo de O2 sobre X5 / cierre de X5).
- Errores de balón (1 cada una): c5-slip PENETRATION 4,3 cm en el aro a 3,13 s; g3 SNAP pase de O1 a 4,65 s; TRAVEL (pie de pivote que vuelve a apoyar 0,27–0,34 m más lejos) de O1 en m-norelocate 3,4 s, m-rollstop 3,4 s, m-static 3,2 s y de X2 en m-predetermine 3,23 s.

## Final engine (24 Dec ~01:30 UTC)
- Branch = ea4muq + V4 episode + frozen V3 (3c45fd8) + final Learn bridge cadee60c (learnPins, pivot lock, kits whiteGold/navy). bridge.py is the shared one (own vfx-label pins dropped so the 30 lessons look alike).
- Bake (V3 + pivot lock), 20 plays: final ball errors 0 except m-norelocate, m-rollstop, m-static = 1 TRAVEL each, all after the play time the edit shows (remap ends 3.2-3.6 s, relanding 3.78-4.55 s). m-predetermine now clean. Overlapping bodies: 16 plays 0, max 3 frames.
- Spot frames 180/600/1440/5100/7830 compared with V4: same moments, captions and chapters; corners filled. Court has no dashed half of the free-throw circle (current FIBA court; engine look, not changed).
- Full render: `python3 tools/gev2/learn/bridge.py template/learn/episodes/E2AL-003/e2al003.props.json --out /tmp/e003f --mix <V4 audio as wav> --frames 10452 --jobs 4` then `bash /tmp/e003f/run.sh` (resumes). Final mux: video + V4 AAC by stream copy.

## Delivered (24 Dec ~05:35 UTC)
- V5 master: 10,452 frames, 348.4 s, V4 AAC stream copy, −14.8 LUFS / TP −1.5, 0 damaged frames, 0 black. sha256 6454cb56…4b21 (verified from GitHub LFS after the push).
- e2a-learn-masters PR #1 (claude/project-thread-qmmkr5 -> claude/project-thread-gjv0re). V4 kept; remove V4 when the owner approves V5. Not published.
