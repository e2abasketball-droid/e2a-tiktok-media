# E2AL-025 V3 (Graphics Engine) — estado

Encargo 23 dic 2026 23:38Z (propietario): rehacer E2A LEARN 1-30 con los gráficos nuevos. Este hilo: E2AL-025 "The 1-2-2 Full-Court Press".
Misma lección, misma toma de voz, mismas jugadas y correcciones (V2); imagen nueva. Nada se publica.

## Fuente
- Rama base: claude/project-thread-wh260s @ 4a13fd15 (V2). Esta rama: claude/project-thread-u30fqv.
- Props de entrada al puente: `learn/episodes/E2AL-025/e2al025.props.json` (55 planos, 15 jugadas e2al25-*, 13 capítulos, 351.506 s).
- Voz: toma única Nathaniel (flow pfXX7DnOefegMTa5UKvG, generation BxMfDERr241fncYeXQyq, 314.2 s). NO regenerar.
  Descargar con creative_get_generations -> `public/e2al025/take-raw.mp3` (gitignored).

## Audio reconstruido (23 dic, 0 créditos)
- `bash learn/episodes/E2AL-025/_audio.sh` (desde template/, necesita scipy): determinista, archivos seguidos sin cambios
  (meta, voice-dynamics.json idénticos), duración 351.506 s.
- Mix del máster = mix.final.wav + filtro de `_finish.sh` -> /tmp/e2al25/mix.master.wav (−14.x LUFS, TP < −1).
  Ese wav es el `--mix` del puente.

## Motor
- Puente Learn -> gev2: hilo 001, rama claude/project-thread-76rupw; estado en /mnt/project-files/E2A_LEARN/BRIDGE_GEV2.md.
- Pista completa: gev2 solo tiene UNA canasta (y=0). La jugada vive en y 14-29 (saque desde detrás de y=28):
  la canasta lejana la añade el hilo 005 (opt-in) y el puente la absorbe. Juez judge_basketball21 marca y>14 como fuera.

## Estado 24 dic
- Render completo V3 hecho (/tmp/e025, 08:41Z); máster sha 8f3d056d…, PR e2a-learn-masters #14 (rama u30fqv -> gjv0re), sin publicar.

## Pendiente (antiguo)
1. Commit del puente -> render de prueba de 2-3 planos (00-hook, trampa, safety) y comparar con V2.
2. Render completo (V3 del motor si está congelada y es mejor) -> QC -> e2a-learn-masters rama claude/project-thread-u30fqv -> PR.
