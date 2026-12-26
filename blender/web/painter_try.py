import sys,os; V3=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','v3'); sys.path.insert(0,V3)
from charlib import *; import glob
reset(); 
L=['male_casualsuit01','male_casualsuit03','male_casualsuit04','male_casualsuit05','male_casualsuit06','male_elegantsuit01','male_worksuit01']
for i,n in enumerate(L):
    b=H.create_human(macro_detail_dict=dict(gender=1,age=.97,muscle=.45,weight=.62,proportions=.5,height=.5,cupsize=.5,firmness=.5,race=dict(caucasian=1,asian=0,african=0))); H.set_character_skin(os.path.join(UD,'skins/old_caucasian_male/old_caucasian_male.mhmat'),b,skin_type='GAMEENGINE') if os.path.exists(os.path.join(UD,'skins/old_caucasian_male/old_caucasian_male.mhmat')) else print(os.listdir(UD+'/skins/old_caucasian_male'))
    f=glob.glob(f'{UD}/clothes/{n}/*.mhclo')[0]; o=H.add_mhclo_asset(f,b,asset_type='Clothes',subdiv_levels=0,material_type='GAMEENGINE',set_up_rigging=False,interpolate_weights=False,import_subrig=False,import_weights=False)
    print(n,len(o.data.polygons),os.listdir(f'{UD}/clothes/{n}'))
    for x in(b,): x.location.x=(i-3)*17*.1*(1 if b.dimensions.z<4 else 5)
print('dim',b.dimensions[:]); s=bpy.context.scene; h=b.dimensions.z; import mathutils
c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera=c; c.data.type='ORTHO'; c.data.ortho_scale=h*7; c.location=(0,-h*6,h*.5); c.rotation_euler=(math.pi/2,0,0); c.data.clip_end=1000
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.8,.8,.85,1); l=bpy.data.objects.new('l',bpy.data.lights.new('l','SUN')); l.data.energy=2; l.rotation_euler=(.8,.3,0); s.collection.objects.link(l)
s.render.engine='CYCLES'; s.cycles.samples=24; s.cycles.use_denoising=True; s.render.resolution_x,s.render.resolution_y=1960,320; s.render.filepath=ROOT+'/web/out/painter_try.png'; bpy.ops.render.render(write_still=True)
