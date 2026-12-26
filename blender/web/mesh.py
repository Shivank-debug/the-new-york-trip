"""STEP 1  web meshes: bash run.sh web/mesh.py <shivank|krishna>
approved high-quality character -> light meshes with facial shapes, bone weights and baked textures (saved to web/out/<key>_mesh.blend)"""
import sys,os; V3=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','v3'); sys.path.insert(0,V3)
from fixlib import *; from cfg import CH; import pickle,copy
key=sys.argv[sys.argv.index('--')+1]; male=key=='shivank'; OUT=ROOT+'/web/out/'; face='R' if male else 'P'; c=CH[key]; c.update(c['faces'][face].get('over',{})); c['rig']=1
if male: c['beardtint']=.42
def wipe():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
# ---- facial shapes: rebuild the same person with each expression and keep the difference
LR=lambda n,v:{n%'left':v,n%'right':v}
SH=dict(
 blink={**LR('eye-%s-closure',1.0),**LR('eye-%s-slit',0)}, smile={'mouth-corner-puller':'+.45','mouth-retraction':'+.22','mouth-upward-retraction':'+.18',**LR('eye-%s-slit','+.18')},
 laugh={'mouth-corner-puller':'+.45','mouth-open':'+.55','mouth-upward-retraction':'+.30','mouth-retraction':'+.2',**LR('eye-%s-closure',.42),**LR('eyebrows-%s-up','+.25')},
 surprise={'mouth-open':'+.50','mouth-corner-puller':0,**LR('eyebrows-%s-up','+1.0'),**LR('eyebrows-%s-inner-up','+.4'),**LR('eye-%s-opened-up',.85),**LR('eye-%s-slit',0)},
 browUp={**LR('eyebrows-%s-up','+.9'),**LR('eyebrows-%s-inner-up','+.3')}, serious={**LR('eyebrows-%s-down',.75),'mouth-compression':.35,'mouth-corner-puller':0,**LR('eye-%s-slit','+.25')},
 browOne={'eyebrows-left-up':'+1.0','eyebrows-left-extern-up':.7,'eyebrows-right-down':.45}, aa={'mouth-open':'+.50'}, oh={'mouth-open':'+.28','mouth-pursing':.75,'mouth-protusion':.4}, ee={'mouth-parling':'+.55','mouth-retraction':'+.45'},
 pucker={'mouth-pursing':.9,'mouth-protusion':.75,'mouth-corner-puller':0})
base=dict(c['smile']); BASE=None; D={}; cache=OUT+key+'_shapes.pkl'
if not os.path.exists(cache):
    for nm,ch in {'base':{},**SH}.items():
        q=dict(base)
        for t,v in ch.items(): q[t]=base.get(t,0)+float(v) if isinstance(v,str) else v
        c['smile']={t:v for t,v in q.items() if v}; wipe(); b,p=human(c,face); X={'body':coords(b,False),**{a:coords(o,False) for a,o in p.items()}}
        if nm=='base': BASE=X
        else: D[nm]={a:(X[a]-BASE[a]).astype('f') for a in X}; print('shape',nm,'moves up to %.1f mm'%(max(np.abs(v).max() for v in D[nm].values())*1e3))
    pickle.dump(D,open(cache,'wb'))
D=pickle.load(open(cache,'rb')); c['smile']=base
# ---- joints and weights in the approved standing pose
wipe(); b,parts=human(c,face); k=marks(b,parts)
if male:
    import sculpt; sculpt.jaw(b,k,c.get('jaw',1.0)); k=marks(b,parts); g_=group(b,'genitals'); P=coords(b,False); gc=P[g_].mean(0); soften(b,np.linalg.norm(P-gc,axis=1)<.085,120)
    pose(b,c,arm=20,foot_x=.145)
else: pose(b,c,arm=22,foot_x=.085)
J,Eb,W,names=c['J'],c['E'],c['W'],c['names']; P1=coords(b,False); par=c['par']; RT=c['RT']
bpy.ops.wm.open_mainfile(filepath=f'{ROOT}/scenes/{key}_outfit_v3.blend'); O=bpy.data.objects; b=O['Human']; P=coords(b,False).astype(float); print('body matches approved within %.2f mm (99%%)'%(np.percentile(np.linalg.norm(P-P1,axis=1),99)*1e3))
Rv=np.einsum('ij,jkl->ikl',W,RT[0])                       # expression offsets follow the pose
for s in D: D[s]['body']=np.einsum('ikl,il->ik',Rv,D[s]['body'])
find=lambda s:[o for o in O if s in o.name.lower() or s in o.data.name.lower()][0]
eye,teeth,brow,lash=find('high-poly'),find('teeth'),find('eyebrow'),find('eyelash'); k=marks(b,dict(eyes=eye)); gaze(eye,1.3 if male else 2.2); T_=coords(teeth,False); T_[:,2]+=c.get('teeth_up',0); put(teeth,T_)
from mathutils.kdtree import KDTree
def tree(X): t=KDTree(len(X)); [t.insert(tuple(p),i) for i,p in enumerate(X)]; t.balance(); return t
KB=tree(P)
def wts(X,E=None,kd=KB,src=W,n=8,it=8):
    w=np.zeros((len(X),src.shape[1]))
    for i,x in enumerate(X):
        for _,j,d in kd.find_n(tuple(x),n): w[i]+=src[j]/(d+.008)**2
    w/=w.sum(1,keepdims=True)
    if E is not None:
        for _ in range(it):
            s=w.copy(); m=np.ones(len(X)); np.add.at(s,E[:,0],w[E[:,1]]); np.add.at(s,E[:,1],w[E[:,0]]); np.add.at(m,E[:,0],1); np.add.at(m,E[:,1],1); w=s/m[:,None]
    return w
def setw(o,w):
    o.vertex_groups.clear(); w=w.copy(); th=np.sort(w,1)[:,-4][:,None]; w[w<th]=0; w[w<.01]=0; w/=w.sum(1,keepdims=True)
    for j,n in enumerate(names):
        ix=np.where(w[:,j]>0)[0]
        if len(ix): g=o.vertex_groups.new(name=n); [g.add([int(i)],float(w[i,j]),'REPLACE') for i in ix]
def only(n): w=np.zeros((1,len(names))); w[0,names.index(n)]=1; return w
def tri(o): return sum(len(p.vertices)-2 for p in o.data.polygons)
def dup(o,name,keep=None,mods=False):
    n=o.copy(); n.data=o.data.copy(); n.name=name; bpy.context.collection.objects.link(n)
    n.modifiers.clear()
    if keep is not None:
        bm=bmesh.new(); bm.from_mesh(n.data); lay=bm.verts.layers.int.new('src'); 
        for v in bm.verts: v[lay]=v.index
        bmesh.ops.delete(bm,geom=[v for v in bm.verts if not keep[v.index]],context='VERTS'); bm.to_mesh(n.data); bm.free()
    return n
def src(o): a=np.empty(len(o.data.vertices),'i'); o.data.attributes['src'].data.foreach_get('value',a); return a
def deci(o,target):
    r=target/max(tri(o),1)
    if r<1: m=o.modifiers.new('d','DECIMATE'); m.ratio=r; m.use_collapse_triangulate=True; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier='d')
    return o
def shapes(o,fn):
    o.shape_key_add(name='Basis')
    X=coords(o,False)
    for s in D:
        d=fn(s)
        if np.abs(d).max()<2e-4: continue
        q=o.shape_key_add(name=s); q.data.foreach_set('co',(X+d).astype('f').ravel())
# ---- skin: head and neck keep every facial vertex; hands are reduced
nk=J['neck_01'][2]; armw=W[:,[i for i,n in enumerate(names) if n.startswith(('hand','index','middle','ring','pinky','thumb'))]].sum(1)
cols=np.stack([P[:,0],P[:,1],P[:,2]],1); low=nk-.030 if male else nk-.045
head=dup(b,'head',(P[:,2]>low)&(np.abs(P[:,0])<.13)); s_=src(head); setw(head,W[s_]); shapes(head,lambda s:D[s]['body'][s_])
cuffz=J['hand_l'][2]+.045; hnd=dup(b,'hands',(np.abs(P[:,0])>abs(J['hand_l'][0])-.09)&(P[:,2]<cuffz)&(armw+W[:,names.index('lowerarm_l')]+W[:,names.index('lowerarm_r')]>.6)); deci(hnd,2500); setw(hnd,wts(coords(hnd,False),n=3)); skins=[head,hnd]
if not male:
    kz=bpy.context.scene['kz']; lg=dup(b,'legs',(P[:,2]<kz+.085+.13)&(P[:,2]>kz-.12)&(armw<.1)&(np.abs(P[:,0])<.21)); lg.data.materials.clear(); lg.data.materials.append(bpy.data.materials['tights']); X=coords(lg,False); Nn=np.array([v.normal[:] for v in lg.data.vertices]); put(lg,X-Nn*(.010*ss(X[:,2],kz+.0,kz+.10))[:,None]); deci(lg,700); setw(lg,wts(coords(lg,False)))
# ---- eyes, teeth
eyes_mat(eye); e_=dup(eye,'eyes'); bm=bmesh.new(); bm.from_mesh(e_.data); bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index==1],context='FACES'); bm.to_mesh(e_.data); bm.free(); setw(e_,np.repeat(only('head'),len(e_.data.vertices),0)); X=coords(e_,False).astype(float)
e_.shape_key_add(name='Basis')
for nm,az,el in (('lookL',26,0),('lookR',-26,0),('lookD',0,-20),('lookU',0,18)):                            # side-eye etc. (character's own left = +x)
    Y=X.copy()
    for sg in (1,-1):
        q=X[:,0]*sg>0; cc=(X[q].min(0)+X[q].max(0))/2; Y[q]=(X[q]-cc)@np.array(Matrix.Rotation(math.radians(az),3,'Z')@Matrix.Rotation(math.radians(-el),3,'X')).T+cc
    e_.shape_key_add(name=nm).data.foreach_set('co',Y.astype('f').ravel())
TX=coords(teeth,False).astype(float); mid=(TX[:,2].min()+TX[:,2].max())/2; te=dup(teeth,'teeth'); setmat(te,simple('teeth',(.74,.65,.52),.22)); KT=tree(TX); bm=bmesh.new(); bm.from_mesh(te.data); yb=TX[:,1].min(); bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.normal.y>.25 or f.calc_center_median().y>yb+.034],context='FACES'); bm.to_mesh(te.data); bm.free(); print('teeth before',tri(te)); deci(te,1900); setw(te,np.repeat(only('head'),len(te.data.vertices),0)); 
def comps(o):
    n=len(o.data.vertices); p_=np.arange(n); E=edges(o)
    while True:
        q=p_.copy(); m=np.minimum(p_[E[:,0]],p_[E[:,1]]); np.minimum.at(q,E[:,0],m); np.minimum.at(q,E[:,1],m); q=q[q]
        if (q==p_).all(): return p_
        p_=q
def upper(o):                                                    # which teeth belong to the upper jaw (each tooth is its own piece)
    X=coords(o,False); r=comps(o); zc=np.array([X[r==i][:,2].mean() for i in np.unique(r)]); return X,dict(zip(np.unique(r),zc>mid)),r
X0,u0,r0=upper(teeth); a0=np.array([u0[i] for i in r0]); X1,u1,r1=upper(te); a1=np.array([u1[i] for i in r1]); Ku,Kl=tree(X0[a0]),tree(X0[~a0]); iu,il=np.where(a0)[0],np.where(~a0)[0]; ix=[iu[Ku.find(p)[1]] if a else il[Kl.find(p)[1]] for p,a in zip(X1,a1)]; print('teeth upper/lower',a1.sum(),(~a1).sum()); shapes(te,lambda s:D[s]['teeth'][ix])
# ---- brows and lashes: one tapered strip per real hair
def strips(o,dk,name,mat_,wide,minlen=0,every=1):
    X=coords(o,False).astype(float); n=len(X); p=np.arange(n); E=edges(o)
    while True:
        q=p.copy(); m=np.minimum(p[E[:,0]],p[E[:,1]]); np.minimum.at(q,E[:,0],m); np.minimum.at(q,E[:,1],m); q=q[q]
        if (q==p).all(): break
        p=q
    V=[];F=[];S={s:[] for s in D}
    for h_i,r in enumerate(np.unique(p)):
        i=np.where(p==r)[0]; Y=X[i]-X[i].mean(0); ax=np.linalg.svd(Y,full_matrices=False)[2][0]; t=Y@ax
        if h_i%every: continue
        rk=np.argsort(t); a,mm,z=[i[g] for g in np.array_split(rk,3)]; pts=[X[g].mean(0) for g in(a,mm,z)]; pts[0]=pts[0]+(pts[0]-pts[1])*.3; pts[2]=pts[2]+(pts[2]-pts[1])*.3; thick=lambda g:np.linalg.norm(X[g]-X[g].mean(0)-((X[g]-X[g].mean(0))@ax)[:,None]*ax,axis=1).mean()
        if thick(a)<thick(z): a,z=z,a; pts=pts[::-1]
        w=norm(np.cross(ax,[0,-1.,.15]))*wide; k0=len(V); V+=[pts[0]-w,pts[0]+w,pts[1]-w*.8,pts[1]+w*.8,pts[2]]; F+=[(k0,k0+1,k0+3,k0+2),(k0+2,k0+3,k0+4)]
        for s in D: d=D[s][dk]; S[s]+=[d[a].mean(0)]*2+[d[mm].mean(0)]*2+[d[z].mean(0)]
    q=newmesh(name,V,F,mat_); setw(q,np.repeat(only('head'),len(V),0)); S={s:np.array(v) for s,v in S.items()}; shapes(q,lambda s:S[s]); return q
bm_=simple('browm',(.012,.008,.006),.6); br=strips(brow,'brow','brows',bm_,.00036 if male else .00046,every=2); la=strips(lash,'lash','lashes',simple('lashm',(.006,.005,.005),.6),.00036,every=2)
# ---- clothes: light copies that receive the detail of the draped originals
LOW=dict(coat=4300,collar=420,trousers=3600,top=1500,neckroll=500,belt=160,boot_l=900,boot_r=900) if male else dict(top=4400,neckband=360,skirt=4200,waistband=260,boot_l=1300,boot_r=1300)
small=[o for o in O if o.name.split('.')[0].split('_')[0] in ('sole','heel','fore','buckle','ziptape','zipteeth')]; lows=[]; ev=bpy.context.evaluated_depsgraph_get(); high={}
def solid(o,name,lvl=1):                                       # finished original as plain mesh
    for m in o.modifiers:
        if m.type=='SUBSURF': m.render_levels=m.levels=lvl
        if m.type=='COLLISION': m.show_viewport=False
    bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); n=bpy.data.objects.new(name,me); n.matrix_world=o.matrix_world; bpy.context.collection.objects.link(n); return n
for n,t in LOW.items():
    o=O[n]; h=solid(o,'H_'+n); lo=dup(o,'L_'+n); 
    if n in('collar','neckroll','belt','neckband','waistband'): bpy.data.objects.remove(lo); lo=solid(o,'L_'+n,0)
    deci(lo,t)
    if n in('coat','skirt','trousers','boot_l','boot_r') or (n=='top' and not male):
        m=lo.modifiers.new('r','SOLIDIFY'); m.thickness=.004; m.offset=-1; m.use_rim_only=True; bpy.context.view_layer.objects.active=lo; bpy.ops.object.select_all(action='DESELECT'); lo.select_set(True); bpy.ops.object.modifier_apply(modifier='r')
    lows.append(lo); high[lo.name]=h
teethz=[o for o in small if o.name.startswith('zipteeth')]
for o in small:
    if o in teethz:                                            # zip: every tooth stays, as a flat strip in the texture budget
        lo=dup(o,'L_'+o.name); bm=bmesh.new(); bm.from_mesh(lo.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[v for v in bm.verts if (v.index//8)%2],context='VERTS'); bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.normal.y>-.3],context='FACES_ONLY'); bm.to_mesh(lo.data); bm.free(); 
    else: lo=dup(o,'L_'+o.name); lo.data.transform(o.matrix_world); lo.matrix_world.identity(); 
    if o.name.startswith('ziptape'): deci(lo,120)
    if o.name.startswith(('sole','heel','fore')): deci(lo,170 if o.name.startswith('sole') else 70)
    lows.append(lo); high[lo.name]=solid(o,'H_'+o.name,1)
# weights
def side(n): return 'l' if n.split('.')[0].endswith('_l') else 'r'
body_w={}; hip=J['thigh_l'][2]
for lo in lows:
    n=lo.name[2:]; X=(np.array([lo.matrix_world@v.co for v in lo.data.vertices])); E=edges(lo)
    if n in('coat','trousers','top'): w=wts(X,E,it=26 if n=='coat' else 12); body_w[n]=(tree(X),w)
    elif n in('collar',) or n.startswith('zip'): kd,sw=body_w['coat']; w=wts(X,None,kd,sw,4)
    elif n=='belt': kd,sw=body_w['trousers']; w=wts(X,None,kd,sw,4)
    elif n.startswith('buckle'): w=np.repeat(only('pelvis'),len(X),0)
    elif n in('neckband','neckroll'): w=wts(X,E,it=3)
    elif n in('skirt','waistband'):
        dn=ss(hip+.055-X[:,2],0,.115)*.97 if n=='skirt' else np.zeros(len(X)); l=ss(X[:,0],-.075,.075); w=np.zeros((len(X),len(names))); up=ss(X[:,2],hip+.05,hip+.13)*.5; w[:,names.index('thigh_l')]=dn*l; w[:,names.index('thigh_r')]=dn*(1-l); w[:,names.index('spine_01')]=up*(1-dn); w[:,names.index('pelvis')]=(1-dn)*(1-up)
    else:
        sd=side(n); ank=J['foot_'+sd]; bl=J['ball_'+sd]; w=np.zeros((len(X),len(names))); f=1-ss(X[:,2],ank[2]-.005,ank[2]+.055); f=np.where(X[:,1]<ank[1]-.06,1,f); bb=(1-ss(X[:,1],bl[1]-.012,bl[1]+.022))*f; kn=ss(X[:,2],J['calf_'+sd][2]-.02,J['calf_'+sd][2]+.06)
        w[:,names.index('foot_'+sd)]=f-bb; w[:,names.index('ball_'+sd)]=bb; w[:,names.index('calf_'+sd)]=(1-f)*(1-kn); w[:,names.index('thigh_'+sd)]=(1-f)*kn
    setw(lo,w)
# ---- textures
s=bpy.context.scene; s.render.engine='CYCLES'; pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='OPTIX'; pr.get_devices(); [setattr(d,'use',d.type=='OPTIX') for d in pr.devices]; s.cycles.device='GPU'; s.cycles.use_denoising=False
def sel(*obs,act=None):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in obs]; bpy.context.view_layer.objects.active=act or obs[-1]
def uvpack(obs,smart,margin=.004):
    for o in obs:
        if smart:
            for u in list(o.data.uv_layers): o.data.uv_layers.remove(u)
        nw=o.data.uv_layers.new(name='web',do_init=True); o.data.uv_layers.active=nw
        if smart: nw.active_render=True
    sel(*obs); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    if smart: bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=margin,area_weight=.3)
    bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale() if smart else None; bpy.ops.uv.pack_islands(margin=margin,rotate=True); bpy.ops.object.mode_set(mode='OBJECT')
def image(n,sz,col): i=bpy.data.images.new(n,sz,sz,alpha=False,is_data=not col); i.generated_color=(.5,.5,1,1) if n.endswith('_n') else (.05,.05,.05,1); return i
def target(o,img):
    for m in {x for x in o.data.materials if x}:
        nt=m.node_tree; t=nt.nodes.get('BAKE') or nt.nodes.new('ShaderNodeTexImage'); t.name='BAKE'; t.image=img; nt.nodes.active=t; [setattr(x,'select',x==t) for x in nt.nodes]
def bake(lo,hi,img,typ,samples,ext=.004,passes=None):
    s.cycles.samples=samples; s.render.bake.margin=10; kw=dict(type=typ,use_clear=False,margin=10)
    if passes: kw['pass_filter']=passes
    if hi: sel(hi,lo,act=lo); kw.update(use_selected_to_active=True,cage_extrusion=ext,max_ray_distance=ext*3)
    else: sel(lo)
    target(lo,img); bpy.ops.object.bake(**kw)
def clean(i):                                                    # flat normal wherever the bake produced a broken pixel
    n=i.size[0]; v=np.empty(n*n*4,'f'); i.pixels.foreach_get(v); v=v.reshape(n,n,4); bad=v[...,2]<.55
    for _ in range(3): bad=bad|np.roll(bad,1,0)|np.roll(bad,-1,0)|np.roll(bad,1,1)|np.roll(bad,-1,1)
    v[bad]=(.5,.5,1,1); i.pixels.foreach_set(v.ravel()); print('cleaned',i.name,'%.2f%%'%(bad.mean()*100))
def save(i,ext='png'):
    if i.name.endswith('_n'): clean(i)
    i.filepath_raw=f'{OUT}{key}_{i.name}.png'; i.file_format='PNG'; i.save(); print('TEX',i.name)
for o in O: o.hide_render=not o.name.startswith('H_')
# clothes atlas
blank={}
for lo in lows:                                                # own plain material: only a place to receive the bake
    lo.data.materials.clear(); lo.data.materials.append(blank.setdefault('m',simple('clothes',(1,1,1),.8)))
    [setattr(p,'material_index',0) for p in lo.data.polygons]; [setattr(p,'use_smooth',True) for p in lo.data.polygons]
uvpack(lows,True); C_,N_,Rf,A_=image('clothes_c',2048,True),image('clothes_n',2048,False),image('clothes_r',2048,False),image('clothes_ao',1024,False)
for lo in lows:
    h=high[lo.name]; lo.hide_render=False
    for o in O:
        if o.name.startswith('H_'): o.hide_render=o is not h
    e=.012 if lo.name in('L_coat','L_trousers','L_skirt','L_top') else .006
    bake(lo,h,C_,'DIFFUSE',8,e,{'COLOR'}); bake(lo,h,N_,'NORMAL',8,e); bake(lo,h,Rf,'ROUGHNESS',4,e); lo.hide_render=True
for lo in lows: lo.hide_render=False
for o in O:
    if o.name.startswith('H_'): o.hide_render=True
for lo in lows: bake(lo,None,A_,'AO',32)
[save(i) for i in(C_,N_,Rf,A_)]
# skin atlas from the approved skin material
m=head.data.materials[0]; hnd.data.materials.clear(); hnd.data.materials.append(m); [setattr(p,'material_index',0) for o in skins for p in o.data.polygons]
for n in m.node_tree.nodes:                                     # scalp under the hair is hair-dark
    if n.type=='MIX' and n.data_type=='RGBA' and abs(n.inputs[7].default_value[0]-.26**2.2)<1e-3: n.inputs[7].default_value=(.012,.009,.008,1)
for n in m.node_tree.nodes:                                     # fuller colour under the goatee cards
    if n.type=='MATH' and n.operation=='MULTIPLY' and abs(n.inputs[1].default_value-c.get('beardtint',.42))<1e-4 and male: n.inputs[1].default_value=.86
for o in skins: o.data.uv_layers[0].active_render=True
for o in lows: o.hide_render=True
uvpack(skins,False); SC,SN=image('skin_c',2048,True),image('skin_n',1024,False)
sel(*skins); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.object.mode_set(mode='OBJECT')
for o in skins: o.hide_render=False
for o in skins: bake(o,None,SC,'DIFFUSE',8,passes={'COLOR'}); bake(o,None,SN,'NORMAL',8)
[save(i) for i in(SC,SN)]
for o in skins: o.data.uv_layers.remove(o.data.uv_layers[0]); 
keep=skins+[e_,te,br,la]+lows+([] if male else [lg])
for o in list(O):
    if o not in keep: O.remove(o)
for o in keep: o.hide_render=False; o.hide_viewport=False
print('TRIS',{o.name:tri(o) for o in keep},'total',sum(tri(o) for o in keep))
pickle.dump(dict(J={n:np.array(v) for n,v in J.items()},E={n:np.array(v) for n,v in Eb.items()},par=par,k=k,names=names),open(OUT+key+'_joints.pkl','wb'))
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}{key}_mesh.blend'); print('SAVED')
