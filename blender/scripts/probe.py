import bpy,os
from bl_ext.blender_org.mpfb.services.humanservice import HumanService as H
b=H.create_human()
print('V',len(b.data.vertices),[k.name for k in b.data.shape_keys.key_blocks])
print('VG',[g.name for g in b.vertex_groups if not g.name.startswith(('joint','helper'))])
print('HELP',[g.name for g in b.vertex_groups if g.name.startswith('helper')])
D='userdir/extensions/.user/blender_org/mpfb/data/'
for f in ['eyes/high-poly/high-poly.mhclo','eyebrows/mindfront_eyebrows_08/mindfront_eyebrows_08.mhclo','teeth/teeth_base/teeth_base.mhclo']:
    o=H.add_mhclo_asset(os.path.abspath(D+f),b,asset_type=f.split('/')[0].capitalize(),subdiv_levels=0,set_up_rigging=False,import_weights=False,import_subrig=False,interpolate_weights=False)
    print(f,len(o.data.vertices),[m.name for m in o.modifiers],[ (n.type,n.name) for n in o.data.materials[0].node_tree.nodes],o.parent, [round(x,3) for x in o.dimensions])
    if 'eyes' in f:
        import collections
        me=o.data
        # connected islands
        p=list(range(len(me.vertices)))
        def r(x):
            while p[x]!=x:p[x]=p[p[x]];x=p[x]
            return x
        for e in me.edges:p[r(e.vertices[0])]=r(e.vertices[1])
        c=collections.defaultdict(list)
        for i in range(len(p)):c[r(i)].append(me.vertices[i].co)
        for k,v in c.items():print(len(v),[round(min(q[a] for q in v),4) for a in range(3)],[round(max(q[a] for q in v),4) for a in range(3)])
