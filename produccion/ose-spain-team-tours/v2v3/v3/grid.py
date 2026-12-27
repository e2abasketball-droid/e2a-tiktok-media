import cv2, numpy as np, subprocess, sys
seg, n, y0, y1 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
f = subprocess.run(['ffmpeg','-v','error','-i',f'/tmp/ose2/pic3/{seg}.mp4','-vf',f'select=eq(n\\,{n})','-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
im = np.frombuffer(f,np.uint8).reshape(1920,1080,3).copy()
for x in range(0,1080,50): cv2.line(im,(x,0),(x,1919),(0,255,0) if x%100==0 else (0,110,0),1)
for y in range(0,1920,50): cv2.line(im,(0,y),(1079,y),(0,255,0) if y%100==0 else (0,110,0),1)
for x in range(0,1080,100):
    for yy in range(y0+40, y1, 300): cv2.putText(im,str(x),(x+3,yy),0,0.9,(255,255,0),2)
for y in range(0,1920,100): cv2.putText(im,str(y),(5,y-5),0,0.9,(255,255,0),2)
cv2.imwrite(f'/tmp/ose2/sheets/grid_{seg}_{n}.jpg', cv2.cvtColor(im[y0:y1], cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 85])
