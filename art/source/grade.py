import os; os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
import cv2, numpy as np
from PIL import Image,ImageDraw,ImageFont
import OpenEXR
def load(p):   # BGRA, linear
    with OpenEXR.File(p) as f: a=next(iter(f.channels().values())).pixels.astype(np.float32)
    return a[...,[2,1,0,3]].copy()
def stars(w,h,seed=1,n=900):
    r=np.random.default_rng(seed); a=np.zeros((h,w,3),np.float32)
    for _ in range(int(n*w*h/7e5)):
        x,y=r.integers(1,w-1),r.integers(1,h-1); b=r.pareto(2.2)*.05; c=np.array([1,.92,.82]) if r.random()<.6 else np.array([.75,.88,1]); a[y,x]+=c*min(b,2.5)
    return cv2.GaussianBlur(a,(0,0),.7*w/1440)*2.2
def bloom(a,strength=.5,streak=.035,thr=.8):
    h,w=a.shape[:2]; s=cv2.resize(np.maximum(a-thr,0).clip(0,30),(w//4,h//4),interpolation=cv2.INTER_AREA); o=0
    for k,g in ((3,.34),(9,.27),(26,.22),(60,.17)): o=o+cv2.GaussianBlur(s,(0,0),k*w/1440)*g
    st=cv2.GaussianBlur(s,(0,0),sigmaX=70*w/1440,sigmaY=.8)*np.array([1.6,1.0,.55],np.float32)   # anamorphic streak, blue
    return a+cv2.resize(o,(w,h),interpolation=cv2.INTER_CUBIC)*strength+cv2.resize(st,(w,h),interpolation=cv2.INTER_CUBIC)*streak
def film(a,exposure=1):
    x=a*exposure; x=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14); return np.clip(x,0,1)**(1/2.2)
def vignette(w,h):
    y,x=np.mgrid[0:h,0:w]; d=((x/w-.5)/.72)**2+((y/h-.5)/.62)**2; return np.clip(1-d*.55,0,1)[...,None].astype(np.float32)
def finish(a,exposure=1,**k): h,w=a.shape[:2]; return (film(bloom(a,**k)*vignette(w,h),exposure)*255).astype(np.uint8)
def lettered(d,xy,s,size,track,fill,font='jost500'):
    f=ImageFont.truetype(f'{font}.ttf',size); x,y=xy
    for ch in s: d.text((x,y),ch,font=f,fill=fill,anchor='ls'); x+=f.getlength(ch)+track
    return x-track
def width(s,size,track,font='jost500'): f=ImageFont.truetype(f'{font}.ttf',size); return sum(f.getlength(c)+track for c in s)-track
