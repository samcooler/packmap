#!/usr/bin/env python3
"""Render a contact sheet for animal characters so they can be checked by eye.

Usage: python3 tools/animal_sheet.py OUT.png wolf [dog ...]
Each row: four frozen frames of the walk, two of the sit (large), then both at real map size in a ring.
Needs Google Chrome installed (used headless).
"""
import os, pathlib, subprocess, sys, tempfile

BIG = int(os.environ.get('BIG', 180))   # size of the large frames, in px
WALK = [float(x) for x in os.environ.get('WALK', '0,.3,.6,.9').split(',')]   # moments (s) to freeze the walk at
SIT = [float(x) for x in os.environ.get('SIT', '0,5.5').split(',')]
RISE = [float(x) for x in os.environ.get('RISE', '').split(',') if x]   # moments in the stand-up move

root = pathlib.Path(__file__).resolve().parent.parent
out, names = pathlib.Path(sys.argv[1]).resolve(), sys.argv[2:]
rows = []
for n in names:
    svg = (root / 'tools' / 'animals' / f'{n}.svg').read_text(encoding='utf-8')
    cells = []
    for pose, delays in (('moving', WALK), ('still', SIT), ('rising', RISE)):
        for d in delays:
            cells.append(f'<div class="cell {pose}" style="--d:-{d}s"><div class="big">{svg}</div><small>{pose} @{d}s</small></div>')
    for pose in ('moving', 'still'):
        cells.append(f'<div class="cell {pose}" style="--d:-.2s"><span class="av">{svg}</span><span class="av sm">{svg}</span><small>{pose} real size</small></div>')
    rows.append(f'<h3>{n}</h3><div class="row">{"".join(cells)}</div>')
css = (root / 'style.css').read_text(encoding='utf-8')
html = f"""<!doctype html><meta charset="utf-8"><style>{css}
html, body {{ height: auto; overflow: visible; }}
body {{ background: #120d22; color: #ddd; font: 12px sans-serif; padding: 10px; margin: 0; }}
h3 {{ margin: 6px 0 2px; }} .row {{ display: flex; gap: 8px; align-items: flex-end; }}
.cell {{ display: flex; flex-direction: column; align-items: center; gap: 4px; --c: #b98cff; }}
.big {{ width: {BIG}px; height: {BIG}px; border-radius: 50%; background: #170f2c; outline: 1px solid #4b3a86; }}
.big svg {{ width: 100%; height: 100%; }}
</style>{"".join(rows)}
<script>
// Freeze every animation at its cell's moment, keeping each part's own phase offset.
for (const cell of document.querySelectorAll('.cell')) {{
  const t = -parseFloat(getComputedStyle(cell).getPropertyValue('--d')) * 1000;
  for (const a of cell.getAnimations({{ subtree: true }})) {{ a.pause(); a.currentTime = t; }}
}}
</script>"""
with tempfile.NamedTemporaryFile('w', suffix='.html', delete=False, encoding='utf-8') as f:
    f.write(html)
subprocess.run(['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '--headless=new', '--disable-gpu', '--hide-scrollbars',
                f'--screenshot={out}', f'--window-size={(BIG + 10) * (len(WALK) + len(SIT) + len(RISE)) + 260},{20 + (BIG + 70) * len(names)}', f'file://{f.name}'],
               check=True, capture_output=True, timeout=120)
print(out)
