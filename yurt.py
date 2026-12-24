"""360 turntable around the yurt. Usage: yurt.py OUTDIR START STEP THREADS (STEP=0: one frame)"""
import bpy, sys
from math import pi
import scene
out,start,step,threads=sys.argv[1],*map(int,sys.argv[2:5]); FR=96
scene.build()
t=bpy.data.objects.new('TurntableTarget',None); t.location=(0,0,1.45); bpy.context.scene.collection.objects.link(t)
scene.add_camera(t,(0,-8.3,.75),34,parent=t)
def pose(f): t.rotation_euler.z=2*pi*f/FR
scene.render(out,[start] if step==0 else range(start,FR,step),threads,pose)
