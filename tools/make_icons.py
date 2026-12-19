"""Draws the Packmap icons (no dependencies). Run: python3 tools/make_icons.py"""
import struct, zlib, os

BG = (11, 13, 18)
DOTS = [  # x, y, radius (fractions of the icon), colour
    (0.50, 0.36, 0.115, (90, 162, 255)),
    (0.30, 0.64, 0.095, (255, 122, 209)),
    (0.70, 0.64, 0.095, (107, 230, 117)),
]

def render(size, scale=1.0):
    ss = 3
    rows = []
    for y in range(size):
        row = bytearray([0])
        for x in range(size):
            r = g = b = 0
            for sy in range(ss):
                for sx in range(ss):
                    px = ((x + (sx + .5) / ss) / size - .5) / scale + .5
                    py = ((y + (sy + .5) / ss) / size - .5) / scale + .5
                    c = BG
                    for dx, dy, rad, col in DOTS:
                        d = ((px - dx) ** 2 + (py - dy) ** 2) ** .5
                        if d < rad:
                            c = col if d < rad * .72 else (255, 255, 255)
                        elif d < rad * 1.9:
                            k = (1 - (d - rad) / (rad * .9)) ** 2 * .35
                            c = tuple(int(c[i] + (col[i] - c[i]) * k) for i in range(3))
                    r += c[0]; g += c[1]; b += c[2]
            n = ss * ss
            row += bytes((r // n, g // n, b // n))
        rows.append(bytes(row))
    raw = b''.join(rows)
    def chunk(tag, data):
        return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', size, size, 8, 2, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))

out = os.path.join(os.path.dirname(__file__), '..', 'icons')
for name, size, scale in [('icon-180.png', 180, 1.0), ('icon-192.png', 192, 1.0), ('icon-512.png', 512, 1.0), ('icon-maskable-512.png', 512, 0.72)]:
    with open(os.path.join(out, name), 'wb') as f:
        f.write(render(size, scale))
    print('wrote', name)
