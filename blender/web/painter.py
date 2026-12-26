"""The painter: an original elderly character (web mesh, hair, textures):  bash run.sh web/painter.py   then  bash run.sh web/rig.py painter all"""
import sys,os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..','v3'))
from fixlib import *; import pickle,re; key='painter'; male=True; OUT=ROOT+'/web/out/'; SRC=open(HERE+'/mesh.py').read(); rng=np.random.default_rng(4)
c=dict(lip=(.55,.36,.31,1),height=1.735,gender=1.,age=.965,muscle=.42,weight=.60,proportions=.42,cup=.5,race=dict(caucasian=1.,asian=0,african=0),skin='old_caucasian_male',body={'torso/torso-vshape-decr':.2},smile={'mouth-corner-puller':.25,'eyebrows-left-inner-up':.15,'eyebrows-right-inner-up':.15},lash='mindfront_eyelashes_01',rig=1,
  faces={'P':dict(name='painter',brow='mindfront_eyebrows_05',t={'head/head-rectangular':.3,'nose/nose-hump-incr':.5,'nose/nose-scale-vert-incr':.45,'nose/nose-volume-incr':.3,'nose/nose-point-down':.35,'cheek/*cheek-bones-incr':.6,'cheek/*cheek-inner-decr':.5,'ears/*ear-scale-incr':.35,'eyes/*eye-bag-incr':.6,'chin/chin-prominent-incr':.2})})
TGT=os.path.join(TG,''); c['faces']['P']['t']={q:v for q,v in c['faces']['P']['t'].items() if os.path.exists(os.path.join(TG,q.replace('*','l-')+'.target.gz')) or print('no target',q)}
exec(SRC[SRC.index('LR=lambda'):SRC.index('base=dict(')])                       # the same expression recipes as the friends
def wipe():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
cache=OUT+'painter_shapes.pkl'; base=dict(c['smile']); D={}
if not os.path.exists(cache):
    for nm,ch in {'base':{},**SH}.items():
        q=dict(base)
        for t,v in ch.items(): q[t]=base.get(t,0)+float(v) if isinstance(v,str) else v
        c['smile']={t:v for t,v in q.items() if v}; wipe(); b,p=human(c,'P'); X={'body':coords(b,False),**{a:coords(o,False) for a,o in p.items()}}
        if nm=='base': BASE=X
        else: D[nm]={a:(X[a]-BASE[a]).astype('f') for a in X}
    pickle.dump(D,open(cache,'wb'))
D=pickle.load(open(cache,'rb')); c['smile']=base; wipe(); c['extra']=dict(suit='clothes/male_casualsuit03/male_casualsuit03',shoes='clothes/shoes04/shoes04'); b,parts=human(c,'P'); k=marks(b,parts); suit,shoes=parts['suit'],parts['shoes']; O=bpy.data.objects
P0=coords(b,False).astype(float); pose(b,c,arm=20,foot_x=.13); J,Eb,W,names,par,RT=c['J'],c['E'],c['W'],c['names'],c['par'],c['RT']; P=coords(b,False).astype(float)
Rv=np.einsum('ij,jkl->ikl',W,RT[0]); 
for s in D: D[s]['body']=np.einsum('ikl,il->ik',Rv,D[s]['body'])
exec(SRC[SRC.index('from mathutils.kdtree'):SRC.index('KB=tree(P)')]); KB=tree(P); K0=tree(P0); exec(SRC[SRC.index('def wts('):SRC.index('# ---- skin: head')])
def follow(o):                                                  # clothes were fitted to the arms-out body: carry them into the standing pose
    X=coords(o,False).astype(float); w=wts(X,edges(o),K0,W,8,6); Y=np.einsum('ij,jkl,il->ik',w,RT[0],X)+w@RT[1]; put(o,Y); return w
ws=follow(suit); wh=follow(shoes); [o.modifiers.clear() for o in(suit,shoes,b)]; lows=[]
eye,teeth,brow,lash=parts['eyes'],parts['teeth'],parts['brow'],parts['lash']; gaze(eye,1.3)
# ---- skin
Hn=J['neck_01'][2]; armw=W[:,[i for i,n in enumerate(names) if n.startswith(('hand','index','middle','ring','pinky','thumb'))]].sum(1)
head=dup(b,'head',(P[:,2]>Hn-.115)&(np.abs(P[:,0])<.125)); s_=src(head); setw(head,W[s_]); shapes(head,lambda s:D[s]['body'][s_])
hnd=dup(b,'hands',(np.abs(P[:,0])>abs(J['hand_l'][0])-.10)&(P[:,2]<J['hand_l'][2]+.06)&(armw+W[:,names.index('lowerarm_l')]+W[:,names.index('lowerarm_r')]>.6)); deci(hnd,2300); setw(hnd,wts(coords(hnd,False),n=3)); skins=[head,hnd]
k=marks(b,dict(eyes=eye)); SG=SRC[SRC.index('# ---- eyes, teeth'):SRC.index('# ---- clothes:')]; i0=SG.index('def comps(o)'); i1=SG.index('# ---- brows and lashes'); exec(SG[:i0]); ix=[KT.find(p)[1] for p in coords(te,False)]; shapes(te,lambda s:D[s]['teeth'][ix]); exec(SG[i1:])
# ---- clothes
def lo(o,name,w,uvbox,smooth=True):                             # uvbox: place inside the shared texture
    o.name='L_'+name; u=o.data.uv_layers[0]; a=np.empty(len(u.data)*2,'f'); u.data.foreach_get('uv',a); a=a.reshape(-1,2); x0,y0,x1,y1=uvbox; a=np.clip(a,0,1)*[x1-x0,y1-y0]+[x0,y0]; [o.data.uv_layers.remove(q) for q in list(o.data.uv_layers)]; o.data.uv_layers.new(name='web').data.foreach_set('uv',a.astype('f').ravel()); setw(o,w); [setattr(p,'use_smooth',smooth) for p in o.data.polygons]; lows.append(o); return o
ARM=[i for i,n in enumerate(names) if n.startswith(('upperarm','lowerarm','hand'))]; sx=coords(suit,False).astype(float); SB=BVHTree.FromPolygons([tuple(p) for p in sx],[tuple(f.vertices) for f in suit.data.polygons if max(ws[v][ARM].sum() for v in f.vertices)<.3]); KS=tree(sx)
hip=J['thigh_l'][2]; top_=J['neck_01'][2]-.19; bot=J['calf_l'][2]+.03
def front(x,z):
    h=SB.ray_cast(Vector((x,-1.2,z)),Vector((0,1,0))); return h[0].y if h[0] else None
nz,nx=34,19; G=np.zeros((nz,nx,3))
for i,z in enumerate(np.linspace(top_,bot,nz)):
    hw=.105 if z>hip+.36 else .105+.085*float(ss(np.array(hip+.36-z),0,.20)); xs=np.linspace(-hw,hw,nx); ys=[front(x,z) for x in xs]; m=min([y for y in ys if y is not None] or [-.1]); G[i]=np.c_[xs,[m+.03 if y is None else y for y in ys],np.full(nx,z)]
Y=G[...,1]; 
for _ in range(14): Q=np.pad(Y,1,mode='edge'); Y=np.minimum(Y,(Q[1:-1,2:]+Q[1:-1,:-2]+Q[2:,1:-1]+Q[:-2,1:-1])/4)          # cloth bridges the hollows
kk=np.argmin(np.abs(G[:,0,2]-hip)); Y[kk:]=np.minimum(Y[kk:],Y[kk-2]+.015); fl=np.clip((hip-G[...,2])/.4,0,1); Y=Y-.012-.012*fl*(1+np.sin(G[...,0]*46+1)*.8); G[...,1]=Y
i_=np.arange(nz*nx).reshape(nz,nx); F=np.stack([i_[:-1,:-1],i_[1:,:-1],i_[1:,1:],i_[:-1,1:]],-1).reshape(-1,4); ap=newmesh('apron',G.reshape(-1,3),[tuple(int(q) for q in f) for f in F]); u=ap.data.uv_layers.new(name='u'); UVg=np.stack(np.meshgrid(np.linspace(0,1,nx),np.linspace(1,0,nz)),-1).reshape(-1,2); u.data.foreach_set('uv',UVg[[l.vertex_index for l in ap.data.loops]].astype('f').ravel())
def bodyw(X): # above the hips follow the shirt, below them hang from both thighs
    w=np.zeros((len(X),W.shape[1]))
    for i,x in enumerate(X):
        for _,j,d in KS.find_n(tuple(x),10): w[i]+=ws[j]/(d+.02)**2
    w/=w.sum(1,keepdims=True); dn=ss(hip+.05-X[:,2],0,.25)*.9; l=ss(X[:,0],-.10,.10); h=np.zeros_like(w); h[:,names.index('thigh_l')]=dn*l; h[:,names.index('thigh_r')]=dn*(1-l); h[:,names.index('pelvis')]=1-dn; q=ss(hip+.10-X[:,2],0,.10)[:,None]; return w*(1-q)+h*q
lo(ap,'apron',bodyw(G.reshape(-1,3)),(.502,.502,.998,.998)); mm=ap.modifiers.new('r','SOLIDIFY'); mm.thickness=.004; mm.offset=1; bpy.ops.object.select_all(action='DESELECT'); ap.select_set(True); bpy.context.view_layer.objects.active=ap; bpy.ops.object.modifier_apply(modifier='r')
def ribbon(name,path,wd,up,box_,w=None,cyc=False):               # flat strap along a path
    X=np.array(path,float); T=np.gradient(X,axis=0); n=len(X); U_=np.array(up,float) if np.ndim(up)==2 else np.repeat([up],n,0); V=np.concatenate([X+U_*wd/2,X-U_*wd/2]); F=[(i,i+1,n+i+1,n+i) for i in range(n-1)]+([(n-1,0,n,2*n-1)] if cyc else []); o=newmesh(name,V,[tuple(int(q) for q in f) for f in F]); u=o.data.uv_layers.new(name='u'); uv=np.concatenate([np.c_[np.linspace(0,1,n),np.ones(n)],np.c_[np.linspace(0,1,n),np.zeros(n)]]); u.data.foreach_set('uv',uv[[l.vertex_index for l in o.data.loops]].astype('f').ravel()); lo(o,name,bodyw(V) if w is None else w,box_); m=o.modifiers.new('r','SOLIDIFY'); m.thickness=.004; m.offset=0; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier='r'); return o
def ring(z,off,n=48,ph=(0,360),only_=None):                      # points round the clothed body at height z
    cy=float(np.median(sx[np.abs(sx[:,2]-z)<.03][:,1])); R=[]
    for a in np.radians(np.linspace(*ph,n)):
        d=Vector((math.sin(a),-math.cos(a),0)); h=SB.ray_cast(Vector((0,cy,z)),d); r=(h[0]-Vector((0,cy,z))).length if h[0] else .12; R.append(min(r,.21))
    R=np.array(R); R=np.minimum(R,.19)
    for _ in range(4): R=np.maximum(R,(np.roll(R,1)+np.roll(R,-1))/2) if abs(ph[1]-ph[0])==360 else R
    a=np.radians(np.linspace(*ph,n)); return np.c_[np.sin(a)*(R+off),cy-np.cos(a)*(R+off),np.full(n,z)]
CLOTH=(.752,.002,.998,.24); ribbon('waist',ring(hip+.155,.007),.022,(0,0,1),CLOTH)
yt=G[0]; 
for sg in(-1,1):                                                # neck straps
    p0=yt[-2 if sg>0 else 1]; pts=[]
    for t in np.linspace(0,1,16):
        x=p0[0]*(1-t)+sg*.066*t; z=p0[2]+(J['neck_01'][2]+.006-p0[2])*t; y=front(x,z); pts.append((x,(y if y is not None else p0[1])-.006,z))
    pts=np.array(pts); 
    for _ in range(4): pts[1:-1,1]=np.minimum(pts[1:-1,1],(pts[:-2,1]+pts[2:,1])/2)
    ribbon('strap',pts,.018,(1,0,0),CLOTH)
# neckerchief: a soft roll and a knot with two tails
nb=np.einsum('ij,j->i',P,[0,0,1.]); nk=P[(np.abs(P[:,2]-(Hn+.022))<.012)&(np.abs(P[:,0])<.10)]; cyn=nk[:,1].mean(); a=np.linspace(0,2*pi_ if 'pi_' in globals() else 2*math.pi,49)[:-1]; rx,ry=np.abs(nk[:,0]).max(),np.ptp(nk[:,1])/2; V=[];F=[];UVk=[]
for i,t in enumerate(a):
    tilt=-.030*math.cos(t); C=np.array([math.sin(t)*(rx+.010),cyn-math.cos(t)*(ry+.012),Hn+.002+tilt])
    for j,q in enumerate(np.linspace(0,2*math.pi,11)[:-1]): r=.0125*(1+.22*math.sin(5*t+q*2)); d=np.array([math.sin(t),-math.cos(t),0]); V.append(C+d*math.cos(q)*r*.7+np.array([0,0,1])*math.sin(q)*r*1.25)
F=[(i*10+j,((i+1)%48)*10+j,((i+1)%48)*10+(j+1)%10,i*10+(j+1)%10) for i in range(48) for j in range(10)]
kn=np.array([0,cyn-ry-.022,Hn-.022])
for sg in(-1,1):
    k0=len(V); 
    for i,t in enumerate(np.linspace(0,1,7)): w_=.007+.013*t; q=kn+[sg*.034*t,-.004-.010*math.sin(3*t),-.066*t]; V+=[q+[-w_*(.9),.002,0],q+[0,-.007,0],q+[w_*.9,.002,0]]
    F+=[(k0+3*i+j,k0+3*i+j+1,k0+3*i+j+4,k0+3*i+j+3) for i in range(6) for j in range(2)]
o=newmesh('kerchief',np.array(V),F); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.create_uvsphere(bm,u_segments=12,v_segments=8,radius=.0125,matrix=Matrix.Translation(kn)); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); X=coords(o,False); u=o.data.uv_layers.new(name='u'); vi=[l.vertex_index for l in o.data.loops]; u.data.foreach_set('uv',np.c_[(X[vi,0]*3+.5)%1,(X[vi,2]*4)%1].astype('f').ravel()); w=np.zeros((len(X),len(names))); w[:,names.index('neck_01')]=.55; w[:,names.index('spine_03')]=.45; lo(o,'kerchief',w,(.752,.252,.998,.498))
# beret, worn at an angle
HC=P[P[:,2]>k['eyez']]; hx=np.abs(HC[(np.abs(HC[:,2]-(k['eyez']+.065))<.008)][:,0]); zb=k['eyez']+.060; band=P[np.abs(P[:,2]-zb)<.009]; band=band[np.abs(band[:,0])<.10]; cx,cy=0,(band[:,1].min()+band[:,1].max())/2; ax,ay=np.abs(band[:,0]).max()+.006,np.ptp(band[:,1])/2+.007; H_=k['top']-zb; prof=[(.98,-.012,0),(1.03,-.004,0),(1.02,.010,0),(1.16,.030,.2),(1.34,.050,.6),(1.38,.066,1),(1.28,.084,1),(1.0,.100,1),(.62,.110,1),(.25,.114,1),(.03,.115,1)]; n=48; V=[];F=[]
for r,h,sl in prof:
    for t in np.linspace(0,2*math.pi,n,endpoint=False): wob=1+.018*sl*math.sin(5*t+1)+.012*sl*math.sin(9*t); V.append((cx+math.sin(t)*ax*r*wob+.020*sl,cy-math.cos(t)*ay*r*wob*.97+.012*sl,zb+h*(H_+.020)/.115+(-.024*sl*(math.sin(t)*r*.5)*1.0)-.010*sl))
F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(prof)-1) for j in range(n)]; F.append(tuple((len(prof)-1)*n+j for j in range(n))); o=newmesh('beret',np.array(V),F); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.create_cone(bm,segments=8,radius1=.004,radius2=.003,depth=.012,matrix=Matrix.Translation(Vector(V[-1])+Vector((0,0,.005)))); bm.to_mesh(o.data); bm.free(); X=coords(o,False); u=o.data.uv_layers.new(name='u'); vi=[l.vertex_index for l in o.data.loops]; u.data.foreach_set('uv',np.c_[np.clip(X[vi,0]*3+.5,0,1),np.clip((X[vi,1]-cy)*3+.5,0,1)].astype('f').ravel()); lo(o,'beret',np.repeat(only('head'),len(X),0),(.502,.002,.748,.24)); BR=(cx,cy,zb,ax,ay)
deci(suit,3900); ws=wts(coords(suit,False),None,KS,ws,4); lo(suit,'suit',ws,(.002,.002,.498,.998)); 
deci(shoes,1500); wf=np.zeros((len(shoes.data.vertices),len(names))); X=coords(shoes,False)
for sd,sg in(('l',1),('r',-1)):
    q=X[:,0]*sg>0; an=J['foot_'+sd]; bl=J['ball_'+sd]; bb=1-ss(X[:,1],bl[1]-.012,bl[1]+.022); wf[q,names.index('ball_'+sd)]=bb[q]; wf[q,names.index('foot_'+sd)]=1-bb[q]
lo(shoes,'shoes',wf,(.502,.252,.748,.498))
# ---- white hair and beard, card by card
Nn=np.array([v.normal[:] for v in b.data.vertices]); lip=group(b,'lips'); ear=group(b,'ears'); D_=k['eyez']-k['lip'][2]; x=np.abs(P[:,0]); eyf=k['ear'][:,1].min(); eyb=k['ear'][:,1].max(); zl=(P[:,2]-k['lip'][2])/D_; cyh=(eyf+eyb)/2
yl=P[:,1]-k['lip'][1]; line=-.10+.50*ss(yl,.02,.075)+.22*ss(yl,.07,.10); B_=(zl<line)&(zl>-1.25)&(P[:,1]<eyf+.004)&~lip&~ear&(P[:,2]>Hn+.02); mou=(zl>.13)&(zl<.40)&(x<k['lipw']*1.25)&(yl<.022)&~lip; sideh=(P[:,1]>eyf-.022)&(P[:,2]<zb+.018)&(P[:,2]>k['ear'][:,2].min()-.030)&~ear&(P[:,1]>cyh-.052)&(x>.03)|((P[:,1]>cyh+.03)&(P[:,2]<zb+.018)&(P[:,2]>k['ear'][:,2].min()-.045)&~ear); print('roots',B_.sum(),mou.sum(),sideh.sum())
def cards(mask,n,ln,wd,dirf,lift,name,curl_=.0,seg=4,morph=False):
    pts,nn=scatter(b,mask.astype(float),n,rng); V=[];F=[];UV=[];N=[];ix=[]
    for p,q in zip(pts,nn):
        d=norm(np.array(dirf(p,q),float)+rng.normal(0,.16,3)); L=ln*rng.uniform(.65,1.25); s=norm(np.cross(d,q)); s=norm(s+q*rng.normal(0,.35)); k0=len(V); col=int(rng.integers(0,4)); vi=KB.find(tuple(p))[1]; ph=rng.uniform(0,6.3)
        for i in range(seg+1):
            t=i/seg; c_=p-q*.002+d*L*t+q*(lift*math.sin(min(1,t*1.3)*math.pi*.6))+s*curl_*math.sin(t*5+ph)*t; w_=wd*(1-.45*t**2)
            for sg in(-1,1): V.append(c_+s*sg*w_); UV.append(((col+.5+sg*.47)/4,1-t*.97)); N.append(norm(q*.8+s*sg*.4)); ix.append(vi)
        F+=[(k0+2*i,k0+2*i+1,k0+2*i+3,k0+2*i+2) for i in range(seg)]
    return np.array(V),F,UV,N,ix
HS=open(HERE+'/hair.py').read(); exec(HS[HS.index('def build('):HS.index("hair=build(")])
v=cards(sideh,430,.050,.0085,lambda p,q:(np.sign(p[0])*.55,.75 if p[1]>cyh-.02 else .35,-.45),.012,'hair',.006); hair=build('hair',v[0],v[1],v[2],v[3]); hair.vertex_groups.new(name='head').add(list(range(len(v[0]))),1,'REPLACE')
def fdir(p,q): return (np.sign(p[0])*.10+q[0]*.25,-.32,-1.)
a1=cards(B_,1000,.055,.0080,fdir,.013,'b',.005,3); a2=cards(mou,150,.036,.0050,lambda p,q:(np.sign(p[0]+1e-4)*1.0,-.25,-.42+.25*(abs(p[0])/k['lipw'])),.007,'m',.002); off=len(a1[0]); V=np.concatenate([a1[0],a2[0]]); F=a1[1]+[tuple(i+off for i in f) for f in a2[1]]; ix=a1[4]+a2[4]; bd=build('beard',V,F,a1[2]+a2[2],a1[3]+a2[3]); bd.vertex_groups.new(name='head').add(list(range(len(V))),1,'REPLACE'); bd.shape_key_add(name='Basis'); X=coords(bd,False)
for s in D:
    d=D[s]['body'][ix]
    if np.abs(d).max()>2e-4: bd.shape_key_add(name=s).data.foreach_set('co',(X+d).astype('f').ravel())
bpy.data.libraries.write(OUT+'painter_hair.blend',{hair,bd},fake_user=True)
keep=skins+[e_,te,br,la]+lows
for o in list(O):
    if o not in keep: O.remove(o)
for o in keep: [o.modifiers.remove(m) for m in list(o.modifiers)]; o.hide_render=o.hide_viewport=False; o.parent=None
print('TRIS',{o.name:tri(o) for o in keep},sum(tri(o) for o in keep)); pickle.dump(dict(J={n:np.array(v) for n,v in J.items()},E={n:np.array(v) for n,v in Eb.items()},par=par,k=k,names=names),open(OUT+'painter_joints.pkl','wb')); bpy.ops.wm.save_as_mainfile(filepath=OUT+'painter_mesh.blend'); print('SAVED')
