# Identidad por cliente

Una carpeta por cliente: `public/e2a-engine/branding/<cliente>/` con `brand.json` y logotipo. Cambiar de marca es cambiar `engine.client`; no se toca código:
```bash
node scripts/e2a-engine.mjs render pelicula.film.json salida --client e2a
```
El archivo define: `colors` (primary, secondary, deep, ink, white, signal), `court` (césped, exterior, marcos), `kits` A y B con su pala, `claims` de las vallas, `logo`, `plate` y `plateColor`, `signature` y `note`. La marca llega a pista, ropa, palas, vallas LED, gráficos, transición, títulos y cierre.

- **Este repositorio es público.** Las marcas de clientes están en `.gitignore`; solo `e2a` se versiona. Pedir los colores al cliente o sacarlos de sus archivos; no inventarlos.
- El logo no se redibuja ni se deforma. Un logo blanco necesita `plateColor`.
- Límite: las fuentes (Barlow Condensed e Inter) están fijas en `EngineFilm.tsx`; `fonts` en `brand.json` es informativo.
