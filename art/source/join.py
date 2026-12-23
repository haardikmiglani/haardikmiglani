"""Turns the rendered parts into one looping WebP per banner, plus a still."""
import json,math,os,sys
from PIL import Image,ImageFilter
W,H,N=1200,600,24
def mask(r):
    w,h=r[2]-r[0],r[3]-r[1]; f=10; m=Image.new('L',(w,h),0)
    x0=0 if r[0]==0 else f; y0=0 if r[1]==0 else f; x1=w if r[2]>=W else w-f; y1=h if r[3]>=H else h-f
    m.paste(255,(x0,y0,x1,y1)); g=m.filter(ImageFilter.GaussianBlur(f/2.2))
    # keep full strength at the picture's own edge
    if x1==w: g.paste(g.crop((w-2*f,0,w-2*f+1,h)).resize((2*f,h)),(w-2*f,0))
    if x0==0: g.paste(g.crop((2*f,0,2*f+1,h)).resize((2*f,h)),(0,0))
    return g
def make(n,out):
    d=f'out/{n}'; on=Image.open(f'{d}/on.png').convert('RGB'); off=Image.open(f'{d}/off.png').convert('RGB') if os.path.exists(f'{d}/off.png') else None
    R=[[max(0,int(r[0]*W)+2),max(0,int(r[1]*H)+2),min(W,int(r[2]*W)-2),min(H,int(r[3]*H)-2)] for r in json.load(open(f'{d}/regions.json'))]
    M=[mask(r) for r in R]; labels=['CTO','PM','QA'] if n=='skills' else ['']; cache={}
    def part(p,r):
        if (p,tuple(r)) not in cache: cache[p,tuple(r)]=Image.open(p).convert('RGB').crop(r)
        return cache[p,tuple(r)]
    F=[]
    for l in labels:
        for f in range(N):
            k=.5+.5*math.cos(2*math.pi*f*2/N); b=on.copy() if off is None else Image.blend(off,on,k)
            for i,r in enumerate(R):
                s=math.sin(2*math.pi*(f/N+i/3)); lv=max(-6,min(6,round(math.asin(s)/(math.pi/2)*6)))+6
                blink=f'{d}/r{i}{l}_blink.png'
                # blink as the robot passes the middle
                p=blink if os.path.exists(blink) and lv==6 and math.cos(2*math.pi*(f/N+i/3))<0 else f'{d}/r{i}{l}_{lv}.png'
                b.paste(part(p,r),r[:2],M[i])
            F.append(b)
    F[0].save(out+'.webp',save_all=True,append_images=F[1:],duration=100,loop=0,quality=80,method=5)
    F[4].save(out+'-still.webp',quality=88,method=6); F[4].save(f'out/{n}-still.png'); print(n,len(F),os.path.getsize(out+'.webp')//1024,'KB')
    return F
if __name__=='__main__': make(sys.argv[1],sys.argv[2])
