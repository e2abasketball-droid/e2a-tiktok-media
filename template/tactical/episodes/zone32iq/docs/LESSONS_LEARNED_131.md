# LESSONS_LEARNED_131: observable problems in the 1-3-1 Basketball IQ V1

Source: delivered master `/mnt/project-files/tactical-studio/zone-131-iq/e2a-how-to-beat-131-zone-v1-master.mp4`
(35.25 s), its episode JSON (`z131iq/build/fit-M.json`), spans (`build/spans-M.json`), validator output and QC.
The owner said the result was not satisfactory and did not give reasons. This file lists only problems that can be
seen or measured in the render. It does not guess why the owner was unhappy.

| # | Observable problem | Evidence |
|---|---|---|
| 1 | A third of the video is frozen | 5 frozen spans: 1.62–2.84, 9.81–10.86, 11.06–13.66, 25.45–29.39, 29.59–32.90 s = 12.1 s of 35.25 s (34 %). The 2-3 had 27 % |
| 2 | The last 2.25 s are a dark end card | Mean luma 27/255 from 33.0 s to the end (the 2-3 ends on the court at luma ≈137) |
| 3 | It is 6.5 s longer than the 2-3 for one fewer read | 35.25 s with 2 reads vs 28.79 s with 3 reads |
| 4 | The first sentence refers to the picture, not to a viewer problem | "One defender can't cover both of these." (needs the image to make sense; the 2-3 opened with an imperative) |
| 5 | The title is not visible on frame 0 | Frame 0 shows only the stamp; "BEAT THE 1-3-1 ZONE" reveals over the first ~0.5 s |
| 6 | The basket and paint leave the frame in the oblique shots | In the hook and read shots (pitch 56–58, yaw −30/−40, fov 50–52) the hoop sits at, or past, the left edge (contact sheet: at the edge at 0.6 s, out of frame at 14 s) |
| 7 | The first scoring action comes late | The corner three is released after ~17 s |
| 8 | Two reads with a rewind make the story more complex | "SAME ACTION. DIFFERENT READ." stamp + a second branch + a two-line recap |
| 9 | Up to three text layers at once | Section label + chip + subtitles on screen together in read A and read B (e.g. 17–18.5 s) |
| 10 | The arrow glyph falls back to another font | "STAY INSIDE → CORNER" in the recap: Anton has no "→", so the arrow renders thin in a fallback font |
| 11 | Read B's help is not decisive | Validator: in read B the nearest helper (X2) is 1.23 m from the finisher at the catch; the finish is open but not by a wide margin |
| 12 | The loudness sits at the edge of tolerance | −15.0 LUFS / −1.4 dBTP (official −14 ±1 LU); the limiter was already working on voice peaks |
| 13 | A player fell to the floor during production (fixed before delivery) | O5 sat on the floor in read B (pelvis 0.09 m) because the layup came < 0.6 s after the catch. Found late; fixed by catching on the move with the layup 0.65 s after the catch |
| 14 | Arena lights appeared as white floor blobs in off-centre overheads (fixed before delivery) | Seen in diagnostic A and the recap; fixed by centring the overhead (pitch 10, fov 74, dist ~19) |

## Rules for the 3-2 (taken from the list above)

- Keep frozen time under ~15 % (one short freeze at the commitment and none during the rotation; the replay runs in motion).
- End on the court with the takeaway and the logo; no dark end card.
- 30–35 s, one continuous scoring action, one replay.
- First sentence works without the picture; the title is readable at frame 0.
- Fit every shot so the hoop and paint stay inside the frame.
- Score (the layup) before ~22 s.
- At most two text layers at once (one graphic label + subtitles).
- No "→" in Anton text.
- Measure the help commitment and the passing window in the simulation before writing the script.
- Mix at −14 LUFS without audible limiting; if that is not possible, report.
- Layup at least 0.65 s after the catch, no very short one-step moves, centred overheads.
