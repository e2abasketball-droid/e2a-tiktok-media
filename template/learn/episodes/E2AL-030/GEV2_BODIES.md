# E2AL-030 bodies on Graphics Engine V2.1 (baseline, 24 Dec 2026)

`OMP_NUM_THREADS=1 python3 ../tools/gev2/bodies.py e2al30-<play> --out /tmp/gev2-030/anim` (from template/), about 50 s per
play, 14 plays about 12 min on 4 cores. Output lives in /tmp (not durable): rebuild with the same loop.

Reading:
- "final ball errors" 1-4 per play (pnr and mismatch 4). Need the bridge / QC to show if any is visible.
- Overlapping bodies: straight 19 frames (the play behind 30 of 60 shots), mismatch 10, m-force 10, fade 9, slip 8,
  m-moving 8, m-angle 4, m-early 4, curl1 3, pnr 2; curl2, toplock, m-close, m-blind 0. Check those moments in stills.
- "O5 on X2: trunk gap +2.8 m" in straight/curl/pnr/m-moving is a judge artifact (plays carry no `screens` list, so the
  judge picks its own contact moment): measured on the tracks, X2 passes 0.56 m from O5 in straight (5.4 s) and 0.78 m in
  curl2. In fade X2 stays 2.5 m from O5 on purpose (he cheats under: that is the read). m-early's O4 gap is the taught
  mistake. No basketball change made.

Raw log:
```
=== curl1
   v33    ball errors 5
   m2     ball errors 4
   final  ball errors 3
   basketball  2 contests, lowest hand +0.50 m over the shoulder, closest body 0.68 m; handler hips - of standing; 2 screens; 3 frames of overlapping bodies
   screen      O4 on X2: trunk gap at the contact +17.3 cm, trunks touch 0.00 s, bodies 0.13 s
   screen      O5 on X2: trunk gap at the contact +282.0 cm, trunks touch 0.00 s, bodies 0.00 s
=== curl2
   v33    ball errors 3
   m2     ball errors 4
   final  ball errors 3
   basketball  1 contests, lowest hand +0.55 m over the shoulder, closest body 1.04 m; handler hips - of standing; 2 screens; 0 frames of overlapping bodies
   screen      O4 on X2: trunk gap at the contact +2.2 cm, trunks touch 0.10 s, bodies 0.10 s
   screen      O5 on X2: trunk gap at the contact +278.6 cm, trunks touch 0.00 s, bodies 0.00 s
=== fade
   v33    ball errors 2
   m2     ball errors 3
   final  ball errors 1
   basketball  no defender within 2 m of a shot; handler hips - of standing; 3 screens; 9 frames of overlapping bodies
   screen      O4 on X2: trunk gap at the contact -10.8 cm, trunks touch 0.03 s, bodies 0.07 s
   screen      O5 on X2: trunk gap at the contact +276.2 cm, trunks touch 0.00 s, bodies 0.00 s
=== toplock
e2al30-toplock       {"v33": 2.3, "m2": 4.2, "ball": 23.9, "judges": 1.5}
   v33    ball errors 7
   m2     ball errors 5
   final  ball errors 3
   basketball  1 contests, lowest hand +0.53 m over the shoulder, closest body 0.63 m; handler hips - of standing; 2 screens; 0 frames of overlapping bodies
=== slip
   v33    ball errors 3
   m2     ball errors 3
   final  ball errors 2
   basketball  no defender within 2 m of a shot; handler hips - of standing; 2 screens; 8 frames of overlapping bodies
   screen      O4 on X2: trunk gap at the contact +1.3 cm, trunks touch 0.07 s, bodies 0.07 s
   screen      O5 on X4: trunk gap at the contact -1.4 cm, trunks touch 0.20 s, bodies 0.40 s
=== pnr
   m2     ball errors 14
   final  ball errors 4
   basketball  1 contests, lowest hand +0.56 m over the shoulder, closest body 0.73 m; handler hips 0.82 of standing; 3 screens; 2 frames of overlapping bodies
   screen      O4 on X2: trunk gap at the contact +18.3 cm, trunks touch 0.00 s, bodies 0.10 s
   screen      O5 on X2: trunk gap at the contact +289.5 cm, trunks touch 0.00 s, bodies 0.00 s
   screen      O5 on X2: trunk gap at the contact -0.2 cm, trunks touch 0.63 s, bodies 0.70 s
=== mismatch
   v33    ball errors 6
   m2     ball errors 9
   final  ball errors 4
   basketball  1 contests, lowest hand +0.53 m over the shoulder, closest body 0.50 m; handler hips - of standing; 2 screens; 10 frames of overlapping bodies
   screen      O4 on X2: trunk gap at the contact +25.8 cm, trunks touch 0.00 s, bodies 0.20 s
   screen      O5 on X4: trunk gap at the contact +7.9 cm, trunks touch 0.00 s, bodies 0.30 s
=== m-close
e2al30-m-close       {"v33": 3.8, "m2": 7.6, "ball": 33.9, "judges": 1.7}
   v33    ball errors 0
   m2     ball errors 1
   final  ball errors 1
   basketball  no defender within 2 m of a shot; handler hips - of standing; 2 screens; 0 frames of overlapping bodies
   screen      O4 on X2: trunk gap at the contact +11.2 cm, trunks touch 0.07 s, bodies 0.10 s
=== m-angle
e2al30-m-angle       {"v33": 3.6, "m2": 9.0, "ball": 33.1, "judges": 2.3}
   v33    ball errors 1
   m2     ball errors 2
   final  ball errors 1
   basketball  no defender within 2 m of a shot; handler hips - of standing; 2 screens; 4 frames of overlapping bodies
   screen      O5 on X2: trunk gap at the contact +15.4 cm, trunks touch 0.00 s, bodies 0.23 s
=== m-moving
   m2     ball errors 4
   final  ball errors 1
   basketball  no defender within 2 m of a shot; handler hips - of standing; 3 screens; 8 frames of overlapping bodies
   screen      O4 on X2: trunk gap at the contact +18.5 cm, trunks touch 0.07 s, bodies 0.17 s
   screen      O5 on X2: trunk gap at the contact +280.7 cm, trunks touch 0.00 s, bodies 0.00 s
   screen      O5 on X2: trunk gap at the contact +4.7 cm, trunks touch 0.00 s, bodies 0.20 s
=== m-early
   v33    ball errors 1
   m2     ball errors 2
   final  ball errors 1
   basketball  no defender within 2 m of a shot; handler hips - of standing; 2 screens; 4 frames of overlapping bodies
   screen      O4 on X2: trunk gap at the contact +256.8 cm, trunks touch 0.00 s, bodies 0.00 s
   screen      O5 on X2: trunk gap at the contact +6.9 cm, trunks touch 0.07 s, bodies 0.07 s
=== m-blind
e2al30-m-blind       {"v33": 4.1, "m2": 6.0, "ball": 34.3, "judges": 1.7}
   v33    ball errors 1
   m2     ball errors 4
   final  ball errors 1
   basketball  no defender within 2 m of a shot; handler hips - of standing; 2 screens; 0 frames of overlapping bodies
=== m-force
   v33    ball errors 2
   m2     ball errors 4
   final  ball errors 1
   basketball  1 contests, lowest hand +0.51 m over the shoulder, closest body 0.28 m; handler hips - of standing; 2 screens; 10 frames of overlapping bodies
   screen      O4 on X2: trunk gap at the contact +3.3 cm, trunks touch 0.00 s, bodies 0.47 s
   screen      O5 on X4: trunk gap at the contact +3.1 cm, trunks touch 0.00 s, bodies 0.23 s
```
