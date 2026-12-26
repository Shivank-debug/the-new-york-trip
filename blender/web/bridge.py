"""Brooklyn Bridge backgrounds: bash run.sh web/bridge.py <test|final>
Three layers from one camera (sky+city, tower+cables, walkway). The site projects them back onto simple 3D shapes, so the camera can drift and feet stay planted."""
import bpy,sys,math,os,numpy as np,json
from mathutils import Vector
q=sys.argv[sys.argv.index('--')+1]; HERE=os.path.dirname(os.path.abspath(__file__)); OUT=HERE+'/out/'; rng=np.random.default_rng(11)
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; CAM=dict(pos=(0,-5.6,1.56),pitch=3.0,fov=60.,aspect=16/9); TY=74.
def lay(n): c=bpy.data.collections.new(n); s.collection.children.link(c); return c
FAR,MID,DECK=lay('far'),lay('mid'),lay('deck'); HAZE=(1.0,.68,.42)
def mat(name,col,rough=.7,metal=0,tex=None,haze=1.,emit=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; N.clear(); L=nt.links.new; o=N.new('ShaderNodeOutputMaterial'); p=N.new('ShaderNodeBsdfPrincipled'); p.inputs['Base Color'].default_value=(*col,1); p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal
    geo=N.new('ShaderNodeNewGeometry')
    if tex: tex(N,L,p,geo)
    cd=N.new('ShaderNodeCameraData'); a=N.new('ShaderNodeMath'); a.operation='MULTIPLY'; a.inputs[1].default_value=-1/2300*haze; L(cd.outputs['View Distance'],a.inputs[0]); e=N.new('ShaderNodeMath'); e.operation='EXPONENT'; L(a.outputs[0],e.inputs[0]); em=N.new('ShaderNodeEmission'); em.inputs[0].default_value=(*HAZE,1); em.inputs[1].default_value=1.05; mx=N.new('ShaderNodeMixShader'); L(e.outputs[0],mx.inputs[0]); L(em.outputs[0],mx.inputs[1]); L(p.outputs[0],mx.inputs[2]); L(mx.outputs[0],o.inputs[0]); return m
def noise(N,L,geo,scale,det=6,stretch=None):
    n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=det; mp=N.new('ShaderNodeMapping'); L(geo.outputs['Position'],mp.inputs[0]); L(mp.outputs[0],n.inputs[0])
    if stretch: mp.inputs['Scale'].default_value=stretch
    return n.outputs[0]
def ramp(N,L,f,stops):
    r=N.new('ShaderNodeValToRGB'); el=r.color_ramp.elements; el[0].position,el[0].color=stops[0][0],(*stops[0][1],1); el[1].position,el[1].color=stops[-1][0],(*stops[-1][1],1)
    for p,c in stops[1:-1]: x=el.new(p); x.color=(*c,1)
    L(f,r.inputs[0]); return r.outputs[0]
def bump(N,L,p,h,st,d): b=N.new('ShaderNodeBump'); b.inputs['Strength'].default_value=st; b.inputs['Distance'].default_value=d; L(h,b.inputs['Height']); L(b.outputs[0],p.inputs['Normal'])
def granite(N,L,p,geo):
    b=N.new('ShaderNodeTexBrick'); mp=N.new('ShaderNodeMapping'); cx=N.new('ShaderNodeSeparateXYZ'); cc=N.new('ShaderNodeCombineXYZ'); ad=N.new('ShaderNodeMath'); L(geo.outputs['Position'],cx.inputs[0]); L(cx.outputs[0],ad.inputs[0]); L(cx.outputs[1],ad.inputs[1]); L(ad.outputs[0],cc.inputs[0]); L(cx.outputs[2],cc.inputs[1]); L(cc.outputs[0],b.inputs[0]); b.inputs['Scale'].default_value=1; b.inputs['Brick Width'].default_value=1.7; b.inputs['Row Height'].default_value=.72; b.inputs['Mortar Size'].default_value=.028; b.inputs['Mortar Smooth'].default_value=.3; b.inputs['Color1'].default_value=(.30,.235,.17,1); b.inputs['Color2'].default_value=(.40,.32,.235,1); b.inputs['Mortar'].default_value=(.12,.095,.07,1)
    mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=.8; L(b.outputs[0],mx.inputs[6]); L(ramp(N,L,noise(N,L,geo,.22,8,(1,1,.35)),[(.3,(.55,.5,.46)),(.7,(1.15,1.1,1.05))]),mx.inputs[7]); L(mx.outputs[2],p.inputs['Base Color']); iv=N.new('ShaderNodeMath'); iv.operation='MULTIPLY_ADD'; iv.inputs[1].default_value=-1; L(b.outputs[1],iv.inputs[0]); L(noise(N,L,geo,3),iv.inputs[2]); bump(N,L,p,iv.outputs[0],.6,.06)
def wood(N,L,p,geo):
    oi=N.new('ShaderNodeObjectInfo'); at=N.new('ShaderNodeAttribute'); at.attribute_name='tone'; g=noise(N,L,geo,5,8,(1.2,14,1)); c=ramp(N,L,g,[(.25,(.105,.070,.046)),(.5,(.20,.140,.092)),(.78,(.315,.235,.160))]); mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; L(c,mx.inputs[6]); L(at.outputs['Color'],mx.inputs[7]); L(mx.outputs[2],p.inputs['Base Color']); L(ramp(N,L,noise(N,L,geo,1.4),[(.35,(.42,)*3),(.7,(.75,)*3)]),p.inputs['Roughness']); bump(N,L,p,g,.35,.012)
def windows(N,L,p,geo):
    at=N.new('ShaderNodeAttribute'); at.attribute_name='tone'; sx=N.new('ShaderNodeSeparateXYZ'); L(geo.outputs['Position'],sx.inputs[0]); ad=N.new('ShaderNodeMath'); L(sx.outputs[0],ad.inputs[0]); L(sx.outputs[1],ad.inputs[1]); cc=N.new('ShaderNodeCombineXYZ'); L(ad.outputs[0],cc.inputs[0]); L(sx.outputs[2],cc.inputs[1]); b=N.new('ShaderNodeTexBrick'); b.offset=0; L(cc.outputs[0],b.inputs[0]); b.inputs['Scale'].default_value=1; b.inputs['Brick Width'].default_value=3.4; b.inputs['Row Height'].default_value=4.; b.inputs['Mortar Size'].default_value=.75; b.inputs['Color1'].default_value=(.06,.07,.085,1); b.inputs['Color2'].default_value=(.10,.11,.12,1); b.inputs['Mortar'].default_value=(.42,.34,.27,1); mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; L(b.outputs[0],mx.inputs[6]); L(at.outputs['Color'],mx.inputs[7]); L(mx.outputs[2],p.inputs['Base Color']); rr=N.new('ShaderNodeMapRange'); rr.inputs[3].default_value=.16; rr.inputs[4].default_value=.8; L(b.outputs[1],rr.inputs[0]); L(rr.outputs[0],p.inputs['Roughness'])
def water(N,L,p,geo): bump(N,L,p,noise(N,L,geo,.09,9,(1,.35,1)),.85,2.2)
GR=mat('granite',(.3,.25,.2),.85,tex=granite); WD=mat('wood',(.2,.14,.1),.6,tex=wood); ST=mat('steel',(.135,.115,.095),.5,.35); CB=mat('cable',(.20,.165,.13),.55,.3); BL=mat('city',(.3,.3,.3),.5,tex=windows,haze=1.15); WA=mat('river',(.018,.032,.040),.12,tex=water,haze=.75); LP=mat('lamp',(.9,.8,.6),.3)
def mesh(name,V,F,m,col,tone=None):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,v)) for v in V],[],F); me.materials.append(m); o=bpy.data.objects.new(name,me); col.objects.link(o)
    if tone is not None: a=me.attributes.new('tone','FLOAT_COLOR','FACE'); a.data.foreach_set('color',np.c_[tone,np.ones(len(tone))].astype('f').ravel())
    return o
BF=((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
def boxes(name,B,m,col,tones=None):
    V=[];F=[];T=[]
    for i,(x0,x1,y0,y1,z0,z1) in enumerate(B):
        k=len(V); V+=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]; F+=[tuple(k+j for j in f) for f in BF]; T+=[tones[i] if tones is not None else (1,1,1)]*6
    return mesh(name,V,F,m,col,np.array(T))
def rods(name,P,r,m,col,n=6):
    """P: list of polylines"""
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=2
    for pl in P: sp=c.splines.new('POLY'); sp.points.add(len(pl)-1); sp.points.foreach_set('co',np.c_[np.array(pl,float),np.ones(len(pl))].astype('f').ravel())
    c.materials.append(m); o=bpy.data.objects.new(name,c); col.objects.link(o); return o
# ---- walkway: crosswise planks, steel edge, railings, lamps
W=2.75; B=[];T=[]; y=-9.
while y<TY+20:
    w=.142; g=.008
    for a,b in ((-W,W),): B.append((a+rng.normal(0,.006),b+rng.normal(0,.006),y,y+w-g,-.05,rng.normal(0,.0022))); t=rng.normal(1,.17); T.append((t,t*rng.normal(1,.02),t*rng.normal(1,.03)))
    y+=w
boxes('planks',B,WD,DECK,T); boxes('edge',[(-W-.22,-W-.01,-9,TY+20,-.35,.06),(W+.01,W+.22,-9,TY+20,-.35,.06)],ST,DECK)
R=[];P=[]
for sg in(-1,1):
    x=sg*(W+.12); P+=[[(x,-9,h),(x,TY,h)] for h in(1.12,)]; R+=[[(x,-9,h),(x,TY,h)] for h in(.28,.49,.70,.91)]
    for yy in np.arange(-8,TY,2.3): P.append([(x,yy,0),(x,yy,1.12)])
rods('rail',P,.032,ST,DECK); rods('railwire',R,.010,ST,DECK)
# roadway trusses below and beside the walkway
tr=[]
for sg in(-1,1):
    for x in (4.9,13.2):
        tr+=[[(sg*x,-9,h),(sg*x,TY+40,h)] for h in(-3.6,-.9)]; ys=np.arange(-8,TY+20,2.3); tr+=[[(sg*x,a,-3.6),(sg*x,a,-.9)] for a in ys]+[[(sg*x,a,-3.6),(sg*x,a+2.3,-.9)] for a in ys]
rods('truss',tr,.09,ST,MID); boxes('road',[(-13.4,-4.7,-9,TY+200,-4.2,-3.9),(4.7,13.4,-9,TY+200,-4.2,-3.9)],mat('asphalt',(.09,.08,.075),.8),MID); boxes('cross',[(-13.4,13.4,a,a+.25,-1.15,-.85) for a in np.arange(-6.5,TY,6.9)],ST,MID)
# ---- tower with two pointed arches
D=6.5; hw=13.2; top=42.; ow=4.9; cxs=(-6.6,6.6); spring=17.; me=bpy.data.meshes.new('t'); 
def prism(pts,y0,y1,name):                                       # extruded outline in the x-z plane
    n=len(pts); V=[(x,y0,z) for x,z in pts]+[(x,y1,z) for x,z in pts]; return mesh(name,V,[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],GR,MID)
base=-42.; body=prism([(-hw,base),(hw,base),(hw,top),(-hw,top)],TY,TY+D,'tower'); cut=[]
for c in cxs:
    r=ow*1.62; a=math.acos((r-ow)/r); arc=[(c+ow-r+r*math.cos(t),spring+r*math.sin(t)) for t in np.linspace(0,a,14)]; arc+=[(c-ow+r-r*math.cos(t),spring+r*math.sin(t)) for t in np.linspace(a,0,14)[1:]]; k=prism([(c-ow,-5.),(c+ow,-5.)]+arc,TY-3,TY+D+3,'cut'); cut.append(k)
for k in cut:
    bpy.context.view_layer.objects.active=body; bpy.ops.object.select_all(action='DESELECT'); 
    for o in(body,k):
        bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
    m=body.modifiers.new('b','BOOLEAN'); m.object=k; m.operation='DIFFERENCE'; m.solver='EXACT'; bpy.context.view_layer.objects.active=body; bpy.ops.object.modifier_apply(modifier='b'); bpy.data.objects.remove(k)
bx=[(-hw-e,hw+e,TY-e,TY+D+e,z0,z1) for e,z0,z1 in((.35,31.6,32.3),(.55,38.2,38.9),(.9,38.9,39.7),(.6,39.7,41.6),(1.1,41.6,42.8),(.5,42.8,43.8),(.5,-6,-4.8))]
for c in(-hw+.1,0,hw-.1): bx.append((c-1.25,c+1.25,TY-.9,TY+D+.9,base,38.2)); bx.append((c-1.55,c+1.55,TY-1.2,TY+D+1.2,base,2.6))
boxes('trim',bx,GR,MID)
# ---- cables: four main cables, hangers and the famous fan of stays
main=[];hang=[];stay=[]; ytop=TY+D/2; zt=41.
def cz(y): u=(ytop-y)/120.; return zt*(1-u)**2+.9*(1-(1-u)**2)
for x in(-13.0,-4.75,4.75,13.0):
    ys=np.linspace(-14,ytop,70); main.append([(x,a,cz(a)) for a in ys]); main.append([(x,ytop+b,zt-b*.42) for b in(0,20,60,90)])
    for a in np.arange(-10,TY-1,2.3): hang.append([(x,a,-.9),(x,a,cz(a))])
    for a in np.arange(TY-64,TY-3,4.6): stay.append([(x,a,-.9),(x,ytop,zt-.5)])
rods('main',main,.20,CB,MID); rods('hang',hang,.026,CB,MID); rods('stay',stay,.030,CB,MID)
lp=[];gl=[]
for sg in(-1,1):
    for a in(9,27,45,63): x=sg*(W+.12); lp+=[[(x,a,0),(x,a,3.5),(x-sg*.25,a,3.75),(x-sg*.5,a,3.72)]]; gl.append((x-sg*.5,a,3.6))
rods('lampposts',lp,.05,ST,DECK)
for g in gl: bpy.ops.mesh.primitive_uv_sphere_add(radius=.17,location=g); o=bpy.context.object; o.data.materials.append(LP); [c.objects.unlink(o) for c in o.users_collection]; DECK.objects.link(o)
# ---- river, far shore and an invented lower-Manhattan style skyline
mesh('river',[(-9000,-300,-41),(9000,-300,-41),(9000,9000,-41),(-9000,9000,-41)],[(0,1,2,3)],WA,FAR)
B=[];T=[]
def tw(x,y,w,d,h,t=None): B.append((x-w/2,x+w/2,y-d/2,y+d/2,-41,-41+h)); T.append(t or tuple(np.clip(rng.normal(.95,.22)*np.array([1,rng.normal(.96,.03),rng.normal(.92,.05)]),.35,1.5)))
for i in range(620):
    x=rng.uniform(-1500,1500); d=rng.uniform(720,1500); pk=np.exp(-((x+250)/330)**2)+.55*np.exp(-((x-420)/260)**2); h=rng.gamma(3.2,16)+pk*rng.uniform(40,215)*(.45 if d<860 else 1); tw(x,d,rng.uniform(24,58),rng.uniform(24,50),h)
    if h>130 and rng.random()<.6: b=B[-1]; f=rng.uniform(.5,.75); w=(b[1]-b[0])*f; c=(b[0]+b[1])/2; B.append((c-w/2,c+w/2,b[2]+5,b[3]-5,b[5],b[5]+rng.uniform(15,45))); T.append(T[-1])
for i in range(260): x=rng.uniform(-2600,2600); tw(x,rng.uniform(640,720),rng.uniform(20,60),30,rng.gamma(2.5,9)+8)
boxes('skyline',B,BL,FAR,T)
def taper(cx,cy,w,h,spire): t=w*.62; a=[(cx-w/2,cy-w/2),(cx+w/2,cy-w/2),(cx+w/2,cy+w/2),(cx-w/2,cy+w/2)]; r=t*.72; u=[(cx,cy-r),(cx+r,cy),(cx,cy+r),(cx-r,cy)]; V=[(x,y,-41) for x,y in a]+[(x,y,18) for x,y in a]+[(x,y,h) for x,y in u]; F=[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)]+[(4+i,4+(i+1)%4,8+i) for i in range(4)]+[(8+i,4+(i+1)%4,8+(i+1)%4) for i in range(4)]+[(8,9,10,11)]; mesh('tall',V,F,BL,FAR,np.tile([.55,.75,.95],(len(F),1))); rods('spire',[[(cx,cy,h),(cx,cy,h+spire)]],1.6,ST,FAR)
taper(-420,1050,64,372,105)
for cx,cy,h in((210,1000,215),(-120,930,190)): B=[];T=[]; [ (B.append((cx-w/2,cx+w/2,cy-w/2,cy+w/2,a,b)),T.append((1.1,1.0,.85))) for w,a,b in((52,-41,h*.6),(38,h*.6,h*.8),(24,h*.8,h*.93),(10,h*.93,h))]; boxes('deco',B,BL,FAR,T); rods('spire',[[(cx,cy,h),(cx,cy,h+42)]],1.2,ST,FAR)
# ---- light: low golden sun behind the left tower leg
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; nt=w.node_tree; N=nt.nodes; L=nt.links.new; bg=N['Background']; tc=N.new('ShaderNodeTexCoord'); sp=N.new('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'],sp.inputs[0]); r=ramp(N,L,sp.outputs[2],[(0,(1.0,.66,.38)),(.07,(1.0,.74,.50)),(.20,(.83,.76,.70)),(.42,(.42,.58,.76)),(.9,(.17,.33,.60))])
sun_az,sun_el=math.radians(-27),math.radians(12); sd=Vector((math.sin(sun_az)*math.cos(sun_el),math.cos(sun_az)*math.cos(sun_el),math.sin(sun_el)))
dt=N.new('ShaderNodeVectorMath'); dt.operation='DOT_PRODUCT'; L(tc.outputs['Generated'],dt.inputs[0]); dt.inputs[1].default_value=sd; gp=N.new('ShaderNodeMath'); gp.operation='POWER'; cl=N.new('ShaderNodeClamp'); L(dt.outputs['Value'],cl.inputs[0]); L(cl.outputs[0],gp.inputs[0]); gp.inputs[1].default_value=22; g2=N.new('ShaderNodeMath'); g2.operation='POWER'; L(cl.outputs[0],g2.inputs[0]); g2.inputs[1].default_value=900; ad=N.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; ad.inputs[1].default_value=8; L(g2.outputs[0],ad.inputs[0]); L(gp.outputs[0],ad.inputs[2])
n=N.new('ShaderNodeTexNoise'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.4,1.4,9); L(tc.outputs['Generated'],mp.inputs[0]); L(mp.outputs[0],n.inputs[0]); n.inputs['Scale'].default_value=2.2; n.inputs['Detail'].default_value=9; cloud=ramp(N,L,n.outputs[0],[(.50,(0,0,0)),(.74,(1,1,1))]); m1=N.new('ShaderNodeMix'); m1.data_type='RGBA'; cf=N.new('ShaderNodeMath'); cf.operation='MULTIPLY'; cf.inputs[1].default_value=.55; L(cloud,cf.inputs[0]); L(cf.outputs[0],m1.inputs[0]); L(r,m1.inputs[6]); m1.inputs[7].default_value=(1.12,.86,.68,1); m2=N.new('ShaderNodeMix'); m2.data_type='RGBA'; m2.blend_type='ADD'; m2.clamp_factor=False; L(ad.outputs[0],m2.inputs[0]); L(m1.outputs[2],m2.inputs[6]); m2.inputs[7].default_value=(1.0,.72,.38,1); L(m2.outputs[2],bg.inputs[0]); bg.inputs[1].default_value=1.0
l=bpy.data.lights.new('sun','SUN'); l.energy=5.2; l.color=(1,.70,.42); l.angle=math.radians(1.2); o=bpy.data.objects.new('sun',l); o.rotation_euler=sd.to_track_quat('Z','Y').to_euler(); s.collection.objects.link(o)
c=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',c); s.collection.objects.link(cam); s.camera=cam; cam.location=CAM['pos']; cam.rotation_euler=(math.radians(90+CAM['pitch']),0,0); c.sensor_fit='VERTICAL'; c.angle=math.radians(CAM['fov']); c.clip_end=20000; c.clip_start=.05
s.render.engine='CYCLES'; pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='OPTIX'; pr.get_devices(); [setattr(d,'use',d.type=='OPTIX') for d in pr.devices]; s.cycles.device='GPU'; s.cycles.use_denoising=True; s.cycles.samples=48 if q=='test' else 220; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=.1; s.render.resolution_x,s.render.resolution_y=(1280,720) if q=='test' else (3200,1800); s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'
LC={c.name:c for c in bpy.context.view_layer.layer_collection.children}
def shot(name,cams,transparent):
    for n_,x in LC.items(): x.holdout=False; x.indirect_only=n_ not in cams
    s.render.film_transparent=transparent; s.render.filepath=OUT+f'bridge_{name}_{q}.png'; bpy.ops.render.render(write_still=True); print('SHOT',name)
if q=='test': shot('all',('far','mid','deck'),False)
else:
    shot('all',('far','mid','deck'),False); shot('far',('far',),False); shot('mid',('mid',),True); shot('deck',('deck',),True)
json.dump(dict(CAM,towerY=TY),open(OUT+'bridge_cam.json','w')); bpy.ops.wm.save_as_mainfile(filepath=OUT+'bridge.blend')
