import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from kit import *
W,H=1600,800
def linter():
    reset(); studio('#4a35ff',(0,-13.5,3.7),(0,0,2.72),36)
    title('SKILL AUDITOR',2.0,2.6,5.05,'#1b0fa8')
    # conveyor
    box((16,1.5,.34),(-1.2,.0,.62),.16,mat('#1a1c4a',.35,coat=.4)); 
    for i in range(33): rod(.05,(-9+i*.5,-.6,.8),(-9+i*.5,.6,.8),mat('#3a3d85',.4))
    for x in (-6,-2.6,.8,4.2): box((.3,1.1,.5),(x,0,.25),.08,GREY())
    def parcel(x,label,body,ink): 
        box((1.35,1.1,1.05),(x,0,1.36),.12,body); 
        if label: words('SKILL.md',.25,(x,-.565,1.36),ink,.008,.002,font='mono')
    parcel(-4.6,1,WHITE(),mat('#1a1c4a')); 
    # scanner: open portal, glass front
    P=WHITE(); X=-.9
    box((.42,2.3,3.0),(X-1.35,0,1.6),.18,P); box((.42,2.3,3.0),(X+1.35,0,1.6),.18,P); box((3.1,2.3,.5),(X,0,3.1),.2,P)
    ring_=mat('#ff4a2e',.4,glow=1.3); PULSE.append((ring_,1.3,.1))
    for x in (X-1.35,X+1.35): box((.07,.05,2.0),(x,-1.17,1.85),.02,ring_)
    box((1.9,.05,.36),(X,-1.16,3.1),.08,DARK()); words('RISKY',.27,(X,-1.2,3.1),mat('#ff6a4a',.4,glow=1.3),.005,.002)
    # what the scan reveals
    box((1.45,1.15,1.12),(X,0,1.4),.12,mat('#c9fbff',.03,glass=1)); 
    box((1.9,.1,1.7),(X,.95,1.75),.1,mat('#a5f4ff',.4,glow=.75)); ball(.36,(X,0,1.33),mat('#1a1040',.25,coat=1)); rod(.09,(X+.12,0,1.62),(X+.17,0,1.72),GREY()); rod(.03,(X+.17,0,1.72),(X+.34,-.02,1.84),mat('#1a1040')); ball(.1,(X+.36,-.02,1.86),mat('#ff4a1c',.4,glow=1.6))
    parcel(2.0,1,WHITE(),mat('#1a1c4a')); d=mat('#12c98f',.3,coat=.6); rod(.3,(2.5,-.5,1.95),(2.5,-.66,1.95),d); rod(.045,(2.38,-.7,1.95),(2.47,-.7,1.85),WHITE()); rod(.045,(2.47,-.7,1.85),(2.64,-.7,2.06),WHITE())
    robot((4.75,-1.2,.1),face=-.5,s=1.1,look=(-.35,.05),eyes='wide',eye='#ffb35c',accent='#ff5a36',armL=((-.95,-.25,1.35),(-1.25,-.7,1.6)),armR=((.88,-.2,1.0),(.8,-.6,1.15)),tilt=.08)
def api():
    reset(); studio('#00a79d',(0,-13.5,4.4),(0,0,2.65),36)
    title('API REHEARSAL',1.95,2.6,4.75,'#006b66')
    # the reply: a crate that says 200 OK, with 13 places and 12 items
    cx=-1.7
    box((7.4,2.3,1.35),(cx,0,.72),.22,WHITE())
    words('200 OK',.9,(cx,-1.17,.72),mat('#00b877',.4,glow=.5),.03,.01)
    tray=box((7.0,2.0,.12),(cx,.05,1.42),.05,mat('#123a52',.4,coat=.4))
    miss_=mat('#ff2f1c',.4,glow=1.5); PULSE.append((miss_,1.5,.05)); k=0
    for row,n in ((0,7),(1,6)):
        for i in range(n):
            x=cx+(i-(n-1)/2)*.95; y=-.42+row*.92; k+=1
            miss=(row==0 and i==4)
            ring(.33,.045 if not miss else .07,(x,y,1.5),miss_ if miss else GREY())
            if not miss: ball(.34,(x,y,1.76),mat('#ffd34d',.22,coat=.8))
    robot((4.35,-.7,.1),face=-.6,s=1.2,look=(-.3,.16),eye='#7dffcf',accent='#ff6a3d',armL=((-.95,-.35,1.3),(-1.45,-.75,1.45)),tilt=.1)
def skills():
    reset(); studio('#ff9d0a',(0,-13.5,3.5),(0,0,2.72),36)
    title('AGENT SKILLS',2.1,2.6,5.05,'#c23d00')
    cols=['#5a4bff','#ff5a36','#12b5b0','#ff4f9a','#2f8dff']
    def cart(t,x,y,z,c,rz=0,s=1,ry=0):
        g=group((x,y,z),(0,ry,rz),s); box((1.5,.34,.98),(0,0,0),.14,mat(c,.3,coat=.6),g); box((1.2,.05,.6),(0,-.165,.06),.06,WHITE(),g); box((.9,.2,.12),(0,0,-.5),.04,mat('#e8c15a',.25,metal=1),g)
        o=words(t,.36 if len(t)<4 else .27,(0,-.2,.06),mat('#1a1c4a',.4),.01,.003,g); g['label']=o; return g
    rows=[['CEO','PM','QA'],['SRE','CFO','HR'],['SEO','SDR','CSM']]
    for sx in (-1,1):
        box((5.0,.5,3.55),(sx*4.55,.9,1.85),.22,WHITE())
        for r in range(3): box((4.7,.7,.1),(sx*4.55,.72,.32+r*1.12),.04,GREY())
    n=0
    left=[['CEO','PM','QA'],['SRE','CFO','HR'],['SEO','SDR','CSM']]; right=[['COO','FE','BE'],['PMM','Data','CMO'],['Legal','EA','AE']]
    for sx,g in ((-1,left),(1,right)):
        for r,row in enumerate(g):
            for i,t in enumerate(row): n+=1; cart(t,sx*4.55+(i-1)*1.56,.45,.95+(2-r)*1.12,cols[(n*2+r)%5],s=.94)
    r=robot((0,-1.3,.1),face=0,s=1.22,look=(0,.06),eye='#5ff2ff',accent='#5a4bff',eyes='happy',armL=((-.95,-.3,1.05),(-.62,-.75,1.0)),armR=((.95,-.3,1.05),(.62,-.75,1.0)))
    global HELD; HELD=cart('CTO',0,-2.35,1.32,'#5a4bff',s=.95); BOB.append((HELD,1.32,.09*1.22,0))
def deck():
    reset(); studio('#ff3f86',(0,-13.5,4.6),(0,0,2.5),36)
    title('24 TOOLS',1.9,2.8,5.2,'#a80f4a')
    T='JSON JWT RegEx cURL Cron Hash PDF ZIP CSV URL Base64 Color HTML Diff DNS API Hooks Certs PII Skills Audit Tests Setup WhatsApp'.split(); assert len(T)==24
    g=group((0,-1.5,1.32),(.95,0,0),.78); box((13.1,4.9,.45),(0,0,-.3),.2,WHITE(),g)
    cols=['#4a35ff','#ff9d0a','#00a79d','#2f8dff','#ff5a36']
    for i,t in enumerate(T):
        x=(i%8-3.5)*1.58; y=(1-i//8)*1.5; box((1.42,1.32,.5),(x,y,.12),.16,mat(cols[(i*2+i//8)%5],.6),g)
        words(t,.42 if len(t)<4 else .34 if len(t)<6 else .27 if len(t)<8 else .21,(x,y,.375),mat('#ffffff',.4,glow=.6),.006,.002,g,rot=(0,0,0))
    robot((0,1.0,1.28),s=.95,look=(0,.18),eyes='happy',accent='#4a35ff',armL=((-1.1,-.1,1.55),(-1.35,-.3,2.1)),armR=((1.1,-.1,1.55),(1.35,-.3,2.1)))
def profile():
    reset(); studio('#8a2bff',(0,-15,3.2),(0,0,2.1),40)
    words('HAARDIK',2.6,(0,.1,1.02),mat('#ffffff',.3,glow=.6),.015,.02,track=1.04); words('HAARDIK',2.6,(0,.55,1.02),mat('#4a10a8',.45),.42,.012,track=1.04)
    robot((-1.15,.3,1.82),s=.98,look=(.1,.12),eyes='happy',accent='#ff5a36',armL=((-1.0,-.1,1.5),(-1.25,-.2,2.05)))
    robot((5.2,-1.6,.1),face=-.4,s=.8,look=(-.25,.04),accent='#00a79d',eye='#7dffcf',armL=((-.92,-.3,1.05),(-.6,-.78,1.1)),armR=((.92,-.3,1.05),(.55,-.8,1.1)))
    robot((-5.2,-1.6,.1),face=.4,s=.8,look=(.25,.04),eye='#ffc27a',accent='#ff9d0a',armL=((-.92,-.3,1.05),(-.62,-.75,1.0)),armR=((.92,-.3,1.05),(.62,-.75,1.0)))
    g=group((-4.86,-2.35,1.08),(0,0,.4),.66); box((1.5,.34,.98),(0,0,0),.14,mat('#ff9d0a',.3,coat=.6),g); box((1.2,.05,.6),(0,-.165,.06),.06,WHITE(),g); words('CTO',.36,(0,-.2,.06),mat('#1a1c4a',.4),.01,.003,g); BOB.append((g,1.08,.072,BOB[2][3]))
    b=ball(.32,(4.86,-2.35,1.15),mat('#ffd34d',.22,coat=.8)); BOB.append((b,1.15,.072,BOB[1][3]))
    g=group((2.35,-3.2,.32),(0,0,-.25),.6); box((1.35,1.1,1.05),(0,0,0),.12,WHITE(),g); words('SKILL.md',.25,(0,-.565,0),mat('#1a1c4a'),.008,.002,g,font='mono')
    ball(.3,(-2.3,-2.8,.3),mat('#ffd34d',.22,coat=.8)); ball(.22,(-1.6,-3.2,.22),mat('#ff5a36',.22,coat=.8)); ball(.18,(3.3,-3.0,.18),mat('#00c4b8',.22,coat=.8))
if __name__=='__main__':
    n=sys.argv[1]; sc=float(sys.argv[2]); spp=int(sys.argv[3]); globals()[n](); setup(int(W*sc),int(H*sc),spp); pose(.25); shot(f'{HERE}/out/{n}.png')
