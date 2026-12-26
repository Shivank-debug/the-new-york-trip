import numpy as np
from mathutils.kdtree import KDTree
def knn(p,g,K,side=None,gside=None):
    I=np.zeros((len(p),K),int); D=np.zeros((len(p),K))
    for s in ([None] if side is None else [-1,1]):
        gi=np.arange(len(g)) if s is None else np.where(gside==s)[0]; t=KDTree(len(gi)); [t.insert(g[i],i) for i in gi]; t.balance()
        for j in (range(len(p)) if s is None else np.where(side==s)[0]):
            r=t.find_n(p[j],K)
            for a,(c,i,d) in enumerate(r): I[j,a]=i; D[j,a]=d
    return I,D
