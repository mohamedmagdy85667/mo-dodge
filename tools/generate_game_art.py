from PIL import Image, ImageDraw
import os, random
W, H = 1600, 2800
themes = {
    "classic": ((4,14,28),(0,105,116),(20,235,210)),
    "road": ((7,15,29),(25,70,95),(60,205,255)),
    "neon": ((14,4,32),(82,20,132),(255,55,190)),
    "lava": ((31,5,4),(135,34,8),(255,165,38)),
}
out_dir = "app/src/main/assets/assets"
os.makedirs(out_dir, exist_ok=True)
for index, (name, (top, mid, glow)) in enumerate(themes.items()):
    image = Image.new("RGB", (W,H))
    pixels = image.load()
    random.seed(500 + index)
    for y in range(H):
        t = y / (H - 1)
        horizon = max(0.0, 1.0 - abs(t - .43) / .55)
        for x in range(W):
            side = max(0.0, 1.0 - abs(x/W - .5) / .62)
            light = horizon * side * .22
            grain = random.randint(-3,3)
            pixels[x,y] = tuple(max(0,min(255,int(top[c]*(1-t)+mid[c]*t+(glow[c]-mid[c])*light+grain))) for c in range(3))
    draw = ImageDraw.Draw(image)
    x = 0
    while x < W:
        width = random.randint(55,135)
        height = random.randint(180,650)
        y = int(H*.57-height)
        draw.rectangle((x,y,x+width,int(H*.64)), fill=tuple(int(v*.75) for v in mid), outline=glow, width=2)
        for wy in range(y+24,int(H*.62),40):
            for wx in range(x+12,x+width-8,25):
                if random.random() < .33:
                    draw.rectangle((wx,wy,wx+7,wy+12), fill=glow)
        x += width + random.randint(8,20)
    draw.polygon([(W*.43,H*.57),(W*.57,H*.57),(W*1.1,H),(W*-.1,H)], fill=(3,7,14), outline=glow)
    draw.line([(W*.43,H*.57),(W*-.1,H)], fill=glow, width=8)
    draw.line([(W*.57,H*.57),(W*1.1,H)], fill=glow, width=8)
    for n in range(9):
        t=(n+1)/9
        y=H*.59+t*t*H*.4
        half=12+t*90
        draw.rounded_rectangle((W/2-half,y,W/2+half,y+12+t*22), radius=8, fill=glow)
    for _ in range(1700):
        x=random.randrange(W); y=random.randrange(int(H*.55)); r=random.choice((1,1,2,3))
        draw.ellipse((x-r,y-r,x+r,y+r), fill=(185,245,255))
    image.save(os.path.join(out_dir, name+".webp"), "WEBP", quality=92, method=6)
