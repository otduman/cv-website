"""What all the films share: renderer, sky-blue studio, white base, simple shapes, colours, light and camera."""
import bpy, bmesh, math, os, sys
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SKY, WHITE, INK, GOLD, BLUE, HOT = '00afca', 'f1f4f4', '0b3442', 'fec20f', '1583c4', 'ff5a2c'
TOP = .16                                      # height of the base every film stands on


def linear(hexcode):
    c = [int(hexcode[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in c) + (1,)


def ease(x):
    x = max(0, min(1, x)); return x * x * x * (x * (6 * x - 15) + 10)


def span(t, a, b):
    return ease((t - a) / (b - a))


def link(o):
    bpy.context.scene.collection.objects.link(o); return o


def empty(name, parent=None):
    o = link(bpy.data.objects.new(name, None)); o.parent = parent; return o


def start(width, height, samples):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
    for d in p.devices: d.use = d.type == 'OPTIX'
    sc.cycles.device = 'GPU'; sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPTIX'
    sc.cycles.max_bounces = 4; sc.render.use_persistent_data = True
    sc.render.resolution_x, sc.render.resolution_y = width, height
    sc.view_settings.view_transform = 'Khronos PBR Neutral'
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']
    # a soft overhead sky, so metal has something to reflect
    tc = nt.nodes.new('ShaderNodeTexCoord'); s = nt.nodes.new('ShaderNodeSeparateXYZ'); r = nt.nodes.new('ShaderNodeValToRGB')
    nt.links.new(tc.outputs['Generated'], s.inputs[0]); nt.links.new(s.outputs[2], r.inputs[0]); nt.links.new(r.outputs[0], bg.inputs[0])
    r.color_ramp.elements[0].position = .0; r.color_ramp.elements[0].color = linear('1d8ea3'); r.color_ramp.elements[1].position = .6; r.color_ramp.elements[1].color = (1, 1, 1, 1)
    bg.inputs[1].default_value = .55
    return sc


def floor(z=0, colour=SKY):
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, z)); o = bpy.context.object
    m = bpy.data.materials.new('floor'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = linear(colour); b.inputs['Roughness'].default_value = .9; b.inputs['Specular IOR Level'].default_value = .1
    o.data.materials.append(m); return o


def softbox(at, to, size, power, colour=(1, 1, 1)):
    d = bpy.data.lights.new('softbox', 'AREA'); d.size = size; d.energy = power; d.color = colour
    o = link(bpy.data.objects.new('softbox', d)); o.location = at; look(o, to); return o


def look(o, to):
    o.rotation_euler = (Vector(to) - Vector(o.location)).to_track_quat('-Z', 'Y').to_euler()


def camera(at, to, lens, focus=None, fstop=0):
    sc = bpy.context.scene
    if not sc.camera: sc.camera = link(bpy.data.objects.new('camera', bpy.data.cameras.new('camera'))); sc.camera.data.clip_start = .01
    c = sc.camera; c.location = at; look(c, to); c.data.lens = lens
    c.data.dof.use_dof = bool(fstop)
    if fstop: c.data.dof.aperture_fstop = fstop; c.data.dof.focus_distance = (Vector(focus or to) - Vector(at)).length
    return c


def paint(name, colour, rough=.45, glow=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = linear(colour); b.inputs['Roughness'].default_value = rough
    b.inputs['Emission Color'].default_value = linear(colour); b.inputs['Emission Strength'].default_value = glow; return m


def tint(m, a, b, k, glow=0):
    """colour between a and b"""
    c = [x + (y - x) * k for x, y in zip(linear(a), linear(b))]; n = m.node_tree.nodes['Principled BSDF'].inputs
    n['Base Color'].default_value = n['Emission Color'].default_value = c; n['Emission Strength'].default_value = glow * k


def finish(o, material, soft, parent=None, steps=5):
    if soft:
        b = o.modifiers.new('soft', 'BEVEL'); b.width = soft; b.segments = steps; b.limit_method = 'ANGLE'
    for f in o.data.polygons: f.use_smooth = True
    if soft: o.modifiers.new('normals', 'WEIGHTED_NORMAL').keep_sharp = True
    o.data.materials.append(material); o.parent = parent; return o


def box(size, at, material, soft=.02, parent=None):
    """a rounded box; `at` is the centre of its bottom"""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = (v.co.x * size[0], v.co.y * size[1], (v.co.z + .5) * size[2])
    me = bpy.data.meshes.new('box'); bm.to_mesh(me); o = link(bpy.data.objects.new('box', me)); o.location = at; return finish(o, material, soft, parent)


def disc(r, h, at, material, soft=.01, parent=None):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=96, radius1=r, radius2=r, depth=h)
    for v in bm.verts: v.co.z += h / 2
    me = bpy.data.meshes.new('disc'); bm.to_mesh(me); o = link(bpy.data.objects.new('disc', me)); o.location = at; return finish(o, material, soft, parent)


def ball(r, material, parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=48, ring_count=24); return finish(bpy.context.object, material, 0, parent)


def ring(r, thick, material, parent=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=thick, major_segments=96, minor_segments=24); return finish(bpy.context.object, material, 0, parent)


def band(points, width, material, closed=False, z=TOP, h=.012):
    """a flat ribbon lying on the base along the points"""
    n = len(points); vs, fs = [], []
    for i, p in enumerate(points):
        a, b = points[(i - 1) % n if closed else max(i - 1, 0)], points[(i + 1) % n if closed else min(i + 1, n - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy); nx, ny = -dy / l * width / 2, dx / l * width / 2
        vs += [(p[0] + nx, p[1] + ny, z + h), (p[0] - nx, p[1] - ny, z + h), (p[0] + nx, p[1] + ny, z), (p[0] - nx, p[1] - ny, z)]
    for i in range(n if closed else n - 1):
        a, b = 4 * i, 4 * ((i + 1) % n); fs += [(a, a + 1, b + 1, b), (a + 2, a, b, b + 2), (a + 1, a + 3, b + 3, b + 1)]
    me = bpy.data.meshes.new('band'); me.from_pydata(vs, [], fs); me.materials.append(material); return link(bpy.data.objects.new('band', me))


class Path:
    """a rounded line through corners; at(s) is the point after a distance s"""
    def __init__(self, corners, radius, closed=False):
        pts = []; n = len(corners)
        for i, c in enumerate(corners):
            c = Vector(c)
            if not closed and i in (0, n - 1): pts.append(c); continue
            a, b = (Vector(corners[(i - 1) % n]) - c).normalized(), (Vector(corners[(i + 1) % n]) - c).normalized()
            for k in range(25):
                u = k / 24; pts.append((c + a * radius) * (1 - u) ** 2 + c * 2 * u * (1 - u) + (c + b * radius) * u * u)
        self.closed, self.points = closed, pts; loop = pts + [pts[0]] if closed else pts; self.loop = loop; self.far = [0]
        for a, b in zip(loop, loop[1:]): self.far.append(self.far[-1] + (b - a).length)
        self.length = self.far[-1]

    def at(self, s):
        import bisect
        s = s % self.length if self.closed else max(0, min(self.length, s)); i = max(1, min(len(self.far) - 1, bisect.bisect_right(self.far, s)))
        d = self.far[i] - self.far[i - 1]; return self.loop[i - 1].lerp(self.loop[i], (s - self.far[i - 1]) / d if d else 0)


def stage():
    """floor, base, light and camera: identical in every film"""
    floor(); box((2.12, 2.12, TOP), (0, 0, 0), paint('base', 'e6eef0'), .035)
    softbox((-3.0, -2.0, 4.6), (0, 0, .1), 2.4, 255, (1, .97, .92)); softbox((4.2, -2.2, 2.6), (0, 0, .2), 2.6, 60, (.88, .96, 1)); softbox((.5, 4.5, 3.4), (0, 0, .4), 3, 90)
    a = math.radians(-58); camera((math.cos(a) * 5.2, math.sin(a) * 5.2, 3.9), (0, 0, .2), 64)


def begin():
    """reads: -- OUT_DIR WIDTH HEIGHT SAMPLES FRAMES [list of frames]"""
    arg = sys.argv[sys.argv.index('--') + 1:]; W, H, samples, frames = map(int, arg[1:5]); os.makedirs(arg[0], exist_ok=True); start(W, H, samples); stage()
    return lambda pose: film(pose, frames, arg[0], [int(x) for x in arg[5].split(',')] if len(arg) > 5 else None)


def film(pose, frames, out, only=None):
    """pose(t) sets the scene for t in 0..1, where 1 is the start again. Frames already on disk are skipped."""
    sc = bpy.context.scene
    for i in (only if only is not None else range(frames)):
        path = os.path.join(out, f'{i:04d}.png')
        if os.path.exists(path): continue
        pose(i / frames); sc.render.filepath = path; bpy.ops.render.render(write_still=True)
