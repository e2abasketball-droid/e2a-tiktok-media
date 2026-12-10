# E2AL-002 "The 2-3 Zone Defense": V2 (revisión del propietario, 9 dic 2026)

Mismo guion, misma toma de Nathaniel (0 créditos), misma mezcla (`public/e2al002/mix.final.wav`, −14,8 LUFS) y misma
duración (6:21,4). El máster V1 se conserva intacto en `e2a-learn-masters/e2al-002/`.

## Correcciones pedidas

| Minuto V1 | Problema | Causa | Arreglo |
|---|---|---|---|
| 4:08 y 5:10 | el pase de salida tras el rebote atraviesa a un atacante | pase de pecho en línea recta a 1,7 m de altura que pasaba a 0,66 m de O3, que seguía en el rebote | pase **bombeado por encima de la cabeza** (`style='overhead'`, arco 2,9 m) del reboteador X3 al base X1, que se abre a la banda; O3 y O4 se repliegan al soltar el balón |
| 4:51 | el atacante se desplaza sin botar | en el motor v33 el balón quedaba en el bolsillo del pecho durante el bote (claves de "bolsillo" dentro del bote) | `play.dribbleGuard` (arreglo compartido con E2AL-001, commit 4ffa098): bote continuo; mano derecha (defensor a su izquierda) |
| 5:27 y 5:56 | bote con la mano equivocada | sin regla de mano | `auto_hands()` + mano explícita `hand=-1` en la penetración de O2 hacia el centro (mano izquierda, protegida del defensor) |
| cap. 7 | errores difíciles de identificar | solo un badge pequeño | sello `verdict` **MISTAKE #1–#7** (rojo, ✕) al empezar cada error y **THE RIGHT WAY** (dorado, ✓) al empezar la solución; a los 1,4 s se encoge a un badge arriba a la derecha |

## Errores adicionales encontrados en la revisión completa

- Pases arriba→ala a 0,6 m del defensor de arriba X2: X1/X2 de la línea superior a (∓1,0, 7,3).
- Cierre del error/solución del cap. 5: X1 corría por la línea del pase (0,32 m del balón): ruta por debajo y bloqueador O4 desplazado.
- Error "dos en el mismo jugador": X4 a (4,5, 5,2) (antes solapaba cuerpos con X2).
- Posesión completa: pase poste alto→esquina corta pasaba junto a X3; X3 cierra la zona en (−1,85, 2,0); esquina corta en (−3,2, 0,6).
- **Pasos (travel) tras el rebote** (X3 0,83 m, O3 2,21 m, X3 0,69 m después de atrapar): `rebound()` espera a que el reboteador llegue antes de atraparlo; X3 llega con paso lateral (`shuffle`).
- El clip correcto del error 7 y la posesión en directo terminaban a mitad de pase: ahora terminan con el rebote asegurado.

## Mejoras estructurales (reutilizables, todas opt-in)

1. `learn/tools/ball_contact_audit.mts`: balón contra los 10 jugadores en cada pase y tiro. CONTACT (< 0,45 m), INTERCEPT (rival < 0,75 m entre 0,95 y 2,1 m de altura), NEAR (aviso). `--strict` sale con error.
2. `playkit`: `dribble(..., hand=±1)` fija la mano; `auto_hands()` elige la mano contraria al defensor (de E2AL-001); `rebound()` sin pasos.
3. Motor v33: `play.dribbleGuard` (bote continuo, sin balón pegado a la mano).
4. `learn/tools/ballhandling_audit.py` (TRAVEL / HAND / SHORT / LAYUP / POCKET; E2AL-003 añade CATCH) y `learn/tools/closeup.mts` (primeros planos de un jugador o del balón para revisar a ojo).
5. `src/learn/E2ALearn.tsx`: item `verdict` (`kind: mistake|correct`, `label`, `hold`) para cualquier capítulo de errores.

Ninguna cambia los valores por defecto del motor: los vídeos ya entregados se renderizan igual. Reglas de prevención
compartidas: `learn/QUALITY_RULES.md` (rama de E2AL-003).

## Resultado QC de las jugadas V2

validate 125/125 · rules 70/70 · ballhandling 0 incidencias en 15 jugadas (también con la regla CATCH de E2AL-003) ·
contacto 0 CONTACT/INTERCEPT (9 NEAR: bombeados por encima de 2,4 m y pases que salen junto al defensor del balón).
