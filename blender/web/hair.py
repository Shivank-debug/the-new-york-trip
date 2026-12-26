"""STEP 2b  hair cards that follow the approved strands: bash run.sh web/hair.py <key>"""
import sys,os; V3=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','v3'); sys.path.insert(0,V3)
from fixlib import *; import styles,hairlib,pickle
key=sys.argv[sys.argv.index('--')+1]; male=key=='shivank'; OUT=ROOT+'/web/out/'; meta=pickle.load(open(OUT+key+'_joints.pkl','rb')); k=meta['k']; J=meta['J']; rng=np.random.default_rng(7); DS=pickle.load(open(OUT+key+'_shapes.pkl','rb'))
bpy.ops.wm.open_mainfile(filepath=f'{ROOT}/scenes/{key}_outfit_v3.blend'); O=bpy.data.objects; b=O['Human']; m_=hairmat('h',1,0)
get=lambda o,n:(lambda a:(o.data.attributes['position'].data.foreach_get('vector',a),a.reshape(n,-1,3).astype(float))[1])(np.empty(len(o.data.attributes['position'].data)*3,'f'))
cards=[]                                                       # centreline (n,3), width profile, column, roll
sc=Scalp(b); C,U=hairlib.frame(k)
if male:
    be=french(b,k,rng,m_); B=get(be,len(be.data.curves)); h=styles.ref(b,k,rng,n=60000); S=get(h,len(h.data.curves)); root=S[:,0]; n=620; pick=[int(rng.integers(len(S)))]; d=np.linalg.norm(root-root[pick[0]],axis=1)
    ln=np.linalg.norm(np.diff(S,axis=1),axis=2).sum(1); wt=np.where(ln>.05,1.05,1.2)                        # more cards where the hair is short
    for _ in range(n-1): j=int((d*wt).argmax()); pick.append(j); d=np.minimum(d,np.linalg.norm(root-root[j],axis=1))
    near=[np.argsort(np.linalg.norm(root-root[j],axis=1)+1.2*np.linalg.norm(S[:,-1]-S[j,-1],axis=1))[:9] for j in pick]
    for j,q in zip(pick,near): cards.append((S[q].mean(0),.0086 if ln[j]>.05 else .0056,int(rng.choice([0,0,1,1,2,3]) if ln[j]>.05 else rng.choice([1,2,2,3])),rng.normal(0,.16),6 if ln[j]>.05 else 3))
else:
    h=hairlib.krishna(b,k,rng); S=get(h,len(h.data.curves)); S=S.reshape(-1,52,S.shape[1],3).mean(1); root=S[:,0]; n=325; pick=[0]; d=np.linalg.norm(root-root[0],axis=1); wt=1+.9*ss(root[:,2],C[2]+.045,C[2]+.09)*ss(-root[:,1],-C[1]-.03,-C[1]+.05)
    for _ in range(n-1): j=int((d*wt).argmax()); pick.append(j); d=np.minimum(d,np.linalg.norm(root-root[j],axis=1))
    for j in pick: cards.append((S[j],.0185*rng.uniform(.85,1.15),int(rng.integers(4)),rng.normal(0,.42),9))
if not male:                                                   # loose curls laid across the parting
    r_=root[(root[:,2]>C[2]+.055)&(root[:,1]<C[1]+.03)&(np.abs(root[:,0]+.016)<.035)]
    for i in range(46):
        a=r_[rng.integers(len(r_))]+rng.normal(0,.004,3)*[1,1,0]; o=norm(a-np.array([0,C[1]+.01,C[2]])); sd=(1 if a[0]>-.016 else -1)*(1 if i%4 else -1); d=norm(np.array([sd,rng.uniform(-.5,.8),0])); t=np.linspace(0,1,12)[:,None]; L=rng.uniform(.055,.085); cards.append((a+o*(.006+.022*np.sin(np.pi*np.minimum(t*.8+.05,1)))+d*L*t-o*.030*t**2,.0125,int(rng.integers(4)),rng.normal(0,.4),4))
V=[];F=[];UV=[];N=[];HW=[]
for P,w,col,roll,seg in cards:
    dd=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; t=np.linspace(0,1,seg+1); X=np.stack([np.interp(t*dd[-1],dd,P[:,i]) for i in range(3)],1); T=norm(np.gradient(X,axis=0)); k0=len(V); ph=rng.uniform(0,6.28)
    if male: X[0]-=0
    for i in range(seg+1):
        l,nn,_,_d=sc.t.find_nearest(Vector(X[i]),.4); o=norm(X[i]-np.array([0,C[1]+.01,min(X[i][2],C[2]+.01)])); nn=norm(np.array(nn)*.6+o*.6) if X[i][2]>k['lip'][2]-.06 else o; s=norm(np.cross(T[i],nn)); up=norm(np.cross(s,T[i])); a=roll+(0 if male else .5*np.sin(t[i]*7+ph)); s=s*math.cos(a)+up*math.sin(a)
        wd=w*((.75+.45*np.sin(np.pi*min(1,t[i]*1.3+.15)))*(1-.45*t[i]**3) if male else (.55+.45*min(1,t[i]*5)))
        c_=X[i]+(up*.0022*np.sin(t[i]*23+ph) if not male else 0)
        if not male: c_=np.array([c_[0],c_[1],min(c_[2],k['top']+.012+.012*math.tanh(max(0,c_[2]-k['top']-.012)/.012))])
        for sg in (-1,1): V.append(c_+s*sg*wd); UV.append(((col+.5+sg*.485)/4,1-t[i]*.995)); N.append(norm(o*.55+up*.45+s*sg*.45)); HW.append(c_[2])
    F+=[(k0+2*i,k0+2*i+1,k0+2*i+3,k0+2*i+2) for i in range(seg)]
def build(name,V,F,UV,N):
    o=newmesh(name,V,F); u=o.data.uv_layers.new(name='web'); li=np.array([l.vertex_index for l in o.data.loops]); u.data.foreach_set('uv',np.array(UV)[li].astype('f').ravel()); [setattr(p,'use_smooth',True) for p in o.data.polygons]; o.data.normals_split_custom_set_from_vertices([tuple(x) for x in N])
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; p=[x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'][0]; ti=nt.nodes.new('ShaderNodeTexImage'); ti.image=bpy.data.images.load(OUT+key+'_hair.png'); nt.links.new(ti.outputs[0],p.inputs['Base Color']); nt.links.new(ti.outputs[1],p.inputs['Alpha']); p.inputs['Roughness'].default_value=.55 if male else .7; p.inputs['Specular IOR Level'].default_value=.16; m.use_backface_culling=False; o.data.materials.append(m); return o
hair=build('hair',V,F,UV,N); z=np.array(HW); lo=ss(-z,-(J['neck_01'][2]+.05),-(J['neck_01'][2]-.05))*.75; g=hair.vertex_groups.new(name='head'); g2=hair.vertex_groups.new(name='spine_03'); 
for i,x in enumerate(lo): g.add([i],float(1-x),'REPLACE'); (g2.add([i],float(x),'REPLACE') if x>0 else None)
keep=[hair]
if True:                                                       # dark inner layer so no gaps show between the curls
    P=coords(b,False); q,phi,t_=hairlib.hairline(P,k,([0,18,34,48,60,70,78,86,100,112,126,150,180],[.60,.61,.65,.62,.50,.30,.12,.16,.20,.12,-.2,-.5,-.55])); on=(q>0)&(P[:,2]>k['lip'][2]-.06); ear=group(b,'ears'); on&=~ear
    if male:
        from mathutils.kdtree import KDTree
        kr=KDTree(len(root)); [kr.insert(tuple(map(float,x)),i) for i,x in enumerate(root)]; kr.balance(); dr=np.array([kr.find(tuple(x))[2] for x in P]); on=(dr<.0085)&~ear&(P[:,2]>k['lip'][2])
    nr=np.array([v.normal[:] for v in b.data.vertices]); d_=ss(q,0,.22)*(.013-.008*ss(P[:,2],C[2]+.05,C[2]+.10))+.001
    d_=d_ if not male else np.full(len(P),.0016)
    fs=[tuple(f.vertices) for f in b.data.polygons if all(on[v] for v in f.vertices)]; us=sorted({v for f in fs for v in f}); mp={v:i for i,v in enumerate(us)}; V0=[P[v]+nr[v]*d_[v] for v in us]; UV0=[(.125+.10*np.sin(P[v][0]*60),.5+.4*np.sin(P[v][2]*25+P[v][1]*9)) for v in us]
    cap=build('cap',V0,[tuple(mp[v] for v in f) for f in fs],UV0,[nr[v] for v in us]); m=bpy.data.materials.new('hairbase'); m.use_nodes=True; pp=[x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'][0]; pp.inputs['Base Color'].default_value=(.010,.006,.005,1); pp.inputs['Roughness'].default_value=1; pp.inputs['Specular IOR Level'].default_value=.05; setmat(cap,m); cap.vertex_groups.new(name='head').add(list(range(len(us))),1,'REPLACE'); md=cap.modifiers.new('d','DECIMATE'); md.ratio=min(1,850/max(1,sum(len(f)-2 for f in fs))); bpy.context.view_layer.objects.active=cap; cap.select_set(True); bpy.ops.object.modifier_apply(modifier='d'); keep.append(cap)
if male:                                                       # goatee tufts, moving with the mouth
    P=coords(b,False); from mathutils.kdtree import KDTree; kd=KDTree(len(P)); [kd.insert(tuple(p),i) for i,p in enumerate(P)]; kd.balance(); nr=np.array([v.normal[:] for v in b.data.vertices]); V=[];F=[];UV=[];N=[];ix=[]
    for j in rng.choice(len(B),700,replace=False):
        p0,p1=B[j][0],B[j][-1]; i=kd.find(p0)[1]; nn=nr[i]; t=norm(p1-p0); s=norm(np.cross(t,nn)); w=.0024; e=p0+(p1-p0)*1.7; k0=len(V); col=int(rng.integers(0,4)); V+=[p0-s*w,p0+s*w,e-s*w*.7,e+s*w*.7]; UV+=[((col+.05)/4,.62),((col+.95)/4,.62),((col+.2)/4,.02),((col+.8)/4,.02)]; N+=[norm(nn+t*.2)]*4; ix+=[i]*4; F.append((k0,k0+1,k0+3,k0+2))
    bd=build('beard',V,F,UV,N); bd.vertex_groups.new(name='head').add(list(range(len(V))),1,'REPLACE'); bd.shape_key_add(name='Basis'); X=coords(bd,False)
    for s in DS:
        d=DS[s]['body'][ix]
        if np.abs(d).max()>2e-4: bd.shape_key_add(name=s).data.foreach_set('co',(X+d).astype('f').ravel())
    keep.append(bd)
for o in list(O):
    if o not in keep: O.remove(o)
print('HAIR tris',{o.name:sum(len(p.vertices)-2 for p in o.data.polygons) for o in keep}); bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}{key}_hair.blend'); print('SAVED')
