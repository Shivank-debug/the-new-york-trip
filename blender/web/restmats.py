"""rest matrices of head and neck bones, in web axes, for attaching props"""
import bpy,json,os; O=os.path.dirname(os.path.abspath(__file__))+'/out/'; H=json.load(open(O+'heads.json'))
from mathutils import Matrix
C=Matrix(((1,0,0,0),(0,0,1,0),(0,-1,0,0),(0,0,0,1)))
for k in H:
    bpy.ops.wm.open_mainfile(filepath=O+k+'_rigged.blend'); b=bpy.data.objects[k].data.bones
    for n in('head','neck_01'): m=C@b[n].matrix_local; H[k]['m_'+n]=[round(m[r][c],5) for c in range(4) for r in range(4)]
json.dump(H,open(O+'../../../site/src/lib/bodies.json','w'))
