# Biblioteca de cámaras

`"camera": {"use": "CAM_05", "side": "left", "mm": 30}`. Focal en mm sobre sensor de 36 mm; vale igual en 16:9 y 9:16.

| Id | Cámara | Uso |
|---|---|---|
| CAM_01 | Broadcast | el punto completo |
| CAM_02 | Cenital táctica | posiciones y ángulos (`angle: 90` tumba la pista en 16:9) |
| CAM_03 | Vista del jugador | lo que ve |
| CAM_04 | Seguimiento de bola | vuela detrás |
| CAM_05 | Cristal | reflejos y rebotes |
| CAM_06 | Ángulo bajo | pies y potencia |
| CAM_07 | Órbita | presentar lugar o jugador |
| CAM_08 | Impacto | contacto en pala, césped o cristal |
| CAM_09 | Bullet time | el tiempo se para, la cámara gira |
| CAM_10 | Isométrica táctica | pizarra sin fuga |
| CAM_11 | Sobre el hombro | la decisión |
| CAM_12 | Lateral técnica | el gesto |

Parámetros: `target` (`S1`, `ball`, `S1.racket`, `S1.head` o punto), `mm`, `mmTo`, `dist`, `height`, `angle`, `sweep`, `side`, `lead`.
Ayudas del plano: `keep` (puntos que deben verse), `calm` (suavizado, s), `focus` (enfoque), `hide` (paredes que estorban), `free` (sin evitar obstáculos), `shadow` (sombra más fina en un primer plano). También valen claves libres en `cam`, unidas con spline.
