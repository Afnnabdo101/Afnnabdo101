import io, math, os, re
import cairosvg
from PIL import Image, ImageDraw

# Keep the original card artwork, but remove its extra animated inner stroke.
# The GIF draws one restrained moving highlight over the single outer border.
src = open("assets/skills-neon-grid.svg", encoding="utf-8").read()
src = re.sub(
    r'<rect x="1\.5" y="1\.5" width="181" height="145" rx="14\.5"[^>]*>.*?</rect>',
    '',
    src
)
png = cairosvg.svg2png(bytestring=src.encode(), output_width=1000, output_height=340)
base = Image.open(io.BytesIO(png)).convert("RGB")

colors = [(56,139,253),(188,140,255),(247,129,102),(63,185,80),(56,139,253)]
def mix(a, b, t):
    return tuple(round(a[i]*(1-t)+b[i]*t) for i in range(3))
def gradient(t):
    p = (t % 1) * (len(colors)-1)
    i = min(int(p), len(colors)-2)
    return mix(colors[i], colors[i+1], p-i)

def rounded_path(x, y, w, h, r, step=1.5):
    pts = []
    corners = [(x+w-r,y+r,-90,0),(x+w-r,y+h-r,0,90),
               (x+r,y+h-r,90,180),(x+r,y+r,180,270)]
    for cx, cy, a, b in corners:
        n = max(2, int((b-a)*math.pi/180*r/step))
        for j in range(n+1):
            ang = math.radians(a+(b-a)*j/n)
            pts.append((cx+r*math.cos(ang), cy+r*math.sin(ang)))
    return pts

cards = [(10,10),(208,10),(406,10),(604,10),(802,10),
         (10,176),(208,176),(406,176),(604,176),(802,176)]
frames = []
N = 48
for frame in range(N):
    im = base.copy()
    draw = ImageDraw.Draw(im)
    phase = frame / N
    for idx, (ox, oy) in enumerate(cards):
        pts = rounded_path(ox+2, oy+2, 180, 144, 15)
        count = len(pts)
        shift = int((phase + idx*0.017) * count)
        # One slim, soft-edged highlight; no second rectangle or stacked frame.
        dash = max(5, int(count*0.075))
        for k in range(dash):
            a = (shift+k) % count
            b = (a+1) % count
            col = gradient(k/max(1,dash-1))
            draw.line((pts[a], pts[b]), fill=col, width=2)
    frames.append(im.convert("P", palette=Image.Palette.ADAPTIVE, colors=256))

os.makedirs("assets", exist_ok=True)
frames[0].save(
    "assets/skills-neon-grid.gif",
    save_all=True,
    append_images=frames[1:],
    duration=125,
    loop=0,
    optimize=True
)
