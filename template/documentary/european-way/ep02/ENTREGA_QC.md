# THE EUROPEAN WAY · EP02 «THE KID WHO CONQUERED EUROPE» (Luka Dončić) · V01

Estado: **SIN PUBLICAR, pendiente de revisión del owner.** No hay nada programado en Metricool.
Fecha: 8 dic 2026. Rama `claude/project-thread-1gbmo2` (repo e2a-tiktok-media). EP01 no se ha tocado.

## Archivos
| Archivo | Qué es |
|---|---|
| `E2A_THE_EUROPEAN_WAY_EP02_LUKA_V01.mp4` | Máster 1080×1920, 30 fps, 51,97 s, H.264 CRF 18, AAC 256k (sha256 bbc69481…) |
| `..._V01_TRIAL.mp4` | Variante trial: zoom 3 %, color/nitidez, EQ suave de voz, misma toma (SSIM 0,76) |
| `..._V01_COVER.jpg` | Portada «HE CONQUERED EUROPE AT 19» |
| `..._V01.srt` | Subtítulos (años y edades en cifras) |
| `contact_sheet_1fps.jpg` | Hoja de contactos 1 fps del MP4 exportado |
| `SCRIPT_FINAL.md` | Guion final de narración + tabla de hechos verificados |
| `ASSETS.md` | Lista de fotos y logos con fuente, autor, licencia y estado de derechos |
| `../01_HOOK_TESTS/hook_test_{A,B,C}.mp4` | Pruebas de hook (540p, sin voz, 0 créditos) |
| `../02_SOURCE_PRIVATE/` | Fotos, recortes, toma bruta de Nathaniel (sha256 d1085a93…), mezcla final. Privado: no va al repo público |

## Hook elegido: A
Cara de Luka desde el fotograma 0, con tres golpes de edad (13 «LEFT HOME», 16 «PRO BASKETBALL» y 19 «EUROPEAN CHAMPION») y cortes enlazados por la cara. Después viene «AND ONLY THEN» con la marca de la NBA. Los otros hooks se descartaron por estas razones:
- **B:** no hay foto real de Luka con el trofeo.
- **C:** es estático y lleva demasiado texto.

## Escenas
1. **Hook A (0–11 s):** edades 13, 16 y 19 con el número rodando, la fila de miniaturas y la revelación del logo NBA.
2. **Presentación:** iris desde la marca NBA hasta un primer plano de 2018. Rótulo «LUKA DONČIĆ · SLOVENIA · BORN 1999».
3. **Mapa:** de Ljubljana a Madrid en 2012, a los 13 años. La burbuja con su foto viaja por el arco y termina en «REAL MADRID YOUTH ACADEMY», solo en texto.
4. **Debut:** 16 años, «SENIOR DEBUT · 30 APRIL 2015», Liga ACB.
5. **Contra profesionales:** foto de la EuroLeague de 2016, con el debut europeo en la temporada 2015–16 separado del debut en la ACB.
6. **Línea de carrera:** «BY 2018», con los hitos de 2015, 2016, 2017 (oro en el EuroBasket con Eslovenia) y 2018.
7. **Clímax:**
   - MVP de la EuroLeague 2017–18;
   - MVP de la Final Four (Belgrado, 20 may 2018);
   - campeón de la EuroLeague, con la foto real del equipo del 21 may 2018;
   - «19 YEARS OLD» con tres checks.
8. **Draft:** mapa de Madrid a Brooklyn, «2018 NBA DRAFT · 3RD OVERALL PICK», «SELECTED BY ATLANTA · RIGHTS TRADED TO DALLAS».
9. **«UNKNOWN KID» tachado:** foto de rookie con los Mavs (dic 2018).
10. **Montaje:** tarjetas de 13, 16 y 19, «CHAMPION OF EUROPE».
11. **Cierre:** «THE EUROPEAN WAY · EPISODE 02 · LUKA DONČIĆ» con el logo E2A y un loop de vuelta al hook.

## QC realizado sobre el MP4 exportado (no sobre el proyecto)
- **ffprobe:** 1080×1920, 30 fps, 1.559 fotogramas, 51,968 s. Audio AAC. Correcto.
- **blackdetect** (0,1 s, pix_th 0,05): sin fotogramas negros. Correcto.
- **freezedetect** (n = 0,002, d = 0,6), un umbral muy estricto:
  - en el primer render saltaron 9 tramos lentos, así que reforcé los push-in y volví a renderizar;
  - quedan 6 tramos cortos (0,6–1,2 s, 4,9–5,6, 33,8–34,9, 42,7–43,8, 44,0–45,2 y 45,4–46,1);
  - los revisé uno a uno y todos son push-in lentos sobre foto con animación de texto en curso (número que rueda, «UNKNOWN KID», tachado), no congelaciones.
- **Loudness del máster:** −14,5 LUFS integrados, LRA 2,2.
  - True peak: −1,0 dBTP en el WAV de mezcla y −4,6 dBFS de pico en el AAC.
  - Dentro del estándar −14 ±1, TP ≤ −1.
- **Loudness de la trial:** −14,9 LUFS, pico −4,1 dBFS.
- **Revisión visual a resolución completa:**
  - 14 fotogramas: 3,5, 9,8, 12,8, 16,5, 21,5, 25,8, 29,9, 32,5, 34,2, 35,9, 37,6 y 40,9 s, más 2 de transición;
  - la hoja de contactos completa;
  - resultado: los subtítulos no tapan caras ni datos y los nombres de lugares del mapa son correctos.
- **Botes de balón:** la música es cine_a con `--no-sfx`. Los SFX son 14 eventos (impact, whip, bass_hit y whoosh), sin ningún bote.
  - La comprobación es por construcción del stem. No he hecho una escucha humana.
- **Hechos:** los verifiqué con fuentes secundarias porque las webs oficiales están bloqueadas desde la nube. Están en la tabla de `SCRIPT_FINAL.md`, sin citas ni anécdotas inventadas.

## Componentes reutilizables para la serie (`template/src/documentary/ewSeries.tsx`)
- `SeriesPhoto`: encuadre alineado a la cara, con máscaras (wipe, iris, barras) y grados (doc, warm, cold, bw). Nunca deforma la foto.
- `AgeNumber`: número de edad o año que rueda.
- `Chip`: etiqueta de dato.
- `LightRays`: rayos de luz.
- `GrainVignette`: grano y viñeta.
- `Bubble` + `arcPoint`: foto que viaja por la ruta del mapa.
- `CareerRail`: línea de carrera.
- Del EP01 se reutilizan el mapa (`MapLayer`, `arcPath`, `Pin`), `LeagueMark`, `PhotoCredit` y `FlagX`.
- El contenido va separado en `ep02Luka.ts`: un episodio nuevo solo necesita sus datos y su composición.

## Cómo volver a renderizar
```
cd template && npx remotion render src/index.ts EuropeanWayEP02 out.mp4 --props=public/european-way-ep02/props-ep02.json --gl=swangle --concurrency=4 --crf=18 --audio-codec=aac --audio-bitrate=256k
bash scripts/trial-variant.sh out.mp4 trial.mp4
```
Los assets privados (fotos, logo NBA y audio) se copian desde `02_SOURCE_PRIVATE/` a `template/public/european-way-ep02/`.

## Limitaciones pendientes
1. **No existe foto con licencia libre de Luka con el trofeo.** El clímax usa la foto real del equipo campeón (21 may 2018, CC BY 4.0) y un icono genérico de copa.
2. **El golpe «13» usa una foto de mayo de 2014, cuando Luka tenía 15 años.** Es la foto libre más antigua que encontré, y el pie de foto indica la fecha real.
3. **Logo NBA:** es el archivo subido por el owner, sin modificar y con uso editorial. **El permiso no está confirmado.**
4. **EuroLeague y Real Madrid solo aparecen en texto, sin logos.** En las fotos se ven escudos y camisetas reales, que son contexto editorial.
5. **Derechos de imagen del jugador:** las fotos son CC BY o CC BY-SA con crédito en pantalla, para uso editorial.
   - Esas licencias no cubren los derechos de imagen personal ni implican patrocinio ni afiliación.
   - En la publicación conviene poner los créditos también en el caption.
6. **Resolución:** las fotos se descargaron a 960/1280 px por el límite de Wikimedia. La del debut de 2015 es de 640 px y se nota algo blanda.
7. **Fuentes:** las webs oficiales (ACB, EuroLeague, Real Madrid) están bloqueadas desde la nube, así que los datos se cruzaron con fuentes secundarias.
8. **Voz:** se generó una única toma de Nathaniel (1.085 créditos). Cualquier re-edición la reutiliza.
