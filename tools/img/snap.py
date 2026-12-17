import numpy as np, os
from PIL import Image
S='./'
a=np.asarray(Image.open(S+'back-glitch.webp').convert('RGBA')).astype(np.int32)
P=np.array([[13,12,11],[255,74,28],[246,241,233],[134,43,20]])   # ink, accent, white, one in-between
i=((a[...,None,:3]-P)**2).sum(-1).argmin(-1); lv=np.clip(np.round(a[...,3]/85),0,3).astype(int)
idx=np.where(lv==0,0,1+i*3+(lv-1)).astype(np.uint8)
pal=[0,0,0]; tr=[0]
for c in P:
    for l in (85,170,255): pal+=list(map(int,c)); tr.append(l)
im=Image.fromarray(idx,'P'); im.putpalette(pal); im.save('back-glitch.png',transparency=bytes(tr),optimize=True); print(os.path.getsize('back-glitch.png')//1024,'KB')
