"""Generate optional 3 mm router profiles from the nominal CCW outlines."""
from pathlib import Path
import math, ezdxf, shutil
from ezdxf.math import Vec2
src=Path(__file__).resolve().parents[1]/'DXF'
dest=src/'Router3mm'
dest.mkdir(exist_ok=True)
shutil.copyfile(src/'Leaf1.dxf',dest/'Leaf1.dxf')
for name in ['Crown','Lower','Rib1','Rib2']:
    doc=ezdxf.readfile(src/(name+'.dxf'))
    outline=doc.modelspace().query('LWPOLYLINE').first
    pts=list(outline.get_points('xyb'))
    result=[]
    count=0
    for i,(x,y,b) in enumerate(pts):
        p=Vec2(x,y)
        prev=Vec2(pts[i-1][:2])-p
        nxt=Vec2(pts[(i+1)%len(pts)][:2])-p
        if prev.det(nxt)>0 and abs(prev.normalize().dot(nxt.normalize()))<1e-5:
            assert b==pts[i-1][2]==0
            # Slightly more than a half-circle to clear the theoretical corner.
            d=math.sqrt(2)*1.65
            result.extend([(*(p+prev.normalize(d)),-1.08),(*(p+nxt.normalize(d)),0)])
            count+=1
        else:
            result.append((x,y,b))
    assert count==(6 if name.startswith('Rib') else 32)
    outline.set_points(result,format='xyb')
    doc.saveas(dest/(name+'.dxf'))
