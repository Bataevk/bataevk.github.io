# Makes the glitch frames of the two cut-outs and the photocopy textures.
# Run: uv run --with numpy --with pillow python glitch.py
import numpy as np
from PIL import Image,ImageFilter
S='./'  # folder with the source photos; they are not in the repo
BG=np.array([13,12,11])
def blur(a,r): return np.asarray(Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32)/255

def copy_tone(g,rng,c=1.35):            # photocopy: hard contrast and coarse grain
    g=np.clip((g-.5)*c+.5,0,1)
    n=blur(rng.random(g.shape).astype(np.float32),.8)-.5
    return np.clip(g+n*.55*(.25+g),0,1)

def frames(g,al,acc,pad,slices,seed,fray_from=None,scan=None,n=3):
    """slices: per frame a list of (y0,y1,dx). fray_from: below this row the right edge breaks into streaks."""
    h,w=g.shape; out=[]
    for f in range(n):
        rng=np.random.default_rng(seed+f)
        G=np.zeros((h,w+2*pad),np.float32); A=np.zeros_like(G); C=np.zeros_like(G)
        G[:,pad:pad+w]=g; A[:,pad:pad+w]=al; C[:,pad:pad+w]=acc
        if fray_from:
            y=fray_from
            while y<h:
                t=int(rng.integers(3,16)); L=int(max(0,rng.normal(70,80))); x=pad+w-int(rng.integers(0,60))
                A[y:y+t,x:]=0
                if L: A[y:y+t,x:x+L]=1; G[y:y+t,x:x+L]=rng.choice([.04,.04,.04,.9])
                y+=t
        for y0,y1,dx in slices[f]:
            for M in (G,A,C): M[y0:y1]=np.roll(M[y0:y1],dx,axis=1)
            # smear: the edge of the slice is dragged out into scanlines
            row=A[(y0+y1)//2]>.5
            if row.any():
                xs=np.where(row)[0]; e=xs[-1] if dx>0 else xs[0]; L=int(abs(dx)*1.6)+40
                for y in range(y0,y1,5):
                    l=int(L*rng.uniform(.3,1)); a,b=(e-4,min(e+l,w+2*pad)) if dx>0 else (max(e-l,0),e+4)
                    A[y:y+3,a:b]=1; G[y:y+3,a:b]=rng.choice([.05,.5,.92]); C[y:y+3,a:b]=0
        if scan:                         # a vertical zone printed in scanlines
            x0,x1=pad+scan[0],pad+scan[1]; A[::5,x0:x1]*=.15; A[1::5,x0:x1]*=.15
        rgb=np.stack([G,G*.98,G*.95],-1)*(255-13)+13
        rgb=rgb*(1-C[...,None])+np.array([255,74,28])*C[...,None]
        out.append(np.dstack([rgb.clip(0,255),A*255]).astype(np.uint8))
    return out

def sheet(fr,name,w):
    h,W=fr[0].shape[:2]; H=round(h*w/W); s=Image.new('RGBA',(w*len(fr),H))
    for i,f in enumerate(fr): s.paste(Image.fromarray(f,'RGBA').resize((w,H),Image.LANCZOS),(i*w,0))
    s.save(S+name,quality=84,method=6); print(name,s.size)

def ink(src,box,size,name,seed,bias=.0,r=22,flip=False):
    rng=np.random.default_rng(seed); im=Image.open(S+src).convert('L').crop(box).resize(size,Image.LANCZOS)
    g=np.asarray(im).astype(np.float32)/255; g=(g-g.min())/(g.max()-g.min()+1e-6); d=blur(g,r)-g
    n=blur(rng.random(g.shape).astype(np.float32),1)-.5; big=blur(blur(rng.random((size[1]//40+1,size[0]//40+1)).astype(np.float32),.6),0)
    big=np.asarray(Image.fromarray((big*255).astype(np.uint8)).resize(size,Image.BICUBIC)).astype(np.float32)/255-.5
    a=(d+n*.16+big*.10+bias>0).astype(np.float32)
    # torn roller edge
    for k in range(0,size[1],4):
        l,rr=rng.integers(0,12,2); a[k:k+4,:l]=0; a[k:k+4,size[0]-rr:]=0
    # two flat tones pack far smaller than a soft alpha channel
    im=Image.fromarray((a>.5).astype(np.uint8),'P'); im.putpalette([0,0,0]+list(BG)); im.save(S+name,transparency=0,optimize=True,bits=1); print(name,size)


if __name__=='__main__':
    rng=np.random.default_rng(1)
    a=np.asarray(Image.open(S+'old-sticker.webp').convert('RGBA').crop((0,0,820,1180))).astype(np.float32)/255
    r,gg,b,al=[a[...,i] for i in range(4)]
    rho=np.clip((r-(gg+b)/2)/.75,0,1); g=np.minimum(gg,b)*(1+.85*rho)   # the red tint sits in R only, the real hair is intact in G and B
    acc=((np.arange(a.shape[0])[:,None]>620)*rho)
    m=Image.fromarray((al*255).astype(np.uint8)); P=60; big=Image.new('L',(m.width+P,m.height+P),0); big.paste(m,(0,P//2)); d=np.asarray(big).copy(); d[:,m.width:]=d[:,m.width-1:m.width]; d[m.height+P//2:]=d[m.height+P//2-1]
    e=Image.fromarray(d)
    for _ in range(9): e=e.filter(ImageFilter.MinFilter(5))          # the old white outline goes away
    al2=blur(np.asarray(e).astype(np.float32)/255,1)[P//2:P//2+a.shape[0],:a.shape[1]]
    # the old white outline also filled the gaps under the ears, where shrinking the edge cannot reach it
    M=((al>.5)&~((np.minimum(np.minimum(r,gg),b)>.62)&(rho<.12))).astype(np.uint8)*255; M[:215]=np.where(al[:215]>.02,255,0); M[500:]=255
    from PIL import ImageDraw
    F=Image.fromarray(M).copy(); ImageDraw.floodfill(F,(2,320),128); ImageDraw.floodfill(F,(F.width-3,320),128)
    gap=np.asarray(F)==128; gap=np.asarray(Image.fromarray((gap*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7)))>127; gap[:215]=False; gap[500:]=False
    al2=np.minimum(al2,1-blur(gap.astype(np.float32),1))
    g=copy_tone(np.clip(g,0,1)**.85,rng)
    sl=[[(58,92,46),(560,592,-70),(700,748,64),(1010,1040,-50)],
        [(58,92,-34),(620,644,84),(820,880,-72),(1010,1040,70)],
        [(80,112,-56),(520,548,60),(748,784,-40),(930,950,120)]]   # never across the face (rows 140-470)
    fr=frames(g,al2,acc,220,sl,10,fray_from=545); sheet(fr,'me-glitch.webp',1000)
    # footer figure: head and shoulders, a hard two-tone print in red instead of a soft photo
    k=Image.open(S+'fig-back.webp').convert('RGBA').crop((0,0,768,640)); k=k.resize((k.width*2,k.height*2),Image.LANCZOS); q=np.asarray(k).astype(np.float32)/255
    L=q[...,0]; L=np.clip((blur(L,1.2)-.07)/.30,0,1)**.62; hh,ww=L.shape; yy,xx=np.mgrid[0:hh,0:ww]
    c=11; scr=(np.cos((xx+yy)*np.pi*2/c/1.414)+np.cos((xx-yy)*np.pi*2/c/1.414))/4+.5
    tone=(L>scr*.92+.04)
    A=blur((q[...,3]>.55).astype(np.float32),1.5)
    def red(dark,light):
        return np.where(tone[...,None],np.array(light),np.array(dark)).astype(np.float32)
    base=red([13,12,11],[255,74,28]); pad=220; out=[]
    sb=[[(150,190,70),(760,820,-110),(1100,1140,90)],[(150,190,-80),(620,650,150),(1000,1060,-90)],[(250,290,90),(820,880,110),(1180,1230,-140)]]
    for f in range(3):
        R=np.zeros((hh,ww+2*pad,4),np.float32); R[:,pad:pad+ww,:3]=base; R[:,pad:pad+ww,3]=A*255
        r2=np.random.default_rng(70+f)
        for y0,y1,dx in sb[f]:
            R[y0:y1]=np.roll(R[y0:y1],dx,axis=1); row=R[(y0+y1)//2,:,3]>128; xs=np.where(row)[0]; e=xs[-1] if dx>0 else xs[0]
            for y in range(y0,y1,9):
                l=int((abs(dx)*1.5+40)*r2.uniform(.3,1)); a0,b0=(e-6,min(e+l,ww+2*pad)) if dx>0 else (max(e-l,0),e+6)
                R[y:y+5,a0:b0,:3]=[255,74,28] if r2.random()<.6 else [246,241,233]; R[y:y+5,a0:b0,3]=255
        out.append(R.clip(0,255).astype(np.uint8))
    sheet(out,'back-glitch.webp',900)
    ink('sit.jpg',(0,1380,700,1990),(760,660),'ink-rock.png',3,.02)
    ink('back.jpg',(0,1300,560,1990),(620,764),'ink-stones.png',4,.0)
    ink('sit.jpg',(0,120,1126,560),(1100,430),'ink-sky.png',5,-.03,40)
    ink('back.jpg',(0,960,570,1260),(760,400),'ink-beach.png',6,.02,10)
