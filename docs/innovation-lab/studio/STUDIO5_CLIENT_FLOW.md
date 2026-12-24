# Studio5: flujo comercial de cliente de punta a punta (Lab S2, ola 5, equipo F, rama `lab/studio5`)

> **Actualización formatskin (2026-12-21, ola 6):** el fork `ClubFormatReel.tsx` se eliminó. La marca blanca es ahora la prop
> opcional `skin` de `template/src/lab/formats/FormatReel.tsx` (paleta, fuentes, `skin.club` = escudo/marca, lower third del club,
> disclaimer). Sin `skin` la salida E2A es idéntica píxel a píxel (19/19 md5); con `skin` es idéntica al antiguo fork (17/17 md5).
> `client_flow.py` renderiza `FormatReel` desde `src/lab/formats/entry.tsx` (mismo bundle para el baseline E2A de la QC de fugas).
> Guardia: `python3 -I tools/lab/formats/e2a_identity.py check`. Las menciones a `ClubFormatReel` de abajo son históricas.


Estado: **PROTOTIPO FUNCIONAL**, probado de punta a punta con 3 clubes FICTICIOS (3 vídeos renderizados de verdad, 26 tests).
Todo es demo con marca ficticia: nadie ha sido contactado, nada se ha publicado, no se ha generado voz.

## Qué hace (un comando)

```bash
python3 -I tools/lab/studio/client_flow.py tools/lab/studio/requests/s5_velmora_three.json --out DIR [--no-render] [--with-3d-stills]
python3 -m pytest -q tools/tests/test_lab_studio5.py        # 26 tests, ~9 s (incluye el flujo real sin render)
```

«Un club (ficticio) envía la petición de un entrenador» → carpeta de entrega para ese club:

| # | etapa | herramienta (reutilizada) | salida |
|---|---|---|---|
| 1 | petición | `e2a.lab.client_request/v1`: club (brand JSON, `is_demo` obligatorio), palabras del entrenador (`input.text`), `input.idea` opcional (id de situación / `play:IDs`) cuando el texto no es una idea del pipeline, formato | `request.json` |
| 2 | identidad | `club_identity.py` (studio3) sobre la spec de referencia | `identity/identity.json`, `IDENTITY.md` (paleta, equipaciones, tipografías, pista, QC) |
| 3 | pipeline | `tools/lab/pipeline/run.py --until edit` (idea → jugada → gates de baloncesto → guion borrador → props FormatReel) | `pipeline/vNNN/` |
| 4 | marca blanca | **nuevo** `whitelabel_format.py` | `club_props.json` + `whitelabel_report.json` |
| 5 | render | **nueva** composición `ClubFormatReel` (`template/src/lab/studio5/entry.tsx`), `flock /tmp/lab/render.lock`, concurrencia 2, sin audio; mide el tiempo DENTRO del lock y la espera aparte | `<club>_<formato>_whitelabel.mp4` |
| 6 | qc | 10 fotogramas del MP4: píxeles de la paleta E2A (oro < 0,1 %, marino < 2 %) + **línea base**: un still del FormatReel E2A con las MISMAS props debe disparar el detector (prueba de que ve una fuga); 1080x1920 | `CLIENT_FLOW.json.qc` |
| 7 | hoja de identidad | Pillow: escudo, paleta, equipaciones, tipografías dibujadas con los archivos de fuente reales, 3 stills del vídeo (+ still 3D de `LabClubIdentity` con `--with-3d-stills`) | `identity_sheet.jpg` |
| 8 | presupuesto | **nuevo** `cost_estimator.client_quote`: cada línea MEASURED / ASSUMPTION / DERIVED con su fuente | `QUOTE.md`, `quote.json` |
| 9 | showcase | **nuevo** `showcase.client_page` (HTML autocontenido: petición, identidad, vídeo, stills, tiempos medidos, qué falta para un cliente real) | `showcase.html` |

## Marca blanca del FormatReel 2D (`whitelabel_format.py` + `ClubFormatReel.tsx`)

- Mismas jugadas, tiempos, overlays, títulos y subtítulos que el FormatReel del pipeline (test: las claves de edición no cambian).
- `skin` derivado de la identidad: página (color del club profundo, blanco ≥ 12:1), pizarra 2D (color del club, líneas blancas ≥ 7:1),
  acento (primer color de la marca que se lee en la pizarra, distinto del blanco, nunca rojo —rojo solo para errores defensivos—, nunca E2A),
  paneles, píldoras, tarjetas IQ, cuenta atrás, chips mal/bien, rótulo inferior, tipografías incluidas del club (con factor de ancho por fuente
  para que los títulos quepan).
- `club`: escudo generado (ficticio), nombre del club arriba siempre, **rótulo inferior con el nombre del club** en una ventana libre de
  subtítulos / tarjetas / rótulos de cobertura / comparación; si no hay ventana (iq, wrongright) usa la apertura 0,35–2,15 s y recorta el
  primer subtítulo (WARN en el informe).
- **«DEMO CON MARCA FICTICIA · Concept identity · not a real club»** en TODOS los fotogramas, también en la versión `clean`.
- `ClubFormatReel.tsx` es una copia con piel (fork) de `FormatReel.tsx`: no importa `MG`, ni `E2A`, ni el logo E2A; reutiliza `layoutOf`,
  `plateTime` y `compareTimeline`. `FormatReel.tsx` no se ha tocado.
- QC (exit 2 en ERROR): contrastes, acento vs blanco y vs rojo, ningún color del skin a < 24 RGB (y mismo tono) de la paleta E2A,
  ningún «E2A» en el texto en pantalla, aviso presente, solo marcas demo.

## Ejecuciones reales (21 dic 2026, contenedor compartido, 3 clubes con lenguajes visuales distintos)

| club ficticio | formato / idea | identidad | vídeo | render (dentro del lock, conc. 2) | fuga E2A en píxeles (máx. de 10 fotogramas) | línea base E2A |
|---|---|---|---|---|---|---|
| **Velmora Basketball Club** (nuevo, morado + aguamarina, Archivo Black / Inter Tight) | three, texto del entrenador → text2play | PASS | 23,2 s, 696 fr, 1,96 MB | **28,3 s** (otra pasada: 35,8 s) | oro 0 %, marino 0,55 % | marino 97 % → detectado |
| **Kestrel Bay College** (verde + celeste, Inter Tight) | iq, situación `low-man` | PASS | 19,47 s, 584 fr, 1,11 MB | **28,6 s** | oro 0 %, marino 0,05 % | marino 93 % → detectado |
| **Talvero Rise Academy** (crema + ámbar, Barlow Condensed) | wrongright, `play:lab-lm-wrong-v4,lab-lm-right-v4` | PASS | 14,7 s, 441 fr, 1,42 MB | **22,8 s** | oro 0,004 %, marino 0,006 % | marino 95 % → detectado |

Pipeline (idea → props) 3,5–6,6 s. Still 3D de identidad 12,6–18,7 s. El flujo completo tarda 75–97 s sin esperas; con el lock ocupado por
otro agente la etapa qc llegó a 270 s (espera, no trabajo). Los marinos residuales son tonos muy oscuros del club que el h264 desplaza.

## Presupuesto: medido vs supuesto (`tools/lab/studio/cost_assumptions.json`)

- Bloque nuevo `measured_s2` (cada valor `tag: MEASURED` + fuente): render 2D formato 23,2 s en 43–75 s (conc. 2, PIPELINE_P10.md);
  3D ~1,5 s/fotograma (conc. 4); voz 84–90 créditos por toma de ~8 s; 5 tomas = 429 créditos (85,8/toma). Además cada ejecución añade su
  propio render medido (línea MEASURED con la ruta del informe).
- Bloque nuevo `client_flow` = SUPUESTOS editables (precio del crédito, horas, tarifa, margen, 1 toma de voz por vídeo = regla del propietario).
- `client_quote` falla si una cifra de `measured_s2` pierde su etiqueta o su fuente. Resultado actual por club: 4–5 líneas MEASURED,
  9 ASSUMPTION, 14 DERIVED; voz 154–261 créditos según duración; opción 3D 661–1044 s de render. El precio indicativo es casi igual en los 3
  clubes porque lo domina el trabajo humano (SUPUESTO): el coste de máquina y voz es pequeño. **No es una oferta.**
- `estimate()` de studio3 no cambia (test).

## Entregables (carpeta privada)
`/mnt/project-files/E2A_INNOVATION_LAB/SHOWROOM/S2/F_studio5/` → `velmora/`, `kestrel/`, `talvero/` (vídeo, hoja de identidad, `showcase.html`,
`QUOTE.md` + `quote.json`, stills, `IDENTITY.md`, informes) + `OVERVIEW_3_CLUBS.jpg`.

## Límites (honestos)
- Solo formatos 2D (iq / wrongright / three). Los 3D (mind / detail / euro / reel) siguen con `LabClubIdentity` (studio3), sin flujo de cliente.
- El texto libre del entrenador solo sirve directamente para `three` (text2play); iq y wrongright necesitan `input.idea` (situación o jugadas):
  el texto del entrenador se guarda y se muestra, pero no se interpreta.
- `ClubFormatReel` es un fork: un cambio futuro en `FormatReel.tsx` hay que portarlo (propuesta: que FormatReel acepte un `skin` opcional).
- Sin voz ni música: vídeos silenciosos; la voz solo se presupuesta.
- Horas humanas, tarifa, margen y precio del crédito son SUPUESTOS; las cifras de voz las midió el integrador en esta sesión (no re-medidas aquí).
- `test_lab_studio3.py::test_real_text2play_hook_builds_board` ya fallaba en la base (`ModuleNotFoundError: def_avoid` al cargar text2play por ruta);
  no es de esta rama.

## Archivos
Nuevos: `tools/lab/studio/client_flow.py`, `tools/lab/studio/whitelabel_format.py`, `template/src/lab/studio5/{ClubFormatReel,entry}.tsx`,
`tools/lab/studio/requests/s5_*.json`, `template/src/lab/brands/DEMO_S5_VELMORA.json` + `template/public/lab/brands/DEMO_S5_VELMORA_crest.png`
(marca ficticia creada con `onboard_brand.py`, QC TS PASS), `tools/tests/test_lab_studio5.py`.
Ampliados (solo añadidos): `cost_estimator.py` (`client_quote`, `quote_md`), `showcase.py` (`client_page`), `cost_assumptions.json`
(`measured_s2`, `client_flow`). Ningún archivo del motor, `Root.tsx`, jugada, default ni máster tocado.
