from set import *
def title():
    reset(); planet(60,(0,48,-63.2),.4)
    sun((0,-1,-.045),10,(1,.72,.45),'sun'); area((-7,-15,7),(0,0,1.2),9,900,(.62,.78,1),'key'); area((9,-13,-3),(3,0,1),8,2000,(.42,.62,1),'key')
    m=metal((.6,.62,.66),.24,0); m.node_tree.links.remove(m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].links[0]); words('HAARDIK',3.0,(0,0,1.35),m,.42,.035,track=1.16)
    ball(1.5,(0,120,-7.9),glow((1,.62,.32),150,'sun'),seg=48)
    for i in range(13): area((-9+1.5*i,-5,4.5),(-9+1.5*i,0,1.2),.45,150,(.85,.92,1),f's{i}',sy=5,spread=70)
    cam((0,-15.5,.9),(0,0,1.25),40)
def gate():
    reset(); planet(40,(34,60,-33),1.2); X=3.6
    sun((-.75,.5,-.35),5,(1,.82,.66),'sun'); area((-4,-9,5),(X,0,0),4,260,(.45,.65,1),'key'); area((X+5,5,6),(X,0,0),4,700,(.5,.7,1),'key')
    g=group((X,0,.1),(0,0,-.55)); dark=metal((.05,.055,.065),.33,3.2); steel=metal((.22,.23,.25),.28,6)
    random.seed(4)
    ring(3.05,.2,(0,0,0),steel,g,(math.pi/2,0,0)); ring(3.5,.12,(0,.15,0),dark,g,(math.pi/2,0,0)); 
    N=48
    for i in range(N):
        a=2*math.pi*i/N; r=3.3; q=group((r*math.cos(a),0,r*math.sin(a)),(0,-a,0),1,g)
        box((random.uniform(.35,.75),random.uniform(.7,1.25),.34),(0,0,0),.025,dark if i%3 else steel,q)
        if i%2==0: box((.05,.5,.16),(-.42,0,0),.01,glow((.55,.8,1),9,f'g{(i//2)%6}'),q)
        if i%6==3: box((.7,.3,.12),(.45,random.uniform(-.3,.3),0),.02,steel,q)
    c=group((0,0,0),(.12,.1,.35),1,g)
    box((1.7,1.5,2.7),(0,0,0),.05,cracked(),c)
    area((-3.2,-.2,0),(0,0,0),.12,1,(1,.2,.1),'none')
    cam((-1.2,-14.6,-1.3),(.8,0,.05),38)
def array():
    reset(); X=0
    floor=metal((.012,.014,.017),.13,1.1,bump=.06); box((90,90,.2),(0,20,-1.6),0,floor)
    fr=metal((.06,.065,.075),.35,4); bad=5
    C=(3.3,6.5); bad=9
    for k in range(13):
        a=2*math.pi*(k+0.250)/13; x=C[0]+5.4*math.cos(a); y=C[1]+5.4*math.sin(a); h=3.3; q=group((x,y,-.28),(0,0,a),.8)
        box((.74,.74,.3),(0,0,-1.36),.04,fr,q); box((.74,.74,.26),(0,0,h-1.36),.04,fr,q)
        for s in (-1,1):
            for u in (-1,1): box((.09,.09,h),(s*.28,u*.28,.3),.015,fr,q)
        rod(.15,(0,0,-1.2),(0,0,h-1.5),glow((1,.05,.015),9,'bad') if k==bad else glow((.5,.8,1),4,'cores'),q)
        ring(.5,.018,(0,0,-1.49),glow((1,.05,.015),5,'bad') if k==bad else glow((.62,.86,1),3,'cores'),q)
    ring(2.2,.03,(C[0],C[1],-1.49),glow((.62,.86,1),2.5,'cores')); ring(1.2,.02,(C[0],C[1],-1.49),glow((.62,.86,1),2.5,'cores'))
    area((3,22,10),(3,6,0),14,1200,(.2,.45,.9),'cores')
    cam((3.3,-16.5,5.0),(3.3,6.5,.75),39)
def helmet(parent,visor,shell,trim,led,lp=12,grp='led'):
    h=group((0,0,0),(0,0,0),1,parent)
    s=ball(1.0,(0,0,0),shell,h,(.98,1.1,1.08)); cut=box((3,3,1),(0,0,-1.28),0,None); cut.parent=h; q=s.modifiers.new('c','BOOLEAN'); q.object=cut; q.operation='DIFFERENCE'; q.solver='EXACT'; cut.hide_render=True
    v=ball(1.028,(0,0,0),visor,h,(.98,1.1,1.08)); kb=box((1.66,2,.98),(0,-1.05,.1),.42,None,seg=10); kb.parent=h; q=v.modifiers.new('c','BOOLEAN'); q.object=kb; q.operation='INTERSECT'; q.solver='EXACT'; kb.hide_render=True
    f=ball(1.018,(0,0,0),trim,h,(.985,1.1,1.085)); kf=box((1.84,2,1.16),(0,-1.05,.1),.5,None,seg=10); kf.parent=h; q=f.modifiers.new('c','BOOLEAN'); q.object=kf; q.operation='INTERSECT'; q.solver='EXACT'; kf.hide_render=True
    for sx in (-1,1):
        rod(.34,(sx*.9,.12,-.05),(sx*1.06,.12,-.05),trim,h); ring(.27,.022,(sx*1.065,.12,-.05),glow(led,lp,grp),h,(0,math.pi/2,0)); rod(.17,(sx*1.0,.12,-.05),(sx*1.1,.12,-.05),shell,h)
    for k in range(4): ring(.66+.07*k,.075,(0,.05,-.86-.13*k),trim if k%2 else shell,h)
    ball(1.0,(0,.15,-2.35),shell,h,(1.9,.95,1.05)); ring(.92,.05,(0,.05,-1.38),glow(led,lp*.5,grp),h)
    return h
def face():
    reset(); X=2.6
    visor=metal((.012,.014,.02),.045,0,m_=.6,coat=1); shell=metal((.42,.44,.48),.34,0,m_=.1,coat=.4); trim=metal((.03,.033,.04),.35,0)
    g=group((X,0,.28),(0,0,-.42),1.25); helmet(g,visor,shell,trim,(.5,.85,1))
    area((X+5,3.5,2),(X,0,0),3,1500,(.4,.65,1),'rim',sy=6); area((X-5,2.6,1),(X,0,0),2,1100,(1,.5,.22),'rim',sy=6)
    area((X-3,-6,6),(X,0,.3),.6,160,(.75,.86,1),'key',sy=5)
    for i in range(24):
        a=2*math.pi*i/24; area((X-1+4.2*math.sin(a),-4.6-1.5*math.cos(a),1.4+.5*math.cos(a)),(X,0,.2),.22,60,(.7,.88,1),f's{i}',sy=2.4)
    cam((-.3,-10.5,.25),(.62,0,.12),42)
def wall():
    reset(); random.seed(3); g=group((2.85,1,.1),(0,0,-.5)); fr=metal((.04,.045,.055),.3,3)
    planet(30,(-20,60,-30),.8); sun((.6,.5,-.3),3,(1,.8,.6),'key')
    # 29 panels, one for each tool: a 6 by 4 wall, and five more beside it, above and below the title.
    for c,r in [(i%6,i//6) for i in range(24)]+[(-1,0),(-1,3),(-2,0),(-2,3),(-3,0)]:
        k=max(c,0); x=(c-2.5)*1.22; z=(1.5-r)*1.22; y=random.uniform(-.35,.35)
        box((1.08,.35,1.08),(x,y,z),.05,fr,g); col=[(.4,.75,1),(.55,.85,1),(.3,.6,1)][(c+r)%3]
        box((.86,.03,.86),(x,y-.17,z),.012,glow(col,1.6,f'c{k}'),g); box((.7,.05,.7),(x,y-.185,z),.03,metal((.01,.012,.016),.18,0,coat=1),g)
        box((.26,.02,.05),(x,y-.216,z),.008,glow(col,7,f'c{k}'),g)
    area((-5,-6,6),(3,0,0),4,350,(.5,.7,1),'key'); area((8,5,4),(3,0,0),4,700,(.5,.7,1),'key')
    cam((-1.6,-12.5,-.4),(.75,0,.05),42)
PASSES={'title':([('base',['sun','key'])],[f's{i}' for i in range(13)]),'gate':([('base',['base','sun','key']),('core',['core'])]+[(f'g{i}',[f'g{i}']) for i in range(6)],[]),
 'array':([('base',['cores']),('bad',['bad'])],[]),'face':([('base',['rim','key','led'])],[f's{i}' for i in range(24)]),'wall':([('base',['key'])]+[(f'c{i}',[f'c{i}']) for i in range(6)],[])}
def lit(names):
    for g,L in GROUPS.items():
        for o,a,p in L: setattr(o,a,p if g in names else 0)
def go(path): bpy.context.scene.render.filepath=path; bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    n,w,spp=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); globals()[n](); setup(w,int(w/2.4),spp)
    if len(sys.argv)<5: lit([g for g in GROUPS if not(g[0]=='s' and g[1:].isdigit() and g!='s4')]); go(f'{HERE}/out/{n}.exr'); sys.exit()
    d=f'{HERE}/out/{n}'; os.makedirs(d,exist_ok=True); A,B=PASSES[n]
    for k,(nm,gs) in enumerate(A): bpy.context.scene.cycles.samples=spp if k==0 else spp*3//4; lit(gs); go(f'{d}/{nm}.exr')
    for nm in B: bpy.context.scene.cycles.samples=spp//2; lit([nm]); go(f'{d}/{nm}.exr')
