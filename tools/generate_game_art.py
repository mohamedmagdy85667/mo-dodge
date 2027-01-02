from PIL import Image, ImageDraw, ImageFilter
import numpy as np, os, random
W,H=2048,3584
themes={
 "classic":((4,14,28),(0,105,116),(20,235,210)),
 "road":((7,15,29),(25,70,95),(60,205,255)),
 "neon":((14,4,32),(82,20,132),(255,55,190)),
 "lava":((31,5,4),(135,34,8),(255,165,38)),
 "space":((2,4,24),(20,28,88),(118,105,255)),
 "ice":((4,24,42),(35,112,145),(135,238,255)),
 "forest":((3,22,15),(18,83,51),(95,255,158)),
 "cyber":((18,5,24),(91,20,70),(255,92,156)),
}
out_dir="app/src/main/assets/assets"
os.makedirs(out_dir,exist_ok=True)
y=np.linspace(0,1,H,dtype=np.float32)[:,None,None]
x=np.linspace(0,1,W,dtype=np.float32)[None,:,None]
for index,(name,(top,mid,glow)) in enumerate(themes.items()):
 rng=np.random.default_rng(500+index)
 base=np.array(top,dtype=np.float32)[None,None,:]*(1-y)+np.array(mid,dtype=np.float32)[None,None,:]*y
 light=np.maximum(0,1-np.abs(x-.5)/.62)*np.maximum(0,1-np.abs(y-.43)/.55)
 base=np.broadcast_to(base,(H,W,3)).copy()
 base+=(np.array(glow,dtype=np.float32)-np.array(mid,dtype=np.float32))[None,None,:]*light*.28
 base+=rng.normal(0,5,(H,W,1)).astype(np.float32)
 image=Image.fromarray(np.clip(base,0,255).astype(np.uint8),"RGB")
 draw=ImageDraw.Draw(image); random.seed(index+500)
 if name=="space":
  draw.ellipse((W*.60,H*.12,W*.98,H*.38),fill=(47,42,116),outline=glow,width=12)
  draw.ellipse((W*.55,H*.19,W*1.02,H*.32),outline=(174,151,255),width=9)
  for _ in range(24):
   px=random.randrange(W); py=random.randrange(int(H*.58)); r=random.randint(4,15)
   draw.ellipse((px-r,py-r,px+r,py+r),fill=(150,170,255))
 if name=="ice":
  for _ in range(75):
   px=random.randrange(W); py=random.randrange(int(H*.68)); length=random.randint(45,240)
   draw.line((px,py,px+random.randint(-50,50),py+length),fill=(105,205,235),width=random.randint(2,7))
 if name=="forest":
  for side in (0,1):
   for _ in range(45):
    px=random.randrange(int(W*.32)) if side==0 else random.randrange(int(W*.68),W)
    py=random.randrange(int(H*.25),H); hh=random.randint(90,420); ww=random.randint(35,120)
    draw.polygon([(px,py-hh),(px-ww,py+30),(px+ww,py+30)],fill=(4,35,28),outline=glow)
 if name=="cyber":
  for yy in range(int(H*.12),int(H*.62),95): draw.line((0,yy,W,yy),fill=(105,35,100),width=3)
  for xx in range(0,W,130): draw.line((xx,int(H*.12),xx,int(H*.62)),fill=(105,35,100),width=2)
 xx=0
 while xx<W:
  bw=random.randint(65,155); bh=random.randint(220,850); yy=int(H*.57-bh)
  draw.rectangle((xx,yy,xx+bw,int(H*.64)),fill=tuple(int(v*.70) for v in mid),outline=glow,width=3)
  for wy in range(yy+28,int(H*.62),48):
   for wx in range(xx+14,xx+bw-10,29):
    if random.random()<.38: draw.rectangle((wx,wy,wx+9,wy+15),fill=glow)
  xx+=bw+random.randint(10,24)
 draw.polygon([(W*.43,H*.57),(W*.57,H*.57),(W*1.1,H),(W*-.1,H)],fill=(3,7,14),outline=glow)
 draw.line([(W*.43,H*.57),(W*-.1,H)],fill=glow,width=10)
 draw.line([(W*.57,H*.57),(W*1.1,H)],fill=glow,width=10)
 for n in range(11):
  t=(n+1)/11; yy=H*.59+t*t*H*.4; half=14+t*110
  draw.rounded_rectangle((W/2-half,yy,W/2+half,yy+14+t*25),radius=9,fill=glow)
 for _ in range(2600):
  px=random.randrange(W); py=random.randrange(int(H*.55)); r=random.choice((1,1,2,3,4))
  draw.ellipse((px-r,py-r,px+r,py+r),fill=(185,245,255))
 image=image.filter(ImageFilter.GaussianBlur(0.25))
 image.save(os.path.join(out_dir,name+".webp"),"WEBP",quality=95,method=6)
