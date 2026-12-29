"""Compares pad nets in the finished KiCad board with PARTS in build.py. Run with /usr/bin/python3."""
import pcbnew
from pathlib import Path
from build import PARTS
b = pcbnew.LoadBoard(str(Path(__file__).with_name('carrier.kicad_pcb')))
real = {(f.GetReference(), q.GetNumber()): q.GetNetname() for f in b.GetFootprints() for q in f.Pads() if q.GetNumber() and f.GetReference()[0] != 'H'}
want = {(r, str(k)): v or '' for r, q in PARTS.items() for k, v in q[7].items()}
bad = {k: (want.get(k), real.get(k)) for k in want.keys() | real.keys() if want.get(k) != real.get(k)}
print(f'{len(want)} pads compared, {len(bad)} differ', bad or '')
raise SystemExit(bool(bad))
