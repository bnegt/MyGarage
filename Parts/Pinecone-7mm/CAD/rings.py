"""Generate ring cut files. Run with uv run --with ezdxf python rings.py."""
import ezdxf
from math import asin, sin, cos, tan, pi, sqrt
from pathlib import Path
body, fit, mount = 7, .2, 40
half=(body+fit)/2
outer=sqrt(90**2-half**2)
step=pi/8
bulge=tan((step-2*asin(half/90))/4)
for name,dia in [('Crown',mount),('Lower',126)]:
    doc=ezdxf.new('R2000',units=4)
    m=doc.modelspace()
    points=[]
    for i in range(16):
        c,s=cos(step*i),sin(step*i)
        for x,y,b in [(outer,-half,0),(76,-half,0),(76,half,0),(outer,half,bulge)]:
            points.append((x*c-y*s,x*s+y*c,b))
    m.add_lwpolyline(points,format='xyb',close=True)
    m.add_circle((0,0),dia/2)
    doc.saveas(Path(__file__).resolve().parents[1]/'DXF'/(name+'.dxf'))
