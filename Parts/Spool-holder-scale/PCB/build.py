"""Carrier board for the spool holder scale. Run: python PCB/build.py

Needs pcbcraft-cli (PCBCRAFT_CLI) and the KiCad libraries in /usr/share/kicad.
Board x = case x - 15.5, board y = 85 - case y (y points down, y = 0 is towards the front panel).
"""
import csv, io, json, math, subprocess, sys, tempfile
from pathlib import Path
from pcb import Pcb
from router import Router

HERE = Path(__file__).resolve().parent
SYM, FP = '/usr/share/kicad/symbols/', '/usr/share/kicad/footprints/'
W, H, GND = 60, 45, 'GND'
HOLES = [(3.5, 3.5), (56.5, 3.5), (3.5, 41.5), (56.5, 41.5)]
R = 'Resistor_SMD.pretty/R_0805_2012Metric_Pad1.20x1.40mm_HandSolder'
C = 'Capacitor_SMD.pretty/C_0805_2012Metric_Pad1.18x1.45mm_HandSolder'
XH = 'Connector_JST.pretty/JST_XH_B{0}B-XH-A_1x0{0}_P2.50mm_Vertical'
SOT = 'Package_TO_SOT_SMD.pretty/SOT-23'
SOCK = 'Connector_PinSocket_2.54mm.pretty/PinSocket_1x04_P2.54mm_Vertical'

# ref: (symbol library, symbol, footprint, value, x, y, rotation, {pin: net}, description)
PARTS = {
    'J1': ('Connector_Generic', 'Conn_01x02', XH.format(2), '4xAA', 12, 40.8, 0, {1: 'BAT_RAW', 2: GND}, 'JST XH 2 pin'),
    'F1': ('Device', 'Polyfuse', 'Fuse.pretty/Fuse_1812_4532Metric', '0.5A 15V', 23, 41.8, 0, {1: 'BAT_RAW', 2: 'BAT_F'}, 'Resettable fuse 1812, 0.5 A hold'),
    'Q1': ('Transistor_FET', 'AO3401A', SOT, 'AO3401A', 30.5, 41.5, 0, {1: 'Q1_G', 2: 'VBAT', 3: 'BAT_F'}, 'Reverse polarity protection'),
    'R1': ('Device', 'R', R, '100k', 35.5, 42, 0, {1: 'Q1_G', 2: GND}, ''),
    'C1': ('Device', 'C', C, '10u 16V', 17.2, 33, 90, {1: 'VBAT', 2: GND}, 'X5R or X7R'),
    'U1': ('Regulator_Linear', 'HT75xx-1-SOT89', '*SOT89', 'HT7833', 21.5, 33, 0, {1: GND, 2: 'VBAT', 3: 'LDO33'}, '3.3 V 500 mA, 8 V max in, SOT-89 (1 GND, 2 VIN, 3 VOUT)'),
    'C2': ('Device', 'C', C, '10u 16V', 27.5, 33.5, 90, {1: 'LDO33', 2: GND}, 'X5R or X7R'),
    'Q2': ('Transistor_FET', 'AO3401A', SOT, 'AO3401A', 41, 41.5, 0, {1: 'VBUS', 2: '3V3', 3: 'LDO33'}, 'Disconnects the battery when USB is present'),
    'D1': ('Device', 'D_Schottky', 'Diode_SMD.pretty/D_SOD-123', '1N5819W', 46.5, 41.5, 180, {1: '3V3', 2: 'LDO33'}, 'Bridges the moment USB is unplugged'),
    'R2': ('Device', 'R', R, '10k', 50.8, 41.5, 90, {1: 'VBUS', 2: GND}, ''),
    'C3': ('Device', 'C_Polarized', 'Capacitor_THT.pretty/CP_Radial_D6.3mm_P2.50mm', '220u 10V', 39, 13, 0, {1: '3V3', 2: GND}, 'Wifi current peaks, max 11 mm tall'),
    'C4': ('Device', 'C', C, '100n', 55.5, 32, 90, {1: '3V3', 2: GND}, ''),
    'Q3': ('Transistor_FET', 'AO3401A', SOT, 'AO3401A', 45.5, 31.5, 0, {1: 'PER_EN', 2: '3V3', 3: 'VPER'}, 'Power switch for HX711 and display'),
    'R3': ('Device', 'R', R, '100k', 50.5, 32, 90, {1: 'PER_EN', 2: '3V3'}, ''),
    'C5': ('Device', 'C', C, '10u 16V', 41.3, 31, 90, {1: 'VPER', 2: GND}, 'X5R or X7R'),
    'R4': ('Device', 'R', R, '1M', 49.3, 25.5, 90, {1: 'VBAT', 2: 'VSENSE'}, ''),
    'R5': ('Device', 'R', R, '470k', 52.4, 25.5, 90, {1: GND, 2: 'VSENSE'}, ''),
    'C6': ('Device', 'C', C, '100n', 55.5, 25.5, 90, {1: GND, 2: 'VSENSE'}, ''),
    'R6': ('Device', 'R', R, '100k', 46, 25.5, 90, {1: 'VBUS', 2: 'USB_SNS'}, ''),
    'R7': ('Device', 'R', R, '150k', 42.7, 25.5, 90, {1: GND, 2: 'USB_SNS'}, ''),
    'R8': ('Device', 'R', R, '100k', 37.8, 20.5, 90, {1: '3V3', 2: 'BTN1'}, ''),
    'R9': ('Device', 'R', R, '100k', 37.8, 26, 90, {1: '3V3', 2: 'BTN2'}, ''),
    'U2': (None, 'XIAO-ESP32-C6', '*XIAO', 'XIAO ESP32-C6', 49.5, 28.5, 0,
           {1: 'BTN1', 2: 'BTN2', 3: 'VSENSE', 4: 'USB_SNS', 5: 'SDA', 6: 'SCL', 7: None, 8: None, 9: 'HX_SCK',
            10: 'HX_DT', 11: 'PER_EN', 12: '3V3', 13: GND, 14: 'VBUS'}, 'On two 1x7 female headers, 8.5 mm'),
    'J2': ('Connector_Generic', 'Conn_01x04', XH.format(4), 'CELL LEFT', 10.5, 3.6, 0, {1: 'E+', 2: 'E-', 3: 'A-', 4: 'A+'}, 'JST XH 4 pin'),
    'J3': ('Connector_Generic', 'Conn_01x04', XH.format(4), 'CELL RIGHT', 24, 3.6, 0, {1: 'E+', 2: 'E-', 3: 'A-', 4: 'A+'}, 'JST XH 4 pin'),
    'J4': ('Connector_Generic', 'Conn_01x04', XH.format(4), 'TO HX711 J1', 37.5, 3.6, 0, {1: 'E+', 2: 'E-', 3: 'A-', 4: 'A+'}, 'JST XH 4 pin'),
    'J5': ('Connector_Generic', 'Conn_01x04', SOCK, 'HX711', 33, 23.69, 0, {1: GND, 2: 'HX_DT', 3: 'HX_SCK', 4: 'VPER'}, 'Female header 1x4, 8.5 mm'),
    'J6': ('Connector_Generic', 'Conn_01x04', XH.format(4), 'OLED', 10.5, 11.5, 0, {1: GND, 2: 'VPER', 3: 'SCL', 4: 'SDA'}, 'JST XH 4 pin'),
    'J7': ('Connector_Generic', 'Conn_01x03', XH.format(3), 'BUTTONS', 24, 11.5, 0, {1: 'BTN1', 2: GND, 3: 'BTN2'}, 'JST XH 3 pin'),
}
WIDTH = {**dict.fromkeys(['BAT_RAW', 'BAT_F', 'VBAT', 'LDO33', '3V3'], 0.8), 'VBUS': 0.4, 'VPER': 0.5}


def pad(n, x, y, sx, sy, drill=None):
    return dict(number=str(n), pad_type='thru_hole' if drill else 'smd', shape='circle' if drill else 'rect',
                position=dict(x=x, y=y), rotation=0, size=dict(x=sx, y=sy),
                layers=['*.Cu', '*.Mask'] if drill else ['F.Cu', 'F.Paste', 'F.Mask'],
                drill=drill, roundrect_ratio=None, raw_source='')


def outline(x0, y0, x1, y1, layer='F.SilkS', width=0.15):
    q = [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]
    return [dict(Line=dict(start=dict(x=a[0], y=a[1]), end=dict(x=b[0], y=b[1]), layer=layer, width=width)) for a, b in zip(q, q[1:])]


def library(p):
    xy = lambda i: (7.62-2.54*(i-1), -7.62) if i < 8 else (-7.62+2.54*(i-8), 7.62)
    probe = p.do
    names = ['D0', 'D1', 'D2', 'D3', 'D4', 'D5', 'D6', 'D7', 'D8', 'D9', 'D10', '3V3', 'GND', '5V']
    pins = [dict(number=str(i+1), name=n, position=dict(x=-15.24 if i < 7 else 15.24, y=(i*2.54-7.62) if i < 7 else (7.62-(i-7)*2.54)),
                 angle=0 if i < 7 else 180, length=2.54, electrical_type='passive', unit=1, body_style=1) for i, n in enumerate(names)]
    probe('library.symbol.upsert', definition=dict(name='XIAO-ESP32-C6', reference='U', value='XIAO ESP32-C6', description='Seeed XIAO ESP32-C6 module',
          keywords='', footprint='', extends=None, raw_source='', unsupported=[], pins=pins,
          graphics=[dict(body_style=1, unit=0, primitive=dict(Rectangle=dict(start=dict(x=-12.7, y=-10.16), end=dict(x=12.7, y=10.16), width=0.254, fill='background', layer='')))]))
    drill = DRILL
    probe('library.footprint.upsert', definition=dict(name='XIAO', description='XIAO on 2.54 mm headers, 15.24 mm row spacing', keywords='', graphics=outline(-10.4, -9.1, 10.4, 9.1)+outline(6.5, -4.5, 10.4, 4.5)
          + outline(-9, -8.9, 9, -6.4, 'F.CrtYd', 0.05)+outline(-9, 6.4, 9, 8.9, 'F.CrtYd', 0.05),
          raw_source='', unsupported=[], pads=[pad(i, *xy(i), 1.7, 1.7, drill) for i in range(1, 15)]))
    tab = pad(2, -1.85, 0, 0.8, 0.8)
    tab.update(shape='custom', polygon=[dict(x=x+1.9, y=y) for x, y in
               ((-2.65, -0.45), (-0.85, -0.45), (-0.85, -0.9), (2.65, -0.9), (2.65, 0.9), (-0.85, 0.9), (-0.85, 0.45), (-2.65, 0.45))])
    probe('library.footprint.upsert', definition=dict(name='SOT89', description='SOT-89-3, tab on pad 2', keywords='', graphics=outline(-3, -2.4, 3.1, 2.4), raw_source='', unsupported=[],
          pads=[pad(1, -1.85, -1.5, 1.5, 0.9), tab, pad(3, -1.85, 1.5, 1.5, 0.9)]))


DRILL = dict(size=dict(x=1.0, y=1.0), offset=dict(x=0, y=0))


def board_pads(board):
    """Absolute pad boxes. Rotation is counter-clockwise with y pointing down, as in KiCad."""
    out = []
    for f in board['footprints']:
        a = math.radians(f['rotation'])
        c, s = round(math.cos(a), 6), round(math.sin(a), 6)
        for q in f['pads']:
            g, o = q['geometry'], q['offset']
            turned = round((f['rotation'] + g['rotation']) / 90) % 2
            boxes = [(0, 0, g['size']['x']/2, g['size']['y']/2)]
            if g['shape'] == 'custom':     # SOT-89 tab: strip and tab as two boxes
                boxes = [(1.9, 0, 2.65, 0.45), (2.8, 0, 1.75, 0.9)]
                out.append(dict(net=q['net'], x=f['position']['x']+o['x'], y=f['position']['y']+o['y'], hw=0.75, hh=0.45, layers=(0,), drill=None))
            for bx, by, hw, hh in boxes:
                x, y = o['x']+bx, o['y']+by
                if turned:
                    hw, hh = hh, hw
                out.append(dict(net=q['net'], x=f['position']['x']+x*c+y*s, y=f['position']['y']-x*s+y*c, hw=hw, hh=hh,
                                layers=(0, 1) if g['drill'] else (0,), drill=g['drill'] and g['drill']['size']['x'], extra=g['shape'] == 'custom'))
    return out


def route(p, board, nid, ids):
    pads = board_pads(board)
    name = {v: k for k, v in nid.items()}
    widths = {nid[n]: w for n, w in WIDTH.items()}
    r = Router(W, H, pads, [(x, y, 2.7) for x, y in HOLES])
    count = {n: sum(q['net'] == n for q in pads) for n in name}
    tracks, vias = r.solve([n for n in name if name[n] != GND and count[n] > 1], widths, nid[GND])
    pt = lambda x, y: dict(x=round(x, 4), y=round(y, 4))
    todo = [dict(command='track.add', params=dict(net=n, layer=('F.Cu', 'B.Cu')[l], start=pt(x0, y0), end=pt(x1, y1), width=w))
            for n, l, x0, y0, x1, y1, w in tracks]
    todo += [dict(command='via.place', params=dict(net=n, position=pt(x, y), diameter=0.8, drill=0.4)) for n, x, y in vias]
    for i in range(0, len(todo), 128):
        p.tool('batch', commands=todo[i:i+128])
    m = 0.5
    for layer in ('F.Cu', 'B.Cu'):
        z = p.do('zone.place', net=nid[GND], layer=layer, outline=[pt(m, m), pt(W-m, m), pt(W-m, H-m), pt(m, H-m), pt(m, m)])
        p.do('zone.pour', id=z['result']['id'], pad_connect='relief', islands='remove', min_width=0.25)
    # Accepted on purpose: small parts sit under the XIAO, which stands on 8.5 mm sockets,
    # and VBAT is driven from the battery connector through F1 and Q1.
    fp = {f['component']: f['id'] for f in p.project()['board']['footprints']}
    under = [fp[ids[r]] for r in ('U2', 'C4', 'Q3', 'R3', 'C5', 'R4', 'R5', 'C6', 'R6', 'R7')]
    p.do('rules.exclude', code='courtyard_overlap', ids=under)
    p.do('rules.exclude', code='power_not_driven', ids=[nid['VBAT']])
    ck = p.tool('checks')
    (HERE/'checks.json').write_text(json.dumps(ck, indent=1))
    p.tool('save', path=str(HERE/'carrier.pcbcraft'))
    with tempfile.TemporaryDirectory() as tmp:
        p.tool('export', path=f'{tmp}/x.kicad_pcb', format='kicad_pcb')
        subprocess.run(['/usr/bin/python3', str(HERE/'kicad.py'), f'{tmp}/x.kicad_pcb'], check=True, stderr=subprocess.DEVNULL)
    (HERE/'BOM.csv').write_text(bom())
    print('PCBCraft checks:', {k: len(ck[k]) for k in ('airwires', 'drc', 'erc')})


def bom():
    rows = {}
    for ref, q in PARTS.items():
        rows.setdefault((q[3], q[2].split('/')[-1].lstrip('*'), q[8]), []).append(ref)
    f = io.StringIO()
    w = csv.writer(f)
    w.writerow(['Refs', 'Qty', 'Value', 'Footprint', 'Note'])
    for (val, fp, note), refs in rows.items():
        w.writerow([' '.join(refs), len(refs), val, fp, note])
    return f.getvalue()


def main():
    p = Pcb()
    p.do('project.rename', name='Spool holder scale carrier')
    p.do('board.resize', width=W, height=H)
    library(p)
    ids, nets = {}, {}
    for k, (ref, q) in enumerate(PARTS.items()):
        lib, sym, fp, val, x, y, rot, pins, note = q
        at = dict(x=30+(k % 6)*45, y=30+(k//6)*40)
        if lib:
            r = p.do('component.place_library', path=f'{SYM}{lib}.kicad_sym', symbol=sym, position=at, reference=ref, value=val)
        else:
            r = p.do('component.place_custom', name=sym, position=at, reference=ref, value=val)
        i = ids[ref] = r['result']['id']
        if fp[0] == '*':
            p.do('footprint.assign_custom', id=i, name=fp[1:])
        else:
            p.do('footprint.assign', id=i, path=f'{FP}{fp}.kicad_mod')
        if note:
            p.do('component.field', id=i, key='Note', value=note)
        for pin, net in pins.items():
            if net:
                nets.setdefault(net, []).append(dict(component=i, pin=str(pin)))
            else:
                p.do('pin.no_connect', pin=dict(component=i, pin=str(pin)))
    nid = {}
    for n, pins in nets.items():
        nid[n] = p.do('net.create', name=n)['result']['id']
        p.do('net.connect', net=nid[n], pins=pins)
    p.do('board.sync')
    fps = {f['component']: f for f in p.project()['board']['footprints']}
    for ref, q in PARTS.items():
        f = fps[ids[ref]]
        if q[6]:
            p.do('footprint.rotate', id=f['id'], degrees=q[6])
        p.do('footprint.move', id=f['id'], position=dict(x=q[4], y=q[5]))
    for x, y in HOLES:
        p.do('board.hole_place', position=dict(x=x, y=y), diameter=2.7)
    board = p.project()['board']
    if '--dump' in sys.argv:
        print(json.dumps(board['footprints'][1])[:2500], '\n', json.dumps([f for f in board['footprints'] if f['component'] == ids['U2']][0])[:1500])
        return
    route(p, board, nid, ids)


if __name__ == '__main__':
    main()
