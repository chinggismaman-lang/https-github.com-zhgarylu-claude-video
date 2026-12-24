"""Boy in a taqiya waving by the yurt. Usage: character.py OUTDIR START STEP THREADS (STEP=0: one frame)"""
import bpy, sys
from math import sin, cos, pi, radians
import scene
out,start,step,threads=sys.argv[1],*map(int,sys.argv[2:5]); FR=120
BX,BY=1.2,-3.5
s=scene.build(clear=(BX-.7,BX+.7,-7.5,-2.6)); C=bpy.context.scene.collection
mat,ball,tube,lathe=s.mat,s.ball,s.tube,s.lathe
SKIN=mat('skin',(.80,.47,.29),.6); DARK=mat('dark',(.012,.008,.008),.25); HAIR=mat('hair',(.02,.012,.01),.7); CHEEK=mat('cheek',(.85,.27,.20))
WHITE=mat('white',(1,1,1),.4,.4); BOOT=mat('boot',(.13,.05,.025),.45); COAT=mat('coat',(.03,.22,.60)); CAP=mat('cap',(.55,.02,.05)); LIP=mat('lip',(.38,.05,.05))

def empty(name,loc,parent=None):
    e=bpy.data.objects.new(name,None); e.location=loc; e.parent=parent; C.objects.link(e); return e
def put(parent,*objs):
    for o in objs: o.parent=parent
root=empty('boy',(BX,BY,0)); body=empty('body',(0,0,.0),root); head=empty('head',(0,0,.66),body)
for x in(-.11,.11): put(root,ball('boot',(x,-.04,.075),(.085,.13,.08),BOOT),ball('leg',(x,0,.17),(.07,.07,.12),BOOT))
# coat (shapan), local z from the ground
prof=[(.02,.17),(.275,.17),(.285,.20),(.235,.40),(.20,.55),(.13,.66),(.02,.68)]
put(body,lathe('coat',prof,COAT,48))
def rad(z):
    for (r0,z0),(r1,z1) in zip(prof[2:],prof[3:]):
        if z0<=z<=z1: return r0+(r1-r0)*(z-z0)/(z1-z0)
    return .285
put(body,tube('hem',[s.ring(.285,.195,48)],.02,s.GOLD,True),tube('belt',[s.ring(rad(.40)+.004,.40,48)],.028,s.RED,True),
    ball('buckle',(0,-.262,.40),(.045,.02,.04),s.GOLD),
    tube('trim',[[(0,-rad(z)-.004,z) for z in(.20,.27,.34,.40,.47,.55,.60,.65)]],.016,s.GOLD),tube('collar',[s.ring(.13,.655,32)],.026,s.GOLD,True))
# head, local origin at the neck; centre .24 above
def face(x,z,r=.27):  # point on the front of the head
    return (x,-(max(r*r*1.0-x*x-(z-.24)**2,0))**.5,z)
put(head,ball('skull',(0,0,.24),(.28,.27,.26),SKIN),ball('hair',(0,.035,.285),(.287,.262,.235),HAIR))
for sx in(-1,1):
    put(head,ball('ear',(sx*.28,.0,.22),(.04,.03,.06),SKIN),ball('cheek',(sx*.155,-.205,.165),(.05,.025,.035),CHEEK))
eyes=[]
for sx in(-1,1):
    x,y,z=face(sx*.10,.25); e=empty('eye',(x,y+.004,z),head); eyes.append(e)
    put(e,ball('pupil',(0,0,0),(.036,.02,.05),DARK),ball('glint',(-.011,-.017,.018),(.011,.007,.013),WHITE))
    put(head,tube('brow',[[face(sx*(.10+d),.335+.012*(1-(d/.04)**2),.278) for d in(-.04,-.02,0,.02,.04)]],.008,HAIR))
put(head,ball('nose',(0,-.272,.195),(.024,.022,.02),SKIN))
put(head,tube('smile',[[face(.075*k/6,.125+.028*(k/6)**2,.268) for k in range(-6,7)]],.010,LIP))
put(head,lathe('cap',[(.262,.345),(.272,.35),(.262,.45),(.235,.515),(.15,.55),(.0,.56)],CAP,48),
    tube('capband',[s.ring(.272,.36,48)],.014,s.GOLD,True),
    tube('capzig',[[(.273*cos(2*pi*i/32),.273*sin(2*pi*i/32),.40+(.028 if i%2 else -.018)) for i in range(32)]],.009,s.GOLD,True),
    ball('capknob',(0,0,.565),(.03,.03,.025),s.GOLD))
arms={}
for sx in(-1,1):
    a=empty('arm',(sx*.155,0,.575),body); arms[sx]=a
    put(a,lathe('sleeve',[(0,.055),(.05,.035),(.062,0),(.075,-.25),(.0,-.25)],COAT,24),tube('cuff',[s.ring(.075,-.245,24)],.014,s.GOLD,True),
        ball('hand',(0,0,-.30),(.058,.045,.065),SKIN),ball('thumb',(-sx*.05,-.01,-.285),(.022,.022,.035),SKIN))

look=empty('look',(0,0,0)); cam=scene.add_camera(look,(0,-9,2),34)
ease=lambda t:(lambda u:u*u*(3-2*u))(min(max(t,0),1))
mix=lambda a,b,t:tuple(p+(q-p)*t for p,q in zip(a,b))
def pose(f):
    u=ease((f-6)/78)                                   # push-in, then hold on the boy
    cam.location=mix((-.3,-9.6,2.3),(.75,-6.7,1.15),u); look.location=mix((.15,-1,1.35),(.95,BY,.80),u)
    hop=0; sq=0
    for a in(44,58):                                   # two hops, squash on landing
        q=(f-a)/12
        if 0<=q<=1: hop=.20*4*q*(1-q)
        sq+=max(0,1-abs(f-a+.5)/3)+max(0,1-abs(f-a-12.5)/3)
    sq=min(sq,1)*.09; root.location=(BX,BY,hop); root.scale=(1.12*(1+sq*.5),1.12*(1+sq*.5),1.12*(1-sq))
    up=ease((f-8)/12); w=sin(2*pi*(f-20)/14)*ease((f-18)/6)
    arms[1].rotation_euler.y=radians(-(20+100*up+17*w)); arms[1].rotation_euler.x=radians(-12*up); arms[1].scale.z=1+.25*up
    arms[-1].rotation_euler.y=radians(20+4*sin(2*pi*f/40)+90*hop/.2*.5)
    body.rotation_euler.y=radians(1.5*sin(2*pi*f/40)); head.rotation_euler=(0,radians(5*sin(2*pi*f/56)),radians(4*sin(2*pi*f/80)))
    bl=min(min(abs(f-b)/3 for b in(30,84,106)),1)
    for e in eyes: e.scale.z=max(.08,bl)
scene.render(out,[start] if step==0 else range(start,FR,step),threads,pose)
