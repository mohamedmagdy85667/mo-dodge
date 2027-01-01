from PIL import Image, ImageDraw
import numpy as np, os, random
W,H=1600,2800
themes={"classic":((4,14,28),(0,105,116),(20,235,210)),"road":((7,15,29),(25,70,95),(60,205,255)),"neon":((14,4,32),(82,20,132),(255,55,190)),"lava":((31,5,4),(135,34,8),(255,165,38))}
y=np.linspace(0,1,H,dtype=np.float32)[:,None,None]
x=np.linspace(0,1,W,dtype=np.float32)[None,:,None]
out_dir="app/src/main/assets/assets"
os.makedirs(out_dir,exist_ok=True)
for index,(name,(top,mid,glow)) in enumerate(themes.items()):
    rng=np.random.default_rng(500+index)
    base=np.array(top,dtype=np.float32)[None,None,:]*(1-y)+np.array(mid,dtype=np.float32)[None,None,:]*y
    light=np.maximum(0,1-np.abs(x-.5)/.62)*np.maximum(0,1-np.abs(y-.43)/.55)
    base=np.broadcast_to(base,(H,W,3)).copy()
    base+=(np.array(glow,dtype=np.float32)-np.array(mid,dtype=np.float32))[None,None,:]*light*.22
    base+=rng.normal(0,3,(H,W,1)).astype(np.float32)
    image=Image.fromarray(np.clip(base,0,255).astype(np.uint8),"RGB")
    draw=ImageDraw.Draw(image); random.seed(index+500); xx=0
    while xx<W:
        bw=random.randint(55,135); bh=random.randint(180,650); yy=int(H*.57-bh)
        draw.rectangle((xx,yy,xx+bw,int(H*.64)),fill=tuple(int(v*.75) for v in mid),outline=glow,width=2)
        for wy in range(yy+24,int(H*.62),40):
            for wx in range(xx+12,xx+bw-8,25):
                if random.random()<.33: draw.rectangle((wx,wy,wx+7,wy+12),fill=glow)
        xx+=bw+random.randint(8,20)
    draw.polygon([(W*.43,H*.57),(W*.57,H*.57),(W*1.1,H),(W*-.1,H)],fill=(3,7,14),outline=glow)
    draw.line([(W*.43,H*.57),(W*-.1,H)],fill=glow,width=8)
    draw.line([(W*.57,H*.57),(W*1.1,H)],fill=glow,width=8)
    for n in range(9):
        t=(n+1)/9; yy=H*.59+t*t*H*.4; half=12+t*90
        draw.rounded_rectangle((W/2-half,yy,W/2+half,yy+12+t*22),radius=8,fill=glow)
    for _ in range(1700):
        px=random.randrange(W); py=random.randrange(int(H*.55)); r=random.choice((1,1,2,3))
        draw.ellipse((px-r,py-r,px+r,py+r),fill=(185,245,255))
    image.save(os.path.join(out_dir,name+".webp"),"WEBP",quality=92,method=6)
