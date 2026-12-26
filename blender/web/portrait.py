"""The painter's portraits: a studio render of the two real characters in the chosen mood:  bash run.sh web/portrait.py <classic|dramatic|silly> [test]"""
import bpy,sys,os,math,pickle; from mathutils import Vector,Matrix
a=sys.argv[sys.argv.index('--')+1:]; mood=a[0]; OUT=os.path.dirname(os.path.abspath(__file__))+'/out/'; bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.render.fps=20
CFG=dict(classic=dict(him=('painting',.5,-10,dict(smile=.35)),her=('painting',1.0,10,dict(smile=.6))),dramatic=dict(him=('boothFolded',.5,0,dict(serious=.8,browOne=.5)),her=('boothFolded',.5,0,dict(serious=.8,lookU=.3))),silly=dict(him=('sitShock',.35,-6,dict(surprise=.8,lookU=.8)),her=('boothLaugh',.12,8,dict(laugh=.95))))[mood]
def person(key,x,y,cfg):
    clip,t,turn,face=cfg
    with bpy.data.libraries.load(OUT+key+'_rigged.blend') as (f,to): to.objects=[n for n in f.objects if n not in('Camera','Light')]
    L=[o for o in to.objects if o]; [S.collection.objects.link(o) for o in L]; rig=[o for o in L if o.type=='ARMATURE'][0]; rig.location=(x,y,0); rig.rotation_euler=(0,0,math.radians(turn))
    for tk in rig.animation_data.nla_tracks: tk.mute=tk.name!=clip
    S.frame_set(int(t*20)); 
    for o in L:
        if o.type=='MESH' and o.data.shape_keys: [setattr(kb,'value',face.get(kb.name,0)) for kb in o.data.shape_keys.key_blocks[1:]]
    return rig,pickle.load(open(OUT+key+'_joints.pkl','rb'))
him,mh=person('shivank',-.27,0,CFG['him']); her,mk=person('krishna',.27,-.06,CFG['her']); bpy.context.view_layer.update()
def wear(rig,m,name,at,lib='props2',scale=1.,off=(0,0,0)):
    with bpy.data.libraries.load(OUT+lib+'.blend') as (f,to): to.objects=[n for n in f.objects if n.startswith(name)]
    H=rig.matrix_world@rig.pose.bones['head'].matrix@rig.data.bones['head'].matrix_local.inverted(); R=[o for o in to.objects if o and o.parent is None]
    for o in to.objects: S.collection.objects.link(o)
    for o in R: o.location=(0,0,0); o.rotation_euler=(0,0,0); o.scale=(1,)*3; o.matrix_world=H@Matrix.Translation(Vector(at)+Vector(off))@Matrix.Scale(scale,4)
if mood=='silly':
    k=mk['k']; wear(him,mh,'pigeon',(0,mh['k']['eyey']+.085,mh['k']['top']-.030),'props',1.); wear(her,mk,'moustache',(0,k['lip'][1]-.006,k['lip'][2]+.017))
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); S.collection.objects.link(cam); S.camera=cam; cam.data.lens=80 if mood!='silly' else 68; cam.location=(0,-3.0,1.16); tz=1.0 if mood!='silly' else 1.10; cam.rotation_euler=(Vector((0,0,tz))-cam.location).to_track_quat('-Z','Y').to_euler(); cam.data.dof.use_dof=False
bg=bpy.data.materials.new('bg'); bg.use_nodes=True; nt=bg.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); e=nt.nodes.new('ShaderNodeEmission'); t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(OUT+('square_far_final.png' if mood=='dramatic' else 'terrace_all_final.png')); mp=nt.nodes.new('ShaderNodeMapping'); tc=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['UV'],mp.inputs[0]); nt.links.new(mp.outputs[0],t.inputs[0]); w=.36; mp.inputs['Scale'].default_value=(w,.80,1); mp.inputs['Location'].default_value=(.5-w/2,.20,0); nt.links.new(t.outputs[0],e.inputs[0]); nt.links.new(e.outputs[0],o.inputs[0]); e.inputs[1].default_value=dict(classic=.55,dramatic=.5,silly=.95)[mood]
if mood=='dramatic':                                            # bare studio darkness with a stormy glow
    nt.nodes.remove(t); n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=2.2; n.inputs['Detail'].default_value=7; r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.35; r.color_ramp.elements[1].position=.75; r.color_ramp.elements[0].color=(.010,.012,.018,1); r.color_ramp.elements[1].color=(.13,.075,.045,1); nt.links.new(tc.outputs['UV'],n.inputs[0]); nt.links.new(n.outputs[0],r.inputs[0]); nt.links.new(r.outputs[0],e.inputs[0]); e.inputs[1].default_value=1
bpy.ops.mesh.primitive_plane_add(size=1,location=(0,2.2,1.05),rotation=(math.pi/2,0,0)); p=bpy.context.object; p.scale=(3.9,4.4,1); p.data.materials.append(bg)
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,.10,.21)); b=bpy.context.object; b.scale=(1.2,.4,.42); m=bpy.data.materials.new('b'); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.05,.03,.02,1); b.data.materials.append(m)
def area(l,pw,sz,c): q=bpy.data.lights.new('a','AREA'); q.energy=pw; q.size=sz; q.color=c; o=bpy.data.objects.new('a',q); o.location=l; o.rotation_euler=(Vector((0,0,1.15))-Vector(l)).to_track_quat('-Z','Y').to_euler(); S.collection.objects.link(o)
for l in dict(classic=[((-1.7,-1.9,2.3),70,1.1,(1,.86,.66)),((2,-1.6,1.4),16,1.8,(.75,.85,1)),((1.3,1.5,2.2),60,.8,(1,.75,.45))],dramatic=[((-1.9,-1.0,2.3),95,.45,(1,.76,.48)),((1.6,1.4,1.9),45,.5,(.55,.68,1))],silly=[((-1.4,-2.2,2.2),75,1.6,(1,.92,.8)),((1.8,-1.8,1.6),45,1.8,(1,.9,.85)),((0,1.5,2.4),60,.9,(1,.8,.5))])[mood]: area(*l)
W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True; W.node_tree.nodes['Background'].inputs[0].default_value=(*dict(classic=(.10,.095,.09),dramatic=(.012,.013,.02),silly=(.22,.21,.2))[mood],1)
S.render.engine='CYCLES'; pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='OPTIX'; pr.get_devices(); [setattr(d,'use',d.type=='OPTIX') for d in pr.devices]; S.cycles.device='GPU'; S.cycles.samples=48 if 'test' in a else 200; S.cycles.use_denoising=True; S.cycles.transparent_max_bounces=32; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=1.0 if mood!='dramatic' else .9; S.render.resolution_x,S.render.resolution_y=1200,1500; S.render.filepath=f'{OUT}portrait_{mood}.png'; bpy.ops.render.render(write_still=True); print('PORTRAIT',mood)
import json; from bpy_extras.object_utils import world_to_camera_view as wc
json.dump([[q.x,1-q.y] for q in(wc(S,cam,(r.matrix_world@r.pose.bones['head'].matrix@r.data.bones['head'].matrix_local.inverted()@Vector((0,m_['k']['eyey'],m_['k']['eyez']-.03)))) for r,m_ in((him,mh),(her,mk)))],open(f'{OUT}portrait_{mood}.json','w'))
