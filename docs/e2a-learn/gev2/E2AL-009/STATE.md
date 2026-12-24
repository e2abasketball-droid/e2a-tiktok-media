# E2AL-009 · remake con Graphics Engine V3 — estado (24 dic 2026)

## Base (verificado)
- Última versión = V7 (vídeo V6 rama media 3kyk5w 38a7a636 + arreglo de audio 0:10.40). Máster sha256 116d1e30… (= repo masters `e2al-009/` = carpeta del proyecto V7/).
- Props: `template/learn/episodes/E2AL-009/e2al009.props.json` de 3kyk5w (65 planos, 26 jugadas, 132 elementos Learn, 11 capítulos). Mapa: `MAPA.md`.
- Audio: pista del máster V7 sin tocar (`ffmpeg -i V7.mp4 -vn -c:a pcm_s16le mix_V7.wav`). Voz NO regenerada.

## Motor
- Rama `claude/e2al009-gev3` = V3 congelado (b1vo7c e1632b5a) + puente Learn (76rupw dd456010) + arreglos de este hilo (rama `claude/e2al009-gev2-bridge-pins`):
  - pins Learn (ov3 y shot.screen) → etiquetas vfx 'stand' (px 24, `minPx` opt-in);
  - `signatures()` con digest por parte (antes: node sin memoria con 14,598 fr);
  - `shot.again` en planos Learn (lint replay daba FAIL).
- Conflicto resuelto en motion/compile.py (V3 STRIDE + arreglo 013 trapsoft, ambos conservados).
- Prueba 04-stunt V2.1 vs V3: mismo encuadre, V3 2.33 s/fr vs 2.82; V3 elegido por sus pies/saltos medidos (V3_STATE.md).

## Comandos
```
python3 tools/gev2/learn/bridge.py <props> --out /home/user/e009v3 --mix mix_V7.wav --jobs 4
/home/user/e009v3/run.sh            # reanudable; --step 90 = hoja
```

## Estado
- 24 dic ~01:10 UTC: render completo V3 en marcha (≈9 h). Al terminar: QC loudness/TP, hoja, comparación V7, PR en e2a-learn-masters (rama propia, V7 intacto).

## 24 dic ~01:25 UTC — reinicio sobre el puente final
- El primer render (rama e2al009-gev3) tenía el ataque azul: parado. Nueva base = rama media `claude/project-thread-76rupw` 900e1c7c (⊃ cadee60c: V3 congelado + learnPins + kits whiteGold,navy por defecto + arreglos de memoria/again). Rama de este hilo: `claude/e2al009-gev3-final`.
- Render: `/home/user/e009f/run.sh` (reanudable). Fotograma 3150 comprobado: ataque blanco/oro, defensa azul marino.
