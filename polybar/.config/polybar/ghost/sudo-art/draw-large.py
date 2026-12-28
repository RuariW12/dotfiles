# Large sudo! poses, from the same grids as the bar version
import re,pathlib
from PIL import Image,ImageDraw
src=open(pathlib.Path(__file__).with_name('draw-ghost.py')).read(); a=src.index('W,H='); b=src.index('CELL=50'); exec(src[a:b])
N=32; OUT=pathlib.Path(__file__).parent
DARK,BLUSH='#2A2438','#FF9EC4'
#      name      body args                    extra            base      light     shade     extra color
P={'sleeping':((tailR,'down','shut',0),[(z,23,6),(Z,26,0)],'#B9B0D6','#D3CCE8','#978DB8','#E8E2FF'),
   'working': ((tailR,'down','open',0),[(dot,22,14),(dot,25,14),(dot,28,14)],'#D9CCFF','#F1EBFF','#B3A2E6','#D9CCFF'),
   'needs-you':((tailR,'up1','wide',0),[(bang,24,3)],'#F9D66B','#FFEDB0','#D9AC3A','#F9D66B'),
   'done':    ((tailR,'both','happy',0),[(star,22,1),(s2,26,9),(s2,23,16)],'#7FE0A0','#BDF5CF','#4FB877','#F9E2AF'),
   'error':   ((tailR,'down','cross',0),[(bang,24,3)],'#FF6B6B','#FFA8A8','#D14747','#FF6B6B')}
def cells(args,extra,base,light,shade,ex):
    full=body(*args[:2],'none'); face=body(*args)
    if args[2]=='cross':
        m=[list(r) for r in full]
        for cx in(5,11):
            for i in range(4): m[5+i][cx+i]=m[5+i][cx+3-i]='.'
        for x,y in((7,12),(8,11),(9,12),(10,11),(11,12),(12,11)): m[y][x]='.'
        face=[''.join(r) for r in m]
    on=lambda x,y:0<=y<len(full) and 0<=x<W and full[y][x]=='#'
    ox=2 if extra else 6; oy=(N-len(full))//2; g={}
    for y in range(len(full)):
        for x in range(W):
            if not on(x,y): continue
            c=base
            if not on(x+1,y) or not on(x,y+1) or (not on(x+2,y) and y>3): c=shade
            elif not on(x-1,y) or not on(x,y-1): c=light
            if (x,y) in((5,3),(6,3),(4,4),(5,4),(4,5)) : c='#FFFFFF' if (x,y) in((5,3),(4,4)) else light
            if y in(10,11) and x in(4,5,14,15) and args[2]!='wide': c=BLUSH if y==10 else c
            if face[y][x]!='#': c=DARK
            g[x+ox,y+oy]=c
    if args[2]=='open':                      # shine in the eyes
        for x in(6,12): g[x+ox,5+oy]='#FFFFFF'
    for art,px,py in extra:
        for j,r in enumerate(art):
            for i,ch in enumerate(r):
                if ch=='#': g[px+i,py+oy+j]=ex
    return g
def save(name,g,px=32):
    im=Image.new('RGBA',(N*px,N*px)); d=ImageDraw.Draw(im)
    for (x,y),c in g.items(): d.rectangle((x*px,y*px,x*px+px-1,y*px+px-1),fill=c)
    im.save(OUT/f'sudo-{name}.png')
    rows=[]; done=set()
    for (x,y) in sorted(g,key=lambda p:(p[1],p[0])):
        if (x,y) in done: continue
        w=1
        while g.get((x+w,y))==g[x,y]: w+=1
        done|={(x+i,y) for i in range(w)}; rows.append(f'<rect x="{x}" y="{y}" width="{w}" height="1" fill="{g[x,y]}"/>')
    (OUT/f'sudo-{name}.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {N} {N}" shape-rendering="crispEdges"><title>sudo! {name}</title>'+''.join(rows)+'</svg>\n')
    return im
ims=[save(n,cells(*v)) for n,v in P.items()]
save('avatar',cells((tailR,'down','open',0),[],*P['working'][2:]))
s=Image.new('RGB',(5*400,400),'#18181B')
for i,im in enumerate(ims): t=im.resize((384,384),0); s.paste(t,(i*400+8,8),t)
s.save(OUT/'sudo-all-poses.png')
