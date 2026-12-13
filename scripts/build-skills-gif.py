import io, math, os, subprocess
import cairosvg
from PIL import Image, ImageDraw

src = open("assets/skills-neon-grid.svg", encoding="utf-8").read()
# Render the existing artwork as a still; only the outer card borders are animated below.
png = cairosvg.svg2png(bytestring=src.encode(), output_width=1000, output_height=340)
base = Image.open(io.BytesIO(png)).convert("RGB")
W, H = base.size
colors = [(56,139,253),(188,140,255),(247,129,102),(63,185,80),(56,139,253)]
def mix(a,b,t): return tuple(round(a[i]*(1-t)+b[i]*t) for i in range(3))
def gradient(t):
    p = (t % 1) * (len(colors)-1)
    i = min(int(p), len(colors)-2)
    return mix(colors[i], colors[i+1], p-i)

def rounded_path(x,y,w,h,r,step=2):
    pts=[]
    corners=[(x+w-r,y+r,-90,0),(x+w-r,y+h-r,0,90),(x+r,y+h-r,90,180),(x+r,y+r,180,270)]
    for cx,cy,a,b in corners:
        n=max(2,int((b-a)*math.pi/180*r/step))
        for j in range(n+1):
            ang=math.radians(a+(b-a)*j/n)
            pts.append((cx+r*math.cos(ang),cy+r*math.sin(ang)))
    return pts

cards=[(10,10),(208,10),(406,10),(604,10),(802,10),(10,176),(208,176),(406,176),(604,176),(802,176)]
frames=[]
N=24
for frame in range(N):
    im=base.copy()
    draw=ImageDraw.Draw(im)
    phase=frame/N
    for idx,(ox,oy) in enumerate(cards):
        pts=rounded_path(ox+5,oy+5,174,138,14)
        count=len(pts)
        shift=int((phase + idx*0.023)*count)
        # A moving, multicolour luminous dash around each card frame.
        for k in range(0, max(1,int(count*0.22))):
            a=(shift+k)%count
            b=(a+1)%count
            col=gradient(k/max(1,count*0.22))
            p1=pts[a]; p2=pts[b]
            draw.line((p1,p2), fill=col, width=4)
    frames.append(im.convert("P", palette=Image.Palette.ADAPTIVE, colors=256))
os.makedirs("assets",exist_ok=True)
frames[0].save("assets/skills-neon-grid.gif", save_all=True, append_images=frames[1:], duration=100, loop=0, optimize=True)
