#!/usr/bin/env python3
"""Draws the ghost and builds ClaudeGhost.ttf next to this file.

Needs fontTools:  sudo apt install python3-fonttools
Each '#' is one pixel in the bar at font size 15. Holes ('.') show the bar behind him.
"""
import pathlib
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
W,H=20,21
top=["......########......","....############....","...##############...","..################..","..################..","..################..",
     "..################..","..################..","..################..","..################..","..################..","..################..","..################..","..################.."]
tailR=["...##############...","....############....","......#########.....","........#######.....","..........######....","............#####..."]
tailM=["...##############...","....############....",".....##########.....","......########......",".......######.......","........####........"]
tailL=[r[::-1] for r in tailR]
def body(tail,arms='down',eyes='open',look=0):
    g=[list(r) for r in top+tail]; g=[r[:] for r in g]
    def put(x,y,c='#'):
        if 0<=y<len(g) and 0<=x<W: g[y][x]=c
    if arms in('down','up1'):
        for x,y in((1,10),(1,11),(0,11),(0,12),(1,12)): put(x,y)
    if arms=='down':
        for x,y in((18,10),(18,11),(19,11),(19,12),(18,12)): put(x,y)
    if arms=='up1':
        for x,y in((18,8),(18,7),(19,7),(19,6),(19,5),(18,6)): put(x,y)
    if arms=='both':
        for x,y in((18,8),(18,7),(19,7),(19,6),(19,5),(18,6)): put(x,y); put(19-x,y)
    if arms=='up2':
        for x,y in((1,10),(1,11),(0,11),(0,12),(1,12),(18,9),(18,8),(19,8),(19,9)): put(x,y)
    holes=[]
    if eyes=='open': holes=[(x+look,y) for x in(6,7,12,13) for y in(5,6,7,8)]
    if eyes=='wide': holes=[(x,y) for x in(6,7,12,13) for y in(4,5,6,7,8)]+[(9,11),(10,11),(9,12),(10,12)]
    if eyes=='shut': holes=[(5,7),(6,8),(7,8),(8,7),(11,7),(12,8),(13,8),(14,7)]
    if eyes=='happy': holes=[(5,8),(5,7),(6,6),(7,6),(8,7),(8,8),(11,8),(11,7),(12,6),(13,6),(14,7),(14,8),(8,11),(9,12),(10,12),(11,11)]
    if eyes=='cross': holes=[(c+a,5+i) for c in(5,11) for i in range(4) for a in(i,3-i)]+[(7,12),(8,11),(9,12),(10,11),(11,12),(12,11)]
    for x,y in holes: put(x,y,'.')
    return [''.join(r) for r in g]
Z=["#####","...#.","..#..",".#...","#####"]; z=["###",".#.","#..","###"]
def place(items):
    g=[['.']*9 for _ in range(H)]
    for a,x,y in items:
        for j,r in enumerate(a):
            for i,c in enumerate(r):
                if c=='#' and 0<=y+j<H and 0<=x+i<9: g[y+j][x+i]='#'
    return [''.join(r) for r in g]
bang=["##","##","##","##","##","..","##","##"]; dot=["##","##"]; star=["..#..","..#..","#####","..#..","..#.."]; s2=[".#.","###",".#."]
G={ # name:(rows, vertical shift in px)
 'A':(body(tailR,eyes='open',look=0),0),'B':(body(tailM,eyes='open',look=1),1),'C':(body(tailL,eyes='open',look=0),2),'D':(body(tailM,eyes='open',look=-1),1),
 'E':(body(tailM,eyes='shut'),-1),'F':(body(tailM,eyes='shut'),0),
 'G':(body(tailM,'up1','wide'),1),'H':(body(tailM,'up2','wide'),1),
 'I':(body(tailR,'both','happy'),3),'J':(body(tailL,'down','happy'),0),
 'a':(place([(dot,0,13)]),0),'b':(place([(dot,0,13),(dot,3,13)]),0),'c':(place([(dot,0,13),(dot,3,13),(dot,6,13)]),0),'d':(place([]),0),
 'e':(place([(z,1,9)]),0),'f':(place([(z,1,8),(Z,4,2)]),0),'g':(place([(Z,4,1)]),0),
 'h':(place([(bang,3,5)]),0),'i':(place([(star,2,2),(s2,5,11)]),0),'j':(place([(s2,1,3),(star,3,9)]),0),
 'K':(body(tailR,eyes='cross'),0),'L':([('.'+r)[:W] for r in body(tailM,eyes='cross')],0)}
CELL=50
def glyph(rows,dy):
    p=TTGlyphPen(None); base=850+dy*CELL   # merge runs so pixels don't show seams
    runs={}
    for j,r in enumerate(rows):
        i=0
        while i<len(r):
            if r[i]=='#':
                k=i
                while k<len(r) and r[k]=='#': k+=1
                runs.setdefault((i,k),[]).append(j); i=k
            else: i+=1
    for (i,k),js in runs.items():
        s=js[0];prev=s
        for j in js[1:]+[None]:
            if j is not None and j==prev+1: prev=j; continue
            y1=base-s*CELL; y0=base-(prev+1)*CELL
            p.moveTo((i*CELL,y0));p.lineTo((i*CELL,y1));p.lineTo((k*CELL,y1));p.lineTo((k*CELL,y0));p.closePath()
            if j is not None: s=prev=j
    return p.glyph()
fb=FontBuilder(1000,isTTF=True);names=list(G)
fb.setupGlyphOrder(['.notdef']+['g%d'%i for i in range(len(names))]);fb.setupCharacterMap({0xE100+i:'g%d'%i for i in range(len(names))})
gl={'.notdef':TTGlyphPen(None).glyph()};
for i,n in enumerate(names): gl['g%d'%i]=glyph(*G[n])
fb.setupGlyf(gl);gt=fb.font['glyf']
fb.setupHorizontalMetrics({**{'.notdef':(500,0)},**{'g%d'%i:((22 if n.isupper() else 10)*CELL,getattr(gt['g%d'%i],'xMin',0) or 0) for i,n in enumerate(names)}})
fb.setupHorizontalHeader(ascent=1050,descent=-300);fb.setupNameTable({'familyName':'ClaudeGhost','styleName':'Regular'})
fb.setupOS2(sTypoAscender=1050,sTypoDescender=-300,usWinAscent=1050,usWinDescent=300);fb.setupPost(keepGlyphNames=False);out=pathlib.Path(__file__).with_name('ClaudeGhost.ttf'); fb.save(out); print('Wrote',out)
print({n:hex(0xE100+i) for i,n in enumerate(names)})
