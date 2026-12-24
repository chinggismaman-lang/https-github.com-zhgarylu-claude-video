"""Reusable set: Kazakh yurt on a tulip steppe. Import from yurt.py / character.py."""
import bpy, math, random, os
from math import sin, cos, pi, radians
from types import SimpleNamespace

def build(clear=None):
    """Build the set. clear=(xmin,xmax,ymin,ymax): keep tulips out of this area."""
    random.seed(7)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S = bpy.context.scene; C = S.collection

    def mat(name, rgb, rough=.8, emit=0):
        m = bpy.data.materials.new(name); m.use_nodes = True
        b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough
        if emit:
            b.inputs['Emission Color'].default_value = (*rgb, 1); b.inputs['Emission Strength'].default_value = emit
        return m
    FELT=mat('felt',(.76,.69,.55)); ROOF=mat('roof',(.74,.69,.58)); RED=mat('red',(.62,.03,.04)); BLUE=mat('blue',(.02,.25,.55))
    GOLD=mat('gold',(.95,.55,.06),.45); WOOD=mat('wood',(.42,.13,.04),.6); GRASS=mat('grass',(.20,.46,.07)); HILL=mat('hill',(.16,.40,.14))
    HILL2=mat('hill2',(.22,.38,.42)); SNOW=mat('snow',(.9,.93,1)); CLOUD=mat('cloud',(1,1,1),1,.35); STEM=mat('stem',(.08,.35,.05)); YEL=mat('yel',(1,.62,.03))

    def mesh(name, v, f, m, smooth=True):
        me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.update()
        if smooth: me.polygons.foreach_set('use_smooth', [True]*len(me.polygons))
        me.materials.append(m); o = bpy.data.objects.new(name, me); C.objects.link(o); return o
    def lathe(name, prof, m, n=96, smooth=True):
        v = [(r*cos(2*pi*i/n), r*sin(2*pi*i/n), z) for r, z in prof for i in range(n)]
        f = [(j*n+i, j*n+(i+1)%n, (j+1)*n+(i+1)%n, (j+1)*n+i) for j in range(len(prof)-1) for i in range(n)]
        return mesh(name, v, f, m, smooth)
    def tube(name, lines, r, m, cyc=False):
        cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=2; cu.use_fill_caps=True
        for pts in lines:
            s = cu.splines.new('POLY'); s.points.add(len(pts)-1); s.use_cyclic_u=cyc
            for p, q in zip(s.points, pts): p.co = (*q, 1)
        cu.materials.append(m); o = bpy.data.objects.new(name, cu); C.objects.link(o); return o
    def box(name, c, d, m):
        x,y,z=[k/2 for k in d]
        v=[(c[0]+a*x,c[1]+b*y,c[2]+e*z) for a in(-1,1) for b in(-1,1) for e in(-1,1)]
        return mesh(name,v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,False)
    def ball(name, c, s, m):
        n,k=20,10; v=[]; f=[]
        for j in range(k+1):
            for i in range(n):
                t=pi*j/k; a=2*pi*i/n; v.append((c[0]+s[0]*sin(t)*cos(a),c[1]+s[1]*sin(t)*sin(a),c[2]+s[2]*cos(t)))
        for j in range(k):
            for i in range(n): f.append((j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n))
        return mesh(name,v,f,m)
    ring=lambda r,z,n=96:[(r*cos(2*pi*i/n),r*sin(2*pi*i/n),z) for i in range(n)]

    # --- yurt ---
    R,H=2.0,1.35
    def roof(t): return (R+.10)*(1-t)+.42*t, H-.04+1.12*t+.24*sin(pi*t)
    lathe('wall',[(R,0),(R,H)],FELT)
    lathe('roof',[(R+.10,H-.12)]+[roof(i/20) for i in range(21)],ROOF)
    lathe('band_low',[(R+.015,.05),(R+.015,.20)],BLUE)
    lathe('band_top',[(R+.112,H-.13),(R+.125,H-.03),(R+.09,H+.0)],RED)
    def horn(w,cx,s):          # ram-horn (qoshqar muiz) in 2D
        L=[]
        for sg in(-1,1):
            p=[(cx,-.24*s)]+[(cx,-.24*s+.2*s*i/4) for i in range(1,5)]
            for i in range(26):
                a=pi-i/25*1.55*2*pi*.95; q=.17*s*(1-.68*i/25)
                p.append((cx+sg*(.17*s+q*cos(a)),.0+.04*s+q*sin(a)))
            L.append(p)
        return L
    def wrap(p,z,r): a=p[0]/R-pi/2; return (r*cos(a),r*sin(a),z+p[1])
    N=14; L=[]; D=[]
    for i in range(1,N):
        x=2*pi*R*i/N
        L+=[[wrap(q,.70,R+.02) for q in l] for l in horn(0,x,1.15)]
        D.append([wrap((x+pi*R/N+.09*cos(a*pi/2),.09*1.5*sin(a*pi/2)),.70,R+.02) for a in range(5)]) if i<N-1 else None
    tube('horns',L,.026,RED); tube('diamonds',D,.022,GOLD)
    # roof straps + tundik ring
    tube('straps',[[(roof(t/16)[0]*1.008*cos(a),roof(t/16)[0]*1.008*sin(a),roof(t/16)[1]+.012) for t in range(17)] for a in [2*pi*k/12+pi/12 for k in range(12)]],.022,RED)
    r1,z1=roof(.78); tube('ring2',[ring(r1+.01,z1+.01)],.035,BLUE,True)
    rt,zt=roof(1); tube('shanyraq',[ring(.44,zt+.03)],.06,WOOD,True)
    bars=[]
    for o in(-.11,0,.11):
        for ax in(0,1):
            w=math.sqrt(.44**2-o*o); arc=[(-w+2*w*i/12,o,zt+.04+.20*sin(pi*i/12)) for i in range(13)]
            bars.append([(p[1],p[0],p[2]) if ax else p for p in arc])
    tube('bars',bars,.022,WOOD)
    # door (faces -Y)
    y=-R-.03
    box('door',(0,y,.55),(.78,.10,1.10),WOOD); box('seam',(0,y-.055,.55),(.02,.01,1.04),GOLD)
    for x in(-.43,.43): box('jamb',(x,y-.02,.58),(.09,.17,1.18),BLUE)
    box('lintel',(0,y-.02,1.18),(.98,.18,.10),BLUE); box('sill',(0,y-.05,.03),(1.0,.3,.06),WOOD)
    for x in(-.2,.2):
        for z in(.32,.78):
            tube('dd',[[(x+.12*cos(a*pi/2),y-.06,z+.17*sin(a*pi/2)) for a in range(4)]],.014,GOLD,True)
    box('rug',(0,-2.95,.015),(.95,1.4,.03),RED); box('rug2',(0,-2.95,.02),(.68,1.12,.035),GOLD); box('rug3',(0,-2.95,.025),(.56,1.0,.04),BLUE)

    # --- steppe ---
    lathe('ground',[(0,0),(8,0),(60,0)],GRASS)
    for i in range(16):
        a=2*pi*i/16+random.uniform(-.1,.1); d=random.uniform(19,24); w=random.uniform(5,7)
        ball('hill',(d*cos(a),d*sin(a),-.6),(w,w,random.uniform(1.6,2.8)),HILL)
    for i in range(18):
        a=2*pi*i/18; d=42; h=random.uniform(5,8); w=random.uniform(7,9); c=(d*cos(a),d*sin(a))
        for nm,z0,z1_,mm in(('mt',0,.72,HILL2),('cap',.72,1,SNOW)):
            o=lathe(nm,[(w*(1-z0),h*z0),(w*(1-z1_)+.01,h*z1_)],mm,9,False); o.location=(*c,-.3); o.rotation_euler.z=i
    for i in range(9):
        a=2*pi*i/9+.2; d=33; z=random.uniform(8,9.6)
        for k in range(4):
            q=a+(k-1.5)*.055; s=(1.0,1.5,1.3,.9)[k]; ball('cloud',(d*cos(q),d*sin(q),z+s*.25),(s*1.3,s*1.3,s*.8),CLOUD).visible_shadow=False
    stems=[]
    for i in range(150):
        a=random.uniform(0,2*pi); d=random.uniform(2.7,5.6)
        x,yy=d*cos(a),d*sin(a)
        if abs(x)<.8 and yy<0: continue
        if clear and clear[0]<x<clear[1] and clear[2]<yy<clear[3]: continue
        h=random.uniform(.16,.30); stems.append([(x,yy,0),(x,yy,h)])
        ball('tulip',(x,yy,h+.045),(.05,.05,.075),random.choice([RED,RED,YEL]))
    tube('stems',stems,.011,STEM)
    blades=[];fs=[]
    for i in range(5000):
        a=random.uniform(0,2*pi); d=math.sqrt(random.uniform(2.2**2,11**2)); x,yy=d*cos(a),d*sin(a)
        if abs(x)<.6 and -3.8<yy<0: continue
        b=random.uniform(0,pi); h=random.uniform(.06,.17); n=len(blades)
        blades+=[(x-.014*cos(b),yy-.014*sin(b),0),(x+.014*cos(b),yy+.014*sin(b),0),(x+random.uniform(-.05,.05),yy+random.uniform(-.05,.05),h)]; fs.append((n,n+1,n+2))
    mesh('blades',blades,fs,STEM,False)

    # --- light ---
    W=bpy.data.worlds.new('W'); S.world=W; W.use_nodes=True
    bg=next(n for n in W.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=(.30,.60,.95,1); bg.inputs[1].default_value=.85
    su=bpy.data.lights.new('sun','SUN'); su.energy=2.7; su.angle=radians(3); su.color=(1,.9,.72)
    so=bpy.data.objects.new('sun',su); so.rotation_euler=(radians(48),0,radians(-35)); C.objects.link(so)
    return SimpleNamespace(**locals())

def add_camera(target, loc, lens, parent=None):
    cd=bpy.data.cameras.new('cam'); cd.lens=lens; cam=bpy.data.objects.new('Camera',cd)
    S=bpy.context.scene; S.collection.objects.link(cam); cam.parent=parent; cam.location=loc
    k=cam.constraints.new('TRACK_TO'); k.target=target; k.track_axis='TRACK_NEGATIVE_Z'; k.up_axis='UP_Y'
    S.camera=cam; return cam

def render(out, frames, threads, pose):
    """Render frames (already existing files are skipped); pose(f) sets the scene for frame f."""
    S=bpy.context.scene
    S.render.engine='CYCLES'; S.cycles.device='CPU'; S.cycles.samples=12; S.cycles.use_denoising=True; S.cycles.max_bounces=3
    S.render.use_persistent_data=True; S.render.threads_mode='FIXED'; S.render.threads=threads
    S.render.resolution_x,S.render.resolution_y=1280,720; S.view_settings.view_transform='Standard'
    S.render.image_settings.file_format='PNG'; os.makedirs(out,exist_ok=True)
    for f in frames:
        p=os.path.join(os.path.abspath(out),f'{f:04d}.png')
        if os.path.exists(p): continue
        pose(f); bpy.context.view_layer.update()
        S.render.filepath=p; bpy.ops.render.render(write_still=True)
