#!/usr/bin/env python3
"""Turn an animal's animated SVG (tools/animals/NAME.svg) into the small animation files the app plays:
animals/NAME-walk.webp, animals/NAME-sit.webp (looping) and animals/NAME-still.webp (one frame, for offline people).

The SVGs are far too detailed to animate live on a phone, so each frame is drawn once here with headless Chrome.
Usage: python3 tools/render_animal.py wolf [dog ...]      Needs Google Chrome, ImageMagick (magick) and img2webp.
"""
import pathlib, re, subprocess, sys, tempfile

root = pathlib.Path(__file__).resolve().parent.parent
PX, COLS = 160, 12            # frame size in pixels; frames per row on the capture sheet
WALK_FPS, SIT_FPS = 16, 10
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'

def render(name):
    svg = (root / 'tools' / 'animals' / f'{name}.svg').read_text(encoding='utf-8')
    walk_s = float(re.search(r'data-walk="([\d.]+)"', svg).group(1))
    sit_s = float(re.search(r'data-sit="([\d.]+)"', svg).group(1))
    nw, ns = round(walk_s * WALK_FPS), round(sit_s * SIT_FPS)
    frames = [('moving', walk_s * 1000 * i / nw) for i in range(nw)] + [('still', sit_s * 1000 * i / ns) for i in range(ns)]
    out = root / 'animals'; out.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        # The SVG is big, so capture a row of frames at a time rather than one enormous page.
        pngs = []
        for r in range(0, len(frames), COLS):
            row = frames[r:r + COLS]
            cells = ''.join(f'<div class="{pose}" data-t="{t:.1f}">{svg}</div>' for pose, t in row)
            html = f'''<!doctype html><meta charset="utf-8"><style>
html, body {{ margin: 0; background: transparent; }} body {{ display: flex; }}
div {{ width: {PX}px; height: {PX}px; flex: none; overflow: hidden; }} svg {{ width: 100%; height: 100%; display: block; }}
.an .walk {{ display: none; }} .moving .an .walk {{ display: inline; }} .moving .an .sit {{ display: none; }}
</style>{cells}<script>
for (const c of document.querySelectorAll('div')) for (const a of c.getAnimations({{ subtree: true }})) {{ a.pause(); a.currentTime = +c.dataset.t; }}
</script>'''
            page = tmp / f'row{r}.html'; page.write_text(html, encoding='utf-8')
            shot = tmp / f'row{r}.png'
            subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1',
                            '--default-background-color=00000000', f'--screenshot={shot}', f'--window-size={PX * len(row)},{PX}',
                            f'file://{page}'], check=True, capture_output=True, timeout=300)
            subprocess.run(['magick', str(shot), '-crop', f'{PX}x{PX}', '+repage', str(tmp / f'f{r:04d}_%02d.png')], check=True)
            pngs += sorted(tmp.glob(f'f{r:04d}_*.png'))[:len(row)]
        def anim(files, ms, dest):
            subprocess.run(['img2webp', '-loop', '0', '-lossy', '-q', '72', '-m', '6', '-min_size', '-d', str(round(ms)), *map(str, files), '-o', str(dest)],
                           check=True, capture_output=True)
        anim(pngs[:nw], walk_s * 1000 / nw, out / f'{name}-walk.webp')
        anim(pngs[nw:], sit_s * 1000 / ns, out / f'{name}-sit.webp')
        subprocess.run(['cwebp', '-quiet', '-q', '80', str(pngs[nw]), '-o', str(out / f'{name}-still.webp')], check=True)
    for k in ('walk', 'sit', 'still'):
        f = out / f'{name}-{k}.webp'; print(f'{f.relative_to(root)}  {f.stat().st_size // 1024} KB')

for n in sys.argv[1:]:
    render(n)
