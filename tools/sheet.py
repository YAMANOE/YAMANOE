"""Build the continuous, linked GitHub profile from the root of YAMANOE.
python tools/sheet.py ../YAMANOE.github.io/assets
All artwork is self-contained. Publish and check assets before updating README.md.
"""
from compose import *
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
    doc=f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" {options} role="img" aria-labelledby="t"><title id="t">{title}</title><style>{css}</style><defs>'+dependencies(content)+'</defs>'+content+'</svg>'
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
        ('orqen',web,'ORQEN · Yaman Obiedat, AI systems engineer in Amman, Jordan. One engineer. Multiple agents. Open portfolio.'),
        ('scout',web+'#project/pulga','SCOUT · Pulga. I built the Agent Council and its database, connecting research, debate and human review to executive reports.'),
        ('flux',web+'#project/voc-360','FLUX · VOC-360. I connected complaint investigations to evidence checks, procedure retrieval and Arabic PDF reports.'),
        ('lens',web+'#project/aerial-traffic-analysis','LENS · Aerial Traffic Analysis. I tracked vehicles in drone footage, measured zone occupancy and calibrated speeds against ground truth.'),
        ('byte',web+'#project/moodle-people-enrolment','BYTE · Moodle People & Enrolment. I built enrolment APIs and bilingual management tools, making sure repeat video events count once.')]
    for i,head in enumerate(ids):
        y,end=boundaries[i:i+2]
        layer=backstage if i==0 else rect(-1,y-2,1002,end-y+4,ivory)
        layer+=cord()+pod()+bodies[i]+details[i]
        if i:
            cx,cy=[(913,955),(476,1346),(911,1740),(475,2146)][i-1]
            layer+=curve(cx,cy)
        band(*head,end-y,layer,y)
def toolkit():
    a=rect(-1,-1,1002,540,orange)
    a+=path('M-1 -2H1001V8C720 166 311 -51 -1 81Z',ivory)
    a+=label('What I build.',48,195,94,840,ink,-.01)
    a+=spark(904,119,35,ivory,8,.25)+spark(851,158,16,ink,5,.45)
    info=['I build tools that understand Arabic, track traffic in videos','and help AI agents work together. I want people to see','the evidence behind each answer.']
    a+=lines(info,53,259,36,44,895)
    a+=mono('MY TOOLKIT',53,418,24)
    stack=['Python  /  TypeScript  /  FastAPI  /  NestJS  /  React','PyTorch  /  OpenCV  /  PostgreSQL  /  PostGIS  /  Docker']
    a+=lines(stack,52,471,35,46,914)
    band('toolkit',web+'#about','About Yaman. '+' '.join(info)+' '+' · '.join(stack),538,a)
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
    cats=[
      ('repos','Public code.',profile+'?tab=repositories','Public repositories on GitHub',[
        ('source','ORQEN portfolio','Code for the interactive tour and its four agents.',git+'yaman-portfolio-studio'),
        ('recs','NextGen Recommender','Explains recommendations using feedback and metadata.',git+'recom_sys'),
        ('nlp','Toxic Text Classification','Compares BiLSTM and LoRA-tuned DistilBERT by class.',git+'nlp_pro1'),
        ('law','RegTech','The earlier public version of my Jordanian legal search project.',git+'rag-tech'),
        ('rag','Mini-RAG','A course project on retrieval-augmented generation.',git+'mini-rag-1')]),
      ('work','More work.',web+'#work','More projects and collaborations',[
        ('traffic','Traffic Intelligence','Bilingual route planning and corridor analysis with evidence checks.','traffic-intelligence'),
        ('agri','AgriBot AI','My graduation project uses Raspberry Pi sensor data to recommend crops and fertilizer.','agribot-ai'),
        ('signal','Intelligent Traffic Light','Our team combined SUMO and YOLO at Wadi Saqra.','intelligent-traffic-light'),
        ('tower','Government Control Tower','Our team connected the work of AI agents to human review.','government-control-tower'),
        ('regtech','TashreeatCom / RegTech V3','Bilingual legal assistance, obligation extraction and conflict analysis.','tashreeatcom-regtech')])]
    colors=[orange,lemon,mint,'#ffcda2','#fff9f0',lemon,mint,orange,'#ffcda2','#fff9f0']
    for s,(key,title,href,alt,items) in enumerate(cats):
        h=238 if not s else 180
        z=rect(-2,-2,1004,h+4,ivory)
        if not s:
            z+=path('M-1 -1H1001V41Q795 -4 537 56T-1 75Z',orange)
            z+=wire(88,186,h+2)+circle(88,179,13,ink)+circle(88,179,6,orange)
        else:
            z+=wire(88,-2,h+2)
            z+=circle(88,112,13,ink)+circle(88,112,6,orange)
        z+=label(title,152,h-36,89,840,ink,-.012)
        z+=spark(842,h-91,29,orange,10,1.7+s)+spark(883,h-53,14,ink,-11,2+s)
        band(key,href,alt,h,z)
        for i,(name,heading,about,link) in enumerate(items):
            if s:link=web+'#project/'+link
            if name=='agri':
                body=['My graduation project uses Raspberry Pi sensor data','to recommend crops and fertilizer.']
            elif name=='regtech':
                body=['Bilingual legal assistance, obligation extraction','and conflict analysis.']
            elif name=='traffic':
                body=['Bilingual route planning and corridor analysis','with evidence checks.']
            elif name=='law':
                body=['An earlier version of a Jordanian legal search tool.']
            elif name=='tower':
                body=['Our team paired AI agents with human reviewers.']
            else:body=[about]
            height=132+36*(len(body)-1)
            m=height//2
            z=rect(-1,-2,1002,height+4,ivory)+wire(88,-3,height+3)
            z+=at(88,m,icon(i+5*s,colors[5*s+i]))
            z+=label(heading,154,57,47,840,ink,-.01,maxw=696)
            z+=lines(body,155,101,31,37,714)
            z+=curve(921,m)
            band(name,link,heading+'. '+about,height,z)
def navigation():
    z=rect(-2,-1,1004,230,ivory)
    z+=wire(88,-1,65)+circle(88,66,15,ink)+circle(88,66,7,orange)
    z+=path('M-2 88C308 195 715 0 1002 79V235H-2Z',orange)
    z+=label('See the work.',44,206,90,840,ink,-.013)+arrow(908,169,ink,2.5)
    band('explore',web+'#work','See all projects',228,z)
    for i,(name,text,href) in enumerate([('tour','Tour',web+'#tour/1'),('all','Projects',web+'#work'),('linkedin','LinkedIn','https://www.linkedin.com/in/yaman-obiedat'),('contact','Contact','mailto:yamanobiedat5@gmail.com')]):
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
    cols=(len(levels)+(first.weekday()+1)%7+6)//7
    def corner(x,z):
        # Receding edges converge at the same vanishing point.
        perspective=1/(1.177-.177*z/7)
        return (500+(x/cols-.5)*930*perspective,531+40.5*z*perspective)
    defs.append(grad('deck',[(0,'#87451d',.20),(.7,'#844219',.12),(1,'#481a02',0)],'',True))
    defs.append(grad('trace',[(0,'#fff6be',1),(.21,'#ffba51',.83),(.72,'#ff7d2e',.24),(1,'#fa7826',0)],'',True))
    a=ellipse(500,522,549,383,url('deck'))
    shapes=[[] for _ in range(5)]
    for i,c in enumerate(levels):
        x,z=divmod(i+(first.weekday()+1)%7,7)
        points=[corner(x+u,z+v) for u,v in ((.08,.13),(.2,.065),(.8,.065),(.92,.13),(.92,.87),(.8,.935),(.2,.935),(.08,.87))]
        shapes[int(c)].append(value_path(points))
    floor=['#3b3530','#88401e','#cc571f','#ff8726','#ffdf8e']
    for c,pp in zip(floor,shapes):
        if not pp:continue
        geom=join(pp)
        a+=group(path(geom,'#0b0908',f'stroke="#0b0908" stroke-width="2"'),'transform="translate(0 3)"')
        a+=path(geom,c)
    # The real tiles stay fixed. Only a travelling pool of light crosses them.
    defs.append('<clipPath id="squares">'+path(join(join(p) for p in shapes),'#fff')+'</clipPath>')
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
    active=len(levels)-levels.count('0')
    z+=mono('GITHUB CONTRIBUTIONS',50,881,23,ivory,'start',1.4)
    z+=label(f'{active} active days',48,931,43,840,ivory,-.01)
    z+=mono(first.strftime('%b %d').upper()+' – '+last.strftime('%b %d, %Y').upper(),948,914,24,ivory,'end',1.15)
    band('rally',profile+f'?tab=overview&amp;from={first}&amp;to={last}',f'Agent rally. Four robots pass the cube over my GitHub contributions. {active} active days from {first} to {last}.',969,z)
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

