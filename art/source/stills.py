from motion import *
import motion
def out(n,name,draw):
    global W,H
    a=load(f'out/{n}.exr'); h,w=a.shape[:2]; al=a[...,3:4].clip(0,1); c=a[...,:3]+(stars(w,h,5)*(1-al) if n!='line' else 0)
    for col,k,dr in draw:
        i=Image.new('L',(w*2,h*2),0); dr(ImageDraw.Draw(i)); c=c+cv2.resize(np.asarray(i,np.float32)/255,(w,h),interpolation=cv2.INTER_AREA)[...,None]*C(*col)*k
    im=Image.fromarray(cv2.resize(finish(c),(1200,round(1200*h/w)),interpolation=cv2.INTER_AREA)[...,::-1]); im.save(f'web/{name}.webp',quality=90,method=6); im.save(f'out/{name}.png'); return im
WH=(.92,.95,1); RED=(1,.2,.08); GRN=(.35,1,.65)
def fixt(d): say(d,455,250,'55',140,6); say(d,985,250,'100',140,6,anchor='r')
def arrow(d): d.line((690*2,196*2,750*2,196*2),fill=255,width=7); d.line((732*2,178*2,750*2,196*2,732*2,214*2),fill=255,width=7,joint='curve')
I=[out('fix','repair',[(WH,1.1,fixt),(RED,1.4,lambda d:say(d,460,310,'3 findings',38,2)),(GRN,1.1,lambda d:say(d,980,310,'0 findings',38,2,anchor='r'))]),
 out('line','flow',[(WH,1.1,lambda d:[say(d,x,500,t,40,2,anchor='m') for x,t in ((238,'API docs'),(720,'Plan you approve'),(1202,'Kit you run'))])]),
 out('crew','agents',[(WH,1.1,lambda d:[say(d,x,478,t,34,2,anchor='m') for x,t in ((158,'Claude Code'),(432,'Codex'),(720,'Cursor'),(1008,'Gemini CLI'),(1282,'Windsurf'))])])]
o=Image.new('RGB',(1200,sum(i.height+6 for i in I))); y=0
for i in I: o.paste(i,(0,y)); y+=i.height+6
o.save('out/sheet.png')
