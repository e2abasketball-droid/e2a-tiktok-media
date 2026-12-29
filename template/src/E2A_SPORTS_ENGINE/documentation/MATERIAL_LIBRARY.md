# Biblioteca de materiales

Doce materiales PBR procedurales en `core/materials/library.ts`. Sin texturas externas ni licencias. Valores por defecto en `MATERIALS`; cada entorno, cliente o película cambia solo lo que necesita (`engine.materials`).

| Material | Función | Parámetros principales |
|---|---|---|
| Césped artificial | `artificialTurf`, `turfFibre` | color, dry, sand, sandAmount, wear, lines, lane, glow |
| Vidrio templado | `temperedGlass`, `glassEdge` | tint, edge, mirror, dust, edgeGlow |
| Acero pintado | `paintedSteel` | color, rough, metal, peel, wear |
| Metal galvanizado | `galvanizedMetal` | color, rough, spangle |
| Fibra de carbono | `carbonFiber` | color, tow, clearcoat, kevlar |
| Goma | `rubber` | color, rough, grain |
| Tejido deportivo | `sportsFabric` | color, thread, sheen |
| Fieltro de bola | `tennisBallFelt` | color, seam, fuzz, wear |
| Red | `netFabric` | color, cell, cord |
| Pantalla LED | `ledDisplay` | gain, pitch, dots |
| Hormigón | `concrete` | color, panel, joint, stain |
| Suelo deportivo | `sportsFlooring` | color, tile, rough, speck, mirror |

- **El detalle depende de la distancia.** Hilo, grano y malla se apagan cuando bajan de un píxel: no hay parpadeo.
- **Césped:** tres escalas y arena en plano; en un primer plano, `fibres` añade fibras de geometría alrededor del punto.
- **Fieltro:** la bola lleva capas de pelo cuando ocupa muchos píxeles.
- **Material nuevo:** escribir `paint` (color, rough, metal, emit, h) sobre `surface()`; luz, sombra y post llegan solos.
- La ropa de los jugadores usa el tejido aprobado de `padel/v2/wear.ts`; `sportsFabric` es para objetos nuevos.
