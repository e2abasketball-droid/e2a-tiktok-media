# Iluminación

`core/lighting/presets.ts`. Los tres comparten estructura (4 luces direccionales, hemisférica e IBL generado), así que se mezclan sin cambiar de sombreador.

| Preset | Entorno | Principal | Carácter |
|---|---|---|---|
| A_DAYLIGHT_ACADEMY | ENV_02 | sol cálido, sombra definida, cielo de relleno | limpio, natural |
| B_PROFESSIONAL_ARENA | ENV_01 | dos focos altos, contra cálido y frío, haz | televisión |
| C_TACTICAL_STUDIO | ENV_03 | caja de luz alta, contras de color | oscuro, manda el gráfico |

- Sombras PCSS de anchura variable, filtro estable en pantalla y una ventana fija por plano: no parpadean.
- Sombra de contacto extra bajo la bola. AO de pantalla (n8ao).
- El IBL se genera por código; no hay archivos HDRI externos.
- Un plano cambia la luz con `light`, y la exposición con `exposure`.
