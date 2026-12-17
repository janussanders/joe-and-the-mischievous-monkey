#!/usr/bin/env python3
"""Draws the ink keyframes for SH01, SH04 and SH22 (1600x1200, no captions or sound words,
so nothing unwanted gets animated). Run: python3 scripts/keyframes.py"""
import base64, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from draw import *

reach = base64.b64encode((R/"assets/cutouts/reach.png").read_bytes()).decode()

def sh01():
    return f'<image href="data:image/png;base64,{reach}" x="14" y="10" width="772" height="580" preserveAspectRatio="none"/>' \
        + f'<path d="M393,499 L445,503 L444,553 L392,547 Z" fill="{PAPER}"/>' \
        + text(414,551,"MASTER",12,-86) + text(434,544,"KEY",15,-86) + peel(150,450,1.2)

def sh04():
    g = bars(30,-10,780,505,gap=105) + line([(-10,505),(810,505)],6) + hatch([(0,508),(800,508),(800,600),(0,600)],24,2.5,.8)
    g += monkey(385,35,540) + banana(628,385,1.25,-65)
    # sharper pupils and the shudder
    g += oval(384,160,5,5,4,INK) + oval(421,159,5,5,4,INK)
    for x, d in ((195,-1),(590,1)):
        for y in (100,150,200):
            g += line([(x,y),(x+14*d,y+10),(x,y+22),(x+14*d,y+32)],4)
    return g + whoosh((300,45,-35,-30),(385,28,0,-25),(470,45,35,-30))

def sh22():
    g = hall()
    g += line([(462,420),(520,455),(575,462),(615,438),(630,400),(618,374),(592,370),(578,390),(590,406),(606,400)],10,j=.8)
    g += line([(368,465),(362,515)],13) + line([(345,512),(341,545),(385,545),(380,512)],5,PAPER,True) + line([(343,532),(383,532)],3)
    g += line([(440,465),(448,515)],13) + line([(442,510),(422,540),(440,532),(442,550),(455,534),(470,548),(466,530),(484,534),(458,510)],4,PAPER,True)
    coat = [(358,262),(446,262),(500,296),(532,410),(494,420),(463,340),(496,475),(310,475),(342,340),(312,420),(274,410),(306,296)]
    g += line(coat,7,PAPER,True) + line([(402,268),(403,400)],4) + line([(362,400),(444,400)],7) + oval(370,400,5,5,3) + oval(436,400,5,5,3)
    g += line([(403,402),(396,475)],4)
    # back of the head, face turned just enough to show one eye and the muzzle
    ear_l = [(345,150),(312,140),(290,166),(297,200),(324,214),(350,196)]
    g += line(ear_l,6,PAPER,True) + text(308,186,"x",32,0)
    g += oval(470,185,34,38,6,PAPER) + text(473,196,"x",30,0)
    head = [(345,140),(385,112),(440,115),(478,150),(482,215),(455,262),(405,278),(355,255),(335,200)]
    g += line(head,1,PAPER,True) + hatch(head,13,3,1.2) + line(head,7,close=True)
    face = [(438,152),(470,158),(484,182),(478,205),(510,214),(522,236),(505,258),(468,264),(440,248),(428,205)]
    g += line(face,6,PAPER,True) + oval(462,190,9,10,4) + oval(464,192,3,3,3,INK)
    g += line([(470,240),(490,248),(510,240)],4) + oval(505,224,3,3,4,INK)
    g += oval(462,190,24,22,5) + line([(438,186),(400,176),(352,168)],5) + line([(486,188),(500,180)],5)
    g += spikes(405,122,.85)
    for x, y, shoe in ((335,575,True),(462,563,False),(350,548,True)):
        if shoe: g += oval(x,y,17,7,3,INK)
        else: g += line([(x-13,y-6),(x,y+4),(x+13,y-6)],5) + line([(x,y+4),(x,y-10)],5)
    return g

for name, fn in (("SH01",sh01),("SH04",sh04),("SH22",sh22)):
    rnd.seed(name)
    render(page(fn()), R/f"assets/keyframes/{name}.png", 2)
    print(name)
