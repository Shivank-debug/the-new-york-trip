import bpy,os,math,numpy as np,random
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bl_ext.blender_org.mpfb.services.humanservice import HumanService as H
from bl_ext.blender_org.mpfb.services.targetservice import TargetService as T
import bl_ext.blender_org.mpfb as mp
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..'))
TG=os.path.join(os.path.dirname(mp.__file__),'data','targets')
UD=os.path.join(ROOT,'userdir/extensions/.user/blender_org/mpfb/data')

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=False)
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
def ensure():
    import addon_utils
    addon_utils.enable('bl_ext.blender_org.mpfb')
def coords(o,ev=True):
    if ev:
        bpy.context.view_layer.update(); d=bpy.context.evaluated_depsgraph_get(); m=o.evaluated_get(d).data
    else: m=o.data
    a=np.empty(len(m.vertices)*3,'f'); m.vertices.foreach_get('co',a); return a.reshape(-1,3).astype(float)
def mixed(o):
    """shape-key mix in base vertex order"""
    kb=o.data.shape_keys.key_blocks; n=len(o.data.vertices)
    def g(k): a=np.empty(n*3,'f'); k.data.foreach_get('co',a); return a.reshape(-1,3).astype(float)
    b=g(kb[0]); r=b.copy()
    for k in kb[1:]:
        if k.value and not k.mute: r+=(g(k)-b)*k.value
    return r
def group(o,name):
    gi=o.vertex_groups[name].index
    return np.array([any(g.group==gi and g.weight>.5 for g in v.groups) for v in o.data.vertices])
def load(b,key,w):
    d,n=key.split('/')
    for s in (['l-','r-'] if '*' in n else ['']):
        f=os.path.join(TG,d,n.replace('*',s)+'.target.gz'); T.load_target(b,f,weight=w)

def human(c,face):
    f=c['faces'][face]
    md=dict(gender=c['gender'],age=c['age'],muscle=c['muscle'],weight=c['weight'],proportions=c['proportions'],height=.5,cupsize=c['cup'],firmness=.55,race=f.get('race',c['race']))
    lo,hi=.2,.85
    for i in range(7):                       # find the macro height nearest the real height
        md['height']=(lo+hi)/2
        b=H.create_human(macro_detail_dict=md); body=group(b,'body'); z=mixed(b)[body][:,2]; h=np.ptp(z)
        if i<6:
            if h<c['height']: lo=md['height']
            else: hi=md['height']
            bpy.data.objects.remove(b)
    for k,w in {**c['body'],**{a:v*f.get('amp',1) for a,v in f['t'].items()},**f.get('asym',{})}.items(): load(b,k,w)
    for k,w in c['smile'].items(): T.load_target(b,os.path.join(TG,'expression','units','caucasian',k+'.target.gz'),weight=w)
    z=mixed(b)[body][:,2]; s=c['height']/np.ptp(z)
    print('HEIGHT macro=%.3f natural=%.4f final scale=%.4f'%(md['height'],np.ptp(z),s))
    parts={}
    for k,p in dict(eyes='eyes/high-poly/high-poly',brow='eyebrows/%s/%s'%(f['brow'],f['brow']),lash='eyelashes/%s/%s'%(c['lash'],c['lash']),teeth='teeth/teeth_base/teeth_base').items():
        parts[k]=H.add_mhclo_asset(os.path.join(UD,p+'.mhclo'),b,asset_type=k.capitalize(),subdiv_levels=0,set_up_rigging=False,interpolate_weights=False,import_subrig=False,import_weights=False)
    # bake: drop helper geometry, freeze the shape, apply real-world scale
    M=mixed(b); zmin=M[body][:,2].min(); lipw=None
    b.shape_key_clear(); b.data.vertices.foreach_set('co',((M-[0,0,zmin])*s).astype('f').ravel())
    for m in list(b.modifiers): b.modifiers.remove(m)
    import bmesh
    bm=bmesh.new(); bm.from_mesh(b.data); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not body[v.index]],context='VERTS'); bm.to_mesh(b.data); bm.free()
    for o in parts.values():
        A=np.array([list(o.matrix_world@v.co) for v in o.data.vertices]); o.parent=None; o.matrix_world.identity()
        o.data.vertices.foreach_set('co',((A-[0,0,zmin])*s).astype('f').ravel()); o.data.update()
    b.data.update(); h=np.ptp(coords(b,False)[:,2]); print('HEIGHT measured %.5f m'%h); assert abs(h-c['height'])<1e-4
    for o in [b,*parts.values()]:
        for p in o.data.polygons: p.use_smooth=True
    sub=b.modifiers.new('sub','SUBSURF'); sub.levels=1; sub.render_levels=3
    return b,parts

# ---------- materials
def mat(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    return m,nt,(lambda t,**k:_n(nt,t,k)),nt.links.new
def _n(nt,t,k):
    n=nt.nodes.new(t)
    for a,v in k.items(): setattr(n,a,v)
    return n
def graded_skin(c,key):
    """grade the CC0 photo texture to a natural warm tan: keep detail, set the average tone"""
    from glob import glob
    out=os.path.join(ROOT,'assets',key+'_skin.png'); bump=os.path.join(ROOT,'assets',key+'_detail.png')
    src=[p for p in glob(os.path.join(UD,'skins',c['skin'],'*')) if p.lower().endswith(('.png','.jpg'))][0]
    im=bpy.data.images.load(src); w,h=im.size; a=np.empty(w*h*4,'f'); im.pixels.foreach_get(a); a=a.reshape(h,w,4); rgb=a[...,:3].astype(float)
    y0,y1,x0,x1=[int(v*w) for v in (.42,.56,.84,.90)]                     # face patch (UV space, bottom-up)
    ref=np.median(rgb[y0:y1,x0:x1].reshape(-1,3),0); lin=lambda v:np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4); un=lambda v:np.where(v<=.0031308,v*12.92,1.055*np.clip(v,0,None)**(1/2.4)-.055)
    tgt=np.array(c['tan']); L=lin(rgb)/lin(ref); L=L**.92; m=L.mean(2,keepdims=True); L=m+(L-m)*.6; g=np.clip(L*lin(tgt),0,1)
    o=np.dstack([un(g),np.ones((h,w))]).astype('f')
    def save(arr,p):
        i=bpy.data.images.new('t',w,h); i.pixels.foreach_set(arr.ravel()); i.filepath_raw=p; i.file_format='PNG'; i.save(); bpy.data.images.remove(i)
    save(o,out); print('skin ref',ref.round(3),'->',c['tan'])
    l=rgb.mean(2); k=9; b=l.copy()
    for ax in (0,1): b=sum(np.roll(b,s,ax) for s in range(-k,k+1))/(2*k+1)
    d=np.clip(.5+(l-b)*3,0,1); save(np.dstack([d,d,d,np.ones_like(d)]).astype('f'),bump)
    return out,bump
def skin(c,key):
    col,det=graded_skin(c,key); m,nt,N,L=mat(key+'_skin')
    o=N('ShaderNodeOutputMaterial'); p=N('ShaderNodeBsdfPrincipled'); L(p.outputs[0],o.inputs[0])
    t=N('ShaderNodeTexImage'); t.image=bpy.data.images.load(col); d=N('ShaderNodeTexImage'); d.image=bpy.data.images.load(det); d.image.colorspace_settings.name='Non-Color'
    tc=N('ShaderNodeTexCoord')
    n1=N('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=28; n1.inputs['Detail'].default_value=5; L(tc.outputs['Object'],n1.inputs['Vector'])
    r=N('ShaderNodeMapRange'); r.inputs[3].default_value=.90; r.inputs[4].default_value=1.09; L(n1.outputs[0],r.inputs[0])
    mx=N('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); mx.inputs[0].default_value=1; L(t.outputs[0],mx.inputs[6])
    cb=N('ShaderNodeCombineColor'); L(r.outputs[0],cb.inputs[0]); L(r.outputs[0],cb.inputs[1]); L(r.outputs[0],cb.inputs[2]); L(cb.outputs[0],mx.inputs[7])
    # vertex paint: R=beard shadow, G=lip, B=cheek flush
    at=N('ShaderNodeAttribute',attribute_name='zones'); sp=N('ShaderNodeSeparateColor'); L(at.outputs[0],sp.inputs[0]); cur=mx.outputs[2]
    for i,(cc,amt) in enumerate([((.30,.24,.21,1),.34),(c.get('lip',(.52,.325,.275,1)),c.get('lipamt',.72)),((.66,.33,.24,1),.16)]):
        q=N('ShaderNodeMix',data_type='RGBA'); a=N('ShaderNodeMath',operation='MULTIPLY',use_clamp=True); a.inputs[1].default_value=amt; L(sp.outputs[i],a.inputs[0]); L(a.outputs[0],q.inputs[0]); L(cur,q.inputs[6])
        q.inputs[7].default_value=(*[ (x**2.2) for x in cc[:3]],1); cur=q.outputs[2]
    L(cur,p.inputs['Base Color'])
    p.subsurface_method='RANDOM_WALK_SKIN'; p.inputs['Subsurface Weight'].default_value=.4; p.inputs['Subsurface Radius'].default_value=(1,.42,.28); p.inputs['Subsurface Scale'].default_value=.0055
    p.inputs['Specular IOR Level'].default_value=.33; p.inputs['Coat Weight'].default_value=0; p.inputs['Coat Roughness'].default_value=.3
    rr=N('ShaderNodeMapRange'); rr.inputs[3].default_value=.50; rr.inputs[4].default_value=.68; L(n1.outputs[0],rr.inputs[0])
    lr=N('ShaderNodeMath',operation='MULTIPLY_ADD'); lr.inputs[1].default_value=-.12; L(sp.outputs[1],lr.inputs[0]); L(rr.outputs[0],lr.inputs[2]); L(lr.outputs[0],p.inputs['Roughness'])
    v=N('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=950; L(tc.outputs['Object'],v.inputs['Vector'])
    b1=N('ShaderNodeBump'); b1.inputs['Strength'].default_value=.16; b1.inputs['Distance'].default_value=.0004; L(v.outputs[0],b1.inputs['Height'])
    n2=N('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=420; n2.inputs['Detail'].default_value=4; L(tc.outputs['Object'],n2.inputs['Vector'])
    b2=N('ShaderNodeBump'); b2.inputs['Strength'].default_value=.18; b2.inputs['Distance'].default_value=.0006; L(n2.outputs[0],b2.inputs['Height']); L(b1.outputs[0],b2.inputs['Normal'])
    b3=N('ShaderNodeBump'); b3.inputs['Strength'].default_value=.25; b3.inputs['Distance'].default_value=.0012; L(d.outputs[0],b3.inputs['Height']); L(b2.outputs[0],b3.inputs['Normal']); L(b3.outputs[0],p.inputs['Normal'])
    return m
def simple(name,col,rough=.5,**kw):
    m,nt,N,L=mat(name); o=N('ShaderNodeOutputMaterial'); p=N('ShaderNodeBsdfPrincipled'); L(p.outputs[0],o.inputs[0]); p.inputs['Base Color'].default_value=(*col,1); p.inputs['Roughness'].default_value=rough
    for k,v in kw.items(): p.inputs[k.replace('_',' ')].default_value=v
    return m
def hairmat(name,mel,red,rough=.28,rad=.35):
    m,nt,N,L=mat(name); o=N('ShaderNodeOutputMaterial'); p=N('ShaderNodeBsdfHairPrincipled'); p.parametrization='MELANIN'; L(p.outputs[0],o.inputs[0])
    for k,v in {'Melanin':mel,'Melanin Redness':red,'Roughness':rough,'Radial Roughness':rad,'Random Color':.12,'Random Roughness':.1}.items(): p.inputs[k].default_value=v
    return m
def eyes_mat(o):
    me=o.data; n=len(me.vertices); p=list(range(n))
    def r(x):
        while p[x]!=x: p[x]=p[p[x]]; x=p[x]
        return x
    for e in me.edges: p[r(e.vertices[0])]=r(e.vertices[1])
    import collections; cnt=collections.Counter(r(i) for i in range(n))
    img=os.path.join(UD,'eyes/materials/brown_eye.png')
    ball,nt,N,L=mat('eyeball'); out=N('ShaderNodeOutputMaterial'); b=N('ShaderNodeBsdfPrincipled'); L(b.outputs[0],out.inputs[0]); t=N('ShaderNodeTexImage'); t.image=bpy.data.images.load(img)
    hs=N('ShaderNodeHueSaturation'); hs.inputs['Value'].default_value=1.0; hs.inputs['Saturation'].default_value=1.25; L(t.outputs[0],hs.inputs['Color']); L(hs.outputs[0],b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=.35; b.inputs['Subsurface Weight'].default_value=.1; b.inputs['Subsurface Scale'].default_value=.002
    cor,nt,N,L=mat('cornea'); out=N('ShaderNodeOutputMaterial'); mix=N('ShaderNodeMixShader'); tr=N('ShaderNodeBsdfTransparent'); gl=N('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.02; fr=N('ShaderNodeFresnel'); fr.inputs[0].default_value=1.4
    L(fr.outputs[0],mix.inputs[0]); L(tr.outputs[0],mix.inputs[1]); L(gl.outputs[0],mix.inputs[2]); L(mix.outputs[0],out.inputs[0])
    me.materials.clear(); me.materials.append(ball); me.materials.append(cor)
    for f in me.polygons: f.material_index=1 if cnt[r(f.vertices[0])]==256 else 0
def setmat(o,m): o.data.materials.clear(); o.data.materials.append(m)

# ---------- landmarks & zones
def marks(b,parts):
    P=coords(b,False); e=coords(parts['eyes'],False); eye=(e.min(0)+e.max(0))/2; lips=P[group(b,'lips')]; top=P[:,2].max()
    return dict(eyez=eye[2],eyey=e[:,1].min(),lip=lips.mean(0),liph=np.ptp(lips[:,2]),lipw=np.ptp(lips[:,0])/2,top=top,ear=P[group(b,'ears')],eyex=np.abs(e[:,0]).mean(),lipv=lips)
def zones(b,k,male):
    P=coords(b,False); lip=group(b,'lips').astype(float); ez,lz=k['eyez'],k['lip'][2]; D=ez-lz      # eye-lip distance as face unit
    x=np.abs(P[:,0]); y=P[:,1]-k['lip'][1]; z=(P[:,2]-lz)/D; ss=lambda a,b_,v:np.clip((v-a)/(b_-a),0,1)**2*(3-2*np.clip((v-a)/(b_-a),0,1))
    eary=k['ear'][:,1].min()-k['lip'][1]
    # beard: below a line rising from mouth corner to the ear, in front of the ear, above the neck
    line=-.02+ss(.5,1.0,x/(.075))*0.62+ (ss(.015,.05,y)*.35); lo=-.95-.1*0
    beard=ss(.12,-.10,z-line)*ss(lo-.35,lo+.1,z)*ss(eary+.012,eary-.006,y)*(1-lip)
    mou=np.exp(-((z-.30)/.13)**2)*ss(k['lipw']*1.25,k['lipw']*.7,x)*(y<.02); beard=np.maximum(beard,mou*.9)*(1-lip)
    cy=k['ear'][:,1].mean(); ph=np.degrees(np.arctan2(x,-(P[:,1]-cy))); H=np.interp(ph,[0,34,60,70,78,84,100,112,126,180],[.60,.66,.42,.16,.1,.14,.18,.10,-.3,-.66]); sca=ss(0,.10,(P[:,2]-k['eyez'])/(k['top']-k['eyez'])-H); beard=(beard if male else beard*0); chk=np.exp(-(((x-k['eyex']*1.25)/.017)**2+((z-.58)/.28)**2))*(y<.05)
    col=np.stack([np.maximum(beard,sca*2.0),lip,chk,np.ones_like(lip)],1).astype('f')
    a=b.data.color_attributes.new('zones','FLOAT_COLOR','POINT'); a.data.foreach_set('color',col.ravel()); return beard

# ---------- strands
def tris(b,w):
    me=b.data; me.calc_loop_triangles(); P=coords(b,False); t=np.array([l.vertices[:] for l in me.loop_triangles]); A,B,C=P[t[:,0]],P[t[:,1]],P[t[:,2]]
    ar=np.linalg.norm(np.cross(B-A,C-A),axis=1)/2*w[t].mean(1); return t,ar
def scatter(b,w,n,rng):
    P=coords(b,False); No=np.array([v.normal[:] for v in b.data.vertices]); t,ar=tris(b,w); i=rng.choice(len(t),n,p=ar/ar.sum()); u=rng.random((n,2)); f=u.sum(1)>1; u[f]=1-u[f]
    q=np.stack([1-u.sum(1),u[:,0],u[:,1]],1)[:,:,None]; p=(P[t[i]]*q).sum(1); nn=(No[t[i]]*q).sum(1); return p,nn/np.linalg.norm(nn,axis=1,keepdims=True)
def curves(name,S,R,m):
    """S: list/array (n,k,3) strands, R root radius (n,) or scalar"""
    n,k,_=S.shape; cu=bpy.data.hair_curves.new(name); cu.add_curves([k]*n); cu.attributes['position'].data.foreach_set('vector',S.astype('f').ravel())
    rad=cu.attributes.get('radius') or cu.attributes.new('radius','FLOAT','POINT'); t=np.linspace(0,1,k)
    r=np.outer(np.broadcast_to(R,(n,)),np.clip(1.05-t**3*.85,.15,1)); rad.data.foreach_set('value',r.astype('f').ravel())
    o=bpy.data.objects.new(name,cu); bpy.context.collection.objects.link(o); cu.materials.append(m); return o
def stubble(b,beard,rng,m):
    p,n=scatter(b,beard**1.5,26000,rng); d=n*.55+np.array([0,-.12,-.75])+rng.normal(0,.22,p.shape); d/=np.linalg.norm(d,axis=1,keepdims=True); L=rng.uniform(.0007,.0019,(len(p),1))
    S=np.stack([p-n*.0002,p+d*L*.5,p+d*L+n*0],1); return curves('stubble',S,.000032,m)
def norm(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
class Scalp:
    def __init__(s,b):
        s.P=coords(b,False); s.t=BVHTree.FromPolygons([tuple(p) for p in s.P],[tuple(f.vertices) for f in b.data.polygons])
    def pull(s,X,mx,zmin):
        '''stop hair floating away from the skull (mx = largest allowed gap)'''
        for i in range(len(X)):
            if X[i][2]<zmin: continue
            l,n,_,d=s.t.find_nearest(X[i],.4)
            if d>mx[i]: X[i]=np.array(l)+(X[i]-np.array(l))*(mx[i]/d)
        return X
    def push(s,X,off):
        """keep points at least off outside the skin"""
        for i in range(len(X)):
            l,n,_,d=s.t.find_nearest(X[i],.12)
            if l is None: continue
            sd=(Vector(X[i])-l).dot(n); 
            if sd<off[i]: X[i]=np.array(l)+np.array(n)*off[i] if sd<0 else X[i]+np.array(n)*(off[i]-sd)
        return X

def studio(target_z,dist=1.55,lens=85,res=(900,1125),samples=160,rot=0,fill=1.0):
    s=bpy.context.scene; s.render.engine='CYCLES'; pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='OPTIX'; pr.get_devices()
    for d in pr.devices: d.use=d.type=='OPTIX'
    s.cycles.device='GPU'; s.cycles.samples=samples; s.cycles.use_denoising=True; s.cycles.denoiser='OPTIX'; s.cycles.adaptive_threshold=.015; s.cycles.transparent_max_bounces=24
    s.render.resolution_x,s.render.resolution_y=res; s.render.resolution_percentage=100; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=.8
    try: s.cycles_curves.shape='RIBBONS'
    except Exception: pass
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.16,.18,.22,1); w.node_tree.nodes['Background'].inputs[1].default_value=.55
    def area(n,loc,size,pw,col):
        l=bpy.data.lights.new(n,'AREA'); l.size=size; l.energy=pw; l.color=col; o=bpy.data.objects.new(n,l); o.location=loc; o.rotation_euler=(Vector((0,0,target_z))-Vector(loc)).to_track_quat('-Z','Y').to_euler(); bpy.context.collection.objects.link(o)
    area('key',(-1.15,-1.5,target_z+.75),1.0,36,(1,.95,.89)); area('fill',(1.5,-1.4,target_z+.1),1.8,17*fill,(.82,.9,1)); area('rim',(.95,1.3,target_z+.75),.6,26,(1,.93,.86)); area('rim2',(-1.2,1.2,target_z+.5),.6,20,(.75,.86,1))
    bpy.ops.mesh.primitive_plane_add(size=12,location=(0,2.6,target_z),rotation=(math.pi/2,0,0)); setmat(bpy.context.object,simple('bg',(.085,.095,.12),.9))
    cd=bpy.data.cameras.new('cam'); cd.lens=lens; cd.sensor_width=36; cam=bpy.data.objects.new('cam',cd); a=math.radians(rot); cam.location=(dist*math.sin(a),-dist*math.cos(a),target_z); cam.rotation_euler=(math.pi/2,0,a); bpy.context.collection.objects.link(cam); s.camera=cam
    cd.dof.use_dof=True; cd.dof.focus_distance=dist-.09; cd.dof.aperture_fstop=13
def shoot(path): bpy.context.scene.render.filepath=path; bpy.ops.render.render(write_still=True); print('RENDERED',path)
