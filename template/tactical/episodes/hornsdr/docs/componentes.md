# Componentes nuevos reutilizables (HORNS: las lecturas defensivas, 2026-12-01)

Todos son **opt-in**: ningún vídeo anterior cambia y no se tocó ningún valor por defecto del motor.

| Componente | Archivo | Cómo se usa |
|---|---|---|
| **E2A DECISION LENS** | `template/src/t3d/decision3d.tsx` (ov3 `decisionLens`) | `{type:'decisionLens', player:'X2', threats:['O5','O2'], keys:[[shotSec, emph, commit]]}`. Retícula roja sobre el defensor que decide; dos hilos de suelo desde su posición REAL a sus dos responsabilidades. Neutros (blancos) mientras no decide; `emph` = la que señala el narrador (flujo dorado); `commit` = la que eligió de verdad (rojo con chevrons) y la otra pasa a dorado (lo que deja libre). Las `keys` las escribe el generador a partir de las ventanas de verdad del validador. |
| **BRANCH FORK** | `template/src/t3d/decision3d.tsx` (ov3 `branchFork`) | `{type:'branchFork', at:[x,y], options:[{id,to,label}], active}`. El punto de decisión en el suelo con una flecha por respuesta posible; `active` ilumina la rama que se reproduce. |
| **BRANCH REPLAY** | patrón del generador `_gen-hornsdr.py` + `reads` (pestañas) + `stamp` con `badge` | Las dos lecturas arrancan del MISMO fotograma de decisión (owner 2.75 s): rebobinado → `READ 01 · ROLL` / `READ 02 · CORNER`. Las dos jugadas comparten el tramo común (el validador lo comprueba: divergencia 3.058 s). |
| **Rutas 3D mejoradas** | `route` existente con `trail:true` + `fout` | Ataque en dorado revelado progresivamente con el jugador y desvanecido al terminar; defensa con flechas rojas cortas; pases con `passLane` dorado fino; espacio con `openSpace`. |
| **E2A TACTICAL SNAPSHOT** | `template/src/t3d/snapshot2d.tsx` (screen item `snapshot`) | Diagrama de 1,5–2,5 s dorado sobre azul semitransparente (no es una pizarra con marco). Coordenadas owner de media pista (las del archivo canónico): `dots`, `paths` (`cut`/`pass`/`def`/`screen`), `zones`, cada elemento con su `at`. |
| **Título en rojo** | `template/src/t3d/screen3d.tsx` (`KineticTitle red?: number[]`) | Líneas en rojo E2A para el reto defensivo ("STOP HORNS?"). |
| **Música por estados** | `tools/audio/darkshuffle_states.py` (estados `L` y `A2`) | `L` = groove ligero bajo la explicación; `A2` = segunda lectura con armonía nueva (Bb–C–Eb–D). Planes antiguos sin cambios. |

Validador de dos ramas: `tools/hornsdr_validate.py` (física, líneas de pase, alineación HORNS, bloqueo, decisión, auditoría de causas, contrato branch-replay, ventanas de verdad por rama).
