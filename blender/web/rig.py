"""STEP 3  skeleton, animation, export: bash run.sh web/rig.py <key> [clip,clip | all]"""
import sys,os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.path.join(HERE,'..','v3'),HERE]
from fixlib import *; import pickle,json,clips
a=sys.argv[sys.argv.index('--')+1:]; key=a[0]; male=key=='shivank'; OUT=ROOT+'/web/out/'; M=pickle.load(open(OUT+key+'_joints.pkl','rb')); J,E_,par,k=M['J'],M['E'],M['par'],M['k']; Ht=k['top']; FPS=20
bpy.ops.wm.open_mainfile(filepath=f'{OUT}{key}_mesh.blend')
with bpy.data.libraries.load(f'{OUT}{key}_hair.blend') as (f,t): t.objects=[n for n in f.objects if n.startswith(('hair','beard','cap'))]
for o in t.objects: bpy.context.collection.objects.link(o); o.name=o.data.name=o.name.split('.')[0]
O=bpy.data.objects; J['Root']=np.zeros(3); E_['Root']=np.array([0,0,.1]); order=sorted(par,key=lambda n:(lambda d:d(d,n))(lambda s,n:0 if par[n] is None else 1+s(s,par[n])))
# ---- skeleton
ar=bpy.data.armatures.new(key); rig=O.new(key,ar); bpy.context.collection.objects.link(rig); bpy.context.view_layer.objects.active=rig; bpy.ops.object.mode_set(mode='EDIT')
for n in order:
    q=ar.edit_bones.new(n); q.head=J[n]; q.tail=E_[n] if np.linalg.norm(E_[n]-J[n])>.004 else J[n]+[0,0,.02]; q.parent=ar.edit_bones.get(par[n]) if par[n] else None; q.use_deform=n!='Root'
bpy.ops.object.mode_set(mode='OBJECT'); RM={n:np.array(ar.bones[n].matrix_local) for n in order}
X3=lambda d:np.array(Matrix.Rotation(math.radians(d),3,'X')); Y3=lambda d:np.array(Matrix.Rotation(math.radians(d),3,'Y')); Z3=lambda d:np.array(Matrix.Rotation(math.radians(d),3,'Z')); AX=lambda ax,d:np.array(Matrix.Rotation(math.radians(d),3,Vector(ax)))
rot=lambda e:Z3(e[1])@Y3(e[2])@X3(e[0])                         # (forward, turn left, lean left)
def frame(d,n): d=norm(np.array(d,float)); n=np.array(n,float); n=norm(n-d*(n@d)); return np.stack([d,n,np.cross(d,n)],1)
def bend(sd,a,b_,c_): return norm(np.cross(J[b_+sd]-J[a+sd],J[c_+sd]-J[b_+sd]))
def aim(R0d,R0n,d,n): return frame(d,n)@frame(R0d,R0n).T
def ik(s,t,l1,l2,pole):
    v=t-s; L=np.linalg.norm(v); L2=min(L,(l1+l2)*.9985); v=v/max(L,1e-6); L2=max(L2,abs(l1-l2)*1.05+.02); x=(l1*l1-l2*l2+L2*L2)/(2*L2); h=math.sqrt(max(l1*l1-x*x,1e-8)); p=np.array(pole,float); p=norm(p-v*(p@v)); return s+v*x+p*h,s+v*L2,L-(l1+l2)*.9985
AH=J['foot_l'][2]; 
def foot_path(u,T,v,st,lift,sd):
    """ankle position + pitch for one leg; while planted the sole moves back at exactly walking speed"""
    a0=J['foot_'+sd]; bl=np.array([a0[0],J['ball_'+sd][1],0]); he=np.array([a0[0],a0[1]+.045,0]); A=v*T*st/2; sh=-(bl[1]*.5+he[1]*.5)
    def planted(u):
        y=-A+v*T*u+sh*.0; hs=22 if v<2 else 8; to=40 if v<2 else 48; q=u/st
        th=-hs*(1-ss(np.array(q),0,.20)) if q<.3 else to*float(ss(np.array(q),.55,1.0))**1.3 if q>.55 else 0.; c=he if th<0 else bl; p=c+X3(th)@(a0-c); return p+[0,y,0],float(th)
    if u<st: return planted(u)
    s=(u-st)/(1-st); p0,t0=planted(st-1e-6); p1,t1=planted(0.); e=s*s*(3-2*s)*.55+s*.45; p=p0*(1-e)+p1*e; p[2]+=lift*math.sin(pi_*s)**1.2; return p,t0*(1-ss(np.array(s),0,.55))+t1*float(ss(np.array(s),.45,1))
pi_=math.pi; worst=[0.]
LAND=dict(neck=J['neck_01'],eyes=np.array([0,k['eyey'],k['eyez']]))
def solve(sp):
    R,p={},{}; R['Root'],p['Root']=np.eye(3),np.zeros(3); g=lambda n,d:sp.get(n,d); sit=g('sit',0.); hipl=J['thigh_l']; tl=np.linalg.norm(J['calf_l']-hipl); cl=np.linalg.norm(J['foot_l']-J['calf_l'])
    off=np.array(g('pelvis',(0,0,0)),float)+sit*np.array([0,.03,.535-hipl[2]]); R['pelvis']=rot(np.array(g('pelr',(0,0,0)),float)+[-6*sit,0,0]); feet={}
    for sd,f in (('l','lf'),('r','rf')):
        if 'gait' in sp:
            u,T,v,st,lift,w=sp['gait']; q,th=foot_path((u+(0 if sd=='l' else .5))%1,T,v,st,lift,sd); q=q.copy(); q[0]=w*(1 if sd=='l' else -1); feet[sd]=(q,th)
        else:
            d=g(f,(0,0,0,0)); th=d[3]; bl=np.array([J['foot_'+sd][0],J['ball_'+sd][1],0]); q=bl+X3(th)@(J['foot_'+sd]-bl) if th>0 else J['foot_'+sd]; feet[sd]=(q+np.array(d[:3])*Ht/1.7+sit*np.array([-.02*(1 if sd=='l' else -1)*0,-tl*.93-(J['foot_'+sd][1]-J['thigh_'+sd][1]),0]),th)
    for _ in range(12):                                         # hips drop just enough for both feet to reach the ground
        p['pelvis']=J['pelvis']+off; ex=max(np.linalg.norm(feet[s][0]-(p['pelvis']+R['pelvis']@(J['thigh_'+s]-J['pelvis'])))-(tl+cl)*.9975 for s in 'lr')
        if ex<=0: break
        off[2]-=ex*1.05
    def child(n,Rn): R[n]=Rn; q=par[n]; p[n]=p[q]+R[q]@(J[n]-J[q])
    s_=np.array(g('spine',(0,0,0)),float); 
    for n in('spine_01','spine_02','spine_03'): child(n,R[par[n]]@rot(s_/3))
    h=np.array(g('head',(0,0,0)),float); child('neck_01',R['spine_03']@rot(h*.4)); child('head',R['neck_01']@rot(h*.6)); chest=R['spine_03']; cv=g('clav',0)
    for sd,sg in (('l',1),('r',-1)):
        child('clavicle_'+sd,chest@Y3(-sg*cv)); up,lo,ha=('upperarm_'+sd,'lowerarm_'+sd,'hand_'+sd); d1,d2=J[lo]-J[up],J[ha]-J[lo]; n0=bend(sd,'upperarm_','lowerarm_','hand_'); l1,l2=np.linalg.norm(d1),np.linalg.norm(d2); S0=p[par[up]]+R[par[up]]@(J[up]-J[par[up]])
        f0=norm(E_[ha]-J[ha]); pn=np.cross(norm(J['index_01_'+sd]-J['pinky_01_'+sd]),f0)*(1 if sd=='l' else -1); pn=norm(pn-f0*(pn@f0)); pn=pn if pn[0]*sg<0 else -pn
        def fk(q): Ru=chest@X3(-q['sw'])@Y3(-sg*q['ab']); return Ru,Ru@AX(n0,q['el']),None
        def hand(q):
            Fr=dict(chest=chest,pelvis=R['pelvis'],head=R['head'],world=np.eye(3))[q['frame']]; ob=dict(chest='spine_03',pelvis='spine_03',head='head',world='Root')[q['frame']]; t=p[ob]+R[ob]@(LAND[q['at']]-J[ob])+Fr@(np.array(q['ik'])*Ht)
            Rh=aim(f0,pn,Fr@np.array(q['fing'],float),Fr@np.array(q['palm'],float)) if q['fing'] is not None else None
            if Rh is not None: t=t-Rh@(E_[ha]-J[ha])*.55                                 # targets describe the palm, not the wrist
            el,w,_=ik(S0,t,l1,l2,Fr@np.array(q['pole'],float)); n=np.cross(el-S0,w-el); return aim(d1,n0,el-S0,n),aim(d2,n0,w-el,n),Rh
        q=g(sd+'a',dict(sw=0,ab=0,el=0)); w_=g(sd+'aw',1.); Ru,Rl,Rh=(hand if 'ik' in q else fk)(q); Rh=Rl if Rh is None else Rh
        if w_<1 or 'blend' in sp:
            base=sp['blend'][0] if 'blend' in sp else clips.rest(0,key); w_=sp['blend'][1] if 'blend' in sp else w_; bu,bl_,_=fk(base[sd+'a']); sl=lambda A,B,w:np.array(Matrix(A.tolist()).to_quaternion().slerp(Matrix(B.tolist()).to_quaternion(),w).to_matrix()); Ru,Rl,Rh=sl(bu,Ru,w_),sl(bl_,Rl,w_),sl(bl_,Rh,w_)
        tw=Rl.T@Rh; ax=norm(d2); qd=Matrix(tw.tolist()).to_quaternion(); ang=2*math.atan2(np.array(qd.axis)@ax*math.sin(qd.angle/2),math.cos(qd.angle/2)); ang=(ang+pi_)%(2*pi_)-pi_; Rl=Rl@AX(ax,math.degrees(ang)*.55)
        child(up,Ru); child(lo,Rl); child(ha,Rh); fc=g('f'+sd,.1); fc=fc if isinstance(fc,dict) else {q:fc for q in('index','middle','ring','pinky','thumb')}
        for fn in('index','middle','ring','pinky','thumb'):
            for i in '123':
                n=f'{fn}_0{i}_{sd}'; fd=norm(E_[n]-J[n]); c=fc[fn]; axf=norm(np.cross(fd,pn)); deg=(62*c if fn!='thumb' else 30*c)*(1 if c>0 else .75)*{'1':.9,'2':1.1,'3':.8}[i]; child(n,R[par[n]]@AX(axf,deg))
        th,ca,fo,ba='thigh_'+sd,'calf_'+sd,'foot_'+sd,'ball_'+sd; q,pit=feet[sd]; S1=p['pelvis']+R['pelvis']@(J[th]-J['pelvis']); kp=R['pelvis']@np.array([sg*(.10+.10*sit),-1,.0+.35*sit]); kn,an,exs=ik(S1,q,tl,np.linalg.norm(J[fo]-J[ca]),kp); worst[0]=max(worst[0],np.linalg.norm(an-q)); n=np.cross(kn-S1,kp); n=norm(np.cross(an-S1,kp)); r0=np.cross(J[fo]-J[th],np.array([0,-1.,0]))
        child(th,aim(J[ca]-J[th],r0,kn-S1,n)); child(ca,aim(J[fo]-J[ca],r0,an-kn,n)); fy=Z3(sg*0); child(fo,fy@X3(pit)); child(ba,X3(0) if pit>0 else X3(pit))
    return R,p
IL={n:np.linalg.inv((np.linalg.inv(RM[par[n]]) if par[n] else np.eye(4))@RM[n]) for n in order}
def basis(R,p):
    P={}; out={}
    for n in order: 
        m=np.eye(4); m[:3,:3]=R[n]@RM[n][:3,:3]; m[:3,3]=p[n]; P[n]=m; b_=IL[n]@(np.linalg.inv(P[par[n]]) if par[n] else np.eye(4))@m; out[n]=b_
    return out
ALL=clips.PAINTER if key=='painter' else clips.CLIPS; want=ALL if len(a)<2 or a[1]=='all' else {n:ALL[n] for n in a[1].split(',')}; rig.animation_data_create(); info={}; tr=rig.animation_data.nla_tracks; [setattr(b_,'rotation_mode','QUATERNION') for b_ in rig.pose.bones]
for nm,(fn,T,loop) in want.items():
    if T is None: T=fn(0,key)['gait'][1]
    N=max(2,round(T*FPS)); act=bpy.data.actions.new(nm); slot=act.slots.new(id_type='OBJECT',name=key); st=act.layers.new('l').strips.new(type='KEYFRAME'); cb=st.channelbag(slot,ensure=True); Q={n:[] for n in order}; Lc=[]; feetp=[]; worst[0]=0
    for i in range(N+1):
        R,p=solve(fn(T*i/N if not(loop and i==N) else 0.,key)); B=basis(R,p); Lc.append(B['pelvis'][:3,3])
        for n in order:
            q=Matrix(B[n][:3,:3].tolist()).to_quaternion(); q=np.array(q); q=-q if Q[n] and q@Q[n][-1]<0 else q; Q[n].append(q)
        feetp.append([p['ball_l']+R['ball_l']@(np.array([J['ball_l'][0],J['ball_l'][1],0])-J['ball_l'])])
    def curve(path,ix,v):
        f=cb.fcurves.new(path,index=ix); f.keyframe_points.add(len(v)); f.keyframe_points.foreach_set('co',np.stack([np.arange(len(v))*T*FPS/N,v],1).astype('f').ravel()); [setattr(kp,'interpolation','LINEAR') for kp in f.keyframe_points]; f.update()
    for n in order:
        if n=='Root': continue
        v=np.array(Q[n]); [curve(f'pose.bones["{n}"].rotation_quaternion',i,v[:,i]) for i in range(4)]
    v=np.array(Lc); [curve('pose.bones["pelvis"].location',i,v[:,i]) for i in range(3)]
    act.use_fake_user=True; t_=tr.new(); t_.name=nm; s_=t_.strips.new(nm,0,act); s_.name=nm; t_.mute=False; info[nm]=dict(dur=round(T,3),loop=bool(loop)); fp=np.array(feetp)[:,0]; msg=''
    if nm in clips.SP:
        v_=clips.SP[nm]; g=fp[:,2]<.004; dy=np.diff(fp[:,1])/(T/N); ok=g[:-1]&g[1:]; info[nm]['speed']=v_; msg='planted foot speed %.3f..%.3f m/s, want %.3f'%(dy[ok].min(),dy[ok].max(),v_)
    print('CLIP',nm,'%.2fs'%T,'foot miss %.1f mm'%(worst[0]*1e3),'lowest toe %.1f mm'%(fp[:,2].min()*1e3),msg)
# ---- materials for the web
def pbr(name,c,n=None,r=None,ro=.6,ao=None,ns=1.):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; p=[x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'][0]; im=lambda f,d:(lambda t:(setattr(t,'image',bpy.data.images.load(f)),setattr(t.image.colorspace_settings,'name','Non-Color') if d else 0,t)[2])(nt.nodes.new('ShaderNodeTexImage'))
    if isinstance(c,str): nt.links.new(im(OUT+c,0).outputs[0],p.inputs['Base Color'])
    else: p.inputs['Base Color'].default_value=(*c,1)
    if n: q=nt.nodes.new('ShaderNodeNormalMap'); q.inputs[0].default_value=ns; nt.links.new(im(OUT+n,1).outputs[0],q.inputs[1]); nt.links.new(q.outputs[0],p.inputs['Normal'])
    if r: sp=nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(im(OUT+r,1).outputs[0],sp.inputs[0]); nt.links.new(sp.outputs[1],p.inputs['Roughness']); nt.links.new(sp.outputs[2],p.inputs['Metallic'])
    else: p.inputs['Roughness'].default_value=ro
    return m
def im_np(f): i=bpy.data.images.load(OUT+f); w,h=i.size; v=np.empty(w*h*4,'f'); i.pixels.foreach_get(v); return v.reshape(h,w,4),w,h
c,w,h=im_np(key+'_clothes_c.png'); aoI,aw,ah=im_np(key+'_clothes_ao.png'); r,_,_=im_np(key+'_clothes_r.png'); ao=np.repeat(np.repeat(aoI[...,0],w//aw,1),h//ah,0); c[...,:3]*=(.45+.55*np.clip(ao*1.15,0,1))[...,None]
def wr(v,n,col): i=bpy.data.images.new(n,v.shape[1],v.shape[0],is_data=not col); i.pixels.foreach_set(v.astype('f').ravel()); i.filepath_raw=OUT+n+'.png'; i.file_format='PNG'; i.save()
metal=(r[...,1]<.3)&(c[...,:3].mean(-1)>.25); wr(c,key+'_clothes_final',True); wr(np.dstack([ao,np.clip(r[...,1],.05,1),metal*1.,np.ones_like(ao)]),key+'_clothes_orm',False)
i=bpy.data.images.load(UD+'/eyes/materials/brown_eye.png'); i.scale(512,512); v=np.empty(512*512*4,'f'); i.pixels.foreach_get(v); v=v.reshape(512,512,4); v[...,:3]=np.clip(v[...,:3]*np.array([1.16,1.12,1.04])*.92,0,1); wr(v,key+'_eye',True)
if male:                                                       # the knit is never seen under the back and sides of the jacket: leave it out so it cannot poke through
    import bmesh
    t_=O['L_top']; bm=bmesh.new(); bm.from_mesh(t_.data); xs=[f.calc_center_median() for f in bm.faces]; ymid=sum(c.y for c in xs)/len(xs); hid=[f for f,c in zip(list(bm.faces),xs) if (c.y>ymid-.02 or abs(c.x)>.098) and (c.z<J['neck_01'][2]-.075 or abs(c.x)>.135)]; print('knit faces hidden',len(hid),'of',len(bm.faces)); bmesh.ops.delete(bm,geom=hid,context='FACES'); bm.to_mesh(t_.data); bm.free()
lows=[o for o in O if o.name.startswith('L_')]; bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in lows]; bpy.context.view_layer.objects.active=lows[0]; bpy.ops.object.join(); cl=lows[0]; cl.name=cl.data.name='clothes'
setmat(cl,pbr('clothes',key+'_clothes_final.png',key+'_clothes_n.png',key+'_clothes_orm.png')); sk=pbr('skin',key+'_skin_c.png',key+'_skin_n.png',ro=.56,ns=.8); setmat(O['head'],sk); setmat(O['hands'],sk); setmat(O['eyes'],pbr('eye',key+'_eye.png',ro=.12)); setmat(O['teeth'],pbr('teeth',(.62,.55,.45),ro=.25)); setmat(O['brows'],pbr('browhair',(.50,.48,.45) if key=='painter' else (.014,.010,.008),ro=.7)); setmat(O['lashes'],O['brows'].data.materials[0])
if 'legs' in O: setmat(O['legs'],pbr('tights',(.012,.011,.011),ro=.75))
for o in O:
    if o.type!='MESH': continue
    for u in o.data.uv_layers[1:] if o.name=='eyes' else []: pass
    for at in [x.name for x in o.data.attributes if x.name in('zones','rest','rib','ribv','src','pl')]: o.data.attributes.remove(o.data.attributes[at])
    while len(o.data.color_attributes): o.data.color_attributes.remove(o.data.color_attributes[0])
    o.parent=rig; md=[m for m in o.modifiers if m.type=='ARMATURE'] or [o.modifiers.new('arm','ARMATURE')]; md[0].object=rig; [o.modifiers.remove(m) for m in list(o.modifiers) if m.type!='ARMATURE']
cnt=sum(len(p.vertices)-2 for o in O if o.type=='MESH' for p in o.data.polygons); print('TOTAL TRIS',cnt); bpy.context.scene.render.fps=FPS; info['_']=dict(height=Ht,tris=cnt,eye=k['eyez']); json.dump(info,open(OUT+key+'_clips.json','w'),indent=1)
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}{key}_rigged.blend')
bpy.ops.export_scene.gltf(filepath=f'{OUT}{key}_raw.glb',export_format='GLB',export_animations=True,export_animation_mode='NLA_TRACKS',export_force_sampling=False,export_optimize_animation_size=True,export_morph_normal=False,export_tangents=False,export_yup=True,export_image_format='AUTO',export_skins=True,export_influence_nb=4,export_def_bones=False,export_extras=False); print('EXPORTED')
