"""World outline for the Map view: Natural Earth low-resolution shapefile (public domain) -> site/world.js. Usage: 08_world.py file.shp"""
import json, struct, sys, pathlib
b = pathlib.Path(sys.argv[1]).read_bytes(); i = 100; out = []
while i < len(b):
    n = struct.unpack('>i', b[i+4:i+8])[0]*2; r = b[i+8:i+8+n]; i += 8+n
    if struct.unpack('<i', r[:4])[0] != 5: continue
    parts, pts = struct.unpack('<2i', r[36:44]); st = [*struct.unpack(f'<{parts}i', r[44:44+4*parts]), pts]
    P = struct.unpack(f'<{2*pts}d', r[44+4*parts:44+4*parts+16*pts])
    rings = [[[round(P[2*k], 1), round(P[2*k+1], 1)] for k in range(a, z)] for a, z in zip(st, st[1:])]
    if min(p[1] for q in rings for p in q) < -61: continue   # Antarctica
    area = lambda q: sum(a[0]*c[1]-c[0]*a[1] for a, c in zip(q, q[1:]))   # clockwise rings (negative) are outlines, the rest are holes
    poly = []
    for q in rings:
        q = [p for k, p in enumerate(q) if not k or p != q[k-1]]
        if len(q) < 4: continue
        if area(q) < 0 or not poly: poly.append([q])
        else: poly[-1].append(q)
    out.append(poly)
pathlib.Path('site/world.js').write_text('window.WORLD='+json.dumps(out, separators=(',', ':'))+';')
print(len(out), 'countries', pathlib.Path('site/world.js').stat().st_size//1024, 'KB')
