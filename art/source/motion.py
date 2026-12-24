import json,sys,math,os; from grade import *
W,H=1440,600; S=np.random.default_rng(7)
TW,TH=1200,500; FPS=12
P=json.load(open('points.json')); N=60
def L(n,k): return load(f'out/{n}/{k}.exr')
def over(s,al,f,seed=1,drift=0):
    b=stars(W,H,seed); tw=.75+.25*math.sin(2*math.pi*f/N); return s+b*(1-al)*tw
def text_layer(draw):   # white-on-black mask -> linear light
    i=Image.new('L',(W*2,H*2),0); draw(ImageDraw.Draw(i)); return cv2.resize(np.asarray(i,np.float32)/255,(W,H),interpolation=cv2.INTER_AREA)
def say(d,x,y,s,size,track=0,font='jost500',fill=255,anchor='l'):
    w=width(s,size*2,track*2,font); x=x*2-(w if anchor=='r' else w/2 if anchor=='m' else 0); lettered(d,(x,y*2),s,size*2,track*2,fill,font)
C=lambda r,g,b: np.array([b,g,r],np.float32)
def card(a,b,extra=None,y=290):
    t=text_layer(lambda d:(say(d,88,y,a,104,15),say(d,88,y+112,b,104,15)))
    return t[...,None]*C(.92,.95,1)*1.15
def sweep(n,count,pos,base):   # cyclic light position, soft crossfade between neighbours
    i=int(pos)%count; f=pos-int(pos); f=f*f*(3-2*f); return base+(L_(n,i)*(1-f)+L_(n,(i+1)%count)*f)*.22
_c={}
def L_(n,i):
    if (n,i) not in _c: _c[n,i]=L(n,f's{i}')[...,:3]
    return _c[n,i]
def quad(img,pts):   # paste a flat image onto four screen points
    h,w=img.shape[:2]; m=cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),np.float32([[x*W,y*H] for x,y in pts])); return cv2.warpPerspective(img,m,(W,H),flags=cv2.INTER_AREA)
def ease(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def title():
    b=L('title','base'); al=b[...,3:4].clip(0,1)
    for f in range(N):
        p=f/N; a=b[...,:3]*(1+.10*math.sin(2*math.pi*p)); t=(p-.12)/.5*12
        if 0<=t<=12: i=int(min(t,11.999)); q=t-i; a=a+(L_('title',i)*(1-q)+L_('title',i+1)*q)*math.sin(math.pi*min(1,max(0,t/12)))**.5*1.5
        yield over(a,al,f),dict(streak=.05+.02*math.sin(2*math.pi*p))
def gate():
    b=L('gate','base'); al=b[...,3:4].clip(0,1); core=L('gate','core')[...,:3]; g=[L('gate',f'g{i}')[...,:3] for i in range(6)]; T=card('SKILL','AUDITOR')
    for f in range(N):
        p=f/N; y=.5-.5*math.cos(2*math.pi*p); heat=.45+.55*(.5+.5*math.sin(4*math.pi*p+1))
        a=b[...,:3]+core*heat
        for i in range(6): a=a+g[i]*(.35+1.1*max(0,math.cos(2*math.pi*(p*3-i/6)))**3)
        q=np.zeros((400,300,1),np.float32); yy=int(8+y*382); up=math.sin(2*math.pi*p)>0
        for k in range(70):
            z=yy-k if up else yy+k
            if 0<=z<400: q[z]=(1-k/70)**2*.5
        q[max(0,yy-2):yy+3]=9
        a=a+quad(q,P['parcel'])[...,None]*C(.55,.85,1)
        yield over(a,al,f,2)+T,{}
def array():
    b=L('array','base')[...,:3]; bad=L('array','bad')[...,:3]; T=text_layer(lambda d: say(d,727,122,'API REHEARSAL',96,17,anchor='m'))[...,None]*C(.92,.95,1)*1.15
    s1=text_layer(lambda d: say(d,690,186,'200 OK',36,1,'mono',anchor='r')); s2=text_layer(lambda d: say(d,730,186,'12 of 13 in stock',36,0,'mono'))
    fl=[1,1,.9,1,.2,.05,.7,.1,1,1,.95,1,1,1,.9,.3,1,.08,.05,.6,1,1,1,1,.95,1,1,1,1,1]
    for f in range(N):
        k=fl[f%30] if f<30 else .92+.08*math.sin(f); yield b*(1+.05*math.sin(2*math.pi*f/N))+bad*k+T+s1[...,None]*C(.35,1,.65)*1.1+s2[...,None]*C(1,.16,.08)*(.5+1.2*k),{}
def wall():
    b=L('wall','base'); al=b[...,3:4].clip(0,1); c=[L('wall',f'c{i}')[...,:3] for i in range(6)]; T=card('24','TOOLS')
    for f in range(N):
        a=b[...,:3]
        for i in range(6): a=a+c[i]*(.22+1.25*max(0,math.cos(2*math.pi*(f/N-i/9)))**4)
        yield over(a,al,f,4)+T,{}
_v=np.float32(P['visor']); _m=_v.mean(0); VIS=((_v-_m)*1.16+_m+np.float32([.006,.05])).tolist()
def face():
    b=L('face','base'); al=b[...,3:4].clip(0,1); T=card('AGENT','SKILLS'); roles=['CTO','PM','QA','SDR']; M=len(roles)*24
    def hud(r,k):
        i=Image.new('L',(1200,620),0); d=ImageDraw.Draw(i); ft=ImageFont.truetype('jost500.ttf',330); w=width(r,330,24); 
        lettered(d,(600-w/2,430),r,330,24,255); q=int(500*ease(k*1.4)); d.rectangle((600-q,520,600+q,527),fill=170)
        a=np.asarray(i,np.float32)/255; a[:, :max(0,int(600-620*ease(k*1.6)))]=0; a[:, int(600+620*ease(k*1.6)):]=0; return a
    for f in range(M):
        r=roles[f//24]; j=f%24; k=j/7; out=1 if j<21 else (24-j)/3*.8; fl=.35 if j in (1,3) else 1
        a=sweep('face',24,f/M*24*2,b[...,:3]); yield over(a,al,f*N/M,3)+quad(hud(r,k),VIS)[...,None]*C(.45,.85,1)*1.5*out*fl+T,{}
def write(n,out,still):
    F=[]
    for a,k in globals()[n](): F.append(Image.fromarray(cv2.resize(finish(a,**k),(TW,TH),interpolation=cv2.INTER_AREA)[...,::-1]))
    F[0].save(f'web/{out}.webp',save_all=True,append_images=F[1:],duration=1000//FPS,loop=0,quality=78,method=5); F[still].save(f'web/{out}-still.webp',quality=90,method=6); F[still].save(f'out/{out}-still.png')
    a=Image.new('RGB',(TW,TH*2)); [a.paste(F[int(len(F)*q)].resize((600,250)),((i%2)*600,(i//2)*250)) for i,q in enumerate((.0,.2,.38,.55,.7,.85))]; a.crop((0,0,1200,750)).save(f'out/{out}-sheet.png'); print(out,len(F),os.path.getsize(f'web/{out}.webp')//1024,'KB')
if __name__=='__main__': os.makedirs('web',exist_ok=True); write(sys.argv[1],sys.argv[2],int(sys.argv[3]))
