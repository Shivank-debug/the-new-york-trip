"""Props for stops two to seven -> web/out/props2_raw.glb      bash run.sh web/props2.py
Wearable props have their origin between the eyes, facing -Y; everything else stands on the floor or has its origin in the hand."""
import os; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'props.py')).read().split('PV=mat(')[0]); rng=np.random.default_rng(3); pi=math.pi
def box(c,s,m,bev=.004,rot=(0,0,0),seg=2):
    bpy.ops.mesh.primitive_cube_add(size=1,location=c,rotation=[math.radians(a) for a in rot]); o=bpy.context.object; o.scale=s; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if bev: k=o.modifiers.new('b','BEVEL'); k.width=bev; k.segments=seg; apply(o)
    shade(o); o.data.materials.append(m); sharp(o); return o
def sharp(o,a=38): act(o); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(a)); return o
def tube(P,r,m,res=6,cyc=False,taper=None):
    c=bpy.data.curves.new('t','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=max(1,res//3); c.use_fill_caps=True; sp=c.splines.new('POLY'); sp.points.add(len(P)-1); sp.points.foreach_set('co',np.c_[np.array(P,float),np.ones(len(P))].astype('f').ravel()); sp.use_cyclic_u=cyc
    if taper is not None: sp.points.foreach_set('radius',np.array(taper,'f'))
    o=obj('t',c); act(o); bpy.ops.object.convert(target='MESH'); o=bpy.context.object; o.data.materials.clear(); o.data.materials.append(m); shade(o); return o
def lathe(prof,m,n=28,loc=(0,0,0),rot=(0,0,0),a=38):
    V=[(r*math.cos(t),r*math.sin(t),z) for r,z in prof for t in np.linspace(0,2*pi,n,endpoint=False)]; F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(prof)-1) for j in range(n)]; me=bpy.data.meshes.new('l'); me.from_pydata(V,[],F); me.materials.append(m); o=obj('l',me); b=bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-5); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); b.free(); shade(o); o.location=loc; o.rotation_euler=[math.radians(q) for q in rot]; return sharp(o,a)
def plate(P,th,m,bev=.0):                                        # extruded outline in the XZ plane, centred on y=0
    n=len(P); V=[(x,-th/2,z) for x,z in P]+[(x,th/2,z) for x,z in P]; F=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]; me=bpy.data.meshes.new('p'); me.from_pydata(V,[],F); me.materials.append(m); o=obj('p',me); b=bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b,faces=b.faces); bmesh.ops.triangulate(b,faces=[f for f in b.faces if len(f.verts)>4]); b.to_mesh(me); b.free()
    if bev: k=o.modifiers.new('b','BEVEL'); k.width=bev; k.segments=2; k.limit_method='ANGLE'; apply(o)
    return sharp(o)
WD=mat('wood',(.30,.165,.075),.55); WL=mat('wood_light',(.52,.35,.19),.6); IR=mat('iron2',(.025,.024,.023),.45,.6); BR=mat('brass',(.62,.42,.16),.3,.85); CN=mat('canvas',(.72,.66,.55),.9); LT=mat('leather',(.23,.055,.035),.5); CO=mat('ceramic',(.82,.78,.70),.25); CF=mat('coffee',(.075,.032,.014),.18); FO=mat('foam',(.86,.74,.56),.75); GR=mat('statue_green',(.21,.47,.38),.85); BK=mat('black2',(.012,.012,.014),.3); GLS=mat('lens',(.008,.008,.012),.05); RD=mat('red_satin',(.50,.03,.05),.38); GD=mat('gold_paper',(.80,.55,.16),.32,.6); BL=mat('blue_paper',(.05,.16,.36),.55); PK=mat('cream_paper',(.86,.78,.62),.6); HA=mat('tache',(.045,.028,.018),.75); ST=mat('steel',(.6,.6,.62),.25,.95)
# ---- the painter's kit
def stool(n):
    P=[lathe([(0,.405),(.165,.405),(.175,.415),(.175,.435),(.160,.445),(0,.448)],LT,28)]; T=[]
    for i in range(4): a=pi/4+i*pi/2; T.append((math.cos(a),math.sin(a))); P.append(tube([(T[-1][0]*.115,T[-1][1]*.115,.41),(T[-1][0]*.185,T[-1][1]*.185,0)],.014,WD,6))
    for z,k in((.16,.158),(.24,.146)):
        for i in range(4): p,q=T[i],T[(i+1)%4]; P.append(tube([(p[0]*k,p[1]*k,z),(q[0]*k,q[1]*k,z)],.008,WD,4))
    return join(P,n)
stool('stool')
E=[]; top=(0,.0,1.80); E+=[box((x*.5,-.02,.93),(.035,.022,1.92),WL,.004,(0,-math.degrees(math.atan(x*.55/1.85)) if False else x*8.,0)) for x in(-.55,.55)]
E+=[box((0,.33,.90),(.035,.022,1.95),WL,.004,(-20,0,0)),box((0,-.035,.80),(.72,.030,.045),WL,.004),box((0,-.075,.835),(.74,.075,.018),WL,.004),box((0,-.03,1.60),(.34,.022,.05),WL,.004),box((0,-.05,1.665),(.05,.05,.10),WL,.006)]; join(E,'easel')
C=[box((0,-.085,1.20),(.62,.020,.72),CN,.003)]+[box((x,-.066,1.20),(.045,.020,.72),WL,.002) for x in(-.287,.287)]+[box((0,-.066,z),(.53,.020,.045),WL,.002) for z in(.863,1.20,1.537)]; join(C,'canvas_back')
P=[]; t=np.linspace(0,2*pi,40)[:-1]; P.append(plate([(math.cos(a)*.150*(1+.10*math.cos(a-1)),math.sin(a)*.105*(1+.08*math.sin(2*a))) for a in t],.007,WD,.002)); o=P[0]; o.rotation_euler=(-pi/2,0,0)
for i,c in enumerate(((.03,.10,.26),(.45,.03,.025),(.75,.42,.05),(.05,.20,.08),(.85,.82,.74),(.30,.06,.20),(.70,.22,.04))): a=.35+i*.62; e=ell((math.cos(a)*.105,math.sin(a)*.068,.006),(.017+.004*(i%2),.014,.006),(0,0,i*40),10); e.data.materials.append(mat(f'paint{i}',c,.25)); shade(e); P.append(e)
join(P,'palette')
join([tube([(0,.09,0),(0,-.10,0)],.0042,WL,6,taper=[.55,1.15]),tube([(0,-.10,0),(0,-.128,0)],.0050,ST,6),tube([(0,-.128,0),(0,-.145,0),(0,-.165,0)],.0062,HA,6,taper=[.8,1.05,.15])],'brush')
# ---- photo-booth dressing up.  origin = midpoint between the eyes, on the skin
S_=[]
for s in(-1,1):
    a=np.linspace(0,2*pi,25)[:-1]; R=[(s*.033+.0265*math.cos(q)*(1+.06*s*math.cos(q)),-.004+.0225*math.sin(q)+.004*s*math.cos(q)*(math.sin(q)>0)) for q in a]; l=plate(R,.0025,GLS); l.location=(0,-.024,0); S_.append(l); S_.append(tube([(x,-.0245,z) for x,z in R],.0032,BK,6,True)); S_.append(tube([(s*.060,-.022,.004),(s*.074,-.005,.004),(s*.077,.055,.003),(s*.076,.088,-.010)],.0030,BK,6))
S_.append(tube([(-.008,-.0255,.003),(0,-.0285,.006),(.008,-.0255,.003)],.0030,BK,6)); join(S_,'sunglasses')
V=[];n=28; cone=lathe([(.066,0),(.064,.002),(.033,.090),(.004,.172),(0,.173)],BL,n); H_=[cone,lathe([(.0675,-.002),(.0675,.010),(.0655,.011)],GD,n)]
for i in range(26): z=.022+(i*.618%1)*.115; a=i*2.4; r=.0655*(1-z/.178); e=ell((math.cos(a)*r,math.sin(a)*r,z),(.0075,.0075,.0075),(0,0,0),8); e.data.materials.append([GD,PK,RD][i%3]); shade(e); H_.append(e)
for i in range(26): a=i*2.399; q=math.acos(1-2*(i+.5)/26); d=np.array([math.sin(q)*math.cos(a),math.sin(q)*math.sin(a),math.cos(q)]); H_.append(tube([(0,0,.173),tuple(np.array([0,0,.173])+d*.024)],.0028,GD,3,taper=[1.2,.2]))
join(H_,'party_hat')
B=[]                                                          # oversized bow tie, origin at the knot
for s in(-1,1):
    V=[];F=[]; nu,nv=9,7
    for i in range(nu):
        u=i/(nu-1); hh=.016+.044*u**.8; 
        for j in range(nv): v=j/(nv-1)*2-1; V.append((s*(.010+.108*u),-.010-.020*math.sin(pi*min(1,u*1.05))*(1-v*v)+.006*math.cos(v*9)*(1-u),v*hh))
    F=[(i*nv+j,i*nv+j+1,(i+1)*nv+j+1,(i+1)*nv+j)[::-s] for i in range(nu-1) for j in range(nv-1)]; me=bpy.data.meshes.new('b'); me.from_pydata(V,[],F); me.materials.append(RD); o=obj('b',me); k=o.modifiers.new('s','SOLIDIFY'); k.thickness=.010; k.offset=1; k=o.modifiers.new('u','SUBSURF'); k.levels=1; apply(o); shade(o); B.append(o)
    for i in range(7): u=.25+.11*i; j=((i*5)%7)/6*1.4-.7; e=ell((s*(.010+.108*u),-.0135-.020*math.sin(pi*min(1,u))*(1-j*j),j*(.016+.044*u**.8)),(.0075,.004,.0075),(0,0,0),8); e.data.materials.append(PK); B.append(e)
e=ell((0,-.018,0),(.017,.014,.021),(0,0,0),14); e.data.materials.append(RD); shade(e); B.append(e); join(B,'bow_tie')
M_=[]                                                          # curled moustache, origin just under the nose
for s in(-1,1):
    for q in range(9): o_=(q-4)*.0011; M_.append(tube([(s*.001,-.005,.003+o_),(s*.013,-.0085-abs(q-4)*-.0003,-.001+o_*1.5),(s*.027,-.004,-.007+o_*1.3),(s*.040,.004,-.003+o_*.8),(s*.048,.008,.007+o_*.4),(s*.045,.008,.014)],.0021,HA,3,taper=[1.1,1.35,1.25,.9,.55,.2]))
join(M_,'moustache')
G=[lathe([(.083,-.008),(.098,-.004),(.099,.022),(.090,.030),(.084,.028)],GR,36)]        # foam crown: a band and seven soft rays
for i in range(7):
    a=math.radians(-60+20*i); d=np.array([math.sin(a),0,math.cos(a)]); p=np.array([math.sin(a)*.088,-.030,.012+.012*math.cos(a)]); G.append(tube([tuple(p),tuple(p+d*.055),tuple(p+d*.115)],.0125,GR,6,taper=[1.1,.85,.22]))
for i in range(9): a=math.radians(-64+16*i); G.append(box((math.sin(a)*.0985,-math.cos(a)*.0985,.010),(.011,.004,.016),GR,.0015,(0,0,math.degrees(a)),1))
o=join(G,'foam_crown')
# ---- café table, bentwood chair, cups
tb=[lathe([(0,.715),(.335,.715),(.345,.722),(.345,.738),(.335,.745),(0,.745)],mat('marble',(.70,.67,.62),.18),48),lathe([(.347,.716),(.352,.718),(.352,.738),(.347,.740)],BR,48),lathe([(.028,.02),(.030,.10),(.022,.2),(.022,.66),(.045,.70),(.14,.714)],IR,20)]
for i in range(3): a=pi/2+i*2*pi/3; tb.append(tube([(0,0,.10),(math.cos(a)*.12,math.sin(a)*.12,.085),(math.cos(a)*.25,math.sin(a)*.25,.018),(math.cos(a)*.27,math.sin(a)*.27,.012)],.016,IR,6))
join(tb,'cafe_table')
P=[lathe([(0,.415),(.190,.415),(.200,.425),(.198,.440),(.180,.444),(0,.438)],WD,32)]+[tube([(sx*.13,sy*.13,.42),(sx*.165,sy*.175,0)],.0135,WD,6) for sx in(-1,1) for sy in(-1,)]
P.append(tube([(-.175,.205,0),(-.150,.155,.42),(-.165,.200,.66),(-.140,.235,.84),(-.07,.252,.915),(0,.256,.93),(.07,.252,.915),(.140,.235,.84),(.165,.200,.66),(.150,.155,.42),(.175,.205,0)],.0135,WD,6)); P.append(tube([(-.095,.165,.43),(-.10,.200,.62),(-.075,.232,.77),(0,.246,.815),(.075,.232,.77),(.10,.200,.62),(.095,.165,.43)],.010,WD,6)); a=np.linspace(0,2*pi,29)[:-1]; P.append(tube([(math.cos(q)*.145,math.sin(q)*.145,.20) for q in a],.009,WD,6,True)); join(P,'cafe_chair')
cup=[lathe([(0,.004),(.022,.004),(.024,0),(.027,.004),(.036,.022),(.043,.050),(.0455,.066),(.0430,.066),(.040,.050),(.033,.024),(0,.014)],CO,32),lathe([(.0405,.056),(0,.0565)],CF,28),tube([(.041,0,.056),(.060,0,.058),(.066,0,.042),(.056,0,.026),(.037,0,.022)],.0042,CO,6)]; join(cup,'cup')
join([lathe([(0,.002),(.040,.002),(.044,0),(.070,.009),(.074,.013),(.070,.0135),(.040,.007),(0,.007)],CO,36),tube([(-.02,-.05,.012),(.02,-.052,.013),(.055,-.045,.016)],.0024,ST,4)],'saucer')
# ---- yellow cab (invented design), nose -Y, true size
YL=mat('cab_yellow',(.85,.46,.02),.28); GLZ=mat('cab_glass',(.02,.028,.035),.05); RB=mat('tyre',(.012,.012,.012),.85); CH_=mat('chrome',(.7,.7,.72),.18,1.); LW=mat('headlamp',(1,.93,.75),.2,em=(1,.86,.6)); LR=mat('taillamp',(.5,.01,.01),.2,em=(1,.03,.02))
def body(prof,w0,w1,m,bev):                                     # side profile (y,z), width follows height
    n=len(prof); f=lambda z:w0+(w1-w0)*max(0,min(1,(z-.75)/.75)); V=[(s*f(z)/2,y,z) for s in(-1,1) for y,z in prof]; F=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]; me=bpy.data.meshes.new('b'); me.from_pydata(V,[],F); me.materials.append(m); o=obj('b',me); b=bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); b.free(); k=o.modifiers.new('b','BEVEL'); k.width=bev; k.segments=4; k.limit_method='ANGLE'; k.angle_limit=math.radians(18); apply(o); return sharp(o,50)
T=[body([(-2.38,.34),(-2.42,.55),(-2.34,.74),(-1.75,.88),(-1.05,.95),(1.55,.98),(2.28,.93),(2.40,.70),(2.38,.36)],1.82,1.82,YL,.075),body([(-1.02,.93),(-.32,1.44),(.10,1.50),(.95,1.48),(1.72,.97)],1.70,1.30,YL,.06)]
T+=[body([(-.93,.97),(-.30,1.40),(-.02,1.44),(-.02,.97)],1.725,1.335,GLZ,.01),body([(.06,.97),(.06,1.445),(.88,1.43),(1.50,.99)],1.725,1.335,GLZ,.01),body([(-1.045,.955),(-.335,1.447),(-.31,1.40),(-.95,.955)],1.50,1.14,GLZ,.004),body([(.93,1.45),(1.0,1.46),(1.735,.985),(1.62,.98)],1.50,1.14,GLZ,.004)]
for sy in(-1.48,1.42):
    for s in(-1,1): a=lathe([(.0,-.11),(.30,-.11),(.335,-.08),(.335,.08),(.30,.11),(0,.11)],RB,28,(s*.82,sy,.335),(0,90,0)); T+=[a,lathe([(0,s*.112),(.19,s*.116),(.205,s*.105)],CH_,20,(s*.82,sy,.335),(0,90,0))]
T+=[box((0,-2.43,.42),(1.74,.09,.13),CH_,.03),box((0,2.42,.42),(1.74,.09,.13),CH_,.03),box((0,-2.40,.62),(.92,.05,.13),BK,.015),box((0,.15,1.58),(.62,.20,.13),mat('cab_sign',(1,.85,.5),.4,em=(1,.72,.32)),.03)]
for s in(-1,1): T+=[box((s*.70,-2.385,.63),(.27,.07,.13),LW,.03),box((s*.74,2.375,.72),(.24,.06,.14),LR,.02),box((s*.96,-.78,1.0),(.10,.07,.10),YL,.03),box((s*.915,.0,.70),(.012,2.9,.09),BK,.002)]
for s in(-1,1):
    for i in range(18): T.append(box((s*.922,-1.36+i*.16,.70+(.022 if i%2 else -.022)),(.006,.08,.042),CO,0))
join(T,'taxi')
print({o.name:sum(len(p.vertices)-2 for p in o.data.polygons) for o in bpy.data.objects if o.type=='MESH'}); bpy.ops.wm.save_as_mainfile(filepath=OUT+'props2.blend'); bpy.ops.export_scene.gltf(filepath=OUT+'props2_raw.glb',export_format='GLB',export_yup=True,export_animations=False,export_apply=True)
# contact picture
s=bpy.context.scene; L=[o for o in bpy.data.objects if o.type=='MESH']; big=dict(sunglasses=5,party_hat=4,bow_tie=5,moustache=7,foam_crown=4,cup=6,saucer=5,palette=3,brush=4,taxi=.3)
for i,o in enumerate(L): k=big.get(o.name,1); o.scale=(k,)*3; o.location=((i%8-3.5)*1.3,-(i//8)*2.2,.3 if k>1 else 0); o.rotation_euler=(0,0,.5)
c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera=c; c.location=(0,-11,5); c.rotation_euler=(Vector((0,-.8,.5))-c.location).to_track_quat('-Z','Y').to_euler(); c.data.lens=38; w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.6,.65,.75,1); l=bpy.data.objects.new('l',bpy.data.lights.new('l','SUN')); l.data.energy=3; l.rotation_euler=(.7,.5,0); s.collection.objects.link(l); s.render.engine='CYCLES'; s.cycles.samples=32; s.cycles.use_denoising=True; s.render.resolution_x,s.render.resolution_y=1500,720; s.render.filepath=OUT+'props2.png'; bpy.ops.render.render(write_still=True)
