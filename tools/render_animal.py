#!/usr/bin/env python3
"""Turn an animal's animated SVG (tools/animals/NAME.svg) into the small animation files the app plays:
animals/NAME-walk.webp and NAME-sit.webp (looping), NAME-rise.webp and NAME-settle.webp (standing up and sitting down,
played once) and NAME-still.webp (one frame, for offline people). These are SMALL px square, for map pins and lists.
NAME-walk-lg, -sit-lg, -rise-lg, -settle-lg and -still-lg.webp are LARGE px, for the one-person card and the icon picker's preview.

The SVGs are far too detailed to animate live on a phone, so each frame is drawn once here with headless Chrome.
Usage: python3 tools/render_animal.py wolf [dog ...]      Needs Google Chrome, ImageMagick (magick) and img2webp.
"""
import pathlib, re, subprocess, sys, tempfile

root = pathlib.Path(__file__).resolve().parent.parent
PX, COLS = 240, 4             # capture size in pixels; frames captured per screenshot
SMALL, LARGE = 96, 168        # sizes written: pins draw at 34 px and the card at 56 px, so about 3x for sharp phone screens
WALK_FPS, SIT_FPS = 16, 10
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'

def render(name):
    svg = (root / 'tools' / 'animals' / f'{name}.svg').read_text(encoding='utf-8')
    walk_s = float(re.search(r'data-walk="([\d.]+)"', svg).group(1))
    sit_s = float(re.search(r'data-sit="([\d.]+)"', svg).group(1))
    rise_s = float(re.search(r'data-rise="([\d.]+)"', svg).group(1))
    nw, ns, nr = round(walk_s * WALK_FPS), round(sit_s * SIT_FPS), round(rise_s * WALK_FPS)
    frames = ([('moving', walk_s * 1000 * i / nw) for i in range(nw)] + [('still', sit_s * 1000 * i / ns) for i in range(ns)]
              + [('rising', rise_s * 1000 * i / (nr - 1)) for i in range(nr)])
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
</style>{cells}<script>
for (const c of document.querySelectorAll('div')) for (const a of c.getAnimations({{ subtree: true }})) {{ a.pause(); a.currentTime = +c.dataset.t; }}
</script>'''
            page = tmp / f'row{r}.html'; page.write_text(html, encoding='utf-8')
            shot = tmp / f'row{r}.png'
            subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1',
                            '--default-background-color=00000000', '--run-all-compositor-stages-before-draw', '--virtual-time-budget=4000',
                            f'--screenshot={shot}', f'--window-size={PX * len(row)},{PX + 40}',
                            f'file://{page}'], check=True, capture_output=True, timeout=300)
            # The window is taller than a frame so nothing sits on its bottom edge, where Chrome can leave a strip unpainted.
            subprocess.run(['magick', str(shot), '-crop', f'{PX * len(row)}x{PX}+0+0', '+repage', '-crop', f'{PX}x{PX}', '+repage',
                            str(tmp / f'f{r:04d}_%02d.png')], check=True)
            pngs += sorted(tmp.glob(f'f{r:04d}_*.png'))[:len(row)]
        for f in pngs:   # every frame has a ground shadow, so an empty bottom strip means a bad capture
            alpha = subprocess.run(['magick', str(f), '-crop', f'{PX}x{PX // 6}+0+{PX - PX // 6}', '-alpha', 'extract', '-format', '%[fx:mean]', 'info:'],
                                   check=True, capture_output=True, text=True).stdout
            if float(alpha) < .002: sys.exit(f'{name}: frame {f.name} lost its bottom strip; run again')
        def sized(files, px):
            # Scale each captured frame down once; a sharp downscale keeps the outlines crisp at the size drawn.
            d = tmp / f's{px}'; d.mkdir(exist_ok=True)
            subprocess.run(['magick', 'mogrify', '-path', str(d), '-filter', 'Lanczos', '-resize', f'{px}x{px}', *map(str, files)], check=True)
            return [d / f.name for f in files]
        def anim(files, ms, dest, loop=0, hold=0):
            # hold: keep the last frame up this long (ms), so a play-once move never snaps back to its first frame
            # while the page is still switching to the next animation.
            args = ['-d', str(round(ms)), *map(str, files)]
            if hold: args = ['-d', str(round(ms)), *map(str, files[:-1]), '-d', str(hold), str(files[-1])]
            subprocess.run(['img2webp', '-loop', str(loop), '-lossy', '-q', '72', '-m', '6', '-min_size', *args, '-o', str(dest)],
                           check=True, capture_output=True)
        for px, tag in ((SMALL, ''), (LARGE, '-lg')):
            f = sized(pngs, px)
            anim(f[:nw], walk_s * 1000 / nw, out / f'{name}-walk{tag}.webp')
            anim(f[nw:nw + ns], sit_s * 1000 / ns, out / f'{name}-sit{tag}.webp')
            subprocess.run(['cwebp', '-quiet', '-q', '80', str(f[nw]), '-o', str(out / f'{name}-still{tag}.webp')], check=True)
            rise = f[nw + ns:]   # large: the icon picker's preview plays sit, stand up, walk, sit down
            anim(rise, rise_s * 1000 / nr, out / f'{name}-rise{tag}.webp', loop=1, hold=5000)
            anim(rise[::-1], rise_s * 1000 / nr, out / f'{name}-settle{tag}.webp', loop=1, hold=5000)
    for k in ('walk', 'sit', 'rise', 'settle', 'still', 'walk-lg', 'sit-lg', 'rise-lg', 'settle-lg', 'still-lg'):
        f = out / f'{name}-{k}.webp'; print(f'{f.relative_to(root)}  {f.stat().st_size // 1024} KB')

for n in sys.argv[1:]:
    render(n)
