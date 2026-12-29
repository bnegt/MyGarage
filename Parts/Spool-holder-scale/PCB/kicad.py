"""Loads the PCBCraft export in KiCad, refills the ground pours, runs DRC and writes gerbers.

PCBCraft's own gerbers are not used: they keep y pointing down, which would give a mirrored board.
Run with the Python that has pcbnew (/usr/bin/python3); build.py does this.
"""
import json, subprocess, sys, zipfile
from pathlib import Path
import pcbnew

HERE = Path(__file__).resolve().parent
src, out = Path(sys.argv[1]), HERE/'carrier.kicad_pcb'
# KiCad does not accept the export's "(filled yes)" directly under a zone
out.write_text(src.read_text().replace('(filled yes)', ''))
b = pcbnew.LoadBoard(str(out))
mm = pcbnew.FromMM
UNDER = {'C4', 'Q3', 'R3', 'C5', 'R4', 'R5', 'C6', 'R6', 'R7'}     # below the XIAO, too tight for side labels
REF_AT = dict(J1=(18.4, 40.8), J2=(8.7, 8.2), J3=(22.2, 8.2), J4=(35.6, 8.2), J5=(33, 21.2), J6=(8.7, 16.1), J7=(22.2, 16.1),
              F1=(23, 39.4), Q1=(30.5, 39.3), R1=(35.5, 40.3), C1=(17.2, 30.6), U1=(21.5, 29.9), C2=(27.5, 31), Q2=(41, 39.3),
              D1=(46.5, 39.7), R2=(50.8, 39.3), C3=(45.4, 13), R8=(39.6, 18.2), R9=(35.9, 28.6), U2=(49.5, 18.6))
for f in b.GetFootprints():
    f.Value().SetVisible(False)
    t, ref = f.Reference(), f.GetReference()
    t.SetTextSize(pcbnew.VECTOR2I(mm(0.8), mm(0.8)))
    t.SetTextThickness(mm(0.12))
    t.SetTextAngle(pcbnew.EDA_ANGLE(0, pcbnew.DEGREES_T))
    if ref in UNDER:
        t.SetVisible(False)
    elif ref in REF_AT:
        t.SetPosition(pcbnew.VECTOR2I(*map(mm, REF_AT[ref])))
# The export drops free holes and silkscreen text, so both are added here
sys.path.insert(0, str(HERE))
from build import HOLES
for i, (x, y) in enumerate(HOLES):
    h = pcbnew.FootprintLoad('/usr/share/kicad/footprints/MountingHole.pretty', 'MountingHole_2.7mm_M2.5')
    h.SetReference(f'H{i+1}')
    h.Reference().SetVisible(False)
    h.Value().SetVisible(False)
    h.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y)))
    b.Add(h)
for t, x, y in (('CELL L', 15, 8.2), ('CELL R', 28.5, 8.2), ('HX711 J1', 41.5, 8.2), ('OLED', 14.5, 16.1), ('BUTTONS', 28, 16.1),
                ('4xAA', 14, 37.6), ('+', 8.4, 40.8), ('HX711', 33, 34.6)):
    q = pcbnew.PCB_TEXT(b)
    q.SetText(t)
    q.SetLayer(pcbnew.F_SilkS)
    q.SetTextSize(pcbnew.VECTOR2I(mm(1), mm(1)))
    q.SetTextThickness(mm(0.15))
    q.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y)))
    b.Add(q)
for z in b.Zones():
    z.SetLocalClearance(pcbnew.FromMM(0.25))
    z.SetMinThickness(pcbnew.FromMM(0.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(pcbnew.FromMM(0.25))
    z.SetThermalReliefSpokeWidth(pcbnew.FromMM(0.4))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(str(out), b)


def cli(*a):
    r = subprocess.run(['kicad-cli', 'pcb', *map(str, a)], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f'kicad-cli {a[0]} failed: {r.stderr[-800:]}')


cli('drc', '--severity-all', '--format', 'json', '-o', HERE/'drc-kicad.json', out)
d = json.loads((HERE/'drc-kicad.json').read_text())
count = {}
for v in d['violations']:
    count[v['type'], v['severity']] = count.get((v['type'], v['severity']), 0)+1
print('KiCad DRC:', count, 'unconnected:', len(d['unconnected_items']))
cli('render', '--side', 'top', '-w', 1400, '--height', 1050, '-o', HERE.parent/'IMG/Carrier-PCB.png', out)
holes = sum(q.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH for f in b.GetFootprints() for q in f.Pads())
assert holes == 4 and not d['unconnected_items'] and not any(v['severity'] == 'error' for v in d['violations'])
g = HERE/'gerber'
g.mkdir(exist_ok=True)
cli('export', 'gerbers', '--layers', 'F.Cu,B.Cu,F.Mask,B.Mask,F.SilkS,F.Paste,Edge.Cuts', '-o', f'{g}/', out)
cli('export', 'drill', '-o', f'{g}/', out)
with zipfile.ZipFile(HERE/'carrier-gerber.zip', 'w', zipfile.ZIP_DEFLATED) as z:
    for f in sorted(g.iterdir()):
        z.write(f, f.name)
