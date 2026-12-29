"""Spool holder scale. Generates assembly, STEP, print STLs and runs the fit checks.

Run: python CAD/build.py [--check-only]   (needs solidcraft-cli 0.70.0 on PATH)
X = left/right, Y = out from the wall (0 = back face), Z = up (0 = table). mm.
Sizes in P marked ASSUMED must be measured on the real parts before printing.
"""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json, struct, subprocess, sys, tempfile

ROOT = Path(__file__).resolve().parents[1]
P = dict(
    AxisZ=158,                       # height of the load cells
    CellL=75, CellW=12.7,            # Electrokit 41016242
    HoleEnd=5, HolePitch=15,         # ASSUMED: end to first hole, hole spacing
    FixD=5.5, FixHead=9.5,           # ASSUMED: M5 threads at the wall end
    TipD=4.5, TipHead=8,             # ASSUMED: M4 threads at the outer end
    BatL=57, BatW=30.5, BatH=28,     # ASSUMED: Goobay 2x2 AA holder
    OledHoleX=23.5, OledHoleZ=23.8,  # ASSUMED: 0.96 inch OLED module hole spacing
    ButtonD=7.2,                     # 7 mm panel push button
)
SPOOL_D, SPOOL_BORE, SPOOL_W, SLEEVE_D = 200, 52, 66, 36
PRINT = ['Frame', 'Sleeve', 'Base', 'Door', 'Front']
CX = 6.6   # each cell's distance from the centre plane (0.5 mm gap between cells)


def commands(p, spool=False):
    c = []

    def add(command, **params):
        c.append(dict(command=command, params=params))

    def box(name, x0, x1, y0, y1, z0, z1, op='new', body='Frame'):
        q = dict(name=name, corner=[str(x0), str(y0), str(z0)], length=f'({x1})-({x0})',
                 width=f'({y1})-({y0})', height=f'({z1})-({z0})', operation=op)
        q.update(dict(body_name=body) if op == 'new' else dict(targets=[body]))
        add('solid.box', **q)

    def cyl(name, base, d, h, axis='Z', op='cut', body='Frame'):
        q = dict(name=name, base=[str(v) for v in base], diameter=str(d), height=str(h),
                 axis=axis, operation=op)
        q.update(dict(body_name=body) if op == 'new' else dict(targets=[body]))
        add('solid.cylinder', **q)

    def poly(name, pts, y0, depth, op, body='Frame'):
        """Extrude an (x, z) outline from y0 outwards."""
        add('sketch.create', plane='XZ', offset=str(y0), name=name + ' outline')
        add('sketch.line', points=[[x, -z] for x, z in pts], closed=True, infer=False)
        add('sketch.finish')
        q = dict(name=name, distance=depth, operation=op)
        q.update(dict(body_name=body) if op == 'new' else dict(targets=[body]))
        add('solid.extrude', **q)

    for k, v in p.items():
        add('parameters.add', name=k, expression=f'{v} mm')
    top = 'AxisZ+CellW/2'            # top face of the cells, they hang from this plane
    az = p['AxisZ']

    # --- Frame: foot shell, A-frame and the fixed end of the cells
    box('Foot back', -79, 79, 0, 13, 4, 36)
    box('Foot roof', -79, 79, 12, 107, 33, 36, 'join')
    for s, n in ((-1, 'left'), (1, 'right')):
        box(f'Foot side {n}', *sorted((s*76, s*79)), 12, 107, 4, 34, 'join')
        for y, m in ((14, 'back'), (98, 'front')):
            box(f'Post {n} {m}', *sorted((s*67.5, s*77)), y-(2 if m == 'back' else 0), y+(8 if m == 'back' else 9), 4, 34, 'join')
    poly('A-frame', [(-79, 30), (79, 30), (79, 36), (25, az-8), (-25, az-8), (-79, 36)], 0, 13, 'join')
    cyl('Head', (0, 0, 'AxisZ'), 52, 29, 'Y', 'join')
    poly('A-frame opening', [(-51, 36), (51, 36), (17, az-50), (-17, az-50)], -1, 13+2, 'cut')
    box('Cell pocket', -13.2, 13.2, 1.5, 30, 'AxisZ-CellW/2-0.4', top, 'cut')
    for s in (-1, 1):
        for i, y in enumerate(('2+HoleEnd', '2+HoleEnd+HolePitch')):
            cyl(f'Fixed bolt {s} {i}', (s*CX, y, top+'-1'), 'FixD', 40, op='cut')
            cyl(f'Fixed head {s} {i}', (s*CX, y, top+'+6'), 'FixHead', 40, op='cut')
    box('Overload finger', -4, 4, 27, 39, f'{top}+2.4', f'{top}+5.8', 'join')
    # cables: under the cells, down a groove in the back, into the foot
    cyl('Cable duct', (0, -1, 'AxisZ-12'), 7, 31, 'Y')
    poly('Cable groove top', [(-3, az-9), (3, az-9), (24.8, az-50), (19.2, az-50), (-3, az-15)], -1, 6, 'cut')
    poly('Cable groove leg', [(19.2, az-49.8), (24.8, az-49.8), (58.8, 36), (62.8, 26), (57, 24), (53.2, 36)], -1, 6, 'cut')
    cyl('Cable into foot', (59.8, -1, 27.5), 7, 16, 'Y')
    for x, z, n in ((-53, 62, 'left'), (53, 62, 'right'), (0, az-38, 'top')):
        cyl(f'Wall screw {n}', (x, -1, z), 4.5, 15, 'Y')
        cyl(f'Wall screw head {n}', (x, 9, z), 9, 5, 'Y')
    # USB-C opening in the side, screw pilots for base and front
    box('USB opening', 75, 80, 50, 63, 20.2, 28.2, 'cut')
    for sx in (-1, 1):
        for y in (18, 102):
            cyl(f'Base pilot {sx} {y}', (sx*71.5, y, 3), 2.6, 13)
        cyl(f'Front pilot {sx}', (sx*71.5, 97, 26), 2.6, 11, 'Y')

    # --- Sleeve: hangs on the outer end of the cells
    cyl('Sleeve outside', (0, 30.5, 'AxisZ'), SLEEVE_D, 77.5, 'Y', 'new', 'Sleeve')
    cyl('Sleeve lip', (0, 104, 'AxisZ'), 42, 4, 'Y', 'join', 'Sleeve')
    cyl('Sleeve bore', (0, 30, 'AxisZ'), 31, 'CellL-HoleEnd-HolePitch-3-30', 'Y', 'cut', 'Sleeve')
    box('Overload pad', -5, 5, 30.5, 38, f'{top}+6.8', 'AxisZ+17', 'join', 'Sleeve')
    cyl('Overload set screw', (0, 34.5, 'AxisZ+8'), 2.6, 12, op='cut', body='Sleeve')
    box('Cell socket', -13.2, 13.2, 40, '2+CellL+1.5', 'AxisZ-CellW/2-0.4', top, 'cut', 'Sleeve')
    for s in (-1, 1):
        for i, y in enumerate(('2+CellL-HoleEnd', '2+CellL-HoleEnd-HolePitch')):
            cyl(f'Tip bolt {s} {i}', (s*CX, y, top+'-1'), 'TipD', 20, body='Sleeve')
            cyl(f'Tip head {s} {i}', (s*CX, y, top+'+4'), 'TipHead', 20, body='Sleeve')

    # --- Base plate with battery bay
    bx1 = '-72+BatL+4.5'                 # bay inner edges
    by0, by1 = '60-BatW/2-0.75', '60+BatW/2+0.75'
    box('Base plate', -79, 79, 0, 110, 0, 4, 'new', 'Base')
    box('Bay walls', -74, bx1+'+2', by0+'-2', by1+'+2', 3, 32, 'join', 'Base')
    cyl('Door screw boss', (bx1+'+8', 60, 3), 8, 9, op='join', body='Base')
    box('Bay', -72, bx1, by0, by1, -1, 40, 'cut', 'Base')
    box('Door recess', -73.5, bx1+'+14.5', by0+'-2', by1+'+2', -1, 2.2, 'cut', 'Base')
    cyl('Door pilot', (bx1+'+8', 60, 1), 2.6, 9.5, body='Base')
    box('Battery wire slot', bx1+'-1', bx1+'+3', 66, 72, 22, 33, 'cut', 'Base')
    for y in (52, 68):
        box(f'Door hook slot {y}', -75, -71.5, y-5.3, y+5.3, 4, 6.4, 'cut', 'Base')
    for x in (19, 72):
        for y in (43.5, 81.5):
            cyl(f'PCB post {x} {y}', (x, y, 3), 6, 6, op='join', body='Base')
            cyl(f'PCB pilot {x} {y}', (x, y, 1.5), 2.1, 9, body='Base')
    for sx in (-1, 1):
        for y in (18, 102):
            cyl(f'Base screw {sx} {y}', (sx*71.5, y, -1), 3.4, 6, body='Base')
            cyl(f'Base head {sx} {y}', (sx*71.5, y, -1), 6.5, 3.2, body='Base')

    # --- Battery door: two hooks and one screw
    box('Door plate', -73.2, bx1+'+14.2', by0+'-1.7', by1+'+1.7', 0, 2, 'new', 'Door')
    for y in (52, 68):
        box(f'Hook riser {y}', -71.7, -69.8, y-5, y+5, 1, 5.8, 'join', 'Door')
        box(f'Hook {y}', -73.8, -69.8, y-5, y+5, 4.3, 5.8, 'join', 'Door')
    cyl('Door screw hole', (bx1+'+8', 60, -1), 3.4, 4, body='Door')

    # --- Front panel
    box('Front plate', -79, 79, 107, 110, 4.2, 36, 'new', 'Front')
    ox, oz = -20, 18.6
    for sx in (-1, 1):
        for sz in (-1, 1):
            b = (f'{ox}+({sx})*OledHoleX/2', 104.5, f'{oz}+({sz})*OledHoleZ/2')
            cyl(f'OLED post {sx} {sz}', b, 4, 3, 'Y', 'join', 'Front')
            cyl(f'OLED pilot {sx} {sz}', (b[0], 104, b[2]), 1.6, 4.5, 'Y', body='Front')
    box('OLED window', ox-12.5, ox+12.5, 106, 111, oz-5.5, oz+8.5, 'cut', 'Front')
    for x in (24, 46):
        cyl(f'Button {x}', (x, 106, 19), 'ButtonD', 5, 'Y', body='Front')
    for sx in (-1, 1):
        cyl(f'Front screw {sx}', (sx*71.5, 106, 26), 3.4, 5, 'Y', body='Front')

    # --- Bought parts, simplified
    for s, n in ((-1, 'left'), (1, 'right')):
        b = f'Load cell {n}'
        box(b, f'{s*CX}-CellW/2', f'{s*CX}+CellW/2', 2, '2+CellL', 'AxisZ-CellW/2', top, 'new', b)
    box('Battery holder', -69.3, '-69.3+BatL', '60-BatW/2', '60+BatW/2', 2.3, '2.3+BatH', 'new', 'Battery holder')
    box('Carrier PCB', 15.5, 75.5, 40, 85, 9, 10.6, 'new', 'Carrier PCB')
    for x in (19, 72):
        for y in (43.5, 81.5):
            cyl(f'PCB hole {x} {y}', (x, y, 8), 2.7, 4, body='Carrier PCB')
    box('XIAO', 54.5, 75.5, 47.6, 65.4, 21.6, 22.8, 'new', 'XIAO')
    box('XIAO USB', 68.5, 76.8, 52, 61, 22.6, 25.8, 'join', 'XIAO')
    box('HX711', 17.5, 51.5, 47, 68, 21.6, 25.6, 'new', 'HX711')
    box('OLED', ox-13.7, ox+13.7, 100.5, 104.5, 4.7, 32.5, 'new', 'OLED')
    if spool:   # hangs with the top of its bore on the sleeve
        zc = az - (SPOOL_BORE-SLEEVE_D)/2 + 0.01
        cyl('Spool', (0, 33, zc), SPOOL_D, SPOOL_W, 'Y', 'new', 'Spool')
        cyl('Spool bore', (0, 32, zc), SPOOL_BORE, SPOOL_W+2, 'Y', body='Spool')
    for b, col, op in [('Frame', '#30343b', 1), ('Sleeve', '#e07a2f', 1), ('Base', '#555b66', 1), ('Door', '#e07a2f', 1),
                       ('Front', '#454b55', 1), ('Load cell left', '#c9ced6', 1), ('Load cell right', '#c9ced6', 1),
                       ('Battery holder', '#15171a', 1), ('Carrier PCB', '#1d6b3a', 1), ('XIAO', '#222222', 1),
                       ('HX711', '#a32020', 1), ('OLED', '#1b3f8f', 1)]:
        add('appearance.assign', bodies=[b], color=col, opacity=op)
    return c


def run(cmds, *extra):
    with tempfile.TemporaryDirectory() as tmp:
        f, o = Path(tmp)/'m.json', Path(tmp)/'o.json'
        f.write_text(json.dumps(dict(commands=cmds)))
        r = subprocess.run(['solidcraft-cli', 'run', str(f), '--results', '--json-out', str(o), *map(str, extra)],
                           capture_output=True, text=True)
        if r.returncode:
            sys.exit(f'FAILED\n{r.stderr[-1500:]}\n{o.read_text()[-600:] if o.exists() else ""}')
        d = json.loads(o.read_text())
        return d['results'] if isinstance(d, dict) else d


def check(p, label):
    tail = [dict(command='inspect.interference', params={}),
            dict(command='inspect.clearance', params=dict(bodies=['Spool'], against=['Frame', 'Front'], clearance=30)),
            dict(command='inspect.clearance', params=dict(bodies=['Sleeve'], against=['Frame'], clearance=5)),
            dict(command='inspect.measure', params={})]
    r = run(commands(p, spool=True) + tail)
    inter, spool, sleeve, m = r[-4:]
    bodies = {b['name']: b for b in m['bodies']}
    print(f'\n{label}: {len(bodies)} bodies, closed: {all(b["closed"] for b in bodies.values())}')
    gap = sleeve['near'][0]['distance_mm']
    foot = p['AxisZ'] - (SPOOL_BORE-SLEEVE_D)/2 - SPOOL_D/2 - 36
    side = min(n['distance_mm'] for n in spool['near'])
    print(f'  overlaps {inter["count"]}, sleeve to frame {gap:.2f}, spool to foot {foot:.1f}, spool to nearest part {side:.1f} mm')
    assert all(b['closed'] for b in bodies.values()) and len(bodies) == 13
    assert inter['count'] == 0, [(i['a'], i['b']) for i in inter['interferences']]
    assert not sleeve['overlaps'] and gap >= 0.99 and foot >= 10 and side >= 3
    return bodies


def export_stl(src, dst, turn):
    """Rotate a binary STL to its print orientation and put it on the bed."""
    b = src.read_bytes()
    n = struct.unpack('<I', b[80:84])[0]
    t = [struct.unpack('<12f', b[84+50*i:132+50*i]) for i in range(n)]
    t = [[c for k in range(0, 12, 3) for c in turn(*q[k:k+3])] for q in t]
    lo = [min(q[k+a] for q in t for k in (3, 6, 9)) for a in range(3)]
    out = bytearray(b'Spool holder scale'.ljust(80) + struct.pack('<I', n))
    for q in t:
        out += struct.pack('<12fH', *q[:3], *(q[k+a]-lo[a] for k in (3, 6, 9) for a in range(3)), 0)
    dst.write_bytes(out)


TURN = dict(Frame=lambda x, y, z: (x, -z, y),     # back on the bed
            Sleeve=lambda x, y, z: (x, z, -y),    # lip on the bed
            Base=lambda x, y, z: (x, y, z),
            Door=lambda x, y, z: (x, y, z),
            Front=lambda x, y, z: (x, z, -y))     # outside on the bed

if __name__ == '__main__':
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(check, (P, {**P, 'HolePitch': 14, 'BatL': 60, 'BatW': 32, 'BatH': 29}),
                      ('nominal', 'changed cell and battery')))
    if '--check-only' not in sys.argv:
        with tempfile.TemporaryDirectory() as tmp:
            cmds = commands(P) + [dict(command='file.export_stl', params=dict(path=f'{tmp}/{b}.stl', bodies=[b], quality='fine')) for b in PRINT]
            run(cmds, '--save', ROOT/'CAD/Spool-holder-scale.sc', '--out', ROOT/'CAD/Spool-holder-scale.step')
            for b in PRINT:
                export_stl(Path(tmp)/f'{b}.stl', ROOT/'STL'/f'{b}.stl', TURN[b])
        print('\nWrote CAD and STL')
