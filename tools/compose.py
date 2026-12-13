"""Compose ORQEN's single-sheet GitHub profile with the portfolio's original artwork.
python compose.py /path/to/portfolio/assets
Requires fonttools[woff] and numpy. All SVG animation is declarative.
"""
import base64, math, pathlib, sys, html, functools, re, json
from math import sin,cos,pi
import numpy as np
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

assets=pathlib.Path(sys.argv[1])
H=2860
ink='#151210'
ivory='#fff1dd'
orange='#ff510e'
lemon='#ffbc16'
mint='#91dfa5'
def fmt(t):
    return str(round(float(t),1)).removesuffix('.0')
def join(a):
    return ''.join(a)
def group(data,attrs=''):
    return '<g '+attrs+'>'+data+'</g>'
def at(x,y,data,angle=0,s=1):
    return group(data,f'transform="translate({x} {y}) rotate({angle}) scale({s})"')
def rect(x,y,w,h,fill,r=0,extra=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" {extra}/>'
def circle(x,y,r,fill,extra=''):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" {extra}/>'
def ellipse(x,y,rx,ry,fill,extra=''):
    return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{fill}" {extra}/>'
def path(d,fill,extra=''):
    return f'<path d="{d}" fill="{fill}" {extra}/>'
def line(d,stroke=ink,width=3,attrs=''):
    return path(d,'none',f'stroke="{stroke}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round" {attrs}')
def use(i,attr=''):
    return f'<use xlink:href="#{i}" {attr}/>'
def grad(i,steps,attrs='x2="0" y2="1"',radial=False):
    tag='radialGradient' if radial else 'linearGradient'
    return f'<{tag} id="{i}" {attrs}>'+join(f'<stop offset="{offset}" stop-color="{c}" stop-opacity="{a}"/>' for offset,c,a in steps)+f'</{tag}>'
def url(i):return 'url(#'+i+')'
def art(i):
    file=assets/(i+'.webp')
    return '<image id="'+i+'" width="1254" height="1254" xlink:href="data:image/webp;base64,'+base64.b64encode(file.read_bytes()).decode()+'"/>'
def robot(i,x,y,w,flip=False):
    left=627 if i%2==1 else 0
    top=627 if i>1 else 0
    if not any(f'id="cut{i}"' in item for item in defs):
        defs.append(f'<clipPath id="cut{i}">'+rect(0,0,627,627,ink)+'</clipPath>')
    z=group(at(-left,-top,use("agents")),f'clip-path="url(#cut{i})"')
    z=group(z,f'transform="scale({w/627:.7f})"')
    if flip: z=group(z,f'transform="translate({w} 0) scale(-1 1)"')
    return at(x,y,z)
def logo(x,y,s=1,color=ink):
    icon=path('M30 2C16 2 2 23 2 34s56 14 56 0S44 2 30 2',color)+line('M23 23v9m14-9v9',ivory if color==ink else ink,5)
    return at(x,y,icon,0,s)
# Cache the actual Inter Tight contours so platform font availability never affects layout.
defs=[]
base=TTFont(assets/'type.woff2')
@functools.cache
def face(w):
    font=instantiateVariableFont(base,{'wght':w},inplace=False)
    return font.getGlyphSet(),font.getBestCmap(),font['head'].unitsPerEm
@functools.cache
def glyph(w,c):
    gs,cm,U=face(w)
    gl=gs[cm[ord(c)]]
    pen=SVGPathPen(gs,ntos=lambda n:str(round(n)))
    gl.draw(pen)
    return gl.width/U,pen.getCommands(),U
def width(t,size,w=600,spacing=-.02):
    return (sum(glyph(w,k)[0] for k in t)+(len(t)-1)*spacing)*size
def label(t,x,y,size,w=600,color=ink,spacing=-.02,align='left',maxw=None):
    tw=width(t,size,w,spacing)
    if maxw and tw>maxw:
        size*=maxw/tw
        tw=maxw
    if align=='right': x-=tw
    if align=='mid': x-=tw/2
    a=[]
    U=face(w)[2]
    X=0
    for c in t:
        step,op,_=glyph(w,c)
        if op:
            key=f'g{w}_{ord(c)}'
            if key not in seen:
                defs.append(path(op,'inherit',f'id="{key}"'))
                seen.add(key)
            a.append(use(key,f'x="{round(X)}"'))
        X+=(step+spacing)*U
    return group(join(a),f'aria-label="{html.escape(t)}" fill="{color}" transform="translate({fmt(x)} {fmt(y)}) scale({size/U:.7f} {-size/U:.7f})"')
seen=set()
def mono(t,x,y,size=20,col=ink,anchor='start',space=1.24):
    return f'<text x="{x}" y="{y}" fill="{col}" font-family="ui-monospace, SFMono-Regular, Consolas, Liberation Mono, monospace" font-weight="700" letter-spacing="{space}" text-anchor="{anchor}" font-size="{size}">{html.escape(t)}</text>'
def lines(text,x,y,size=30,leading=37,maxw=455,col=ink):
    size=min(size,min(size*maxw/width(t,size,500,-.002) for t in text))
    return join(label(a,x,y+i*leading,size,500,col,-.002) for i,a in enumerate(text))
def arrow(x,y,c=ink,size=1):
    return at(x,y,line('M-12 12L11 -11M-10 -11H11V10',c,4.4),0,size)
def spark(x,y,r,color=ink,angle=0,delay=0):
    shape=path('M0 -22C2 -5 5 -2 19 0C5 2 2 5 0 22C-2 5 -5 2 -19 0C-5 -2 -2 -5 0 -22',color)
    return at(x,y,group(shape,f'class="glint" style="animation-delay:-{delay}s"'),angle,round(r/22,3))
defs.extend([
    grad('soft',[(0,'#8c3408',.33),(.45,'#a74b14',.16),(1,'#ba621b',0)],'',True),
    grad('depth',[(0,'#260900',.55),(.5,'#430b00',.26),(1,'#431404',0)],'',True),
    grad('carbon',[(0,'#51453d',1),(.26,'#362f29',1),(1,'#171411',1)],'x2=".36" y2=".92"'),
    grad('obsidian',[(0,'#393330',1),(.3,'#201b16',1),(1,'#090705',1)],'x2=".68" y2=".84"'),
    grad('ceramic',[(0,'#ffffff',1),(.42,'#fff7e9',1),(1,'#ffd391',1)],'x2=".76" y2=".74"'),
    grad('ember',[(0,'#ffa62b',1),(.31,'#ff6411',1),(1,'#fa3810',1)],'x2=".24" y2=".95"'),
    grad('jade',[(0,'#ceffda',1),(.37,'#77dfa4',1),(1,'#3fba8f',1)],'x2=".26" y2=".92"'),
    grad('glass',[(0,'#ffa629',1),(.18,'#f98525',1),(.48,'#71301f',1),(.77,'#201317',1),(1,'#0e0c12',1)],'cx=".65" cy=".68" r=".71"',True),
    grad('shadow',[(0,'#7f3104',.37),(1,'#7f3104',0)],'',True)
])
css="""
.glint{animation:shimmer 4s ease-in-out infinite}
@keyframes shimmer{0%,39%,100%{transform:scale(.74) rotate(-5deg)}56%{transform:scale(1.08) rotate(9deg)}}
.charge{animation:charge 2s linear infinite}
@keyframes charge{to{stroke-dashoffset:-100}}
.scout{animation:inspect 4.8s -1s ease-in-out infinite}
.flux{animation:feed 3s -0.25s ease-in-out infinite}
.lens{animation:pan 3.8s -1.85s ease-in-out infinite}
.byte{animation:confirm 4s ease-in-out infinite}
@keyframes inspect{0%,27%,100%{transform:rotate(0)}50%,70%{transform:translate(8px,-4px) rotate(4deg)}}
@keyframes feed{0%,100%{transform:translateY(0)}31%{transform:translate(-7px,-13px) rotate(-3deg)}52%{transform:translate(0,2px)}76%{transform:translateY(-4px)}}
@keyframes pan{0%,100%{transform:rotate(-3deg)}50%{transform:translate(6px,-2px) rotate(3deg)}}
@keyframes confirm{0%,19%,36%,100%{transform:rotate(0)}10%,28%{transform:rotate(-2deg)}52%{transform:translateY(-13px) rotate(2deg)}65%{transform:translateY(2px)}}
.rest{display:none}
@media(prefers-reduced-motion:reduce){.motion{display:none}.rest{display:inline}*{animation:none!important}}
"""

def value_path(pts,closed=True):
    return 'M'+' '.join(fmt(x)+','+fmt(y) for x,y in pts)+('Z' if closed else '')
class Rig:
    """Project a mesh at key positions and let the viewer interpolate screen coordinates."""
    def __init__(self,frames,period,offset,scale=1):
        self.frames=frames; self.period=period; self.offset=offset; self.scale=scale
        self.prims=[]
    def project(self,pts):
        r=self.mat@np.array(pts).T
        r[:2,:]*=self.scale*360/(360-r[2,:])
        return (r[:2,:]+self.pos).T
    def draw(self,pts,fill,stroke='none',sw=1,closed=True,extra=''):
        op=f'stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round" {extra}' if stroke!='none' else extra
        v=value_path(self.project(pts),closed)
        if self.n==0:self.prims.append(([],fill,op))
        self.prims[self.idx][0].append(v)
        self.idx+=1
    def move(self,az,el,y=0,x=0,roll=0):
        a=math.radians(az); b=math.radians(el); r=math.radians(roll)
        self.mat=np.array(((cos(r),-sin(r),0),(sin(r),cos(r),0),(0,0,1)))@np.array(((1,0,0),(0,cos(b),sin(b)),(0,-sin(b),cos(b))))@np.array(((cos(a),0,sin(a)),(0,1,0),(-sin(a),0,cos(a))))
        self.pos=np.array([[x],[y]])
    def box(self,x,y,z,w,h,d,palette,outline='#472300',sw=1.6):
        l,r=x-w/2,x+w/2
        t,b=y-h/2,y+h/2
        a,f=z-d/2,z+d/2
        top,side,front=palette
        self.draw([(l,t,a),(r,t,a),(r,t,f),(l,t,f)],top,outline,sw)
        self.draw([(l,t,a),(l,t,f),(l,b,f),(l,b,a)],side,outline,sw)
        self.draw([(l,t,f),(r,t,f),(r,b,f),(l,b,f)],front,outline,sw)
    def inset(self,x,y,w,h,z,col,stroke='none',sw=1):
        self.draw([(x,y,z),(x+w,y,z),(x+w,y+h,z),(x,y+h,z)],col,stroke,sw)
    def segment(self,pts,col,sw):
        self.draw(pts,'none',col,sw,False)
    def ring(self,x,y,r,z,col,stroke='none',sw=1,n=16,angle=0):
        self.draw([(x+r*cos(i*2*pi/n+angle),y+r*sin(i*2*pi/n+angle),z) for i in range(n)],col,stroke,sw)
    def build(self,fn):
        for i in range(self.frames):
            self.idx=0; self.n=i
            a=2*pi*i/self.frames
            fn(self,a)
            assert self.idx==len(self.prims)
        still=[]; moving=[]
        for vs,fill,op in self.prims:
            d=path(vs[0],fill,op)
            still.append(d)
            anim=f'<animate attributeName="d" dur="{self.period}s" begin="-{self.offset}s" repeatCount="indefinite" values="{";".join(vs+[vs[0]])}"/>'
            moving.append(d[:-2]+'>'+anim+'</path>')
        return group(join(still),'class="rest"')+group(join(moving),'class="motion"')
shell=('#67574b',url('carbon'),url('obsidian'))
plastic=('#ffc870','#c43508',url('ember'))
def seed(r,t):
    r.move(31+18*sin(t),22+6*cos(t),-10*sin(t+.7),0,-7+8*sin(t+.6))
    r.box(0,0,0,79,79,79,('#fff7dd','#e8a668',url('ceramic')),ink,2)
    r.inset(-32,-32,64,64,40,url('obsidian'),ink,5)
    r.segment([(-26,-31,41),(21,-31,41)],'#776658',1.7)
    for u in (-12,12):
        blink=9*(1-0.94*max(0,sin(t))**22)
        r.segment([(u,-blink,41),(u,blink,41)],'#fff9cc',8)
    for k in [0,1,2]:
        z=-16+11*k
        r.segment([(-40,9,z),(-40,22,z)],'#552816',3.8)
    r.segment([(-18,-40,12),(18,-40,12)],'#cc8a49',5)
    r.segment([(-18,-40,12),(3+14*sin(t),-40,12)],orange,5)
def research(r,t):
    """An opening hardback, with one page rotating on the spine."""
    r.move(16+5*sin(t),38+5*cos(t),-4*cos(t),0,-9)
    spread=.78+.22*cos(t)
    for side in [-1,1]:
        x=side*54*spread
        y=-9-55*math.sqrt(max(0,1-spread**2))
        for depth,col,edge in [(9,orange,2.5),(4,'#f6c085',1.6),(0,'#fffaf1',2)]:
            r.draw([(0,depth,-39),(x,y+depth,-39),(x,y+depth,39),(0,depth,39)],col,ink,edge)
        for j,end in enumerate([.75,.87,.7,.8]):
            z=14*j-23
            r.segment([(.2*x,.2*y-1,z),(end*x,end*y-1,z)],orange if j==0 else ink,3.1)
    # The leaf lifts clear of the covers and settles before the next turn.
    phase=max(0,min(1,(t/(2*pi)-.06)/.42))
    turn=.22+2.70*(.5-.5*cos(pi*phase))
    x=50*cos(turn); y=-51*sin(turn)-2
    r.draw([(0,0,-37),(x,y,-37),(x,y,37),(0,0,37)],'#ffebc6',ink,1.6)
    for j in range(3):
        z=13*j-20
        r.segment([(.2*x,.2*y,z),(.8*x,.8*y,z)],orange if j==0 else ink,2.8)

def slide(data,coords,times,period=4,offset=0):
    anim=(f'<animateTransform attributeName="transform" type="translate" values="{coords}" '
          f'keyTimes="{times}" dur="{period}s" begin="-{offset}s" repeatCount="indefinite"/>')
    return group(data+anim,'class="motion"')

def research_glass():
    frame=line('M17 16L39 38',ink,13)+line('M19 18L37 36',orange,6)
    frame+=circle(0,0,24,'#fff0cb',f'stroke="{ink}" stroke-width="5" fill-opacity=".91"')
    frame+=line('M-11 0L-3 9 12 -8','#267648',5)
    frame+=line('M-13 -9Q-10 -14 -3 -15','#fff',4)
    return at(357,976,slide(frame,'35 5;35 5;13 16;-27 20;-14 7;35 5','0;.38;.54;.73;.84;1',4.8,1))

def stream():
    # Data packets stream into three lanes, then illuminate the graph.
    z=''
    for j in range(3):
        x=604+j*26
        dot=rect(-7,-7,14,14,mint if j!=1 else orange,4,f'stroke="{ink}" stroke-width="2"')
        dot+=animate('opacity','0;1;1;0;0','0;.08;.27;.36;1',.24*j,3)
        z+=at(x,1303,slide(dot,f'{-36+j*27} 0;0 20;0 61;0 61','0;.16;.36;1',3,.24*j))
    return z

def tracking():
    # Two lanes sit below the camera. The focus box rides the lead car.
    z=rect(-88,-37,176,74,ink,18)+rect(-84,-33,168,66,'#39322d',15)
    z+=line('M-80 0H80',ivory,2.3,'stroke-dasharray="11 10"')
    defs.append('<clipPath id="lanes">'+rect(-84,-32,168,64,ink,14)+'</clipPath>')
    cars=''
    for i,col in enumerate((orange,mint)):
        car=rect(-19,-9,38,18,col,6,'stroke="#100e0c" stroke-width="2"')
        car+=rect(-12,-7,24,14,ink,4)+rect(-8,-7,15,14,col,2)
        car+=line('M16 -5v2M16 4v2',ivory,3)
        if not i:
            car+=line('M-23 -6v-7h9M14 -13h9v7M23 6v7h-9M-14 13h-9v-7','#faffb9',2.5)
        start,end,y=(-112,112,-16) if not i else (112,-112,16)
        cars+=slide(at(0,0,car,180*i),f'{start} {y};{end} {y}','0;1',3.8-i*.9,1.85-i*1.07)
        cars+=at(20-48*i,y,group(car,'class="rest"'),180*i)
    z+=group(cars,'clip-path="url(#lanes)"')
    stripe=rect(-2,-34,5,68,'#fffad8',2)+rect(-13,-32,12,64,'#fffad8',0,'opacity=".26"')
    z+=slide(stripe,'-75 0;75 0;75 0;-75 0;-75 0','0;.28;.48;.76;1',3.8,.8)
    beam=path('M351 1814L264 1940L431 1927Z','#ffbd39','opacity=".25"')
    return pulse(beam,.8,3.8)+at(348,1944,z,-5)

def terminal():
    panel=rect(-68,-45,136,94,ink,13)
    panel+=rect(-65,-42,130,87,orange,10)+rect(-61,-23,122,64,ink,7)
    for j in range(3):
        panel+=circle(-51+13*j,-32,3.5,ivory)
    prompt=line('M-49 -13L-40 -5 -49 3',mint,4)
    text=mono('test',-31,3,22,ivory,'start',.3)
    defs.append('<clipPath id="typing"><rect x="-32" y="-16" width="60" height="21">'+
                '<animate attributeName="width" calcMode="discrete" values="0;14;27;40;60;60;0" keyTimes="0;.09;.18;.27;.36;.88;1" dur="4s" repeatCount="indefinite"/></rect></clipPath>')
    panel+=prompt+group(text,'clip-path="url(#typing)" class="motion"')+group(text,'class="rest"')
    ok=line('M-48 22l6 6 10 -12',mint,4)+mono('PASS',-23,30,20,mint)
    # The cursor follows each completed letter, then vanishes when the test passes.
    cursor=rect(0,-14,4,20,ivory)
    cursor+=animate('opacity','1;1;0;0','0;.43;.46;1',0)
    panel+=group(cursor+'<animateTransform attributeName="transform" type="translate" calcMode="discrete" values="-31 0;-17 0;-4 0;9 0;23 0;23 0" keyTimes="0;.09;.18;.27;.36;1" dur="4s" repeatCount="indefinite"/>','class="motion"')
    panel+=group(ok+animate('opacity','0;0;1;1;0','0;.46;.51;.91;1',0),'class="motion"')+group(ok,'class="rest"')
    return at(610,2209,panel,-6)

def signals():
    # Acknowledgements travel across the four portrait antennae.
    z=''
    for n,(x,y,col) in enumerate(((597,265,lemon),(926,213,mint),(576,432,ivory),(800,97,orange))):
        delay=round(1.4*n+.2,2)
        z+=pulse(circle(x,y,38,url('light' if col!=mint else 'green')),delay,6)
        ray=line('M-16 -16Q0 -30 16 -16M-24 -28Q0 -45 24 -28',ivory,3.4)
        z+=at(x,y,pulse(ray,delay,6),[-41,22,-75,19][n])
    return z

def bars(r,t):
    r.move(26+11*sin(t),19+4*cos(t),-7*cos(t),0,4)
    r.box(0,31,0,104,11,52,shell,ink,1.8)
    for j in range(4):
        x=j*24-36
        h=23+48*(.5+.5*sin(2*t+j*1.4))*(.8+.2*sin(t+j))
        r.box(x,25-h/2,1,18,h,26,('#cdffd9','#299865',url('jade')) if j!=1 else plastic,ink,1.9)
        r.segment([(x-5,31-h,15),(x+4,31-h,15)],'#ffffd3',2.3)
def optics(r,t):
    r.move(24+13*sin(t),16+7*cos(t),-6*cos(t),0,-6+5*sin(t))
    r.box(0,0,0,79,76,55,('#fff7dd','#f09b59',url('ceramic')),ink,2.2)
    r.ring(0,0,31,28,'#2c2823',ink,3)
    h=34+12*(.5+.5*cos(2*t))
    r.ring(0,0,29,h,'#211913','#453d35',2.4)
    r.ring(0,0,23,h+2,url('glass'),'#fe7320',5)
    r.ring(0,0,8+5*cos(2*t),h+3,'#190f13',n=12)
    r.ring(-9,-10,4,h+5,'#fff7dc',n=8)
    r.segment([(-26,-39,-5),(-8,-39,-5)],'#544436',5)
    r.segment([(-40,7,-5),(-40,7,11)],orange,6)
def code(r,t):
    press=max(0,cos(t))**4
    r.move(28+12*sin(t),19+5*sin(t+.2),-5*sin(t-.4),0,4)
    r.box(0,21,0,93,28,73,shell,ink,2)
    y=-21+17*press
    r.box(0,y,0,84,46,65,plastic,ink,2)
    r.inset(-32,y-16,64,32,34,ink,ink,4)
    for a in [-1,1]:
        r.segment([(15*a,y-8,35),(24*a,y,35),(15*a,y+8,35)],'#fff7d8',4.5)
    r.segment([(-4,y+10,35),(4,y-10,35)],orange,3.5)
    r.segment([(-29,25,37),(6,25,37)],'#966445',4)
    r.segment([(-29,25,37),(-25+29*(.5+.5*cos(t)),25,37)],'#94ff95',4)
def prize(x,y,fn,frames,period,offset,size=1):
    return at(x,y,Rig(frames,period,offset,size).build(fn))

# A single continuous lead winds through all four encounters.
lead=('M853 457 C1000 464 1014 682 872 805 C748 913 447 836 349 991 '
      'C298 1068 324 1214 379 1216 C445 1218 422 1147 373 1178 '
      'C266 1242 450 1293 553 1297 C630 1300 660 1354 636 1405 '
      'C552 1566 756 1620 552 1654 C468 1668 378 1679 356 1775 '
      'C335 1867 295 2013 403 2055 C518 2110 663 2120 616 2074 '
      'C583 2044 532 2085 592 2140 Q643 2166 612 2223 '
      'C557 2327 600 2463 772 2391 C838 2364 957 2333 1016 2408')
def cord():
    a=group(line(lead,'#bb4f13',17),'transform="translate(0 6)" opacity=".15"')
    a+=line(lead,ink,16)+line(lead,'#46352d',9)+line(lead,'#211b17',7)
    a+=line(lead,'#ff9c40',4,'stroke-dasharray="21 79" class="charge"')
    return a
def pod():
    def small(r,t):
        r.move(37+17*sin(t),23+5*cos(t),0,0,10*sin(t))
        r.box(0,0,0,36,36,36,('#ffe5a8','#ee6711',url('ceramic')),ink,2.5)
        r.inset(-12,-12,24,24,19,ink,ink,3)
        for k in (-5,5):r.segment([(k,-4,20),(k,4,20)],ivory,3.4)
    piece=Rig(10,2.6,.58).build(small)
    offsets=re.sub(r'(\d+) (\d+)',lambda m:f'{int(m[1])-853} {int(m[2])-457}',lead)
    track=f'<animateMotion path="{offsets}" dur="12s" begin="-1.3s" repeatCount="indefinite" calcMode="paced"/>'
    return at(853,457,group(piece+track,'class="motion"'))
def tag(x,y,i,t,c):
    badge=circle(x+23,y-7,22,c,f'stroke="{ink}" stroke-width="2"')+mono('0'+str(i),x+23,y,20,ink,'middle',-.3)
    return badge+mono(t,x+62,y,24,ink,'start',1)
def opening():
    a=rect(0,0,1000,H,ivory)
    rim='M0 0H1000V568C823 684 553 622 362 587Q150 548 0 594Z'
    defs.append('<clipPath id="sky">'+path(rim,'#fff')+'</clipPath>')
    a+=path(rim,orange)
    a+=logo(44,36,.95)+label('ORQEN',108,74,44,900,ink,-.024)
    a+=mono('AMMAN, JORDAN',947,66,22,ink,'end',1.2)+circle(733,59,7,ink)
    a+=mono('AI SYSTEMS ENGINEER',52,161,24)
    a+=label('Yaman',45,277,110,840,ink,-.009)
    a+=label('Obiedat.',45,376,114,840,ink,-.009,maxw=445)
    a+=label("Arabic NLP, vision & agents",51,426,31,660,ink,-.009,maxw=376)
    a+=rect(50,466,297,75,ink,38)+label('Open portfolio',78,514,29,800,ivory,-.01)+arrow(307,503,ivory,.85)
    a+=group(at(433,81,use('team'),0,.457),'clip-path="url(#sky)"')
    a+=spark(489,134,27,ivory,7,.5)+spark(450,168,12,ink,8,.8)
    a+=label('One engineer.',47,729,99,840,ink,-.01)
    a+=label('Multiple agents.',47,819,99,840,ink,-.01)
    a+=spark(814,699,28,orange,10,.4)+spark(782,738,11,ink,7,.5)
    return a
# Simple Icons paths, including the 16 marks used in the previous profile.
marks=json.loads(pathlib.Path(__file__).with_name("marks.json").read_text())
def mark(tool,x,y,d,c=ink):
    if tool=='PostGIS':
        # Location pin over a database.
        icon=ellipse(12,5.2,9.15,3.6,'none',f'stroke="{c}" stroke-width="1.9"')
        icon+=line('M2.85 5.2 V18 Q3 22 11 22 M2.85 11 Q4 14 10 14 M21.15 5.2V8',c,1.9)
        icon+=path('M17.5 23.7 C16.2 21.5 12 17.6 12 15 A5.5 5.5 0 1 1 23 15 Q23 18 17.5 23.7 M17.5 12.8 A2.2 2.2 0 1 0 17.5 17.2 A2.2 2.2 0 1 0 17.5 12.8',c,'fill-rule="evenodd"')
    elif tool=='Three.js':
        icon=line('M1.5 1L22.5 6.3 7.1 23Z M4.3 12L12 3.65 14.8 14.65Z M2.9 6.5L6.75 2.325 8.15 7.825Z M13.4 9.15L17.25 4.975 18.65 10.475Z M5.7 17.5L9.55 13.325 10.95 18.825Z',c,1.24)
    else:icon=path(marks[tool.upper()],c)
    return at(fmt(x-d/2),fmt(y-d/2),icon,0,d/24)
def techpair(x,y,tools):
    z=''
    for tool in tools:
        z+=mark(tool,x+18,y,35)
        z+=label(tool,x+46,y+10,29,700,ink,-.015)
        x+=46+width(tool,29,700,-.015)+38
    return z
def perform(data,actor,x,y):
    # The character and face overlays move in one coordinate system about the feet.
    return group(data, f'class="{actor}" style="transform-origin:{x}px {y}px"')

def gallery(split=False):
    parts=[]
    a=ellipse(855,511,77,20,url('depth'))
    a+=prize(853,458,seed,24,4.4,3.65,1.07)+spark(920,394,18,ivory,8,1.2)
    parts.append(a); a=''
    # Research
    a+=ellipse(167,1207,148,24,url('soft'))+perform(robot(1,-4,884,330),'scout',163,1180)
    a+=tag(475,960,1,'SCOUT / RESEARCH',lemon)
    a+=label('Pulga',470,1060,99,840,ink,-.008)
    a+=lines(['I built the Agent Council to','flag conflicting crisis reports','for a human reviewer.'],476,1110,34,37,467)+techpair(477,1224,['Python','PostgreSQL'])
    a+=prize(359,994,research,27,4.8,1,1.05)+research_glass()
    a+=spark(70,899,23,orange,10,1.8)+spark(42,929,10,ink,0,1.86)
    parts.append(a); a=''
    # Automation
    a+=ellipse(825,1605,150,28,url('soft'))+perform(robot(3,653,1290,323,True),'flux',808,1597)
    a+=tag(52,1352,2,'FLUX / AUTOMATION',mint)
    a+=label('VOC-360',45,1454,99,840,ink,-.008)
    a+=lines(['I linked each finding in an','Arabic PDF to the complaint','and the relevant procedure.'],53,1503,34,37,477)+techpair(54,1618,['FastAPI','React'])
    a+=stream()+prize(633,1400,bars,20,3,2.35)
    a+=spark(943,1308,25,orange,-7,1.1)+spark(907,1346,12,ink,-8,1.18)
    parts.append(a); a=''
    # Vision
    a+=ellipse(154,2006,136,19,url('soft'))+perform(robot(2,0,1702,329),'lens',155,1960)
    a+=tag(474,1747,3,'LENS / VISION','#fffdf5')
    a+=label('Aerial Traffic',470,1828,74,840,ink,-.007,maxw=465)
    a+=label('Analysis',470,1891,74,840,ink,-.007)
    a+=lines(['I tracked cars in drone video','and checked their speeds','against ground measurements.'],476,1932,33,33,476)+techpair(477,2030,['Python','OpenCV'])
    a+=tracking()+prize(356,1775,optics,18,3.8,1.7,1.04)
    a+=spark(61,1738,22,orange,9,2.5)+spark(42,1770,10,ink,9,2.65)
    parts.append(a); a=''
    # Code
    a+=ellipse(802,2390,163,32,url('soft'))+perform(robot(0,643,2061,347),'byte',809,2367)
    a+=tag(52,2152,4,'BYTE / CODE','#ff783a')
    a+=label('Moodle',46,2253,99,840,ink,-.008)
    a+=lines(['I built enrolment APIs and','stopped duplicate events','from inflating watch time.'],53,2303,34,36,470)+techpair(54,2416,['TypeScript','PostgreSQL'])
    a+=prize(602,2299,code,20,4,2.95,.84)+terminal()
    a+=spark(939,2094,21,orange,10,3.2)+spark(954,2127,10,ink,10,3.38)
    parts.append(a)
    return parts if split else join(parts)
def ending():
    a=path(f'M0 2499C344 2359 645 2581 1000 2432V{H}H0Z',orange)
    a+=mono('MY TOOLKIT',52,2570,22)
    a+=lines(['Python  /  TypeScript  /  FastAPI  /  NestJS  /  React','PyTorch  /  OpenCV  /  PostgreSQL  /  PostGIS  /  Docker'],52,2621,33,45,907)
    a+=label('See the work.',45,2810,118,840,ink,-.01,maxw=760)
    a+=circle(887,2766,64,ink)+arrow(887,2766,ivory,1.95)
    return a

# Light responses follow the carrier's distance along the cable. Three short
# cycles per circuit keep each encounter alive while scrolling through the page.
def animate(attr,values,times,offset,period=4):
    return f'<animate attributeName="{attr}" values="{values}" keyTimes="{times}" dur="{period}s" begin="-{offset:.3f}s" repeatCount="indefinite"/>'
def pulse(z,offset,period=4):
    return group(z+animate('opacity','0;1;1;0;0','0;.08;.16;.33;1',offset,period),'class="motion" opacity="0"')
def look(x,y,dx,angle):
    a=ellipse(0,0,85,53,url('visor'))
    eyes=''
    for u in (-dx,dx):
        k=animate('height','34;34;4;34;34','0;.32;.338;.36;1',1.3,6)
        k+=animate('y','-17;-17;-2;-17;-17','0;.32;.338;.36;1',1.3,6)
        eyes+=circle(u,0,35,url('lit'))
        eyes+=f'<rect x="{u-6.5}" y="-17" width="13" height="34" rx="6.5" fill="#fff3ce">{k}</rect>'
    eyes+='<animateTransform attributeName="transform" type="translate" values="0 0;6 7;6 7;0 0;0 0" keyTimes="0;.12;.32;.48;1" dur="6s" begin="-1.3s" repeatCount="indefinite"/>'
    return at(x,y,group(a+group(eyes),'class="motion"'),angle)
def lights(split=False):
    parts=[]
    defs.extend([
        grad('visor',[(0,'#0f0804',1),(.52,'#0f0804',1),(.97,'#120a05',0)],'',True),
        grad('lit',[(0,'#fff7e7',.45),(.46,'#ff941a',.18),(1,'#ff8e18',0)],'',True),
        grad('green',[(0,'#fffcce',1),(.21,'#a6ffc2',.91),(1,'#79ffbf',0)],'',True),
        grad('light',[(0,'#ffffeb',1),(.2,'#fff4ad',.94),(1,'#ff7800',0)],'',True)
    ])
    a=look(739,314,29.5,-15)+signals()
    parts.append(a); a=''
    # Reflections run across SCOUT's goggles.
    for j,(x,y) in enumerate([(158,1029),(218,1000)]):
        defs.append(f'<clipPath id="gog{j}">'+ellipse(0,0,29,33,ink)+'</clipPath>')
        glint=path('M-60 -40L-49 -40L-81 40L-92 40ZM-43 -40L-40 -40L-72 40L-75 40Z','#fff9db')
        glint+=f'<animateTransform attributeName="transform" type="translate" values="0 0;134 0;134 0" keyTimes="0;.18;1" dur="4s" begin="-{fmt(2.3-.1*j)}s" repeatCount="indefinite"/>'
        a+=at(x,y,group(group(glint,'class="motion" opacity=".62"'),f'clip-path="url(#gog{j})"'),-19)
    parts.append(perform(a,'scout',163,1180)); a=''
    a+=pulse(circle(788,1308,44,url('green')),1.84,3)
    for i in range(2):
        p=1.84-.22*i
        ring=animate('r','15;47;47','0;.26;1',p,3)+animate('opacity','.95;0;0','0;.26;1',p,3)
        a+=f'<circle class="motion" cx="788" cy="1308" r="15" opacity="0" stroke="#2e9961" fill="none" stroke-width="3">{ring}</circle>'
    parts.append(perform(a,'flux',808,1597)); a=''
    # LENS focuses on the small camera at the next bend.
    a+=perform(pulse(circle(194,1786,40,url('light')),1.74,3.8),'lens',155,1960)
    marks=line('M-60 -39V-59H-40M40 -59H60V-39M60 39V59H40M-40 59H-60V39',orange,4)
    marks+='<animateTransform attributeName="transform" type="scale" values="1.3;1;1;1.3;1.3" keyTimes="0;.08;.2;.29;1" dur="3.8s" begin="-1.74s" repeatCount="indefinite"/>'
    a+=at(356,1775,pulse(group(marks),1.74,3.8))
    parts.append(a); a=''
    a+=pulse(at(842,2208,line('M2 -18L-2 18','#ffae33',6),18),3.2)
    a+=pulse(circle(888,2095,46,url('light')),2)
    parts.append(perform(a,'byte',809,2367))
    return parts if split else join(parts)

def build():
    defs.extend([art('team'),art('agents')])
    sheet=opening()+cord()+pod()+gallery()+lights()+ending()
    title="Yaman Obiedat · ORQEN"
    desc="AI systems engineer in Amman, Jordan. A small cube travels between SCOUT, FLUX, LENS and BYTE, connecting four of my projects."
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1000" height="{H}" viewBox="0 0 1000 {H}" role="img" aria-labelledby="title desc"><title id="title">{title}</title><desc id="desc">{desc}</desc><style>{css}</style><defs>'+join(defs)+'</defs>'+sheet+'</svg>'
    pathlib.Path('relay.svg').write_text(svg)
if __name__=='__main__':build()

