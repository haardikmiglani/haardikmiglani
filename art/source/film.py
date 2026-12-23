import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import scenes; from kit import *; import kit, json
n=sys.argv[1]; w,h,spp=1200,600,40
getattr(scenes,n)(); setup(w,h,spp); d=f'{HERE}/out/{n}'; os.makedirs(d,exist_ok=True)
pose(0); pulse(1); shot(f'{d}/on.png'); 
if PULSE: pulse(0); shot(f'{d}/off.png'); pulse(1)
def tree(o): return [o]+[c for q in o.children for c in tree(q)]
held=getattr(scenes,'HELD',None); R=[]
for g,z,a,p in BOB:
    if g.name.startswith('g') and any('t'==o.name[:1] for o in tree(g)) and len(tree(g))<8 or len(tree(g))<3: continue
    P=[]
    for lv in (-1,1):
        g.location.z=z+a*lv; bpy.context.view_layer.update(); P+=[at(o.matrix_world@Vector(c)) for o in tree(g) if o.type=='MESH' for c in o.bound_box]
    R.append([max(0,min(x for x,_ in P)-.03),max(0,min(y for _,y in P)-.05),min(1,max(x for x,_ in P)+.03),min(1,max(y for _,y in P)+.07)])
    if n=='profile' and len(R)>1: R[-1][0]=max(0,R[-1][0]-.02); R[-1][2]=min(1,R[-1][2]+.02)
json.dump(R,open(f'{d}/regions.json','w')); print(R)
def lift(k):
    for g,z,a,p in BOB: g.location.z=z+a*math.sin((k/6)*math.pi/2)
labels=['CTO','PM','QA'] if n=='skills' else ['']
for l in labels:
    if l: o=held['label']; o.data.body=l
    for i,r in enumerate(R):
        for k in range(-6,7): lift(k); shot(f'{d}/r{i}{l}_{k+6}.png',r)
        if EYES:
            for e in EYES: e.scale.z=.12
            lift(0); shot(f'{d}/r{i}{l}_blink.png',r)
            for e in EYES: e.scale.z=1
