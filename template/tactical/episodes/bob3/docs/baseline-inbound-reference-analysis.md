# Baseline out-of-bounds: reference analysis (bob3)

Owner master prompt 2026-12-04 ("THE ULTIMATE BASELINE OUT-OF-BOUNDS BREAKDOWN"). Reference supplied in the thread:
`WhatsApp Video 2026-12-04 at 11.57.47.mp4`. The file is analysed only. It is never committed and never shown in the video.

## 1. Source metadata (measured with ffprobe/ffmpeg, not taken from the brief)

| field | value |
|---|---|
| container | MP4, 2.1 MB |
| video | 384 x 848, **60 fps**, **1,164 frames** |
| duration | **19.44 s** |
| audio | AAC (Spanish voice-over, not transcribed: no paid transcription, on-screen captions used instead) |
| type | **screen recording of an Instagram Reel showing a 2D tactical board** (orange half court, blue numbered attackers, red defender symbols). No live footage, no scoreboard, no game clock. |

The brief's metadata ("~742 frames at 30 fps") does not match the file and is superseded by the table above.

On-screen caption: "Saca de fondo del Real Madrid: dos opciones..." (third-party account, watermark "Five Out"). The board itself shows
**three** options (labels OPCIÓN 1, OPCIÓN 2, OPCIÓN 3). The attribution to a club is **UNRESOLVED** (not verifiable here),
so the club is not named in the E2A video.

Inspection: contact sheet at 2 fps over the whole clip, dense sheets at 4 fps (0-8 s, 8-16 s, 16-19.4 s), single frames at
2.6, 10.2, 12.6 and 13.4 s. Court calibrated from the lane (4.9 m wide = 130 px at full width) and the baseline.

## 2. Timeline of the reference (source seconds)

| t (s) | caption | what the board shows |
|---|---|---|
| 0.0-1.8 | OPCIÓN 1 / SI ESTÁ SOLO / PASE Y BANDEJA | preview of read 1: 2 receives under the basket and scores |
| 1.8-2.4 | OPCIÓN 2 / SI NO | preview: 2 goes on to the right, 5 and 4 set screens |
| 2.4-4.0 | SACA DE FONDO / ¡SACAS DE FONDO! / Y NADIE SE / QUEDA SOLO | the formation; 2 curls to the rim, then out to the right |
| 4.0-6.5 | REAL MADRID / CÓPIASELA AL REAL / EL CINCO BLOQUEA / CORTE AL ARO | O5 screens (T symbol toward O2's defender) |
| 6.5-8.2 | Y EL DOS CORTA AL ARO / OPCIÓN 1 / SI ESTÁ SOLO / PASE Y BANDEJA | 2 cuts off 5 to the rim, pass from 3, layup |
| 8.2-11.5 | OPCIÓN 2 / SI NO / EL CINCO Y EL CUATRO BLOQUEAN SEGUIDOS / Y EL UNO SALE SOLO AL TIRO | 2 clears to the right corner; 5 (left) and 4 (right) set screens at the top; 1 runs from the right wing around the outside of both screens to the left wing; pass 3 -> 1; shot |
| 11.5-15.3 | OPCIÓN 3 / DEFENSOR DEL CINCO CAMBIA PARA TAPAR / EL CINCO CONTINÚA / Y SE QUEDA SOLO | 1 comes off again; 5's defender steps out toward 1; 5 dives down the lane; pass 3 -> 5 inside |
| 15.3-16.8 | GUÁRDALA PARA EL PRÓXIMO PARTIDO | final frame |
| 16.8-19.4 | (end card of the source account) | |

## 3. Player identification (stable for the whole project)

Board numbers are used directly as the tactical ids (the board already numbers 1-5). Defenders: X# guards O#.

| id | board | start (owner m, x left -, y from baseline) | role |
|---|---|---|---|
| O3 | 3 | (-3.00, -0.55), out of bounds, left of the basket | inbounder, makes every pass |
| O5 | 5 | (-3.40, 4.10), left mid-post | screens for 2, then second screen of the stagger, then the read-3 scorer |
| O2 | 2 | (-5.20, 7.60), deep left wing | read-1 cutter, then clears to the right corner |
| O4 | 4 | (0.60, 7.20), top of the key | first screen of the stagger |
| O1 | 1 | (6.30, 4.40), right wing | read-2 shooter (left wing) |
| X1..X5 | red symbols | basket side of each man; X3 on the court facing the thrower | man-to-man |

## 4. Classified conclusions

| # | conclusion | class |
|---|---|---|
| 1 | Formation 3 inbounder left of the basket, 5 left post, 2 deep left wing, 4 top, 1 right wing | OBSERVED |
| 2 | Defence is man-to-man (one red symbol next to each attacker, the switch is explicitly captioned) | OBSERVED (system) / INFERRED (exact spots) |
| 3 | Read 1: 5 screens 2's defender, 2 cuts to the rim, 3 -> 2, layup | OBSERVED |
| 4 | Read 2: 2 clears through to the right; 4 and 5 screen back to back (stagger) for 1, who runs over the top to the left wing; 3 -> 1, shot | OBSERVED |
| 5 | Read 3: 5's defender switches out onto 1; 5 keeps going to the rim; 3 -> 5 | OBSERVED |
| 6 | Why read 1 is not open (the "si no" case): not shown. E2A version: X5 steps into the lane to help on the cut | INFERRED (Class C design) |
| 7 | Whether the shot in read 2 is a three: the catch is drawn on the left wing near the arc | INFERRED: E2A places the catch 7.06 m from the basket, behind the arc |
| 8 | Name of the play / club | UNRESOLVED: descriptive English title used |
| 9 | Ruleset | INFERRED FIBA (Spanish source); FIBA rules applied: throw-in released within 5 s, thrower stays out of bounds and does not move > 1 m laterally (art. 17), legal screens (art. 33.7) |

## 5. Decisive tactical mechanism

**The screener is the hidden threat.** O5 screens twice (for O2, then for O1). Every read is a defensive decision:
read 1 = X2 caught on the back screen; read 2 = X5 stays home, X1 trails through two screens, O1 open on the wing;
read 3 = X5 switches out to stop O1's shot, so nobody is left with O5 on his way to the rim. Takeaway line:
"Every screen here creates a second threat."

## 6. Sources

- Reference board (above): observed.
- FIBA Official Basketball Rules 2024 art. 17 (throw-in) and 33.7 (screening): principles as already cited in the E2A specs
  (`tactical/specs/_gen-hidden-layup-v3.py`). **Not re-verified live today.**
- drillsandplays.com "Fondo Lado 2" (candidate named in the brief): **not reachable** from this session (DNS blocked);
  not used, the play was identified from the footage only.

## 7. Unresolved / limits

- Defender positions are drawn schematically in the board; exact spots and timings are E2A design (Class C).
- The board is 2D: it gives no body mechanics. Footwork, catch and finish come from the validated E2A motion library
  (FBCV V4 catch-to-finish timing, method A).
