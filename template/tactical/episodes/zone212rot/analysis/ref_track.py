import sys, json, numpy as np, cv2
from scipy import ndimage
cap=cv2.VideoCapture(sys.argv[1]); out=[]; i=0
while True:
    ok,f=cap.read()
    if not ok: break
    f=f[120:760].astype(int); B,G,R=f[...,0],f[...,1],f[...,2]
    red=(R>130)&(G<90)&(B<70)&(R-G>90)
    ball=(R>190)&(G>85)&(G<160)&(B<110)&(R-G>60)
    grn=(G>R+35)&(G>B+35)
    def blobs(m,mn):
        m=ndimage.binary_opening(m,iterations=1)
        lab,n=ndimage.label(m); res=[]
        for k,sl in enumerate(ndimage.find_objects(lab)):
            area=(lab[sl]==k+1).sum()
            if area>=mn:
                cy,cx=ndimage.center_of_mass(lab==k+1); res.append([round(cx,1),round(cy+120,1),int(area)])
        return res
    out.append({'f':i,'red':blobs(red&~ball,120),'grn':blobs(grn,120),'ball':blobs(ball,40)}); i+=1
json.dump(out,open(sys.argv[2],'w'))
print(i, out[0])
