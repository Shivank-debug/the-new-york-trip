"""Original props: pigeon, airliner, cabin bags, camera  ->  web/out/props_raw.glb      bash run.sh web/props.py"""
import bpy,bmesh,math,os,numpy as np
from mathutils import Vector,Matrix
OUT=os.path.dirname(os.path.abspath(__file__))+'/out/'; bpy.ops.wm.read_factory_settings(use_empty=True)
def mat(n,c,r=.6,m=0,vc=False,em=None):
    x=bpy.data.materials.new(n); x.use_nodes=True; p=[q for q in x.node_tree.nodes if q.type=='BSDF_PRINCIPLED'][0]; p.inputs['Base Color'].default_value=(*c,1); p.inputs['Roughness'].default_value=r; p.inputs['Metallic'].default_value=m
    if vc: a=x.node_tree.nodes.new('ShaderNodeVertexColor'); a.layer_name='Col'; x.node_tree.links.new(a.outputs[0],p.inputs['Base Color'])
    if em: p.inputs['Emission Color'].default_value=(*em,1); p.inputs['Emission Strength'].default_value=1.
    return x
def obj(n,me): o=bpy.data.objects.new(n,me); bpy.context.collection.objects.link(o); return o
def act(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
def apply(o): act(o); [bpy.ops.object.modifier_apply(modifier=m.name) for m in list(o.modifiers)]
def shade(o): [setattr(f,'use_smooth',True) for f in o.data.polygons]
def ell(c,r,rot=(0,0,0),seg=24):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=seg//2,location=c,rotation=[math.radians(a) for a in rot]); o=bpy.context.object; o.scale=r; bpy.ops.object.transform_apply(location=False,rotation=True,scale=True); return o
def join(L,n): act(L[0]); [o.select_set(True) for o in L]; bpy.ops.object.join(); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); L[0].name=L[0].data.name=n; return L[0]
def fuse(L,n,vox,sm,ratio): o=join(L,n); bpy.ops.object.transform_apply(); m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=vox; m=o.modifiers.new('s','SMOOTH'); m.iterations=sm; m=o.modifiers.new('d','DECIMATE'); m.ratio=ratio; apply(o); shade(o); return o
def paint(o,f):
    a=o.data.color_attributes.new('Col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.array([(*f(np.array(v.co),np.array(v.normal)),1) for v in o.data.vertices],'f').ravel()); o.data.materials.clear(); o.data.materials.append(PV)
PV=mat('feathers',(1,1,1),.62,vc=True); rng=np.random.default_rng(2); mix=lambda a,b,t:np.array(a)*(1-t)+np.array(b)*t; ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))))
# ---- pigeon, faces -Y, about 30 cm long, chest out
GREY=(.23,.255,.30); DK=(.055,.06,.075); GRN=(.055,.125,.105); PUR=(.135,.085,.15)
body=fuse([ell((0,0,.145),(.058,.105,.062),(14,0,0)),ell((0,-.060,.160),(.050,.055,.058)),ell((0,.095,.128),(.036,.075,.026),(10,0,0)),ell((0,.17,.115),(.026,.055,.009),(10,0,0)),ell((.025,.0,.10),(.018,.022,.030)),ell((-.025,.0,.10),(.018,.022,.030))],'pigeon_body',.006,8,.42)
paint(body,lambda p,n:mix(mix(GREY,(.30,.33,.375),ss(-n[2],-.2,.8)),DK,ss(p[1],.175,.20)) if p[1]>-.055 else mix(GREY,mix(GRN,PUR,ss(p[2],.17,.145)),ss(p[1],-.055,-.085)))
head=fuse([ell((0,-.082,.190),(.034,.036,.042)),ell((0,-.092,.222),(.026,.028,.036)),ell((0,-.098,.252),(.0265,.031,.027))],'pigeon_head',.0045,6,.5); paint(head,lambda p,n:mix(mix(PUR,GRN,ss(p[2],.175,.20)),(.125,.14,.17),ss(p[2],.222,.240)))
beak=mat('beak',(.05,.045,.045),.4); cere=mat('cere',(.75,.72,.70),.7); eo=mat('eye_ring',(.80,.20,.035),.25); ep=mat('pupil',(.004,.004,.004),.05); pink=mat('feet',(.55,.13,.11),.6); L=[]
def add(o,m): o.data.materials.clear(); o.data.materials.append(m); shade(o); L.append(o)
b=ell((0,-.138,.244),(.0055,.018,.0052),(12,0,0),12); add(b,beak); add(ell((0,-.128,.2505),(.0065,.007,.0042),(0,0,0),10),cere)
for s in(-1,1): add(ell((s*.0232,-.108,.2565),(.0050,.0082,.0082),(0,0,0),14),eo); add(ell((s*.0265,-.1085,.2565),(.0032,.0045,.0045),(0,0,0),10),ep)
head=join([head]+L,'pigeon_head')
def pivot(o,p): o.data.transform(Matrix.Translation(-Vector(p))); o.location=p
pivot(head,(0,-.075,.18)); wings=[]
for s in(-1,1):
    V=[];F=[];n=14;m=9
    for i in range(n+1):
        t=i/n
        for j in range(m+1):
            u=j/m; w=.050*math.sin(math.pi*min(1,t*.62+.16))*(1-.55*t); V.append((s*(.048+.013*math.sin(math.pi*u)*(1-t*.5)-.024*t),-.070+.265*t+.012*u,.182-.030*t-(u*2*w)*.92+.0))
    F=[(i*(m+1)+j,i*(m+1)+j+1,(i+1)*(m+1)+j+1,(i+1)*(m+1)+j) for i in range(n) for j in range(m)]; me=bpy.data.meshes.new('w'); me.from_pydata(V,[],F); o=obj('pigeon_wing_'+('l' if s>0 else 'r'),me); k=o.modifiers.new('s','SOLIDIFY'); k.thickness=.006; k.offset=0; apply(o); shade(o); bmesh_=bmesh.new(); bmesh_.from_mesh(o.data); bmesh.ops.recalc_face_normals(bmesh_,faces=bmesh_.faces); bmesh_.to_mesh(o.data); bmesh_.free()
    paint(o,lambda p,n_:DK if (.075<p[1]-.25*(p[2]-.15)<.092 or .115<p[1]-.25*(p[2]-.15)<.134) or p[1]>.155 else (.27,.30,.35)); pivot(o,(s*.045,-.055,.178)); wings.append(o)
L=[]
for s in(-1,1):
    add(ell((s*.026,.0,.045),(.0042,.0042,.045),(0,0,0),10),pink)
    for a in(-28,0,28,180): r=math.radians(a); add(ell((s*.026+math.sin(r)*.016,-math.cos(r)*.016,.0045),(.0035,.018,.0035),(0,0,-a if a<180 else 0),8),pink)
feet=join(L,'pigeon_feet'); pr=bpy.data.objects.new('pigeon',None); bpy.context.collection.objects.link(pr); [setattr(o,'parent',pr) for o in [body,head,feet]+wings]
# ---- airliner (invented livery: cream, wine red, gold line), nose -Y, 1 unit = 1 m at 1:10
def lathe(prof,m,n=28):                                        # prof: (y, radius, z)
    V=[(r*math.cos(a),y,z+r*math.sin(a)) for y,r,z in prof for a in np.linspace(0,2*math.pi,n,endpoint=False)]; F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(prof)-1) for j in range(n)]; me=bpy.data.meshes.new('l'); me.from_pydata(V,[],F); me.materials.append(m); o=obj('x',me); shade(o); return o
CR=mat('plane_cream',(.80,.76,.68),.32); WN=mat('plane_wine',(.17,.018,.035),.3); GO=mat('plane_gold',(.62,.42,.16),.3,.7); DW=mat('plane_window',(.015,.02,.03),.08); GY=mat('plane_wing',(.52,.53,.55),.38,.2)
P=[lathe([(-2.02,.004,-.05),(-1.99,.055,-.045),(-1.92,.105,-.035),(-1.80,.155,-.02),(-1.6,.197,-.005),(-1.35,.215,0),(1.05,.215,0),(1.35,.19,.022),(1.65,.135,.065),(1.9,.07,.105),(2.02,.02,.12)],CR)]
def wing(root,tip,chr_,cht,th,m,mirror=True,vert=False):
    out=[]
    for s in((1,-1) if mirror else (1,)):
        V=[]
        for (x,y,z),c in((root,chr_),(tip,cht)):
            for u,t in((0,0),(.12,.5),(.4,.55),(1,0),(.4,-.35),(.12,-.35)): V.append((s*x+(t*th*c if vert else 0),y+u*c,z+(0 if vert else t*th*c)))
        n=6; F=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(range(n,2*n))]; me=bpy.data.meshes.new('w'); me.from_pydata(V,[],F); me.materials.append(m); o=obj('w',me); b=bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); b.free(); out.append(o)
    return out
P+=wing((.12,-.50,-.10),(2.05,.55,.10),.95,.24,.15,GY)+wing((2.05,.55,.10),(2.10,.68,.30),.24,.12,.12,WN)+wing((.05,1.50,.10),(.78,1.86,.16),.44,.18,.12,GY)+wing((0,1.28,.16),(0,1.80,.86),.62,.26,.10,WN,False,True)
for s in(-1,1):
    e=lathe([(-.62,.070,0),(-.60,.092,0),(-.42,.100,0),(-.18,.085,0),(-.04,.050,0)],WN,20); e.location=(s*.66,0,-.145); P.append(e); f=lathe([(-.59,.005,0),(-.58,.082,0)],DW,16); f.location=(s*.66,0,-.145); P.append(f)
    B=[]; 
    for i in range(34):
        y=-1.36+i*.071
        if abs(y+.02)<.03: continue
        a=math.radians(20); B.append((s*.2165*math.cos(a),y,.2165*math.sin(a)))
    V=[];F=[]
    for x,y,z in B: k=len(V); V+=[(x,y-.013,z-.020),(x,y+.013,z-.020),(x-s*.006,y+.013,z+.020),(x-s*.006,y-.013,z+.020)]; F.append((k,k+1,k+2,k+3) if s>0 else (k+3,k+2,k+1,k))
    me=bpy.data.meshes.new('win'); me.from_pydata(V,[],F); me.materials.append(DW); P.append(obj('win',me))
    V=[];F=[]
    for i,y in enumerate(np.linspace(-1.55,1.1,30)): a=math.radians(-4); V+=[(s*.2162*math.cos(a),y,-.030),(s*.2166,y,-.004)]
    F=[(2*i,2*i+2,2*i+3,2*i+1) for i in range(29)]; me=bpy.data.meshes.new('line'); me.from_pydata(V,[],F); me.materials.append(GO); P.append(obj('line',me))
V=[(math.cos(a)*.150*c,-1.80-.045*0+b,z) for b,z,c in((-.02,.075,.72),(.10,.125,.80)) for a in np.linspace(math.radians(-10),math.radians(190),12)]
plane=join(P,'airliner')
# ---- cabin bags and camera
def box(c,s,m,bev=.02):
    bpy.ops.mesh.primitive_cube_add(size=1,location=c); o=bpy.context.object; o.scale=s; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); k=o.modifiers.new('b','BEVEL'); k.width=bev; k.segments=3; apply(o); shade(o); o.data.materials.append(m); return o
BK=mat('rubber',(.015,.015,.017),.7); AL=mat('alloy',(.55,.55,.56),.3,.9)
def bag(n,m,st):
    P=[box((0,0,.31),(.36,.22,.50),m,.035)]+[box((x,-.111,.31),(.016,.008,.42),m,.003) for x in(-.12,-.06,0,.06,.12)]+[box((0,0,.31),(.364,.012,.504),st,.004)]+[box((x,.06,.78),(.014,.014,.46),AL,.004) for x in(-.09,.09)]+[box((0,.06,1.01),(.21,.026,.026),BK,.01),box((0,0,.572),(.13,.03,.018),BK,.008)]
    for x in(-.14,.14):
        for y in(-.07,.07): P.append(box((x,y,.03),(.03,.05,.055),BK,.012))
    return join(P,n)
bag('bag_navy',mat('bagnavy',(.018,.030,.065),.42),GO); bag('bag_wine',mat('bagwine',(.17,.02,.04),.42),GO)
C=[box((0,0,0),(.128,.045,.078),BK,.008),box((0,0,.046),(.05,.040,.022),BK,.006),box((0,-.001,.028),(.130,.046,.016),AL,.004)]
for y,r,h,m in((-.040,.031,.040,BK),(-.066,.028,.020,AL),(-.078,.024,.006,DW)): bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,location=(0,y,-.004),rotation=(math.pi/2,0,0),vertices=28); o=bpy.context.object; o.data.materials.append(m); shade(o); C.append(o)
bpy.ops.mesh.primitive_cylinder_add(radius=.008,depth=.012,location=(-.045,0,.044)); o=bpy.context.object; o.data.materials.append(WN); C.append(o); join(C,'camera')
print({o.name:sum(len(p.vertices)-2 for p in o.data.polygons) for o in bpy.data.objects if o.type=='MESH'})
bpy.ops.wm.save_as_mainfile(filepath=OUT+'props.blend'); bpy.ops.export_scene.gltf(filepath=OUT+'props_raw.glb',export_format='GLB',export_yup=True,export_animations=False,export_apply=True); print('EXPORTED')
