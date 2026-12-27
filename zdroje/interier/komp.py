import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def komp(T,dig=1):
    """trojúhelníky rozdělí na souvislé části"""
    v=np.unique(np.round(T.reshape(-1,3),dig),axis=0,return_inverse=True)[1].reshape(-1,3);n=v.max()+1
    g=coo_matrix((np.ones(len(v)*2),(np.r_[v[:,0],v[:,1]],np.r_[v[:,1],v[:,2]])),shape=(n,n));l=connected_components(g,directed=False)[1][v[:,0]]
    return [T[l==i] for i in np.unique(l)]
