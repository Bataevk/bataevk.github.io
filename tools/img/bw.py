import glob,numpy as np
from PIL import Image,ImageFilter,ImageDraw
S='./'  # folder with the source photos; they are not in the repo
rng=np.random.default_rng(4)
def cut(src,mask,box,k,out,gamma,lo,hi,fix=None):
    im=Image.open(S+src).convert('RGB'); m=Image.open(S+mask).convert('L').resize(im.size)
    if fix: ImageDraw.Draw(m).polygon(fix,fill=0)
    sz=(round((box[2]-box[0])*k),round((box[3]-box[1])*k))
    g=im.crop(box).convert('L').resize(sz,Image.LANCZOS).filter(ImageFilter.UnsharpMask(3,70,2))
    g=np.asarray(g).astype(np.float32)/255
    g=np.clip((g-lo)/(hi-lo),0,1)**gamma
    g=.035+.93*g
    n=Image.fromarray(rng.normal(128,38,(sz[1],sz[0])).clip(0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.7))
    g=np.clip(g+(np.asarray(n).astype(np.float32)/255-.5)*.16*(.35+g),0,1)
    a=m.crop(box).resize(sz,Image.LANCZOS).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
    rgb=np.stack([g*1.0,g*.975,g*.94],-1)
    o=Image.fromarray(np.dstack([(rgb*255).astype(np.uint8),np.asarray(a)]),'RGBA'); o.save(S+out+'.webp',quality=86,method=6); print(out,o.size); return o
if __name__=='__main__':
    ms=max(glob.glob(S+'msit-*.png'),key=lambda f:np.asarray(Image.open(f)).astype(float).sum())
    m=np.asarray(Image.open(ms))>127; ys,xs=np.where(m); print(m.shape,xs.min(),xs.max(),ys.min(),ys.max())
    a=cut('sit.jpg',ms.split('/')[-1],(225,555,1000,1262),1.8,'fig-sit',.62,.02,.62)
    b=cut('back.jpg','mask-1.png',(580,850,1092,1996),1.5,'fig-back',.62,.02,.62,[(560,1040),(752,1040),(748,1086),(716,1108),(692,1131),(676,1156),(664,1192),(652,1232),(645,1262),(560,1262)])
    c=Image.open(S+'old-sticker.webp').convert('RGBA'); print('old',c.size)
    W=Image.new('RGB',(1800,800),(13,12,11)); d=ImageDraw.Draw(W)
    for x,o in ((0,a),(760,b),(1250,c.crop((0,0,820,1150)))):
        d.ellipse((x+60,120,x+640,700),fill=(255,75,20)); o=o.copy(); o.thumbnail((720,760)); W.paste(o,(x+20,800-o.height),o)
    W.save(S+'figs.jpg',quality=90)
