"""contact sheet: bash run.sh web/sheet.py <key> <out> <rot> clip:time clip:time ...  (quick check render of the light web model)"""
import bpy,sys,math,os
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]; key,out,rot=a[0],a[1],float(a[2]); O_=os.path.join(os.path.dirname(os.path.abspath(__file__)),'out'); face='face' in a; items=[x for x in a[3:] if ':' in x]
bpy.ops.wm.open_mainfile(filepath=f'{O_}/{key}_rigged.blend'); s=bpy.context.scene; rig=bpy.data.objects[key]; s.render.engine='CYCLES'; pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='OPTIX'; pr.get_devices(); [setattr(d,'use',d.type=='OPTIX') for d in pr.devices]; s.cycles.device='GPU'; s.cycles.samples=24; s.cycles.use_denoising=True; s.cycles.transparent_max_bounces=24
H=dict(shivank=1.8,painter=1.75).get(key,1.63); tz=H*.5 if not face else H*.90; r=math.radians(rot); cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); bpy.context.collection.objects.link(cam); s.camera=cam; d=5.4 if not face else 1.9; cam.data.lens=60 if not face else 100; cam.location=(math.sin(r)*d,-math.cos(r)*d,tz+.1); cam.rotation_euler=(Vector((0,0,tz))-cam.location).to_track_quat('-Z','Y').to_euler()
for loc,e,sz in (((-2,-3,3),260,2),((3,-2,1.6),90,3),((1,3,2.6),120,1.5)):
    l=bpy.data.lights.new('a','AREA'); l.energy=e; l.size=sz; o=bpy.data.objects.new('a',l); o.location=(loc[0]*math.cos(r)-loc[1]*math.sin(r),loc[0]*math.sin(r)+loc[1]*math.cos(r),loc[2]); o.rotation_euler=(Vector((0,0,1))-o.location).to_track_quat('-Z','Y').to_euler(); bpy.context.collection.objects.link(o)
bpy.ops.mesh.primitive_plane_add(size=12); w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.36,.4,1); s.view_settings.view_transform='AgX'; s.view_settings.exposure=.4
s.render.resolution_x,s.render.resolution_y=(360,560) if not face else (420,460)
if any(x.startswith('sit') or x.startswith('booth') or x.startswith('paint') or x.startswith('sip') for x in items): bpy.ops.mesh.primitive_cube_add(size=1,location=(0,.12,.215)); bpy.context.object.scale=(.5,.42,.43)
for i,x in enumerate(items):
    c,t=x.split(':')[:2]; sh=x.split(':')[2:]                 # optional face shape
    for tk in rig.animation_data.nla_tracks: tk.mute=tk.name!=c
    for o in bpy.data.objects:
        if o.type=='MESH' and o.data.shape_keys:
            for kb in o.data.shape_keys.key_blocks[1:]: kb.value=1. if kb.name in sh else 0.
    f=float(t)*s.render.fps; s.frame_set(int(f),subframe=f%1); s.render.filepath=f'{O_}/s_{key}_{i:02d}.png'; bpy.ops.render.render(write_still=True)
