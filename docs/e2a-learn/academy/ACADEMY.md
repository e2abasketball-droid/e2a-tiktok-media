# E2A Learn — Estructura académica (V005)

Estado: **PENDING_HUMAN_REVIEW** · todo el contenido táctico REVIEW_REQUIRED (coach). Generado por `build_academy.py` desde `academy_src.py`; no editar a mano.

> Develop your Basketball IQ. Understand the game. Make better decisions.

## Resumen

| Nivel | Masters | Nuevas | Módulos | Horas est. | Examen |
|---|---|---|---|---|---|
| L1 Foundation | 6 | 9 | 5 | 5.0 | EXAM-L1 |
| L2 Intermediate | 28 | 8 | 6 | 11.5 | EXAM-L2 |
| L3 Advanced | 26 | 4 | 6 | 10.0 | EXAM-L3 |
| **Total** | **60** | **21** | **17** | **26.5** | 3 |

Horas estimadas = minutos de vídeo × 3 (ver, repasar, quiz) + 1 h de examen final; las lecciones nuevas cuentan 4:00. Duraciones de los masters: registro anterior al 20 dic (el inventario V005 las actualizará).

## Regla de clasificación

El nivel de cada lección se decide por el **conocimiento que exige** para entenderla, no por lo compleja que parezca. Los prerrequisitos son las lecciones cuyo conocimiento la narración da por sabido sin enseñarlo (evidencia por master en `academy.json` → `prerequisite_evidence`: capítulos, palabras de la narración y el pack de la lección). Validación automática: ningún prerrequisito es de nivel superior, ninguno aparece después en el orden recomendado y el grafo no tiene ciclos.

**Decisiones para revisar (owner/coach):**

- **E2AL-009 Help Defense and Rotations → L1 (no L2).** Solo exige postura (016) y es la raíz de todo el grafo defensivo (la citan 002, 004, 022, 028, 034, 038, 048). Sus capítulos de rotación anticipan L2.
- **E2AL-020 Attacking Defensive Closeouts → L2.** Integra tres lecciones L1 (007, 009, 016) y lee al defensor de ayuda: es una lectura construida sobre principios, no un principio.
- **E2AL-019 Breaking Man to Man Full Court Pressure → L2 (el pack decía Foundation).** Supone cortes (015) y manejo bajo presión; abre el módulo de presión.
- **E2AL-050 The Horns Offense → L3 (el pack decía Intermediate).** Encadena PnR, pop, Spain PnR y DHO: es un sistema; exige 003, 004 y 047.
- **E2AL-014 How to Attack a 1-3-1 Zone → L3 (el pack decía Intermediate).** Exige conocer la 1-3-1 que atrapa (013, L3); un prerrequisito nunca puede ser de nivel superior.
- **E2AL-034 The Short Roll → L3.** Contraataque a hedge/blitz con lecturas 4c3: exige 004 (L2) y PnR básico.
- **Zonas y presiones → L2 las básicas, L3 las especiales.** 2-3, 3-2, 2-1-2, 1-2-2 y presiones 2-2-1 / 1-2-2 en L2; 1-3-1, matchup, box-and-one, triangle-and-two, diamante, run and jump y 3/4 en L3.

Grafo de dependencias: `academy_graph.svg` (masters = tarjetas blancas, nuevas = doradas).

## L1 · Foundation

**Objetivo.** Understand how basketball works as a team game: read space, time and advantage, space the floor, move without the ball, make simple decisions with the ball, defend the ball and the space, and speak the common language of the game.

**Prerrequisitos.** Basic rules of the game (FIBA Official Basketball Rules 2024: travelling, dribbling, fouls, 24 seconds); No previous E2A Learn lesson

**Examen final:** EXAM-L1 · **Horas estimadas:** 5.0

**Competencias**

- **L1-C1 Read the game and speak its language** — Names court areas and roles, and recognises space, time and a numerical advantage before acting. Conceptos: `court-terminology`, `reading-the-game`, `advantage-creation`.
- **L1-C2 Space the floor and move without the ball** — Keeps spacing, fills empty spots, cuts with purpose and plays pass and cut. Conceptos: `spacing-drive-kick`, `off-ball-cuts`, `give-and-go`.
- **L1-C3 Make simple decisions with the ball** — Catches ready to shoot, drive or pass, dribbles with a purpose and uses drive and kick. Conceptos: `triple-threat`, `dribble-purpose`, `spacing-drive-kick`, `advantage-creation`.
- **L1-C4 Defend the ball and the space** — Contains the ball, closes out under control, helps and recovers, and finishes the possession with the rebound. Conceptos: `on-ball-defense`, `closeouts`, `help-rotation`, `low-man`, `defensive-rebounding`.
- **L1-C5 Play a role inside a team** — Understands positions as flexible roles and communicates on both ends. Conceptos: `positions-roles`, `communication`.

### M1-1 · The language and logic of the game

| # | Lección | Cat. | Estado | Prerrequisitos |
|---|---|---|---|---|
| 1 | E2AL-N04 Court Language: Areas, Spots and Basic Terms | A | planificada | — |
| 2 | E2AL-N03 Reading the Game: Space, Time and Advantage | A | planificada | N04 |

### M1-2 · Spacing and moving without the ball

| # | Lección | Cat. | Estado | Prerrequisitos |
|---|---|---|---|---|
| 1 | E2AL-007 European Spacing Principles (FREE_DEMO propuesta) | C | master | — |
| 2 | E2AL-015 The Art of Off Ball Movement (FREE_DEMO propuesta) | B | master | 007 |
| 3 | E2AL-N01 Give and Go: Pass and Cut (FREE_DEMO propuesta) | C | piloto en producción | 007, 015 |

### M1-3 · Simple decisions with the ball

| # | Lección | Cat. | Estado | Prerrequisitos |
|---|---|---|---|---|
| 1 | E2AL-N05 Triple Threat and the Catch: Ready to Shoot, Drive or Pass | B | planificada | N04 |
| 2 | E2AL-N09 Dribble With a Purpose: Attack, Escape or Reset | B | planificada | N05 |
| 3 | E2AL-N02 Drive and Kick: Create and Use the Advantage | C | piloto en producción | 007, N05 |
| 4 | E2AL-017 The Read and React Offense | C | master | 007, 015, N01, N02 |

### M1-4 · Basic defense

| # | Lección | Cat. | Estado | Prerrequisitos |
|---|---|---|---|---|
| 1 | E2AL-N06 Guarding the Ball: Stance, Cushion and Containment | D | planificada | N04 |
| 2 | E2AL-016 Closeouts and Defensive Footwork (FREE_DEMO propuesta) | D | master | — |
| 3 | E2AL-009 Help Defense and Rotations | E | master | 016 |
| 4 | E2AL-052 Defensive Rebounding | D | master | 009 |

### M1-5 · Roles and team play

| # | Lección | Cat. | Estado | Prerrequisitos |
|---|---|---|---|---|
| 1 | E2AL-N07 Positions as Roles: Handler, Wing, Big in Modern Basketball | F | planificada | 007 |
| 2 | E2AL-N08 Talk, Trust and Effort: Communication on Both Ends | G | planificada | 009 |

## L2 · Intermediate

**Objetivo.** Use and defend the actions that create advantages: screens, pick and roll, handoffs, off-ball screens, transition and pressure; help and rotate as five; read closeouts and help defenders and keep the advantage moving.

**Prerrequisitos.** Level 1 Foundation completed (EXAM-L1 recommended)

**Examen final:** EXAM-L2 · **Horas estimadas:** 11.5

**Competencias**

- **L2-C1 Read and keep the advantage** — Attacks closeouts, chooses good shots and plays the numbers in transition. Conceptos: `attack-closeouts`, `shot-selection`, `transition-offense`.
- **L2-C2 Set and use screens** — Sets legal, well-angled screens and reads the defender on off-ball screens and screen actions. Conceptos: `screen-fundamentals`, `off-ball-screens-offense`, `stagger-screen`, `iverson-cut`, `hammer-action`.
- **L2-C3 Play the two-player game** — Runs and reads pick and roll, the dribble handoff and the post as two-player actions, including the modern big's options. Conceptos: `pnr-basics`, `pnr-offense-reads`, `dho`, `post-play`, `modern-big`.
- **L2-C4 Help, rotate and defend actions** — Defends cutters, off-ball screens, the post, pick and roll, handoffs and transition with team rules. Conceptos: `help-rotation`, `low-man`, `cutter-defense`, `off-ball-screen-defense`, `denial-top-lock`, `post-defense`, `pnr-coverages`, `transition-defense`.
- **L2-C5 Zones and pressure: the base structures** — Plays and attacks the standard zones and presses, and escapes traps. Conceptos: `zone-defense-principles`, `zone-2-3`, `zone-3-2`, `zone-1-2-2`, `zone-attack-principles`, `press-break-principles`, `trap-escape`, `ball-protection`, `press-traps-rotations`.
- **L2-C6 Read as five** — Recognises the shared triggers that make five players react to the same picture. Conceptos: `collective-reading`.

### M2-1 · Reading advantages

| # | Lección | Cat. | Estado | Prerrequisitos |
|---|---|---|---|---|
| 1 | E2AL-020 Attacking Defensive Closeouts (FREE_DEMO propuesta) | B | master | 007, 009, 016 |
| 2 | E2AL-N15 Shot Selection: What Is a Good Shot? | A | planificada | N02, 020 |
| 3 | E2AL-N12 Transition Offense: Run the Lanes and Read the Numbers | C | planificada | N02, 007 |

### M2-2 · Screens, pick and roll and handoffs

| # | Lección | Cat. | Estado | Prerrequisitos |
|---|---|---|---|---|
| 1 | E2AL-N10 Setting and Using Screens: Angle, Timing and the Screener's Second Action | C | planificada | 015, 009 |
| 2 | E2AL-N11 Pick and Roll Basics: The Two-Player Game | C | planificada | N10, N02, 007 |
| 3 | E2AL-047 The Dribble Handoff | C | master | N10, N11 |
| 4 | E2AL-N13 Post Play Basics: Seal, Catch and Read the Help | B | planificada | 007, 015 |
| 5 | E2AL-N16 The Modern Big: Screener, Roller, Popper, Passer | F | planificada | N07, N11 |

### M2-3 · Off-ball screen actions

| # | Lección | Cat. | Estado | Prerrequisitos |
|---|---|---|---|---|
| 1 | E2AL-030 The Stagger Screen | C | master | 015, N10 |
| 2 | E2AL-027 The Floppy Action | C | master | 030 |
| 3 | E2AL-041 The Iverson Cut | C | master | 015, N10, 047 |
| 4 | E2AL-021 The Hammer Action | C | master | 007, 009, N10 |

### M2-4 · Help, rotations and defending actions

| # | Lección | Cat. | Estado | Prerrequisitos |
|---|---|---|---|---|
| 1 | E2AL-N14 Defending the Cutter: Jump to the Ball | D | planificada | 009, N01 |
| 2 | E2AL-022 Defending Off Ball Screens | D | master | 009, 016, 030 |
| 3 | E2AL-048 Defensive Denial and Top Lock | D | master | 009, 022 |
| 4 | E2AL-028 Post Defense and Double Teams | D | master | 009 |
| 5 | E2AL-004 Pick and Roll Defensive Coverages (FREE_DEMO propuesta) | E | master | 009, N11 |
| 6 | E2AL-056 Defending the Dribble Handoff | E | master | 004, 047 |
| 7 | E2AL-038 Transition Defense | E | master | 009, 016 |
| 8 | E2AL-N17 Five Players, One Read: Collective Intelligence | G | planificada | 017, 009, N08 |

### M2-5 · Zone defense and zone attack

| # | Lección | Cat. | Estado | Prerrequisitos |
|---|---|---|---|---|
| 1 | E2AL-002 The 2-3 Zone Defense (FREE_DEMO propuesta) | E | master | 009, 016 |
| 2 | E2AL-001 How to Attack a 2-3 Zone | C | master | 002, 007 |
| 3 | E2AL-012 The 3-2 Zone Defense | E | master | 002 |
| 4 | E2AL-008 How to Attack a 3-2 Zone | C | master | 001, 012 |
| 5 | E2AL-057 The 2-1-2 Zone Defense | E | master | 002 |
| 6 | E2AL-043 The 1-2-2 Half Court Zone Defense | E | master | 002, 012 |
| 7 | E2AL-051 How to Attack a 1-2-2 Zone | C | master | 008, 043 |

### M2-6 · Pressure: breaking it and applying it

| # | Lección | Cat. | Estado | Prerrequisitos |
|---|---|---|---|---|
| 1 | E2AL-019 Breaking Man to Man Full Court Pressure (FREE_DEMO propuesta) | C | master | 015, N09 |
| 2 | E2AL-036 Breaking Half Court Traps | C | master | 019 |
| 3 | E2AL-006 Breaking a 1-2-1-1 Diamond Press | C | master | 007, 019 |
| 4 | E2AL-011 Breaking a 2-2-1 Full Court Press | C | master | 006 |
| 5 | E2AL-026 Breaking a 1-2-2 Full Court Press | C | master | 006 |
| 6 | E2AL-055 Press Break Using the Inbounder | C | master | 019, N01 |
| 7 | E2AL-054 The Full Court Man to Man Press | E | master | 009, N06 |
| 8 | E2AL-010 The 2-2-1 Full Court Press | E | master | 009 |
| 9 | E2AL-025 The 1-2-2 Full Court Press | E | master | 010 |

## L3 · Advanced

**Objetivo.** Understand and run systems, choose and beat advanced coverages and special defenses, handle complex rotations and pressure systems, make multiple reads, manipulate the defense and adapt decisions to the game context.

**Prerrequisitos.** Level 2 Intermediate completed (EXAM-L2 recommended)

**Examen final:** EXAM-L3 · **Horas estimadas:** 10.0

**Competencias**

- **L3-C1 Systems and advanced screening actions** — Runs consecutive actions and systems: Spain pick and roll, short roll, elevator, Horns. Conceptos: `spain-pnr`, `short-roll`, `elevator-screen`, `horns`.
- **L3-C2 Advanced coverages, switching and special defenses** — Chooses and executes advanced coverages, switching schemes, matchup and combination defenses. Conceptos: `pnr-coverages`, `scram-switch`, `matchup-zone`, `zone-1-3-1`, `combination-defense`.
- **L3-C3 Complex rotations and pressure systems** — Runs and breaks trapping systems, rotations behind the trap and the recovery into half court. Conceptos: `press-diamond`, `press-traps-rotations`, `trap-escape`.
- **L3-C4 Attack complex defenses** — Recognises the defense and attacks zones and special defenses with screens, overloads and decoys. Conceptos: `screening-vs-zone`, `zone-attack-principles`, `defense-recognition`.
- **L3-C5 Manipulate and adapt** — Moves defenders with eyes, fakes and decoys, adapts to what the defense takes away and manages game situations. Conceptos: `defensive-manipulation`, `game-adaptation`, `situational-play`.

### M3-1 · Systems and advanced pick and roll

| # | Lección | Cat. | Estado | Prerrequisitos |
|---|---|---|---|---|
| 1 | E2AL-034 The Short Roll | C | master | 004, 009, N11 |
| 2 | E2AL-003 The Spain Pick and Roll | C | master | 004, N10, N11 |
| 3 | E2AL-044 Defending the Spain Pick and Roll | E | master | 003, 004 |
| 4 | E2AL-037 The Elevator Screen | C | master | 030, N10 |
| 5 | E2AL-050 The Horns Offense | C | master | 003, 004, 047 |

### M3-2 · Switching and mismatches

| # | Lección | Cat. | Estado | Prerrequisitos |
|---|---|---|---|---|
| 1 | E2AL-031 Attacking a Switching Defense | C | master | 004, N11, N13 |
| 2 | E2AL-060 The Scram Switch and Mismatch Defense | E | master | 004, 028 |

### M3-3 · Special zones and how to attack them

| # | Lección | Cat. | Estado | Prerrequisitos |
|---|---|---|---|---|
| 1 | E2AL-013 The 1-3-1 Zone Defense | E | master | 002, 012 |
| 2 | E2AL-014 How to Attack a 1-3-1 Zone | C | master | 001, 013 |
| 3 | E2AL-024 The Matchup Zone Defense | E | master | 002, 009 |
| 4 | E2AL-023 How to Attack a Matchup Zone | C | master | 001, 015, 024 |
| 5 | E2AL-053 The 2-3 Matchup Zone Defense | E | master | 002, 024 |
| 6 | E2AL-029 Screening Against Zone Defense | C | master | 001, 008, N10 |
| 7 | E2AL-039 Zone Overload Offense | C | master | 001, 008, 014 |

### M3-4 · Combination defenses

| # | Lección | Cat. | Estado | Prerrequisitos |
|---|---|---|---|---|
| 1 | E2AL-032 The Box and One Defense | E | master | 002, 048 |
| 2 | E2AL-033 How to Attack a Box and One | C | master | 001, 032 |
| 3 | E2AL-040 The Triangle and Two Defense | E | master | 032 |
| 4 | E2AL-042 How to Attack a Triangle and Two Defense | C | master | 033, 040 |

### M3-5 · Pressure systems and traps

| # | Lección | Cat. | Estado | Prerrequisitos |
|---|---|---|---|---|
| 1 | E2AL-035 The 1-3-1 Half Court Trap | E | master | 010, 013 |
| 2 | E2AL-005 Diamond Press | E | master | 010, 025 |
| 3 | E2AL-045 The 1-3-1 Three Quarter Court Press | E | master | 005, 013 |
| 4 | E2AL-049 Breaking the 1-3-1 Three Quarter Court Press | C | master | 011, 045 |
| 5 | E2AL-058 The 2-1-2 Three Quarter Court Press | E | master | 010, 057 |
| 6 | E2AL-018 The Run and Jump Press | E | master | 010, 054 |
| 7 | E2AL-046 Breaking the Run and Jump Press | C | master | 018, 019 |
| 8 | E2AL-059 The 1-2-1-1 Press Into Half Court Defense | E | master | 002, 005, 038 |

### M3-6 · Manipulation, recognition and adaptation

| # | Lección | Cat. | Estado | Prerrequisitos |
|---|---|---|---|---|
| 1 | E2AL-N19 Which Defense Is That? Recognise Man, Zone, Matchup and Combination | A | planificada | 001, 024, 032 |
| 2 | E2AL-N18 Manipulating the Defense: Eyes, Fakes and Decoys | A | planificada | 020, N11, N15 |
| 3 | E2AL-N20 Adapting During the Game: What Is the Defense Taking Away? | G | planificada | N19, 004 |
| 4 | E2AL-N21 Situational Basketball: Clock, Score and the Last Possession | G | planificada | N15, N12 |

## Análisis de huecos (categorías A–G del owner)

Masters por nivel y categoría (masters + nuevas propuestas):

| Nivel | A · Fundamentos de IQ | B · Ataque individual | C · Ataque colectivo | D · Defensa individual | E · Defensa colectiva | F · Posiciones / roles | G · Inteligencia colectiva y mentalidad |
|---|---|---|---|---|---|---|---|
| L1 | 0 + 2 | 1 + 2 | 2 + 2 | 2 + 1 | 1 + 0 | 0 + 1 | 0 + 1 |
| L2 | 0 + 1 | 1 + 1 | 14 + 3 | 3 + 1 | 10 + 0 | 0 + 1 | 0 + 1 |
| L3 | 0 + 2 | 0 + 0 | 13 + 0 | 0 + 0 | 13 + 0 | 0 + 0 | 0 + 2 |

**Lo que los 60 cubren bien:** zonas y su ataque, defensas combinadas y presiones/traps (35 de 60 masters), acciones con bloqueo indirecto (stagger, floppy, Iverson, hammer, elevator), coberturas de PnR y DHO, defensa de poste, rebote defensivo y transición defensiva.

**Lo que falta o es fino:** Foundation solo tiene 6 masters; 0 masters de categoría A (leer el juego), F (posiciones como roles) y G (mentalidad / inteligencia colectiva); no hay pase y corte ni drive and kick como lección propia; no hay PnR básico (10+ masters lo suponen), ni bloqueos como fundamento, ni ataque en transición, ni juego de poste ofensivo, ni defensa del balón en media pista, ni defensa del cortador.

### Lecciones nuevas prioritarias (E2AL-N01…N21)

Cada una se comprobó contra los 60 títulos y los 656 capítulos (`chapters.json`); los solapes parciales están declarados en su ficha y en `lessons_new.json` (`overlap`, `differs`). Fichas de producción: `lessons/Nxx.md` (estándar de 10 secciones, linter PASS).

| Id | Título | Nivel | Cat. | Prerrequisitos | Por qué |
|---|---|---|---|---|---|
| E2AL-N01 | Give and Go: Pass and Cut | L1 | C | 007, 015 | Pass and cut is the first team-play principle; today it is only a chapter inside other lessons. |
| E2AL-N02 | Drive and Kick: Create and Use the Advantage | L1 | C | 007, N05 | The advantage concept is assumed by most masters but never taught on its own. |
| E2AL-N03 | Reading the Game: Space, Time and Advantage | L1 | A | N04 | Category A (IQ fundamentals) has no master at all. |
| E2AL-N04 | Court Language: Areas, Spots and Basic Terms | L1 | A | — | Every master assumes this vocabulary; members starting from zero need it first. |
| E2AL-N05 | Triple Threat and the Catch: Ready to Shoot, Drive or Pass | L1 | B | N04 | Individual offense basics (category B) are missing at Foundation. |
| E2AL-N06 | Guarding the Ball: Stance, Cushion and Containment | L1 | D | N04 | Individual defense on the ball is not taught as its own topic. |
| E2AL-N07 | Positions as Roles: Handler, Wing, Big in Modern Basketball | L1 | F | 007 | Category F has no master. |
| E2AL-N08 | Talk, Trust and Effort: Communication on Both Ends | L1 | G | 009 | Category G (collective intelligence and mindset) has no master. |
| E2AL-N09 | Dribble With a Purpose: Attack, Escape or Reset | L1 | B | N05 | Simple decisions with the ball are thin at Foundation. |
| E2AL-N10 | Setting and Using Screens: Angle, Timing and the Screener's Second Action | L2 | C | 015, 009 | No master teaches what a screen is and how to set it. |
| E2AL-N11 | Pick and Roll Basics: The Two-Player Game | L2 | C | N10, N02, 007 | There is no basic pick and roll master although 10+ lessons assume it. |
| E2AL-N12 | Transition Offense: Run the Lanes and Read the Numbers | L2 | C | N02, 007 | Transition offense (owner L2 topic) has no master. |
| E2AL-N13 | Post Play Basics: Seal, Catch and Read the Help | L2 | B | 007, 015 | Individual post offense is missing although post defense (028, 060) exists. |
| E2AL-N14 | Defending the Cutter: Jump to the Ball | L2 | D | 009, N01 | The defensive answer to the most basic team action is not taught. |
| E2AL-N15 | Shot Selection: What Is a Good Shot? | L2 | A | N02, 020 | Category A (IQ) needs an L2 decision lesson; shot quality claims are REVIEW_REQUIRED (coach). |
| E2AL-N16 | The Modern Big: Screener, Roller, Popper, Passer | L2 | F | N07, N11 | Positions as modern roles at L2. |
| E2AL-N17 | Five Players, One Read: Collective Intelligence | L2 | G | 017, 009, N08 | Category G at L2: collective intelligence is the E2A positioning. |
| E2AL-N18 | Manipulating the Defense: Eyes, Fakes and Decoys | L3 | A | 020, N11, N15 | Owner L3 topic "defensive manipulation" has no dedicated lesson. |
| E2AL-N19 | Which Defense Is That? Recognise Man, Zone, Matchup and Combination | L3 | A | 001, 024, 032 | Adaptation (owner L3) needs recognition first. |
| E2AL-N20 | Adapting During the Game: What Is the Defense Taking Away? | L3 | G | N19, 004 | Owner L3 topic "adaptation / contextual decisions" has no dedicated lesson. |
| E2AL-N21 | Situational Basketball: Clock, Score and the Last Possession | L3 | G | N15, N12 | Contextual decisions (owner L3) need rules-based situational knowledge. |

### Backlog (huecos sin ficha todavía)

- L1 · A · Offensive balance and offensive rebounding: who crashes, who gets back — E2AL-038 teaches it from the defensive side only (TRANSITION DEFENSE STARTS ON OFFENSE).
- L2 · C · Out-of-bounds plays (baseline and sideline throw-ins in the half court) — No master; plays blob-a-rim / blob-b-three exist in the engine.
- L2 · E · Pack-line / gap help as a team defensive system (man-to-man shell drill logic) — E2AL-009 teaches help and rotations; no lesson on a complete man-to-man system.
- L2 · B · Finishing at the rim against a help defender (reading the shot blocker) — Drives end in layups in many masters; reading the rim protector is never taught.
- L3 · E · Defending the two-for-one and end-of-quarter defense — N21 covers the offensive side of situations only.
- L3 · C · Motion offense systems beyond read and react (e.g. 4-out-1-in, 5-out motion rules) — E2AL-017 is the only principles-based offense; systems are action based (Horns, Floppy, Hammer).

## Catálogo

`catalog.json`: 81 elementos (60 masters + 21 nuevas), todos `UNPUBLISHED`. `video_location` = ruta privada de la versión actual en la carpeta del proyecto (o la carpeta de versión si el master no está allí) o `NOT_RENDERED`. Acceso `FREE_DEMO` = **propuesta** para 8 lecciones (E2AL-007, E2AL-016, E2AL-015, E2AL-N01, E2AL-020, E2AL-002, E2AL-004, E2AL-019); el resto `MEMBERS`. Sin precios (TBD, decisión del owner).

## Qué requiere revisión

- Coach: niveles y prerrequisitos de las decisiones de arriba; todas las lecturas tácticas de las fichas N01–N21; afirmaciones de reglas (FIBA 2024) en N04, N05, N06, N09, N10, N13, N14, N21 (N21 también árbitro).
- Owner: propuesta FREE_DEMO; prioridad de producción de N03–N21; idioma y tono de los guiones.
- Validación automática (VALIDATED_AUTO) ≠ aprobación del coach o del owner.
