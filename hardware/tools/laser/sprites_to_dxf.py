#!/usr/bin/env python3
"""Export the five E-ink ingredient icons as laser DXF tiles (10 x 10 mm).

Source: firmware/bench/eink/IngredientSprites.h (48x48, black|red = ink, as the
E-ink shows them in black/white mode). All icons use one shared crop (the
pixels that contain ink in any icon) and one scale, so the five tiles match.

DXF R12 (AC1009), units mm, layers:
  ENGRAVE (blue, 5): closed outlines of the icon pixels; fill/engrave these.
  CUT     (red, 1):  the 10 x 10 mm tile outline.
Pixel unions are traced into outlines (no overlapping squares), and every file is
checked by rasterising its polygons (even-odd) back onto the source pixels.

Usage: python3 -I hardware/tools/laser/sprites_to_dxf.py
"""
import os
import re
import struct
import sys
import zlib

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
SPRITES = os.path.join(ROOT, 'firmware', 'bench', 'eink', 'IngredientSprites.h')
OUT = os.path.join(ROOT, 'hardware', 'laser', 'ingredient_icons')
TILE_MM = 10.0     # square tile cut outline
ICON_MM = 9.0      # the shared crop is scaled to this; 0.5 mm border
SHEET_GAP_MM = 2.0
NAMES = ['protein', 'carb', 'vegetables', 'spice', 'oil']  # switches 1..5, left to right


def load_masks():
    text = open(SPRITES).read()

    def blocks(array):
        body = text[text.index(array):]
        found = re.findall(r'\{\s*/\*\s*(\w+)\s*\*/(.*?)\}', body, re.S)[:5]
        return [(name, [int(v, 16) for v in re.findall(r'0x[0-9A-Fa-f]{2}', data)]) for name, data in found]

    black, red = blocks('IngredientSpriteBlack'), blocks('IngredientSpriteRed')
    masks = []
    for (name, b), (_, r) in zip(black, red):
        assert len(b) == len(r) == 288, name
        masks.append((name.lower(), [[((b[y * 6 + x // 8] | r[y * 6 + x // 8]) >> (7 - x % 8)) & 1
                                       for x in range(48)] for y in range(48)]))
    return masks


def trace(mask):
    """Closed lattice loops (y up) around the filled pixels; holes come out reversed."""
    h = len(mask)
    edges = {}

    def toggle(a, b):
        if (b, a) in edges:
            del edges[(b, a)]
        else:
            edges[(a, b)] = True

    for y, row in enumerate(mask):
        for x, v in enumerate(row):
            if v:
                yb, yt = h - y - 1, h - y   # pixel spans x..x+1, yb..yt (y up)
                for a, b in (((x, yb), (x + 1, yb)), ((x + 1, yb), (x + 1, yt)),
                             ((x + 1, yt), (x, yt)), ((x, yt), (x, yb))):
                    toggle(a, b)
    out = {}
    for a, b in edges:
        out.setdefault(a, []).append(b)
    loops = []
    while out:
        start = next(iter(out))
        loop, prev, cur = [start], None, start
        while True:
            nexts = out[cur]
            if len(nexts) > 1 and prev is not None:
                # Pinch vertex (diagonal pixels): turn left to stay on the same pixel group.
                dx, dy = cur[0] - prev[0], cur[1] - prev[1]
                left = (cur[0] - dy, cur[1] + dx)
                nxt = left if left in nexts else nexts[0]
            else:
                nxt = nexts[0]
            nexts.remove(nxt)
            if not nexts:
                del out[cur]
            prev, cur = cur, nxt
            if cur == start and (start not in out or prev is not None and len(loop) > 2 and cur == loop[0]):
                break
            loop.append(cur)
        loops.append(simplify(loop))
    return loops


def simplify(loop):
    pts = []
    n = len(loop)
    for i in range(n):
        a, b, c = loop[i - 1], loop[i], loop[(i + 1) % n]
        if (b[0] - a[0]) * (c[1] - b[1]) != (b[1] - a[1]) * (c[0] - b[0]):
            pts.append(b)
    return pts


def smooth_loop(loop, sigma=1.2, chaikin_passes=2):
    """Curved version of a pixel loop (does not follow the pixels exactly):
    edge-step midpoints turn 1-px stairs into diagonals, a circular Gaussian over
    arc length removes the remaining stair wobble, Chaikin passes round it off."""
    import math
    pts = []
    for i in range(len(loop)):
        (x1, y1), (x2, y2) = loop[i], loop[(i + 1) % len(loop)]
        steps = int(abs(x2 - x1) + abs(y2 - y1))
        pts += [(x1 + (x2 - x1) * (k + 0.5) / steps, y1 + (y2 - y1) * (k + 0.5) / steps) for k in range(steps)]
    n = len(pts)
    sigma = min(sigma, n / 6.0)
    r = max(1, int(3 * sigma))
    w = [math.exp(-k * k / (2 * sigma * sigma)) for k in range(-r, r + 1)]
    total = sum(w)
    pts = [(sum(w[k + r] * pts[(i + k) % n][0] for k in range(-r, r + 1)) / total,
            sum(w[k + r] * pts[(i + k) % n][1] for k in range(-r, r + 1)) / total) for i in range(n)]
    for _ in range(chaikin_passes):
        out = []
        for i in range(len(pts)):
            (ax, ay), (bx, by) = pts[i], pts[(i + 1) % len(pts)]
            out += [(0.75 * ax + 0.25 * bx, 0.75 * ay + 0.25 * by), (0.25 * ax + 0.75 * bx, 0.25 * ay + 0.75 * by)]
        pts = out
    return pts


def bridge_diagonals(mask):
    """Add one pixel at every diagonal-only joint so thin strokes are 4-connected;
    otherwise smoothing pulls the pieces of a 1-px stroke apart at those corners."""
    m = [row[:] for row in mask]
    changed = True
    while changed:
        changed = False
        for y in range(len(m) - 1):
            for x in range(len(m[0]) - 1):
                a, b, c, d = m[y][x], m[y][x + 1], m[y + 1][x], m[y + 1][x + 1]
                if a and d and not b and not c:
                    m[y][x + 1] = 1; changed = True
                elif b and c and not a and not d:
                    m[y][x] = 1; changed = True
    return m


def crossings(loops):
    """Count proper segment intersections within/between loops (0 = clean)."""
    segs = [(loop[i], loop[(i + 1) % len(loop)], li, i, len(loop)) for li, loop in enumerate(loops) for i in range(len(loop))]

    def orient(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    count = 0
    for i in range(len(segs)):
        a, b, la, ia, na = segs[i]
        for j in range(i + 1, len(segs)):
            c, d, lb, ib, nb = segs[j]
            if la == lb and (abs(ia - ib) <= 1 or abs(ia - ib) == na - 1):
                continue  # neighbours share an endpoint
            if (orient(a, b, c) > 0) != (orient(a, b, d) > 0) and (orient(c, d, a) > 0) != (orient(c, d, b) > 0):
                count += 1
    return count


def render(loops, x0, y0, size, zoom):
    """Even-odd scanline raster of loops over the crop, top row first."""
    rows = []
    for py in range(size * zoom):
        ly = y0 + size - (py + 0.5) / zoom
        xs = []
        for loop in loops:
            for i in range(len(loop)):
                (x1, y1), (x2, y2) = loop[i], loop[(i + 1) % len(loop)]
                if (y1 > ly) != (y2 > ly):
                    xs.append(x1 + (ly - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        row = [255] * (size * zoom)
        for a, b in zip(xs[0::2], xs[1::2]):
            for px in range(max(0, int((a - x0) * zoom + 0.5)), min(size * zoom, int((b - x0) * zoom + 0.5))):
                row[px] = 0
        rows.append(row)
    return rows


def inside(loops, px, py):
    hit = False
    for loop in loops:
        n = len(loop)
        for i in range(n):
            (x1, y1), (x2, y2) = loop[i], loop[(i + 1) % n]
            if (y1 > py) != (y2 > py) and px < x1 + (py - y1) * (x2 - x1) / (y2 - y1):
                hit = not hit
    return hit


def dxf(entities):
    def g(code, value):
        return '%d\n%s\n' % (code, value)
    s = g(0, 'SECTION') + g(2, 'HEADER') + g(9, '$ACADVER') + g(1, 'AC1009')
    s += g(9, '$INSUNITS') + g(70, 4) + g(9, '$MEASUREMENT') + g(70, 1) + g(0, 'ENDSEC')
    s += g(0, 'SECTION') + g(2, 'TABLES') + g(0, 'TABLE') + g(2, 'LAYER') + g(70, 2)
    for name, color in (('ENGRAVE', 5), ('CUT', 1)):
        s += g(0, 'LAYER') + g(2, name) + g(70, 0) + g(62, color) + g(6, 'CONTINUOUS')
    s += g(0, 'ENDTAB') + g(0, 'ENDSEC') + g(0, 'SECTION') + g(2, 'ENTITIES')
    for layer, pts in entities:
        s += g(0, 'POLYLINE') + g(8, layer) + g(66, 1) + g(10, 0.0) + g(20, 0.0) + g(30, 0.0) + g(70, 1)
        for x, y in pts:
            s += g(0, 'VERTEX') + g(8, layer) + g(10, '%.4f' % x) + g(20, '%.4f' % y) + g(30, 0.0)
        s += g(0, 'SEQEND') + g(8, layer)
    return s + g(0, 'ENDSEC') + g(0, 'EOF')


def tile_entities(loops, crop, ox):
    scale = ICON_MM / crop['size']
    border = (TILE_MM - ICON_MM) / 2
    ents = [('CUT', [(ox, 0.0), (ox + TILE_MM, 0.0), (ox + TILE_MM, TILE_MM), (ox, TILE_MM)])]
    for loop in loops:
        ents.append(('ENGRAVE', [(ox + border + (x - crop['x0']) * scale,
                                  border + (y - crop['y0']) * scale) for x, y in loop]))
    return ents


def png(path, rows):
    raw = b''.join(b'\x00' + bytes(r) for r in rows)
    def chunk(t, d):
        return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    with open(path, 'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', len(rows[0]), len(rows), 8, 0, 0, 0, 0))
                + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))


def main():
    masks = load_masks()
    assert [m[0] for m in masks] == NAMES, [m[0] for m in masks]
    xs = [x for _, m in masks for y in range(48) for x in range(48) if m[y][x]]
    ys = [y for _, m in masks for y in range(48) for x in range(48) if m[y][x]]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    size = max(x1 - x0 + 1, y1 - y0 + 1)
    cx, cy = (x0 + x1 + 1) / 2, (y0 + y1 + 1) / 2
    # Shared square crop in lattice units (y up), centred on the union of all ink.
    crop = {'size': size, 'x0': cx - size / 2, 'y0': (48 - cy) - size / 2}
    os.makedirs(OUT, exist_ok=True)
    sheet, preview_rows = [], None
    zoom = 6
    for i, (name, mask) in enumerate(masks):
        loops = trace(mask)
        # Verify: the polygons reproduce every source pixel exactly (even-odd).
        for y in range(48):
            for x in range(48):
                assert inside(loops, x + 0.5, (48 - y - 1) + 0.5) == bool(mask[y][x]), (name, x, y)
        path = os.path.join(OUT, 'icon_%d_%s.dxf' % (i + 1, name))
        open(path, 'w').write(dxf(tile_entities(loops, crop, 0.0)))
        sheet += tile_entities(loops, crop, i * (TILE_MM + SHEET_GAP_MM))
        # Preview rendered from the traced polygons, one tile per icon.
        tile = []
        for py in range(size * zoom):
            ly = crop['y0'] + size - (py + 0.5) / zoom
            tile.append([0 if inside(loops, crop['x0'] + (px + 0.5) / zoom, ly) else 255
                         for px in range(size * zoom)])
        pad = 12
        tile = [[255] * pad + r + [255] * pad for r in tile]
        preview_rows = tile if preview_rows is None else [a + b for a, b in zip(preview_rows, tile)]
        print('%-28s %3d outlines, %4d vertices' % (os.path.basename(path), len(loops), sum(map(len, loops))))
    open(os.path.join(OUT, 'ingredient_icons_sheet.dxf'), 'w').write(dxf(sheet))
    blank = [255] * len(preview_rows[0])
    png(os.path.join(OUT, 'preview.png'), [blank] * 12 + preview_rows + [blank] * 12)
    print('crop %d px -> %.1f mm (%.4f mm per pixel), tile %.0f mm; all icons verified pixel-exact'
          % (size, ICON_MM, ICON_MM / size, TILE_MM))

    # Curved variants. --smooth-all uses the per-icon settings chosen by eye
    # (thin strokes need gentle smoothing; the oil spout needs diagonal bridging).
    # --smooth NAME... [--sigma S] [--bridge] experiments with one setting.
    chosen = {'protein': (3.0, False), 'carb': (1.0, False), 'vegetables': (1.5, False),
              'spice': (3.0, False), 'oil': (1.5, True)}
    jobs = []
    if '--smooth-all' in sys.argv:
        jobs = [(name,) + chosen[name] for name in NAMES]
    elif '--smooth' in sys.argv:
        sigma = float(sys.argv[sys.argv.index('--sigma') + 1]) if '--sigma' in sys.argv else 3.0
        jobs = [(a, sigma, '--bridge' in sys.argv) for a in sys.argv[sys.argv.index('--smooth') + 1:] if a in NAMES]
    smooth_sheet, smooth_rows = [], None
    for name, sigma, bridge in jobs:
        if True:
            i = NAMES.index(name)
            mask = masks[i][1]
            if bridge:
                mask = bridge_diagonals(mask)
            loops = [smooth_loop(loop, sigma) for loop in trace(mask)]
            bad = crossings(loops)
            assert bad == 0, '%s: smoothed outlines cross (%d)' % (name, bad)
            match = sum(inside(loops, x + 0.5, (48 - y - 1) + 0.5) == bool(mask[y][x])
                        for y in range(48) for x in range(48)) / (48 * 48)
            path = os.path.join(OUT, 'icon_%d_%s_smooth.dxf' % (i + 1, name))
            open(path, 'w').write(dxf(tile_entities(loops, crop, 0.0)))
            pixel = render(trace(mask), crop['x0'], crop['y0'], size, 8)
            curved = render(loops, crop['x0'], crop['y0'], size, 8)
            gap = [[255] * 24 for _ in pixel]
            rows = [[255] * 24 + a + g + b + [255] * 24 for a, g, b in zip(pixel, gap, curved)]
            blank = [255] * len(rows[0])
            png(os.path.join(OUT, 'preview_%s_smooth.png' % name), [blank] * 16 + rows + [blank] * 16)
            print('%-28s %3d curves, %4d vertices, no crossings, %.1f%% of pixels unchanged (sigma %.1f%s)'
                  % (os.path.basename(path), len(loops), sum(map(len, loops)), 100 * match,
                     sigma, ', bridged' if bridge else ''))
            smooth_sheet += tile_entities(loops, crop, i * (TILE_MM + SHEET_GAP_MM))
            tile = [[255] * 12 + r + [255] * 12 for r in curved]
            smooth_rows = tile if smooth_rows is None else [a + b for a, b in zip(smooth_rows, tile)]
    if '--smooth-all' in sys.argv:
        open(os.path.join(OUT, 'ingredient_icons_smooth_sheet.dxf'), 'w').write(dxf(smooth_sheet))
        blank = [255] * len(smooth_rows[0])
        png(os.path.join(OUT, 'preview_smooth.png'), [blank] * 12 + smooth_rows + [blank] * 12)
        print('ingredient_icons_smooth_sheet.dxf: all five curved tiles, %.0f mm apart' % SHEET_GAP_MM)


if __name__ == '__main__':
    sys.exit(main())
