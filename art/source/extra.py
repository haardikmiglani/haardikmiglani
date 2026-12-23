import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
INK=lambda: mat('#1a1c4a',.4)
def name(t,x,z,y=-1.2,s=.42): words(t,s,(x,y,z),mat('#ffffff',.3,glow=.6),.004,0,track=1.06)
def repair():
    reset(); studio('#4a35ff',(0,-12,2.9),(0,0,1.62),37)
    def num(t,x,c,side): words(t,2.3,(x,-.3,1.75),mat(c,.35,coat=.4,glow=.25),.02,.02,track=1.04); words(t,2.3,(x,.05,1.75),mat(side,.45),.33,.012,track=1.04)
    num('55',-3.05,'#ff5a36','#a8240c'); num('100',2.75,'#19d99a','#067a56')
    rod(.13,(-1.0,-.2,1.7),(-.05,-.2,1.7),WHITE()); rod(.13,(-.05,-.2,1.7),(-.42,-.2,2.07),WHITE()); rod(.13,(-.05,-.2,1.7),(-.42,-.2,1.33),WHITE())
    name('Before: 3 findings',-3.05,.42,-1.4,.44); name('After: 0 findings',2.75,.42,-1.4,.44)
def flow():
    reset(); studio('#00a79d',(0,-12,3.3),(0,0,1.55),38)
    box((14,1.5,.34),(0,0,.95),.16,mat('#0c3b4a',.35,coat=.4))
    for i in range(29): rod(.05,(-7+i*.5,-.6,1.13),(-7+i*.5,.6,1.13),mat('#1c6577',.4))
    g=group((-3.5,-.1,2.02),(-.12,0,.12)); box((1.35,.12,1.7),(0,0,0),.06,WHITE(),g)
    for i,w in enumerate((.6,.95,.8,.95,.5)): box((w,.03,.1),(-.475+w/2,-.075,.55-i*.27),.015,mat('#ff9d0a' if not i else '#9fb0c9',.4),g)
    g=group((0,-.1,2.02),(-.12,0,0)); box((1.4,.16,1.75),(0,0,0),.12,mat('#4a35ff',.3,coat=.5),g); box((1.15,.05,1.4),(0,-.08,-.06),.04,WHITE(),g); box((.5,.16,.2),(0,-.08,.82),.07,GREY(),g)
    for i in range(3):
        z=.4-i*.42; box((.55,.03,.1),(.16,-.12,z),.015,mat('#9fb0c9',.4),g); t=mat('#12c98f',.4,glow=.3); rod(.035,(-.42,-.13,z),(-.34,-.13,z-.09),t,g); rod(.035,(-.34,-.13,z-.09),(-.18,-.13,z+.12),t,g)
    box((1.5,1.1,1.2),(3.5,0,1.72),.13,mat('#ffc933',.35,coat=.4)); words('>_',.55,(3.5,-.57,1.72),INK(),.01,.004,font='mono')
    for t,x in (('API docs',-3.5),('Plan you approve',0),('Kit you run',3.5)): name(t,x,.42,-1.4,.44)
def agents():
    reset(); studio('#ff9d0a',(0,-13.5,3.0),(0,0,1.62),36)
    for i,(t,c,e) in enumerate((('Claude Code','#ff5a36','#ffd08a'),('Codex','#00a79d','#7dffcf'),('Cursor','#4a35ff','#5ff2ff'),('Gemini CLI','#2f8dff','#bfe6ff'),('Windsurf','#ff3f86','#ffc2dc'))):
        x=(i-2)*2.45; robot((x,0,.5),s=.88,accent=c,eye=e,eyes='happy' if i%2 else 'open',armL=((-.92,-.3,1.05),(-.62,-.75,1.0)),armR=((.92,-.3,1.05),(.62,-.75,1.0)))
        box((1.05,.26,.72),(x,-.76,1.39),.1,mat('#1a1c4a',.3,coat=.6)); box((.86,.04,.46),(x,-.885,1.41),.05,WHITE()); words('SKILL.md',.155,(x,-.912,1.41),INK(),.006,.001,font='mono')
        name(t,x,.18,-1.5,.31)
n=sys.argv[1]; globals()[n](); setup(1200,460,int(sys.argv[2])); shot(f'{HERE}/out/{n}.png')
