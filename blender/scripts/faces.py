import sys,os; sys.path.insert(0,os.path.dirname(__file__))
import bpy,numpy as np; from charlib import *; from cfg import CH
a=sys.argv[sys.argv.index('--')+1:]; key,face=a[0],a[1]; q=a[2] if len(a)>2 else 'test'; rot=float(a[3]) if len(a)>3 else 0; hair='nohair' not in a
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
c=CH[key]; rng=np.random.default_rng(7); b,parts=human(c,face); k=marks(b,parts); print({x:(np.round(v,4).tolist() if x not in('ear','lipv') else (v.min(0).round(3).tolist(),v.max(0).round(3).tolist())) for x,v in k.items()})
beard=zones(b,k,key=='shivank'); setmat(b,skin(c,key)); eyes_mat(parts['eyes']); hm=hairmat('brow',.98,.3); setmat(parts['brow'],simple('browm',(.012,.008,.006),.45)); setmat(parts['lash'],simple('lashm',(.006,.005,.005),.5))
if key=='shivank': stubble(b,beard,rng,hm)
# provisional dark top so options are compared as people, not busts
P=coords(b,False); d=b.data.copy(); g=b.copy(); g.data=d; bpy.context.collection.objects.link(g); cut=k['lip'][2]-(k['eyez']-k['lip'][2])*(1.75 if key=='shivank' else 2.0)
import bmesh
bm=bmesh.new(); bm.from_mesh(d); bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,k['lip'][1]+.09,cut+.006),plane_no=Vector((0,-.42,1)).normalized(),clear_outer=True); bm.to_mesh(d); bm.free(); g.modifiers.clear(); s=g.modifiers.new('s','SUBSURF'); s.levels=s.render_levels=2; x=g.modifiers.new('d','SOLIDIFY'); x.thickness=.007; x.offset=1; setmat(g,simple('top',(.02,.021,.025),.85))
if hair:
    import hairlib; getattr(hairlib,key)(b,k,rng)
z=(k['top']+k['lip'][2])/2-.03
studio(z,dist=1.12,res=(900,1125) if q!='test' else (640,800),samples=300 if q!='test' else 64,rot=rot)
os.makedirs(ROOT+'/renders/faces',exist_ok=True); shoot(f'{ROOT}/renders/faces/{key}_{face}_{q}_{int(rot)}.png')
