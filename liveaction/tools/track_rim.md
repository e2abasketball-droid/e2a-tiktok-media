# Rim tracking (OpenCV template matching)
1. Pick a frame where the backboard is sharp and note a box around it (x,y,w,h) and the rim centre offset inside that box.
2. For each frame: `cv2.matchTemplate(gray, template, TM_CCOEFF_NORMED)`, take the max location, and add the offset to get the rim centre.
3. Accept only if every frame scores ≥ 0.85; otherwise don't use tracked graphics.
4. Save `[{f,x,y,score}]` JSON next to the timeline and reference it in `rimZoom.track`.
Used for IMG_0642 (s17): template 210×220 at (375,525) on segment frame 40, offset (65,180).
