"""Sample a 4 mm radius tangent ball against the STL vertices."""
from pathlib import Path
import numpy as np, trimesh
from scipy.spatial import cKDTree
import sys
m=trimesh.load(sys.argv[1] if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'STL/SantaR4-X.stl')
v=m.vertices
print('Bounds',m.bounds,'solid',m.is_volume,'Euler',m.euler_number,'radius',np.linalg.norm(v[:,1:],axis=1).max())
assert m.is_volume and m.euler_number==2
s=(v[:,0]>.1)&(v[:,0]<104.9)
d=4-cKDTree(v).query(v[s]+4*m.vertex_normals[s],workers=6)[0]
print('Samples',len(d),'intrusion over 0.01 mm',sum(d>.01),'peak mm',d.max(),'at',v[s][d.argmax()])
print('Affected stations',np.unique(v[s][d>.01,0].astype(int)))
