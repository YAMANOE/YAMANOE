"""Build the continuous, linked GitHub profile from the root of YAMANOE.
python tools/sheet.py ../YAMANOE.github.io/assets
All artwork is self-contained. Publish and check assets before updating README.md.
"""
from compose import *
import activity
from datetime import date,timedelta
from xml.etree import ElementTree as ET

out=pathlib.Path("assets/crew")
out.mkdir(parents=True,exist_ok=True)
web="https://yamanoe.github.io/"
git="https://github.com/YAMANOE/"
profile="https://github.com/YAMANOE"
years=pathlib.Path(__file__).with_name("activity.txt").read_text().split()
first=date.fromisoformat(years[0])
levels=years[1]
last=first+timedelta(days=len(levels)-1)
assert set(levels)<=set('01234') and len(levels)>330
defs.extend([art('team'),art('agents')])
bands=[]
def dependencies(svg):
    mapping={re.search(r'\bid="([^"]+)"',v)[1]:v for v in defs}
    used=set()
    while True:
        need=set(re.findall(r'(?:href="|url\()#([\w-]+)',svg))-used
        if not need:break
        used.update(need)
        svg=join(mapping[i] for i in sorted(need))
    return join(v for i,v in mapping.items() if i in used)
def band(name,href,alt,h,content,y=0,w=1000):
    title=html.escape(alt,quote=True)
    options=f'width="{w}" height="{h}" viewBox="0 {y} {w} {h}" preserveAspectRatio="none"'
    styles=css if name in ('scout','flux','lens','byte') else re.sub(r'\.scout\{.*?\.rest\{', '.rest{',css,flags=re.S)
    doc=f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" {options} role="img" aria-labelledby="t"><title id="t">{title}</title><style>{styles}</style><defs>'+dependencies(content)+'</defs>'+content+'</svg>'
    ET.fromstring(doc)
    target=out/(name+'.svg')
    target.write_text(doc)
    bands.append(f'<a href="{href}"><img align="top" width="{w//10}%" src="{target}" alt="{title}"></a>')
def curve(x,y,c=ivory):
    return circle(x,y,25,c,f'stroke="{ink}" stroke-width="2.7"')+arrow(x,y,ink,.8)
def top():
    backstage=opening()
    bodies=gallery(True)
    details=lights(True)
    boundaries=[0,856,1260,1665,2050,2440]
    ids=[
        ('orqen',web,'ORQEN · Yaman Obiedat, AI systems engineer in Amman, Jordan. Arabic NLP, vision and agents. One engineer. Multiple agents. Open portfolio.'),
        ('scout',web+'#project/pulga','SCOUT · Pulga. I built the Agent Council to flag conflicting crisis reports for a human reviewer. Python and PostgreSQL.'),
        ('flux',web+'#project/voc-360','FLUX · VOC-360. I linked each finding in an Arabic PDF to the complaint and the relevant procedure. FastAPI and React.'),
        ('lens',web+'#project/aerial-traffic-analysis','LENS · Aerial Traffic Analysis. I tracked cars in drone video and checked their speeds against ground measurements. Python and OpenCV.'),
        ('byte',web+'#project/moodle-people-enrolment','BYTE · Moodle People & Enrolment. I built enrolment APIs and stopped duplicate events from inflating watch time. TypeScript and PostgreSQL.')]
    for i,head in enumerate(ids):
        y,end=boundaries[i:i+2]
        layer=backstage if i==0 else rect(-1,y-2,1002,end-y+4,ivory)
        layer+=cord()+pod()+bodies[i]+details[i]
        if i:
            cx,cy=[(913,955),(476,1346),(911,1740),(475,2146)][i-1]
            layer+=curve(cx,cy)
        band(*head,end-y,layer,y)
def toolkit():
    groups=[
       ('AI & VISION',['PyTorch','TensorFlow','OpenCV','Ollama','Hugging Face','scikit-learn']),
       ('APIS & DATA',['Python','FastAPI','NestJS','PostgreSQL','Qdrant','Redis']),
       ('WEB & MAPS',['React','TypeScript','Next.js','Three.js','PostGIS','OpenStreetMap']),
       ('DEVELOPER TOOLS & CLOUD',['Claude Code','Jupyter','Git','Docker','Supabase','GitHub Actions'])]
    a=rect(-1,-1,1002,1309,orange)
    a+=path('M-1 -2H1001V8C720 166 311 -51 -1 81Z',ivory)
    a+=label('Tools I use.',48,198,100,840,ink,-.01)
    a+=spark(904,119,35,ivory,8,.25)+spark(851,158,16,ink,5,.45)
    for n,(title,tools) in enumerate(groups):
        y=268+n*257
        a+=circle(63,y-9,9,ink)+mono(title,89,y,26,ink,'start',1.15)
        for j,tool in enumerate(tools):
            x=84+(j%3)*308;cy=y+67+(j//3)*92
            a+=circle(x,cy+3,34,ink)+circle(x,cy,34,ivory,f'stroke="{ink}" stroke-width="2.6"')
            a+=mark(tool,x,cy,39)
            a+=label(tool,x+48,cy+11,33,720,ink,-.014,maxw=221)
    band('toolkit',web+'#about','Tools I use. '+' · '.join(t+' — '+', '.join(v) for t,v in groups),1261,a)
def icon(k,col):
    a=circle(0,0,38,col,f'stroke="{ink}" stroke-width="3.3"')
    marks=[
        'M-8 -11L-20 0 -8 11M8 -11L20 0 8 11M3 -17L-3 17',
        'M-16 10L-4 -10 16 6M-16 10L16 6',
        'M-20 16L-7 -16 6 16M-16 6H1M13 -12V3M13 13v1',
        'M-21 -7L0 -19 21 -7ZM-14 0V11M0 0V11M14 0V11M-20 18H20',
        'M-19 -14Q-8 -17 0 -10Q8 -17 19 -14V12Q7 10 0 17Q-9 10 -19 12ZM0 -9V16',
        'M-15 13H5C18 13 18 -2 6 -2H-7C-17 -2 -17 -15 -5 -15H14M8 -21L15 -15 8 -9',
        'M-3 20C-3 -3 14 -3 20 -19C0 -19 -7 -12 -3 4M-4 9C-5 -5 -17 -5 -21 -6C-21 6 -14 12 -4 9',
        'M-5 -22H5Q11 -22 11 -16V16Q11 22 5 22H-5Q-11 22 -11 16V-16Q-11 -22 -5 -22Z',
        'M-15 -6H15L20 -16H-20ZM-7 -6L-11 18H11L7 -6M0 -16V-23M-6 3H6',
        'M0 -17V17M-11 18H11M-18 -10H18M-13 -10L-21 6H-5ZM13 -10L5 6H21ZM-21 6Q-13 14 -5 6M5 6Q13 14 21 6']
    a+=line(marks[k],ink,4)
    if k==1:
        for x,y in [(-16,10),(-4,-10),(16,6)]: a+=circle(x,y,5.5,ivory,f'stroke="{ink}" stroke-width="3"')
    if k==7:
        for y in (-12,0,12): a+=circle(0,y,3.6,ink)
    return a
def wire(x,y,end):
    d=f'M{x} {y}V{end}'
    return line(d,ink,6)+line(d,orange,2.6,'stroke-dasharray="18 82" class="charge"')
def directory():
    z=rect(-2,-2,1004,238,ivory)
    z+=path('M-1 -1H1001V41Q795 -4 537 56T-1 75Z',orange)
    z+=wire(88,186,239)+circle(88,179,13,ink)+circle(88,179,6,orange)
    z+=label('Public code.',152,205,92,840,ink,-.012)
    z+=spark(828,145,29,orange,10,1.7)+spark(869,183,14,ink,-11,2)
    band('repos',profile+'?tab=repositories','Public repositories on GitHub',235,z)
    items=[
      ('law','RegTech',['Trace a Jordanian law query from the search','box to the legislation graph.'],'rag-tech',3,lemon),
      ('recs','NextGen Recommender',['See how metadata and feedback shape','a movie recommendation.'],'recom_sys',1,mint),
      ('nlp','Toxic Text Classification',['In my tests, BiLSTM reached 88% accuracy','and DistilBERT with LoRA reached 67%.'],'nlp_pro1',2,'#fbb791'),
      ('source','ORQEN portfolio',['See how scrolling moves the 3D camera','through four interactive stories.'],'yaman-portfolio-studio',0,orange)]
    for name,title,explain,link,k,color in items:
        z=rect(-1,-1,1002,187,ivory)+wire(88,-4,190)+at(88,90,icon(k,color))
        z+=label(title,154,58,48,840,ink,-.014,maxw=703)
        z+=lines(explain,155,105,34,38,714)
        z+=curve(921,91)
        band(name,git+link,title+'. '+' '.join(explain),185,z)
def navigation():
    z=rect(-2,-1,1004,230,ivory)
    z+=wire(88,-1,65)+circle(88,66,15,ink)+circle(88,66,7,orange)
    z+=path('M-2 88C308 195 715 0 1002 79V235H-2Z',orange)
    z+=label('All 12 projects.',44,206,88,840,ink,-.013)+arrow(908,169,ink,2.5)
    band('explore',web+'#work','All 12 projects',228,z)
    for i,(name,text,href) in enumerate([('tour','Tour',web+'#tour/1'),('all','Code',profile+'?tab=repositories'),('linkedin','LinkedIn','https://www.linkedin.com/in/yaman-obiedat'),('contact','Contact','mailto:yamanobiedat5@gmail.com')]):
        z=rect(-1,-1,252,138,orange)
        x=[44,29,14,-1][i]
        z+=rect(x,24,207,81,ink,41)
        z+=label(text,x+85,76,34,800,ivory,-.008,align='mid',maxw=130)
        z+=arrow(x+176,64,ivory,.70)
        band(name,href,text,134,z,w=250)

# Four-player rally, on the public calendar. The cube and each player share the
# same time base, with short ballistic jumps and a separate arc for every pass.
period=9.6
order=[0,3,2,1,0,2,3,1]
contacts=[(247,399),(376,458),(544,501),(763,422)]
arc=[116,105,127,94,149,103,141,109]
jerseys=['#ffcc30','#ff631d','#ffdec5','#86f5ac']
N=160
def flight(t):
    k=int(math.floor(t))%8
    u=t%1
    a,b=contacts[order[k]],contacts[order[(k+1)%8]]
    return (a[0]*(1-u)+b[0]*u,a[1]*(1-u)+b[1]*u-4*u*(1-u)*arc[k])
def hop(i,t):
    phase=min(((t-hit+4)%8-4 for hit,p in enumerate(order) if p==i),key=abs)
    rising=max(0,1-(phase/.30)**2)
    drift=(15,-7,-9,-14)[i]*max(0,1-(phase/.55)**2)**2
    bounce=5*math.sin(pi*t+i)*max(0,1-rising)
    return drift+bounce,-(42,39,44,43)[i]*rising
def travel(data,fn,offset=0,n=N):
    # The poster frame is taken halfway through a long cross-court pass.
    pts=[fn((i*8/n+.5-offset)%8) for i in range(n+1)]
    values=';'.join(fmt(x)+' '+fmt(y) for x,y in pts)
    x,y=pts[0]
    anim=f'<animateTransform attributeName="transform" type="translate" values="{values}" dur="{period}s" repeatCount="indefinite"/>'
    return at(fmt(x),fmt(y),group(data,'class="rest"'))+group(data+anim,'class="motion"')
def glowspot(i,x,y):
    # Hit sparks, timed with the exact landing on the player's hand or aerial.
    z=join(at(0,0,line('M0 -33V-48',jerseys[i],4),a) for a in range(0,360,45))
    frags=''
    for hit,p in enumerate(order):
        if p!=i:continue
        advance=((.5-hit)*1.2+.04)%period
        pulseTime=f'dur="{period}s" begin="-{advance:.3f}s" repeatCount="indefinite"'
        frags+=group(z+f'<animateTransform attributeName="transform" type="scale" values=".66;1.24;1.24" keyTimes="0;.035;1" {pulseTime}/><animate attributeName="opacity" values="0;1;0;0" keyTimes="0;.007;.036;1" {pulseTime}/>','class="motion" opacity="0"')
    return at(x,y,frags)
def court():
    mask, floor = activity.tiles(first, levels)
    defs.append(grad('deck',[(0,'#87451d',.20),(.7,'#844219',.12),(1,'#481a02',0)],'',True))
    defs.append(grad('trace',[(0,'#fff6be',1),(.21,'#ffba51',.83),(.72,'#ff7d2e',.24),(1,'#fa7826',0)],'',True))
    a=ellipse(500,522,549,383,url('deck'))
    a+=activity.slot('floor',floor)
    defs.append('<clipPath id="squares">'+activity.slot('mask',mask)+'</clipPath>')
    beam=travel(ellipse(0,0,113,125,url('trace')),lambda t:(flight(t)[0],630+(flight(t)[1]-340)*.75),n=80)
    a+=group(beam,'clip-path="url(#squares)" opacity=".86"')
    a+=line('M500 528V810','#ffddaf',3,'stroke-dasharray="11 12" opacity=".67"')
    for x,y,r in [(137,579,90),(863,585,88),(340,732,100),(676,722,95)]:
        a+=ellipse(x,y,r+14,28,'#150e0b','opacity=".59"')+ellipse(x,y,r-15,16,'#100b09','opacity=".76"')
    return a
def rally():
    dark='#181513'
    z=rect(-1,-2,1002,974,dark)
    z+=path('M-1 -2H1001V38C649 148 414 -4 -1 69Z',orange)
    z+=label('Agent rally.',47,202,101,840,ivory,-.015)
    z+=mono('4 PLAYERS',941,185,25,ivory,'end',1.2)+circle(768,176,8,mint)
    z+=court()
    z+=spark(143,276,18,'#ffac46',9,.1)+spark(877,313,23,mint,-13,1.2)
    players=[(1,34,388,200,False),(0,219,513,231,False),(2,547,506,235,True),(3,765,391,203,True)]
    for k in [0,3,1,2]:
        img,x,y,w,flip=players[k]
        z+=travel(robot(img,x,y,w,flip),lambda t:hop(k,t))
        z+=glowspot(k,*contacts[k])
    for n in range(5,0,-1):
        z+=travel(circle(0,0,12-n*1.7,ivory,f'opacity="{.96-.15*n:.2f}"'),flight,n*.034,n=96)
    ball=circle(0,0,53,url('lit'))+prize(0,0,seed,20,2.4,1,.48)
    z+=travel(ball,flight)
    z+=mono('GITHUB CONTRIBUTIONS',50,881,23,ivory,'start',1.4)
    z+=activity.slot('score',activity.footer(first,levels))
    band('rally',profile+'?tab=overview',activity.title(first,levels),969,z)
    # Automated commits land on output, separate from the account's contributions.
    bands[-1]=('<a href="'+profile+'?tab=overview"><img align="top" width="100%" '
               'src="https://raw.githubusercontent.com/YAMANOE/YAMANOE/output/agent-rally.svg" '
               'alt="Agent rally. Four robots pass the cube across my daily GitHub activity over the past year."></a>')
def build_sheet():
    top()
    toolkit()
    directory()
    navigation()
    rally()
    # Inline links share the same line box. Any spaces between tags could wrap
    # on phones and break the continuous artwork, particularly the four buttons.
    pathlib.Path('README.md').write_text('<p>'+join(bands)+'</p>\n')
if __name__=='__main__':build_sheet()

