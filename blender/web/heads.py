"""Where the eyes, crown, mouth and neck sit in each person's own space: used to place props exactly"""
import pickle,json,os,numpy as np
O=os.path.dirname(os.path.abspath(__file__))+'/out/'; R={}
for k in('shivank','krishna','painter'):
    m=pickle.load(open(O+k+'_joints.pkl','rb')); q=m['k']; f=lambda v:[round(float(v[0]),4),round(float(v[2]),4),round(float(-v[1]),4)]
    R[k]=dict(eyes=f([0,q['eyey'],q['eyez']]),lip=f(q['lip']),top=round(float(q['top']),4),neck=f(m['J']['neck_01']),head=f(m['J']['head']),ear=f([0,q['ear'][:,1].mean(),q['ear'][:,2].mean()]))
json.dump(R,open(O+'heads.json','w')); print(json.dumps(R))
