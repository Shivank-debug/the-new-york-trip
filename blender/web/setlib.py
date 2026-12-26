"""Shared kit for every stop's Blender set: materials, builders, trees, light and layered rendering (same camera for all layers)."""
import bpy,bmesh,sys,math,os,json,numpy as np
from mathutils import Vector,Matrix
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=HERE+'/out/'; ARGV=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []; Q=ARGV[0] if ARGV else 'test'
rng=np.random.default_rng(11); S=None; COL={}; HAZE=dict(col=(1.,.7,.44),dist=2300,power=1.05)
def start(*layers,seed=11):
    global S,rng
    bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; rng=np.random.default_rng(seed)
    for n in layers: c=bpy.data.collections.new(n); S.collection.children.link(c); COL[n]=c
    return S
# ---------------------------------------------------------------- materials
class M:
    """tiny node helper"""
    def __init__(s,name):
        s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.nt=s.m.node_tree; s.nt.nodes.clear(); s.N=s.nt.nodes; s.p=s.N.new('ShaderNodeBsdfPrincipled'); s.geo=s.N.new('ShaderNodeNewGeometry'); s.pos=s.geo.outputs['Position']
    def L(s,a,b): s.nt.links.new(a,b)
    def new(s,t,**k):
        n=s.N.new('ShaderNode'+t)
        for a,b in k.items(): setattr(n,a,b)
        return n
    def math(s,op,a,b=None,c=None):
        n=s.new('Math',operation=op)
        for i,v in enumerate((a,b,c)):
            if v is None: continue
            if isinstance(v,(int,float)): n.inputs[i].default_value=v
            else: s.L(v,n.inputs[i])
        return n.outputs[0]
    def map(s,scale=(1,1,1),src=None,rot=(0,0,0),loc=(0,0,0)): n=s.new('Mapping'); n.inputs['Scale'].default_value=scale; n.inputs['Rotation'].default_value=rot; n.inputs['Location'].default_value=loc; s.L(src or s.pos,n.inputs[0]); return n.outputs[0]
    def noise(s,scale,det=6,stretch=(1,1,1),src=None,rough=.55): n=s.new('TexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=det; n.inputs['Roughness'].default_value=rough; s.L(s.map(stretch,src),n.inputs[0]); return n.outputs[0]
    def voro(s,scale,feature='F1',out=0,src=None): n=s.new('TexVoronoi',feature=feature); n.inputs['Scale'].default_value=scale; s.L(src or s.pos,n.inputs[0]); return n.outputs[out]
    def ramp(s,f,*st):
        r=s.new('ValToRGB'); e=r.color_ramp.elements; C=lambda c:(*c,1) if np.ndim(c) else (c,c,c,1); e[0].position,e[0].color=st[0][0],C(st[0][1]); e[1].position,e[1].color=st[-1][0],C(st[-1][1])
        for p,c in st[1:-1]: x=e.new(p); x.color=C(c)
        s.L(f,r.inputs[0]); return r.outputs[0]
    def mix(s,a,b,f=.5,mode='MIX'):
        n=s.new('Mix',data_type='RGBA',blend_type=mode)
        for i,v in((0,f),(6,a),(7,b)):
            if isinstance(v,(int,float)): n.inputs[i].default_value=v
            elif isinstance(v,tuple): n.inputs[i].default_value=(*v,1)
            else: s.L(v,n.inputs[i])
        return n.outputs[2]
    def attr(s,n): a=s.new('Attribute'); a.attribute_name=n; return a.outputs['Color']
    def rand(s): return s.new('ObjectInfo').outputs['Random']
    def brick(s,vec,w,h,mortar,c1,c2,cm,offset=.5,smooth=.2):
        b=s.new('TexBrick'); b.offset=offset; s.L(vec,b.inputs[0]); I=b.inputs; I['Scale'].default_value=1; I['Brick Width'].default_value=w; I['Row Height'].default_value=h; I['Mortar Size'].default_value=mortar; I['Mortar Smooth'].default_value=smooth
        for n,c in(('Color1',c1),('Color2',c2),('Mortar',cm)): I[n].default_value=(*c,1)
        return b.outputs[0],b.outputs[1]
    def wallvec(s):                                              # (x+y, z): one brick mapping for walls facing either way
        x=s.new('SeparateXYZ'); s.L(s.pos,x.inputs[0]); c=s.new('CombineXYZ'); s.L(s.math('ADD',x.outputs[0],x.outputs[1]),c.inputs[0]); s.L(x.outputs[2],c.inputs[1]); return c.outputs[0]
    def bump(s,h,st=.4,d=.02): b=s.new('Bump'); b.inputs['Strength'].default_value=st; b.inputs['Distance'].default_value=d; s.L(h,b.inputs['Height']); s.L(b.outputs[0],s.p.inputs['Normal'])
    def set(s,**k):
        for n,v in k.items():
            i=s.p.inputs[dict(col='Base Color',rough='Roughness',metal='Metallic',alpha='Alpha',trans='Transmission Weight',spec='Specular IOR Level',emit='Emission Color',power='Emission Strength',coat='Coat Weight',ior='IOR',sheen='Sheen Weight',sss='Subsurface Weight')[n]]
            if isinstance(v,(int,float)): i.default_value=v
            elif isinstance(v,tuple): i.default_value=(*v,1)
            else: s.L(v,i)
        return s
    def image(s,path,vec=None,data=False): t=s.new('TexImage'); t.image=bpy.data.images.load(path,check_existing=True); t.image.colorspace_settings.name='Non-Color' if data else 'sRGB'; (s.L(vec,t.inputs[0]) if vec else None); return t
    def done(s,haze=1.,surf=None):
        o=s.new('OutputMaterial'); sh=surf or s.p.outputs[0]
        if haze:
            d=s.new('CameraData').outputs['View Distance']; e=s.math('EXPONENT',s.math('MULTIPLY',d,-haze/HAZE['dist'])); em=s.new('Emission'); em.inputs[0].default_value=(*HAZE['col'],1); em.inputs[1].default_value=HAZE['power']; mx=s.new('MixShader'); s.L(e,mx.inputs[0]); s.L(em.outputs[0],mx.inputs[1]); s.L(sh,mx.inputs[2]); sh=mx.outputs[0]
        s.L(sh,o.inputs[0]); return s.m
def plain(n,col,rough=.6,metal=0,haze=1.,**k): return M(n).set(col=col,rough=rough,metal=metal,**k).done(haze)
def glow(n,col,power,haze=0): return M(n).set(col=(0,0,0),emit=col,power=power).done(haze)
# ---------------------------------------------------------------- builders
def L_(o,layer):
    [c.objects.unlink(o) for c in list(o.users_collection)]; COL[layer].objects.link(o); return o
def mesh(name,V,F,m,layer,tone=None,smooth=False,uv=None):
    me=bpy.data.meshes.new(name); V=np.asarray(V,'f'); F=[tuple(int(i) for i in f) for f in F]; me.from_pydata(V.tolist(),[],F); (me.materials.append(m) if m else None); o=bpy.data.objects.new(name,me); COL[layer].objects.link(o)
    if tone is not None: a=me.attributes.new('tone','FLOAT_COLOR','FACE'); a.data.foreach_set('color',np.c_[tone,np.ones(len(tone))].astype('f').ravel())
    if uv is not None: u=me.uv_layers.new(name='uv'); u.data.foreach_set('uv',np.asarray(uv,'f').ravel())
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    return o
BF=((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
def boxes(name,B,m,layer,tones=None,bevel=0):
    V=[];F=[];T=[]
    for i,(x0,x1,y0,y1,z0,z1) in enumerate(B): k=len(V); V+=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]; F+=[tuple(k+j for j in f) for f in BF]; T+=[tones[i] if tones is not None else (1,1,1)]*6
    o=mesh(name,V,F,m,layer,np.array(T,float))
    if bevel: b=o.modifiers.new('b','BEVEL'); b.width=bevel; b.segments=2; b.limit_method='ANGLE'
    return o
def box(name,c,s,m,layer,bevel=0,rot=(0,0,0)): o=boxes(name,[(-s[0]/2,s[0]/2,-s[1]/2,s[1]/2,-s[2]/2,s[2]/2)],m,layer,bevel=bevel); o.location=c; o.rotation_euler=[math.radians(a) for a in rot]; return o
def rods(name,P,r,m,layer,res=2,cyclic=False,taper=None):
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=res; c.use_fill_caps=True
    for i,pl in enumerate(P):
        sp=c.splines.new('POLY'); sp.points.add(len(pl)-1); sp.points.foreach_set('co',np.c_[np.array(pl,float)[:,:3],np.ones(len(pl))].astype('f').ravel()); sp.use_cyclic_u=cyclic; sp.use_smooth=True
        if taper is not None: sp.points.foreach_set('radius',np.asarray(taper[i],'f'))
    c.materials.append(m); o=bpy.data.objects.new(name,c); COL[layer].objects.link(o); return o
def lathe(name,prof,m,layer,n=40,loc=(0,0,0)):
    V=[(r*math.cos(a),r*math.sin(a),z) for r,z in prof for a in np.linspace(0,2*pi,n,endpoint=False)]; F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(prof)-1) for j in range(n)]; o=mesh(name,V,F,m,layer,smooth=True); o.location=loc; e=o.modifiers.new('e','EDGE_SPLIT'); e.split_angle=math.radians(40); return o
def ball(name,c,s,m,layer,seg=32,rot=(0,0,0)): bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=seg//2,location=c,rotation=[math.radians(a) for a in rot]); o=bpy.context.object; o.name=name; o.scale=s if np.ndim(s) else (s,)*3; o.data.materials.append(m); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); return L_(o,layer)
def quad(name,P,m,layer): return mesh(name,P,[(0,1,2,3)],m,layer,uv=[(0,0),(1,0),(1,1),(0,1)])
def copy(o,loc,rot=0,scale=1,layer=None): n=bpy.data.objects.new(o.name,o.data); (layer and COL[layer] or o.users_collection[0]).objects.link(n); n.location=loc; n.rotation_euler=(0,0,rot); n.scale=(scale,)*3 if not np.ndim(scale) else scale; [setattr(n.modifiers.new(m.name,m.type),a,getattr(m,a)) for m in o.modifiers for a in(('width','segments') if m.type=='BEVEL' else ('split_angle',) if m.type=='EDGE_SPLIT' else ())]; return n
def join(L,name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in L:
        o.select_set(True); bpy.context.view_layer.objects.active=o
        if o.type!='MESH': bpy.ops.object.convert(target='MESH')
    for o in L:
        bpy.context.view_layer.objects.active=o
        for m in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
    [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active=L[0]; bpy.ops.object.join(); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); L[0].name=name; return L[0]
pi=math.pi
# ---------------------------------------------------------------- trees
def leafmat(name,cols,haze=1.,trans=.55):
    m=M(name); t=m.attr('tone'); r=m.new('SeparateColor'); m.L(t,r.inputs[0]); c=m.ramp(r.outputs[0],*[(i/(len(cols)-1),c) for i,c in enumerate(cols)]); c=m.mix(c,m.ramp(m.rand(),(0,.72),(1,1.2)),1.,'MULTIPLY'); m.set(col=c,rough=.55,spec=.3); tr=m.new('BsdfTranslucent'); m.L(c,tr.inputs[0]); mx=m.new('MixShader'); mx.inputs[0].default_value=trans; m.L(m.p.outputs[0],mx.inputs[1]); m.L(tr.outputs[0],mx.inputs[2]); return m.done(haze,mx.outputs[0])
def leaves(C,size,mat,layer,name='leaves',flat=0.,seed=0):
    """one mesh of many slightly folded leaves (6 vertices each)"""
    r=np.random.default_rng(seed); n=len(C); C=np.asarray(C,float); a=r.uniform(0,2*pi,n); tilt=r.normal(0,.9,n)*(1-flat)+r.normal(0,.12,n)*flat; roll=r.normal(0,.8,n)*(1-flat)+r.normal(0,.12,n)*flat; s=size*r.uniform(.65,1.25,n)
    B=np.array([[0,0,0],[.36,.32,.07],[.30,.72,.06],[0,1.05,-.05],[-.30,.72,.06],[-.36,.32,.07]]); V=B[None]*s[:,None,None]; cx,sx=np.cos(tilt),np.sin(tilt); y=V[...,1]*cx[:,None]-V[...,2]*sx[:,None]; z=V[...,1]*sx[:,None]+V[...,2]*cx[:,None]; x=V[...,0]; cr,sr=np.cos(roll),np.sin(roll); x,z=x*cr[:,None]+z*sr[:,None],-x*sr[:,None]+z*cr[:,None]; ca,sa=np.cos(a),np.sin(a); X=np.stack([x*ca[:,None]-y*sa[:,None],x*sa[:,None]+y*ca[:,None],z],-1)+C[:,None]
    i=np.arange(n)[:,None]*6; F=np.concatenate([i+[0,1,2,3],i+[0,3,4,5]],1).reshape(-1,4); me=bpy.data.meshes.new(name); me.vertices.add(n*6); me.vertices.foreach_set('co',X.astype('f').ravel()); me.loops.add(len(F)*4); me.loops.foreach_set('vertex_index',F.ravel().astype('i')); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,len(F)*4,4,dtype='i')); me.update(calc_edges=True); t=np.clip(r.beta(2,2,n)+r.normal(0,.05,n),0,1); at=me.attributes.new('tone','FLOAT_COLOR','FACE'); at.data.foreach_set('color',np.repeat(np.c_[t,t,t,np.ones(n)],2,0).astype('f').ravel()); me.materials.append(mat); o=bpy.data.objects.new(name,me); COL[layer].objects.link(o); return o
def tree(name,h,spread,bark,leaf,layer,seed=0,n=42000,size=.085,trunk=.22,first=.28,bare=0.):
    """recursive branching, leaves clustered round the twigs"""
    r=np.random.default_rng(seed); P=[];Tp=[];tips=[]
    def grow(p,d,l,rad,k):
        m=7; pts=[p]; q=p.copy(); dd=d.copy()
        for i in range(m): dd=dd+r.normal(0,.11 if k else .05,3)+np.array([0,0,.05 if k else 0]); dd/=np.linalg.norm(dd); q=q+dd*l/m; pts.append(q.copy())
        P.append(np.array(pts)); Tp.append(np.linspace(rad,rad*(.45 if k<4 else .15),m+1))
        if k>=2: tips.extend(pts[2:])
        if k==4: return
        for i in range([7,5,4,4][k]):
            u=r.uniform(first if k==0 else .3,1); j=min(m-1,int(u*m)); b=pts[j]+(pts[j+1]-pts[j])*(u*m-j); az=r.uniform(0,2*pi) if k else i*2.4+r.normal(0,.3); perp=np.cross(dd,[math.cos(az),math.sin(az),.2]); perp/=np.linalg.norm(perp)+1e-6; nd=dd*r.uniform(.45,.8)+perp*spread*r.uniform(.7,1.1); nd/=np.linalg.norm(nd); grow(b,nd,l*r.uniform(.50,.72)*(1.15-u*.45 if k==0 else 1),rad*(.62-.25*u),k+1)
    grow(np.zeros(3),np.array([r.normal(0,.04),r.normal(0,.04),1.]),h*.62,trunk,0)
    w=rods(name+'_wood',P,1.,bark,layer,1,taper=Tp); T=np.array(tips); C=T[r.integers(len(T),size=int(n*(1-bare)))]+r.normal(0,.20*h/9,(int(n*(1-bare)),3)); C=C[C[:,2]>h*.16]; lf=leaves(C,size,leaf,layer,name+'_leaves',seed=seed+1); return w,lf
def put(T,loc,rot=0,scale=1,layer=None): return [copy(o,loc,rot,scale,layer) for o in T]
def hide(L): [setattr(o,'hide_render',True) for o in L]
# ---------------------------------------------------------------- light, camera, render
def camera(pos=(0,-5.6,1.56),pitch=3.,fov=60.,aspect=16/9):
    c=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',c); S.collection.objects.link(cam); S.camera=cam; cam.location=pos; cam.rotation_euler=(math.radians(90+pitch),0,0); c.sensor_fit='VERTICAL'; c.angle=math.radians(fov); c.clip_end=20000; c.clip_start=.03; S['cam']=json.dumps(dict(pos=pos,pitch=pitch,fov=fov)); S['aspect']=aspect; return cam
def sunvec(az,el): a,e=math.radians(az),math.radians(el); return Vector((math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e)))
def sun(az,el,power,col,size=1.2): l=bpy.data.lights.new('sun','SUN'); l.energy=power; l.color=col; l.angle=math.radians(size); o=bpy.data.objects.new('sun',l); o.rotation_euler=sunvec(az,el).to_track_quat('Z','Y').to_euler(); S.collection.objects.link(o); return o
def area(loc,to,power,size,col=(1,1,1),sy=None): l=bpy.data.lights.new('area','AREA'); l.energy=power; l.size=size; l.color=col; (setattr(l,'shape','RECTANGLE'),setattr(l,'size_y',sy)) if sy else 0; o=bpy.data.objects.new('area',l); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); S.collection.objects.link(o); o.visible_camera=False; return o
def point(loc,power,col=(1,.75,.45),r=.05): l=bpy.data.lights.new('pt','POINT'); l.energy=power; l.color=col; l.shadow_soft_size=r; o=bpy.data.objects.new('pt',l); o.location=loc; S.collection.objects.link(o); o.visible_camera=False; return o
def sky(stops,cloud=(1.1,.95,.85),amount=.5,cover=(.5,.74),strength=1.,glow_at=None,glow_col=(1,.72,.38),scale=(1.4,1.4,9)):
    w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; h=M.__new__(M); h.nt=w.node_tree; h.N=h.nt.nodes; bg=h.N['Background']; tc=h.new('TexCoord').outputs['Generated']; z=h.new('SeparateXYZ'); h.L(tc,z.inputs[0]); c=h.ramp(z.outputs[2],*stops); n=h.noise(2.2,9,scale,src=tc); c=h.mix(c,cloud,h.math('MULTIPLY',h.ramp(n,(cover[0],0.),(cover[1],1.)),amount))
    if glow_at: d=h.new('VectorMath',operation='DOT_PRODUCT'); h.L(tc,d.inputs[0]); d.inputs[1].default_value=glow_at; q=h.math('MAXIMUM',d.outputs['Value'],0.); g=h.math('ADD',h.math('POWER',q,22.),h.math('MULTIPLY',h.math('POWER',q,900.),8.)); m=h.mix(c,glow_col,g,'ADD'); m.node.clamp_factor=False; c=m
    h.L(c,bg.inputs[0]); bg.inputs[1].default_value=strength; return w
def setup(samples=220,exposure=.1,look='AgX - Medium High Contrast',res=None):
    S.render.engine='CYCLES'; pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='OPTIX'; pr.get_devices(); [setattr(d,'use',d.type=='OPTIX') for d in pr.devices]; y=S.cycles; y.device='GPU'; y.use_denoising=True; y.samples=40 if Q=='test' else samples; y.max_bounces=8; y.transparent_max_bounces=12; y.sample_clamp_indirect=6; S.view_settings.view_transform='AgX'; S.view_settings.look=look; S.view_settings.exposure=exposure; a=S['aspect']; h=(720,1800) if not res else res; h=h[0] if Q=='test' else h[1]; S.render.resolution_x,S.render.resolution_y=round(h*a),h; S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGBA'
def shoot(stop,shots):
    """shots: [(name, layers seen, transparent)]; other layers still cast light and shadow"""
    LC={c.name:c for c in bpy.context.view_layer.layer_collection.children}
    if Q=='test': shots=[('all',tuple(COL),False)]
    for n,see,tr in shots:
        for k,x in LC.items(): x.indirect_only=k not in see
        S.render.film_transparent=tr; S.render.filepath=f'{OUT}{stop}_{n}_{Q if Q in("test","final") else "final"}.png'; bpy.ops.render.render(write_still=True); print('SHOT',stop,n)
    json.dump(json.loads(S['cam']),open(f'{OUT}{stop}_cam.json','w')); bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}{stop}.blend')
