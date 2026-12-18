#!/usr/bin/env python3
"""Draws the rough boards in assets/rough/ from the artist's linework in assets/cutouts/.
Needs macOS with Google Chrome (rasterizer) and sips. Run: python3 scripts/draw.py"""
import base64, math, pathlib, random, subprocess, tempfile
R = pathlib.Path(__file__).resolve().parent.parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
INK, PAPER, YELLOW = "#161412", "#dad7c6", "#e8c33c"
SIZE = {"joe": (443, 1098), "jhead": (443, 502), "monkey": (920, 1015), "mhead": (458, 503), "key": (688, 440)}
DATA = {n: base64.b64encode((R/f"assets/cutouts/{n}.png").read_bytes()).decode() for n in SIZE}
rnd = random.Random(7)

def cut(n, x, y, h, flip=False, rot=0):
    """cutout with its top centre at (x,y) and height h"""
    W, H = SIZE[n]; s = h / H
    return (f'<g transform="translate({x},{y}) rotate({rot}) scale({-s if flip else s},{s})">'
            f'<image href="data:image/png;base64,{DATA[n]}" x="{-W/2}" y="0" width="{W}" height="{H}"/></g>')

def line(pts, w=4, fill="none", close=False, j=2.2):
    """a hand-wobbled pen line, gone over twice"""
    if close: pts = list(pts) + [pts[0]]
    def path(j):
        d = f"M{pts[0][0]+rnd.uniform(-j,j):.1f},{pts[0][1]+rnd.uniform(-j,j):.1f}"
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = max(1, int(math.hypot(x1-x0, y1-y0) // 40))
            for i in range(1, n+1):
                d += f" L{x0+(x1-x0)*i/n+rnd.uniform(-j,j):.1f},{y0+(y1-y0)*i/n+rnd.uniform(-j,j):.1f}"
        return d
    base = f'<path d="{path(j)}{" Z" if close else ""}" fill="{fill}" stroke="{INK}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
    return base + f'<path d="{path(j*1.3)}" fill="none" stroke="{INK}" stroke-width="{w*.4:.1f}" stroke-linecap="round"/>'

def oval(x, y, rx, ry, w=4, fill="none"):
    return line([(x+rx*math.cos(a/14*6.283), y+ry*math.sin(a/14*6.283)) for a in range(14)], w, fill, True, 1.6)

_clip = [0]
def hatch(pts, gap=13, w=2.5, slope=1.0):
    _clip[0] += 1; i = f"h{_clip[0]}"
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    span = (y1-y0)/slope
    out = f'<clipPath id="{i}"><polygon points="{" ".join(f"{x},{y}" for x,y in pts)}"/></clipPath><g clip-path="url(#{i})">'
    x = x0-span
    while x < x1:
        out += line([(x, y1), (x+span, y0)], w, j=1.4); x += gap
    return out + "</g>"

def text(x, y, s, size=30, rot=-2):
    return f'<text x="{x}" y="{y}" transform="rotate({rot} {x} {y})" font-family="Bradley Hand, Noteworthy, cursive" font-weight="bold" font-size="{size}" fill="{INK}">{s}</text>'

def banana(x, y, s=1, rot=0):
    g = line([(-70,-20),(-40,14),(5,24),(48,6),(72,-34),(58,-30),(34,-8),(0,2),(-40,-4)], 4, YELLOW, True, 1.5)
    g += line([(72,-34),(80,-48)], 7) + line([(-40,-4),(0,12),(40,0)], 2)
    return f'<g transform="translate({x},{y}) rotate({rot}) scale({s})">{g}</g>'

def peel(x, y, s=1):
    g = "".join(line(p, 4, "#4a3b22", True, 1.5) for p in (
        [(0,0),(-30,6),(-62,30),(-30,24),(-6,14)], [(0,0),(28,4),(60,32),(26,24),(4,14)], [(-8,6),(-14,30),(-4,48),(8,26),(8,6)]))
    return f'<g transform="translate({x},{y}) scale({s})">{g}{line([(0,0),(3,-14)],7)}</g>'

def tag(x, y, s=1):
    g = line([(0,0),(78,0),(100,24),(78,48),(0,48)], 4, PAPER, True) + oval(82,24,6,6,3)
    return f'<g transform="translate({x},{y}) scale({s})">{g}{text(8,22,"MASTER",18,0)}{text(22,42,"KEY",18,0)}</g>'

def glasses(x, y, s=1):
    g = oval(-36,0,30,27,6) + oval(36,0,30,27,6) + oval(-36,1,32,28,2) + oval(36,-1,28,29,2)
    g += line([(-6,-4),(0,-12),(6,-4)],5) + line([(-66,-4),(-100,-20)],5) + line([(66,-4),(100,-20)],5)
    return f'<g transform="translate({x},{y}) scale({s})">{g}</g>'

def spikes(x, y, s=1):
    p = [(-95,30),(-120,-55),(-68,-30),(-50,-105),(-12,-52),(30,-125),(48,-55),(105,-95),(80,-20),(125,-25),(90,35),(45,0),(0,-8),(-45,2)]
    g = line(p, 1, PAPER, True) + hatch(p, 14, 3, 1.3) + line(p, 6, close=True)
    return f'<g transform="translate({x},{y}) scale({s})">{g}</g>'

def mhead(x, y, h, trait=0):
    """monkey head; trait 1 adds glasses, trait 2 adds Joe's hair too"""
    s = h/503
    g = cut("mhead", x, y, h)
    if trait > 1: g += spikes(x, y+80*s, s*1.25)
    if trait > 0: g += glasses(x+10*s, y+236*s, s*1.15)
    return g

def monkey(x, y, h, coat=False, trait=0):
    s = h/1015
    X = lambda px: x+(px-460)*s
    Y = lambda py: y+(py-25)*s
    P = lambda pts: [(X(a), Y(b)) for a, b in pts]
    g = cut("monkey", x, y, h)
    if coat:
        g += line(P([(340,515),(580,515),(690,590),(770,790),(690,820),(640,720),(700,950),(230,950),(290,720),(240,820),(160,780),(250,590)]), 7*max(s,.5), PAPER, True)
        for pts in ([(345,520),(420,620),(465,720),(510,620),(575,520)], [(465,720),(465,950)], [(290,720),(320,600)], [(640,720),(610,600)], [(540,700),(600,695),(590,750)]):
            g += line(P(pts), 5*max(s,.5))
    if trait > 1: g += spikes(X(478), Y(105), s*1.2)
    if trait > 0: g += glasses(X(495), Y(262), s*1.1)
    return g

def shirt_joe(x, y, h, arm=None):
    """Joe with the coat off: his head plus striped shirt"""
    s = h/100
    P = lambda pts: [(x+a*s, y+b*s) for a, b in pts]
    g = line(P([(-12,43),(12,43),(16,72),(-16,72)]), 4, PAPER, True)
    for k in (47,55,63): g += hatch(P([(-14,k),(14,k),(14,k+4),(-14,k+4)]), 6, 2.5, 2)
    g += line(P([(-16,72),(16,72),(17,94),(4,94),(0,78),(-4,94),(-17,94)]), 4, PAPER, True)
    g += line(P([(-17,94),(-22,99),(-4,99),(-4,94)]),4,PAPER) + line(P([(4,94),(4,99),(22,99),(17,94)]),4,PAPER)
    g += line(P([(-12,46),(-24,60),(-21,70)]),4)
    g += line(P([(12,46)]+(arm or [(24,60),(21,70)])),4)
    return g + cut("jhead", x, y, 46*s)

def hand(x, y, s=1, hairy=0):
    g = line([(0,0),(40,-4),(58,10),(52,18),(36,12),(54,26),(46,34),(24,22),(36,38),(26,42),(8,26),(-4,24)], 4, PAPER, True)
    for i in range(hairy):
        a = rnd.uniform(-150,-4); b = rnd.choice((0,24))
        g += line([(a,b+a*0),(a-7,b+(-13 if b==0 else 13))], 2.5, j=1)
    return f'<g transform="translate({x},{y}) scale({s})">{g}</g>'

def curl(x, y, r=16, d=1, w=4):
    return line([(x + d*(r - a*r/13)*math.cos(a*.6), y + (r - a*r/13)*math.sin(a*.6)) for a in range(12)], w, j=.7)

def bars(x0, y0, x1, y1, gap=62):
    """the Puzzle Gazebo: wide, curly, open-topped lattice"""
    g, x, posts = "", x0, []
    gap = max(gap, 78)
    while x <= x1 + 1:
        posts.append(x); x += gap
    top = max(y0, 26)
    for x in posts:
        g += line([(x + 7*math.sin(k*1.7), y0 + (y1-y0)*k/8) if y0 < 0 else (x + 7*math.sin(k*1.7), top + (y1-top)*k/8) for k in range(9)], 6, j=.8)
        if y0 >= 0: g += oval(x, top-10, 9, 9, 4, PAPER)
        g += curl(x+14, top + (y1-top)*.3, 14, 1) + curl(x-14, top + (y1-top)*.68, 14, -1)
    for a, b in zip(posts, posts[1:]):
        if y0 >= 0:
            g += line([(a + (b-a)*k/6, top - 4 + 26*math.sin(math.pi*k/6)) for k in range(7)], 4, j=.8)
    return g

def lantern(x, y):
    return line([(x,0),(x,y)],3) + oval(x,y+26,22,27,4,PAPER) + line([(x-12,y+1),(x+12,y+1)],6) + line([(x-10,y+52),(x+10,y+52)],6) + line([(x,y+52),(x,y+68)],3)

def cushion(x, y, s=1):
    g = line([(-60,0),(-40,-20),(0,-16),(40,-20),(60,0),(40,18),(0,14),(-40,18)],4,PAPER,True) + oval(0,-1,5,4,3,INK)
    return f'<g transform="translate({x},{y}) scale({s})">{g}</g>'

def floor(y=540):
    return line([(-10,y),(810,y)],5) + hatch([(0,y+2),(800,y+2),(800,y+22),(0,y+22)], 22, 2.5, 1)

def arch(a, b, ya, yb, ha, hb):
    """a rounded door on a slanted wall: floor points (a,ya),(b,yb), heights ha, hb"""
    top = [(a+(b-a)*k/8, (ya-ha)+((yb-hb)-(ya-ha))*k/8 - 34*math.sin(math.pi*k/8)) for k in range(9)]
    return line([(a,ya)]+top+[(b,yb)], 5, PAPER)

def hall():
    g = line([(0,20),(300,190),(500,190),(800,20)],5) + line([(0,590),(300,400),(500,400),(800,590)],5)
    g += line([(300,190),(300,400)],5) + line([(500,190),(500,400)],5)
    for a, b in ((40,130),(175,245)):
        for m in (False, True):
            X = (lambda v: 800-v) if m else (lambda v: v)
            bot = lambda v: 590-v*190/300
            h = lambda v: 330-v*.75
            g += arch(X(a), X(b), bot(a), bot(b), h(a), h(b))
            cx, cy = (a+b)/2, bot((a+b)/2) - h((a+b)/2)*.7
            g += oval(X(cx), cy, (b-a)*.24, (b-a)*.3, 4) + line([(X(cx),cy-(b-a)*.3),(X(cx),cy+(b-a)*.3)],3)
            g += oval(X(a+(b-a)*.78), bot(a+(b-a)*.78)-h(a)*.35, 5, 6, 3, INK)
    return g

def door(x, y, w, h):
    return line([(x,y+h),(x,y),(x+w,y),(x+w,y+h)],6) + line([(x+10,y+h),(x+10,y+10),(x+w-10,y+10),(x+w-10,y+h)],3)

def whoosh(*p):
    return "".join(line([(x,y),(x+dx,y+dy)],4) for x,y,dx,dy in p)

def opening():
    b = base64.b64encode((R/"assets/cutouts/reach.png").read_bytes()).decode()
    hand_shape = "188,118 255,128 305,165 352,205 395,212 440,228 486,248 490,292 470,305 475,324 420,328 398,305 388,318 345,322 322,300 300,272 268,248 225,212 198,168"
    lower = "0,600 0,430 230,350 440,324 800,324 800,600"
    _clip[0] += 1; i = f"o{_clip[0]}"
    return (bars(30,-10,430,375,gap=130) + line([(-10,400),(150,372),(430,345)],5) + lantern(610,0) + cushion(120,335,.8)
        + f'<polygon points="{hand_shape}" fill="{PAPER}"/>'
        + f'<clipPath id="{i}"><polygon points="{hand_shape}"/><polygon points="{lower}"/></clipPath>'
        + f'<g clip-path="url(#{i})"><image href="data:image/png;base64,{b}" x="14" y="10" width="772" height="580" preserveAspectRatio="none"/></g>'
        + f'<path d="M393,499 L445,503 L444,553 L392,547 Z" fill="{PAPER}"/>'
        + text(414,551,"MASTER",12,-86) + text(434,544,"KEY",15,-86))

def scene(name):
    if name == "hand-and-peel":
        return opening() + peel(150,455,1.1)
    if name == "key-alone":
        return bars(30,-10,200,250) + line([(-10,262),(250,250),(800,330)],5) + cut("key",440,250,240,rot=-4) + banana(640,480,1.1,-15) + lantern(690,0)
    if name == "empty":
        g = floor() + bars(60,70,240,540) + bars(580,70,740,540)
        g += line([(300,0),(318,330)],3) + line([(430,0),(448,330)],3) + line([(312,330),(456,330)],9) + cushion(380,525) + lantern(530,0)
        g += line([(580,90),(520,130),(505,520),(580,540)],6) + curl(540,260,18,-1) + curl(540,400,18,-1)
        return g + cut("joe",165,200,340) + whoosh((290,300,-30,10),(470,340,30,-8)) + text(330,110,"gone!",52)
    if name == "eat":
        return (floor() + monkey(400,70,480) + banana(455,250,1.3,-20) + whoosh((230,120,-50,-40),(580,110,55,-45),(215,230,-70,0),(600,240,70,5))
                + text(60,90,"crunch!",42) + text(590,370,"hmmmm...",32))
    if name == "corridor":
        g = hall()
        for x, f in ((90,1), (710,-1)):
            d = [(x,150),(x+30*f,118),(x+62*f,128),(x+85*f,185),(x+85*f,445),(x,545)]
            g += line(d,6,PAPER,True) + oval(x+44*f,240,24,32,4) + line([(x+44*f,208),(x+44*f,272)],3) + oval(x+68*f,335,6,7,3,INK)
        return g + cut("joe",400,245,240) + cut("key",430,490,75,rot=-8) + text(330,80,"boing!",54) + text(250,565,"...jingle",30)
    if name == "coat-hook":
        coat = [(150,160),(190,150),(230,160),(270,260),(240,275),(225,235),(250,430),(130,430),(155,235),(135,275),(105,260)]
        g = floor() + door(520,90,210,450) + line([(160,135),(225,135),(225,152)],8)
        g += line(coat,6,PAPER,True) + line([(160,160),(190,230),(220,160)],4) + line([(190,230),(190,430)],4) + oval(205,265,3,3,4)
        g += line([(200,315),(245,312),(240,360),(202,362)],4) + line([(215,318),(212,290),(230,280)],3) + tag(215,250,.55)
        g += glasses(222,318,.3)
        return g + shirt_joe(610,200,340) + text(300,110,"creak",30)
    if name == "coat-on":
        return (floor() + monkey(360,55,500,coat=True,trait=1) + cut("key",610,300,110,rot=15) + oval(575,345,30,20,4,PAPER)
                + whoosh((620,265,20,-30),(665,290,35,-20)) + text(585,200,"&#9835; &#9834;",54) + text(40,95,"just like Joe...",34))
    if name == "lure":
        return (floor(520) + door(470,40,300,480) + hatch([(482,52),(758,52),(758,518),(482,518)],26,2,1.4)
                + shirt_joe(330,150,375,arm=[(34,52),(44,62)]) + hand(490,372,1.1) + peel(650,505,1) + banana(640,480,.8,-70) + text(60,90,"squeak",34))
    if name == "tie":
        coat = [(300,250),(500,250),(600,330),(620,480),(545,490),(525,400),(575,580),(225,580),(275,400),(255,490),(180,480),(200,330)]
        head = oval(400,170,95,100,6,PAPER) + hatch([(320,110),(480,110),(495,230),(305,230)],15,3,1.2)
        ears = oval(285,165,36,42,5,PAPER) + oval(515,165,36,42,5,PAPER) + text(273,176,"x",30,0) + text(504,176,"x",30,0)
        return (ears + head + spikes(400,95,.75) + line(coat,7,PAPER,True) + line([(400,260),(400,580)],4)
                + line([(310,250),(400,300),(490,250)],5) + line([(225,185),(300,160)],6) + line([(575,185),(500,160)],6)
                + line([(575,480),(610,515),(640,500)],3) + tag(630,478,1) + text(580,100,"squeak",34))
    if name == "offer":
        g = shirt_joe(175,150,400,arm=[(30,52),(52,53)]) + monkey(610,130,420,coat=True,trait=2)
        g += line([(520,370),(420,365)],6) + line([(365,335),(440,330),(448,395),(370,400)],5,PAPER,True)
        g += line([(365,335),(448,395)],3) + line([(440,330),(370,400)],3) + tag(375,425,.9) + line([(400,398),(385,440)],3) + hand(345,362,1)
        return g + bars(300,-10,505,610,gap=100)
    if name == "unwrap":
        g = line([(-10,470),(200,390),(300,420)],6) + line([(810,470),(600,390),(500,420)],6)
        g += hand(285,385,2) + f'<g transform="translate(800,0) scale(-1,1)">{hand(285,385,2)}</g>'
        g += line([(250,330),(330,420),(470,430),(560,320),(470,370),(330,365)],5,PAPER,True)
        return g + banana(405,300,2.4) + line([(400,345),(420,440),(470,470)],3) + tag(470,460,1.3) + text(60,90,"...?",70)
    if name == "pull-back":
        return (floor() + cut("joe",230,170,370) + banana(300,385,.8,30) + bars(60,40,420,540,gap=60) + lantern(520,0) + cushion(130,525) + cushion(360,532,.8)
                + monkey(610,190,360,coat=True,trait=2) + cut("key",720,330,80,rot=20) + text(440,110,"DING!",70,-8))
    if name == "key-down":
        g = bars(20,-10,290,400,gap=54) + line([(-10,400),(320,400),(810,600)],5)
        g += line([(170,285),(300,330),(365,362)],5) + line([(160,330),(280,375),(352,395)],5) + hand(365,362,1.2)
        return g + cut("key",590,335,190,rot=-6) + peel(105,500,1) + text(430,110,"clink.",44)
    if name == "dilemma":
        g = floor() + shirt_joe(250,110,420,arm=[(34,56),(56,62)]) + hand(480,370,1) + bars(400,-10,470,610,gap=60)
        g += cut("key",660,455,110) + cushion(110,530) + lantern(700,0) + banana(130,520,1.1,10)
        return g + text(560,330,"so close...",34)
    if name == "bite":
        g = cut("jhead",330,40,430) + banana(400,395,2,-25)
        g += line([(150,600),(225,470),(330,425)],6) + line([(245,600),(300,500),(385,455)],6) + hand(325,425,1.6)
        for i in range(60):
            t = rnd.random(); x, y = 150+180*t, 600-175*t
            g += line([(x,y),(x-rnd.uniform(12,30),y-rnd.uniform(4,26))],3,j=1)
        return g + whoosh((540,150,60,-40),(560,260,75,0),(540,380,60,35)) + text(560,80,"CRUNCH",48) + text(560,500,"hmmmm...",34)
    if name == "walk-away":
        # seen from behind, heading down the hall, glancing back over one shoulder
        coat = [(360,265),(445,262),(495,300),(520,395),(485,402),(462,345),(495,470),(312,470),(342,345),(318,402),(284,395),(308,300)]
        legs = line([(368,470),(362,515)],12) + line([(347,512),(343,540),(383,540),(378,512)],5,PAPER,True) + line([(345,530),(381,530)],3)
        foot = line([(438,470),(446,512)],12) + line([(440,508),(424,532),(438,528),(440,542),(452,528),(464,540),(462,525),(478,530),(456,508)],4,PAPER,True)
        spiral = [(462,440),(505,468),(548,474),(582,462)] + [(585+(46-a*3.4)*math.cos(1.57-a*.5), 418+(46-a*3.4)*math.sin(1.57-a*.5)) for a in range(12)]
        tail = line(spiral, 9, j=.8)
        g = hall() + tail + legs + foot + line(coat,7,PAPER,True)
        g += line([(402,268),(404,400)],4) + line([(365,400),(440,400)],6) + line([(404,400),(396,470)],4) + oval(372,400,5,5,3) + oval(434,400,5,5,3)
        g += f'<g transform="rotate(14 420 260)">{mhead(425,75,210,trait=2)}</g>'
        # one of Joe's angular ears in place of the monkey's
        ear = [(400,132),(370,126),(352,150),(358,180),(382,192),(404,176)]
        g += line(ear,6,PAPER,True) + text(368,170,"x",34,0)
        # footprints left behind: shoe, paw, shoe
        for x, y, shoe in ((330,590,True),(455,578,False),(352,566,True)):
            if shoe: g += oval(x,y,17,7,3,INK)
            else: g += line([(x-13,y-6),(x,y+4),(x+13,y-6)],5) + line([(x,y+4),(x,y-10)],5)
        return g + text(250,50,"half Joe. half monkey.",32)
    raise ValueError(name)

def grid():
    g = f'<rect width="800" height="600" fill="{PAPER}"/>'
    g += "".join(f'<path d="M{x},0 L{x+4},600" stroke="#b9bba6" stroke-width="1.5"/>' for x in range(20,800,38))
    return g + "".join(f'<path d="M0,{y} L800,{y+3}" stroke="#b9bba6" stroke-width="1.5"/>' for y in range(24,600,38))

def render(svg, out, scale):
    """rasterize an 800x600 SVG to a JPG or PNG with headless Chrome"""
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        (tmp/"p.html").write_text(f'<body style="margin:0">{svg}')
        subprocess.run([CHROME,"--headless","--disable-gpu",f"--user-data-dir={tmp}/profile","--hide-scrollbars",
            f"--force-device-scale-factor={scale}","--window-size=800,600",f"--screenshot={tmp}/p.png",(tmp/"p.html").as_uri()],
            check=True,capture_output=True,timeout=60)
        fmt = ["png"] if str(out).endswith(".png") else ["jpeg","-s","formatOptions","80"]
        subprocess.run(["sips","-s","format",*fmt,f"{tmp}/p.png","--out",str(out)],check=True,capture_output=True)

def page(body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="800" height="600" viewBox="0 0 800 600">{grid()}{body}</svg>'

NAMES = "hand-and-peel eat corridor coat-hook coat-on lure tie offer unwrap pull-back key-down dilemma bite walk-away key-alone empty".split()
if __name__ == "__main__":
    for n in NAMES:
        rnd.seed(n)
        render(page(scene(n)), R/f"assets/rough/{n}.jpg", 1.5)
        print(n)
