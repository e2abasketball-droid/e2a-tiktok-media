# E2A WEEKLY — Informe de la sesión autónoma (21–22 dic 2026)

**En una frase:** E2A Weekly ya tiene un sistema real que lee noticias de varias fuentes en vivo, agrupa duplicados, verifica
cada afirmación, propone qué historias entran y en qué orden, escribe el guion sin numerar las noticias, genera el montaje de
la composición V2 sincronizado con la voz real, pasa el control de calidad y calcula costes. La voz, las fotos y la
publicación siguen pasando por ti.

**Tiempo real:** unas 1 h 45 min de trabajo activo (21 dic 23:40–22 dic 00:45 UTC y 22 dic 18:00–18:40 UTC). La sesión
estuvo parada entre medias. No fueron 8 horas.
**Coste:** 0 € y 0 créditos de ElevenLabs. El consumo de Claude no se puede ver desde aquí. Trabajaron 8 subagentes en
paralelo (fuentes, audiencia, competencia + hooks, presentador + voz, herramientas + negocio, motor editorial, guion/QA/orquestador
y librería visual).

## 1. Qué funciona (con prueba)
| Sistema | Estado | Prueba |
|---|---|---|
| Radar en vivo (`weekly/scripts/run_radar.py`) | FUNCIONAL | 22 dic: 8 feeds, 541 noticias → 457 tras el filtro de ruido → 369 historias |
| Base de fuentes (131) | VALIDADO AUTOMÁTICAMENTE | A 38 · B 13 · C 43 · D 16 · E 8 · F 13; feeds verificados: ESPN NBA, BBC y Google News (solo para descubrir temas) |
| Duplicados | FUNCIONAL | 26 tests; los titulares reales de A'ja Wilson de 11 medios se agrupan en uno |
| Taxonomía de 26 categorías | FUNCIONAL (heurística) | tests |
| Verificación por afirmación + segunda revisión | FUNCIONAL | EP001: 31 CONFIRMADAS, 1 PENDIENTE ("regular season") y 1 DISPUTADA (récord del club, no de la EuroLeague) |
| Puntuación, diversidad y orden narrativo | FUNCIONAL; pesos = HIPÓTESIS | el orden del EP001 sale razonable y explicado |
| Hooks (64), humor (32), fórmulas (A–H) y conectores | FUNCIONAL | el comprobador de promesas bloquea los hooks que el episodio no cumple |
| Motor de guion sin enumeración (FAST/STANDARD/EXTENDED/DEEP) | FUNCIONAL | cada número del texto tiene que salir de una afirmación confirmada |
| Auto-montaje V2 (`episode_v2.py`) | FUNCIONAL · PROTOTIPO visual | EP001 V002 regenerado solo con guion + voz real: 19 planos, 33 gráficos, todas las anclas resuelven; render 70 s |
| QA automático | FUNCIONAL | máster EP001 V001: WARN, 0 FAIL (−14.0 LUFS, TP −1.3, 1080×1920, 30 fps, sin negros) |
| Orquestador (16 estados, aprobaciones, idempotencia) | PROTOTIPO | tests; sin tareas programadas activadas |
| Analítica normalizada (por 1.000 vistas) | PROTOTIPO | importador listo; sin datos reales (EP001 no está publicado) |
| Estimador de costes | FUNCIONAL | calibrado con el EP001: 1.276 créditos por episodio, ~5.100 al mes con 4 episodios |
| Librería de motion graphics (46 componentes, 3 looks) | PROTOTIPO | vídeo galería + comparativa de looks |
| Control Center | PROTOTIPO | https://claude.ai/artifact/JmrLEmz99dxxb5Han3sFYq (privado) |
| Tests | VALIDADO AUTOMÁTICAMENTE | 221 tests en verde |

## 2. Resultados audiovisuales
- `E2A_WEEKLY/SYSTEM/AUTO_EDIT_EP001_V002_placeholders.mp4`: montaje 100 % automático con la voz y la mezcla de la V002
  (PROTOTIPO; las fotos son placeholders etiquetados por la regla de no descargar fotos).
- `E2A_WEEKLY/SYSTEM/lib_gallery.mp4` y `looks_compare.png`: 46 componentes y las 3 direcciones de arte (PREMIUM, FASTBREAK, GLOBAL).
- Presentador: 5 conceptos ficticios con prompts (SIMULACIÓN IDENTIFICADA: no hay nada renderizado).

## 3. Conclusiones de la investigación (evidencia frente a hipótesis)
Fuente: `weekly/research/`. Las páginas se leyeron mediante extractos de búsqueda, así que todo está marcado como "no verificado en vivo".
1. **Evidencia:** sincronizar cada cifra con el momento exacto en que se dice, con un solo elemento destacado cada vez, ayuda a entender (metaanálisis de aprendizaje multimedia). El sistema ya lo hace por palabra.
2. **Evidencia:** la imagen tiene que mostrar literalmente lo que se dice, con palabras clave en vez de frases.
3. **Evidencia:** el humor baja la credibilidad de la fuente. Humor ligero, nunca encima del dato.
4. **Evidencia:** las historias sorprendentes, emocionantes o útiles se comparten más (Berger & Milkman).
5. **Evidencia:** un avatar casi fotorrealista es la opción más arriesgada (valle inquietante; poca aceptación de noticias hechas sobre todo por IA). Hipótesis: un formato híbrido con un personaje estilizado.
6. **Hipótesis sin evidencia sólida:** duración y número de historias. La investigación sugiere probar 45–60 s con 5 historias frente a los 70–77 s actuales (EXP-003 y EXP-004).
7. **Competencia:** en esta búsqueda no apareció ningún resumen semanal en inglés que cubra varias ligas y además explique táctica. Ese es el hueco de E2A, pero es una inferencia, no un estudio exhaustivo.
8. **Límite de datos:** la API de Instagram no da seguidores ni visitas al perfil por Reel. Hay que apuntarlos a mano desde las estadísticas de la app.

## 4. Decisiones que necesito de ti
1. **Presentador:** ¿apruebas el prototipo PULSE, hecho en Remotion y a 0 €? ¿Y una prueba de pago de 15 s con OmniHuman, Aurora o HeyGen dentro de ElevenLabs (primero con estimate_only)? El plan está en `docs/PRESENTER_GUIDELINES.md`.
2. **Licencia de Remotion:** la licencia gratuita solo cubre organizaciones de 3 personas o menos. Hay que confirmar qué nivel necesita E2A.
3. **Duración:** ¿hacemos el test 60 s frente a 75 s en los próximos episodios (EXP-003)?
4. **Google News** solo como radar para descubrir temas (nunca como prueba): ¿lo aceptas?
5. **Política de patrocinio y transparencia** (6 puntos en `research/business/MONETISATION.md`). La recomendación es no meter dinero externo en los episodios 1–12.
6. **Licencia de música de ElevenLabs** para redes: sigue marcada como [ASSUME].

## 5. Diez próximas tareas (impacto > coste)
Están ordenadas en `weekly/BACKLOG.md`: EP002 de prueba sobre el radar real, flujo de fotos del owner, conectar la librería con la V2,
mejorar la calidad del radar, extraer afirmaciones de los artículos, cerrar el ciclo de analítica, PULSE, Tactical Detail,
tarea programada (preparada, no activada) y la prueba de pago del presentador.

## 6. Lo que NO funciona o está simulado
- NBA.com, EuroLeague, WNBA y FIBA no ofrecen un RSS utilizable desde aquí: se añaden con entrada manual. Para las 131 fuentes, `automation_allowed` sigue en "unknown" salvo las verificadas.
- Las clasificaciones y puntuaciones son heurísticas; los pesos se ajustaron sobre el EP001.
- Sin métricas reales, sin voz nueva y sin avatar. El orquestador no tiene planificador activado.
- Nada se ha publicado ni programado, y no se ha fusionado ninguna rama.

Rutas: repo de media, rama `claude/project-thread-7mqcm3` (`weekly/`, `template/src/weekly/lib/`); entregables en `/mnt/project-files/E2A_WEEKLY/SYSTEM/`.
