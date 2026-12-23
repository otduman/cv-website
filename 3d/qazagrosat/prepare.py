"""Real input for the QazAgroSat film: one 21 x 21 km survey square of the 2026 season.

Reads the QazAgroSat project (never changes it) and writes two files to data/:
photo.png (Sentinel-2 true colour) and fields.json (field shapes and crop group only, no owners).
Run: python 3d/qazagrosat/prepare.py
"""
import csv, json, math, os
import numpy as np, tifffile
from PIL import Image
from shapely.geometry import shape, box, Polygon
from shapely import transform

SQUARE = 'C:/Programming Projects/qaz-agro-sat/data/tayynsha/E560N5960/'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
DAY = '2026-07-15'
X0, Y1, SIZE = 560160.0, 5979940.0, 21600      # the square's north-west corner (UTM 42N) and side, metres


def utm42(xy):
    a, f, k0 = 6378137.0, 1 / 298.257223563, .9996
    e2 = f * (2 - f); ep = e2 / (1 - e2)
    lon, la = np.radians(xy[:, 0]), np.radians(xy[:, 1])
    n = a / np.sqrt(1 - e2 * np.sin(la) ** 2); t = np.tan(la) ** 2; c = ep * np.cos(la) ** 2; A = np.cos(la) * (lon - math.radians(69))
    m = a * ((1 - e2 / 4 - 3 * e2**2 / 64 - 5 * e2**3 / 256) * la - (3 * e2 / 8 + 3 * e2**2 / 32 + 45 * e2**3 / 1024) * np.sin(2 * la)
             + (15 * e2**2 / 256 + 45 * e2**3 / 1024) * np.sin(4 * la) - (35 * e2**3 / 3072) * np.sin(6 * la))
    x = k0 * n * (A + (1 - t + c) * A**3 / 6 + (5 - 18 * t + t * t + 72 * c - 58 * ep) * A**5 / 120) + 500000
    y = k0 * (m + n * np.tan(la) * (A * A / 2 + (5 - t + 9 * c + 4 * c * c) * A**4 / 24 + (61 - 58 * t + t * t + 600 * c - 330 * ep) * A**6 / 720))
    return np.column_stack([x, y])


group = {r['field']: r['group'] for r in csv.DictReader(open(SQUARE + 'crops-2026-v2-l1.csv', encoding='utf8'))}
frame = box(X0, Y1 - SIZE, X0 + SIZE, Y1)
norm = lambda ring: [[round((x - X0) / SIZE - .5, 5), round((y - Y1) / SIZE + .5, 5)] for x, y in ring.coords[:-1]]
out = []
for f in json.load(open(SQUARE + 'fields-2026-l1.geojson', encoding='utf8'))['features']:
    g = group.get(f['properties']['id'])
    if not g: continue
    s = transform(shape(f['geometry']), utm42).buffer(0).intersection(frame).buffer(-45).buffer(20).simplify(14)
    for p in getattr(s, 'geoms', [s]):
        if p.is_empty or p.area < 120000: continue
        out.append({'group': g, 'outline': norm(p.exterior), 'holes': [norm(h) for h in p.interiors if Polygon(h).area > 25000]})
json.dump(out, open(os.path.join(OUT, 'fields.json'), 'w'))

row = next(r for r in csv.DictReader(open(SQUARE + 'season-2026/index.csv', encoding='utf8')) if r['date'] == DAY)
n = SIZE // 10
a = np.stack([tifffile.imread(f'{SQUARE}season-2026/{DAY}/{b}.tif')[:n, :n] * float(row['scale']) + float(row['offset']) for b in ('red', 'green', 'blue')], -1)
a = np.clip((a - .018) / (.2 - .018), 0, 1) ** (1 / 1.25)
Image.fromarray((a * 255).astype('uint8')).save(os.path.join(OUT, 'photo.png'))
print(len(out), 'field pieces,', n, 'px photo')
