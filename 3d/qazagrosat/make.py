"""QazAgroSat loop: a satellite glides over a real survey square; the fields rise and take their crop colour as it passes,
and settle again on the way back.  blender -b --factory-startup -P 3d/qazagrosat/make.py -- OUT_DIR W H SAMPLES FRAMES [list]"""
import bpy, sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from studio import *

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
run = begin()
CROP = {'short season': 'eec06a', 'yellow flowers': 'ffe428', 'long season': '2a78cf', 'perennial grass': '7fb64a'}


# ---------- land ----------
def nodes(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    new = lambda kind, **v: _set(nt.nodes.new('ShaderNode' + kind), v)
    return m, nt, new, nt.nodes['Principled BSDF'], (lambda a, b: nt.links.new(a, b))


def _set(n, v):
    for k, x in v.items(): setattr(n, k, x)
    return n


photo = bpy.data.images.load(os.path.join(DATA, 'photo.png'))
scanners = []                                  # value nodes holding the scan line's place, set for each frame


def photo_nodes(new, ln):
    g = new('NewGeometry'); mp = new('Mapping'); mp.inputs['Scale'].default_value = (.5, .5, 1); mp.inputs['Location'].default_value = (.5, .5, 0)
    im = new('TexImage', image=photo, interpolation='Cubic'); ln(g.outputs['Position'], mp.inputs[0]); ln(mp.outputs[0], im.inputs[0]); return g, im


def scanned(new, ln, g, width):
    """1 where the scan line has passed, 0 ahead of it"""
    s = new('SeparateXYZ'); ln(g.outputs['Position'], s.inputs[0]); v = new('Value'); scanners.append(v)
    d = new('Math', operation='SUBTRACT'); ln(v.outputs[0], d.inputs[0]); ln(s.outputs[0], d.inputs[1])
    r = new('MapRange'); r.inputs[1].default_value = 0; r.inputs[2].default_value = width; ln(d.outputs[0], r.inputs[0]); return r.outputs[0]


m, nt, new, b, ln = nodes('land'); g, im = photo_nodes(new, ln)
hs = new('HueSaturation'); hs.inputs['Saturation'].default_value = 1.05; hs.inputs['Value'].default_value = 1.25; ln(im.outputs[0], hs.inputs['Color']); ln(hs.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .85
land = m
LAND = TOP + .03
bpy.ops.mesh.primitive_plane_add(size=2, location=(0, 0, LAND)); top = bpy.context.object; top.data.materials.append(land)
box((2, 2, .0295), (0, 0, TOP), paint('edge', INK), 0)


def crop_material(name, colour):
    m, nt, new, b, ln = nodes(name); g, im = photo_nodes(new, ln); on = scanned(new, ln, g, .05)
    bw = new('RGBToBW'); ln(im.outputs[0], bw.inputs[0]); r = new('MapRange'); r.inputs[1].default_value = .04; r.inputs[2].default_value = .22; r.inputs[3].default_value = .42; r.inputs[4].default_value = 1.3; ln(bw.outputs[0], r.inputs[0])
    tint = new('Mix', data_type='RGBA', blend_type='MULTIPLY'); tint.inputs[0].default_value = 1; tint.inputs[6].default_value = linear(colour); ln(r.outputs[0], tint.inputs[7])
    hs = new('HueSaturation'); hs.inputs['Saturation'].default_value = 1.05; hs.inputs['Value'].default_value = 1.25; ln(im.outputs[0], hs.inputs['Color'])
    mx = new('Mix', data_type='RGBA'); ln(on, mx.inputs[0]); ln(hs.outputs[0], mx.inputs[6]); ln(tint.outputs[2], mx.inputs[7]); ln(mx.outputs[2], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .7
    return m


mats = {k: crop_material(k, c) for k, c in CROP.items()}
fields = []
for f in json.load(open(os.path.join(DATA, 'fields.json'))):
    c = bpy.data.curves.new('field', 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.bevel_depth = .0016; c.bevel_resolution = 1; c.extrude = .01
    for ring in [f['outline']] + f['holes']:
        s = c.splines.new('POLY'); s.points.add(len(ring) - 1); s.use_cyclic_u = True
        for p, (x, y) in zip(s.points, ring): p.co = (x * 2, y * 2, 0, 1)
    c.materials.append(mats[f['group']]); o = link(bpy.data.objects.new('field', c))
    fields.append((o, sum(p[0] for p in f['outline']) / len(f['outline']) * 2, {'short season': .016, 'yellow flowers': .034, 'long season': .026, 'perennial grass': .01}[f['group']]))


# ---------- satellite: a few simple shapes ----------
craft = empty('craft'); white, blue, gold, ink = paint('white', WHITE, .35), paint('blue', '1a4fa3', .25), paint('gold', GOLD, .3), paint('ink', INK, .3)
box((.2, .2, .26), (0, 0, -.13), white, .03, craft); box((.206, .206, .05), (0, 0, -.02), gold, .012, craft); disc(.066, .07, (0, 0, -.185), ink, .012, craft); disc(.045, .02, (0, 0, -.195), blue, .006, craft)
for side in (-1, 1):
    box((.12, .022, .022), (side * .15, 0, -.011), white, .006, craft)
    for k in range(3):
        x = side * (.29 + k * .185); box((.175, .27, .014), (x, 0, -.007), white, .005, craft)
        for u in (-1, 1):
            for v in (-1, 0, 1): box((.074, .078, .003), (x + u * .041, v * .085, .0066), blue, 0, craft)
line = box((.012, 2.0, .006), (0, 0, 0), paint('line', 'eaffff', .5, 4), .002); line.visible_shadow = False


def glide(x):
    x = max(0, min(1, x)); return .5 - .5 * math.cos(math.pi * x)


def pose(t):
    way = glide((t - .02) / .46) - glide((t - .60) / .38)                 # 0 at the left edge, 1 at the right
    tip = math.sin(math.pi * glide((t - .02) / .46)) * .16 - math.sin(math.pi * glide((t - .60) / .38)) * .16
    scan = -1.03 + 2.06 * way
    for v in scanners: v.outputs[0].default_value = scan
    for o, fx, h in fields: o.location = (0, 0, LAND - .0105 + h * ease((scan - fx + .03) / .26))
    craft.location = (scan * .93, .02, .7 + .025 * math.sin(2 * math.pi * t)); craft.rotation_euler = (.12, tip, math.radians(-24))
    line.location = (max(-.994, min(.994, scan)), 0, LAND + .02); line.hide_render = way < .004 or way > .996


run(pose)
