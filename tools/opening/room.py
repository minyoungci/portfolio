"""Night research room for the minyoungxi.com opening.

Builds the whole scene from code (no external assets), so it renders the same in
Blender 4.5 (Windows, OptiX) and the bpy 5.x module (Linux, CPU previews).

    blender -b -P room.py -- --mode still --frames 1,72,142 --res 960 --samples 64 --out out/
    blender -b -P room.py -- --mode anim --range 1-72 --out frames/intro/
    blender -b -P room.py -- --mode anim --range 101-142 --out frames/enter/

Timeline: frames 1-72 = intro glide (start -> idle), 101-142 = push into the monitor
(idle -> screen fills the frame). 30 fps.
"""
import bpy, bmesh, math, random, sys, os, argparse
from mathutils import Vector, Matrix, Euler

HERE = os.path.dirname(os.path.abspath(__file__))

# ------------------------------------------------------------------ args
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument('--mode', default='still', choices=['still', 'anim', 'save', 'corners'])
ap.add_argument('--frames', default='72')
ap.add_argument('--range', default='1-72')
ap.add_argument('--res', type=int, default=1920)
ap.add_argument('--aspect', default='16:9')
ap.add_argument('--samples', type=int, default=256)
ap.add_argument('--device', default='AUTO')
ap.add_argument('--screen', default=os.path.join(HERE, 'tex', 'screen_placeholder.png'))
ap.add_argument('--out', default=os.path.join(HERE, 'out'))
ap.add_argument('--blur', type=int, default=1)
ap.add_argument('--exposure', type=float, default=0.0)
ap.add_argument('--haze', type=float, default=0.0)
A = ap.parse_args(argv)
A.out = os.path.abspath(A.out)
A.screen = os.path.abspath(A.screen)

random.seed(7)

# ------------------------------------------------------------------ reset
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
coll = scene.collection

# ------------------------------------------------------------------ dimensions (metres)
DESK_Z = 0.74
SCREEN_W, SCREEN_H = 0.5976, 0.3362          # 27in 16:9 panel
SCREEN_C = Vector((0.0, 0.205, 1.075))        # centre of the lit panel (front face)
FPS = 30

# ------------------------------------------------------------------ materials
def node_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n)
    return m, nt, nt.nodes['Material Output']


def principled(name, color, rough=0.5, metal=0.0, coat=0.0, spec=0.5, sss=0.0):
    m, nt, out = node_mat(name)
    b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if 'Coat Weight' in b.inputs:
        b.inputs['Coat Weight'].default_value = coat
        b.inputs['Coat Roughness'].default_value = 0.08
    if 'Specular IOR Level' in b.inputs:
        b.inputs['Specular IOR Level'].default_value = spec
    nt.links.new(b.outputs[0], out.inputs[0])
    return m


def srgb(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def emission(name, color, strength):
    m, nt, out = node_mat(name)
    e = nt.nodes.new('ShaderNodeEmission')
    e.inputs['Color'].default_value = (*color, 1)
    e.inputs['Strength'].default_value = strength
    nt.links.new(e.outputs[0], out.inputs[0])
    return m


def wood(name, dark, light, scale=3.0, rough=0.38, coat=0.35, planks=False):
    m, nt, out = node_mat(name)
    N = nt.nodes; L = nt.links
    tc = N.new('ShaderNodeTexCoord')
    mp = N.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (scale * 0.15, scale, scale)   # grain runs along local X
    L.new(tc.outputs['Object'], mp.inputs['Vector'])
    noise = N.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 2.0
    noise.inputs['Detail'].default_value = 6.0
    L.new(mp.outputs[0], noise.inputs['Vector'])
    wave = N.new('ShaderNodeTexWave')
    wave.wave_type = 'BANDS'
    wave.bands_direction = 'Y'
    wave.inputs['Scale'].default_value = 6.0
    wave.inputs['Distortion'].default_value = 7.0
    wave.inputs['Detail'].default_value = 3.0
    L.new(mp.outputs[0], wave.inputs['Vector'])
    mix = N.new('ShaderNodeMix'); mix.data_type = 'FLOAT'
    mix.inputs['Factor'].default_value = 0.35
    L.new(wave.outputs['Fac'], mix.inputs[2]); L.new(noise.outputs['Fac'], mix.inputs[3])
    ramp = N.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (*dark, 1)
    ramp.color_ramp.elements[1].color = (*light, 1)
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[1].position = 0.85
    L.new(mix.outputs[0], ramp.inputs[0])
    col_out = ramp.outputs[0]
    if planks:
        brick = N.new('ShaderNodeTexBrick')
        brick.inputs['Scale'].default_value = 1.0
        brick.inputs['Mortar Size'].default_value = 0.004
        brick.inputs['Brick Width'].default_value = 1.6
        brick.inputs['Row Height'].default_value = 0.18
        brick.inputs['Color1'].default_value = (1, 1, 1, 1)
        brick.inputs['Color2'].default_value = (0.82, 0.82, 0.82, 1)
        brick.inputs['Mortar'].default_value = (0.25, 0.25, 0.25, 1)
        tc2 = N.new('ShaderNodeTexCoord')
        L.new(tc2.outputs['Object'], brick.inputs['Vector'])
        mul = N.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'
        mul.inputs['Factor'].default_value = 1.0
        L.new(ramp.outputs[0], mul.inputs[6]); L.new(brick.outputs['Color'], mul.inputs[7])
        col_out = mul.outputs[2]
    b = N.new('ShaderNodeBsdfPrincipled')
    L.new(col_out, b.inputs['Base Color'])
    rr = N.new('ShaderNodeMapRange')
    rr.inputs['To Min'].default_value = rough - 0.08
    rr.inputs['To Max'].default_value = rough + 0.12
    L.new(noise.outputs['Fac'], rr.inputs['Value'])
    L.new(rr.outputs[0], b.inputs['Roughness'])
    if 'Coat Weight' in b.inputs:
        b.inputs['Coat Weight'].default_value = coat
        b.inputs['Coat Roughness'].default_value = 0.12
    bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.08
    L.new(wave.outputs['Fac'], bump.inputs['Height'])
    L.new(bump.outputs[0], b.inputs['Normal'])
    L.new(b.outputs[0], out.inputs[0])
    return m


def plaster(name, color, rough=0.92, bump=0.06):
    m, nt, out = node_mat(name)
    N = nt.nodes; L = nt.links
    b = N.new('ShaderNodeBsdfPrincipled')
    noise = N.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = 40.0; noise.inputs['Detail'].default_value = 8
    ramp = N.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (*[c * 0.88 for c in color], 1)
    ramp.color_ramp.elements[1].color = (*[min(1, c * 1.08) for c in color], 1)
    L.new(noise.outputs['Fac'], ramp.inputs[0]); L.new(ramp.outputs[0], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump
    L.new(noise.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
    L.new(b.outputs[0], out.inputs[0])
    return m


def image_mat(name, path, rough=0.8, emit=0.0, axes='XY'):
    m, nt, out = node_mat(name)
    N = nt.nodes; L = nt.links
    tex = N.new('ShaderNodeTexImage')
    tex.image = bpy.data.images.load(path, check_existing=True)
    tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); comb = N.new('ShaderNodeCombineXYZ')
    L.new(tc.outputs['Generated'], sep.inputs[0])
    L.new(sep.outputs[axes[0]], comb.inputs['X']); L.new(sep.outputs[axes[1]], comb.inputs['Y'])
    L.new(comb.outputs[0], tex.inputs['Vector'])
    b = N.new('ShaderNodeBsdfPrincipled')
    L.new(tex.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    if emit:
        L.new(tex.outputs['Color'], b.inputs['Emission Color'])
        b.inputs['Emission Strength'].default_value = emit
    L.new(b.outputs[0], out.inputs[0])
    return m


M = {}
M['wall'] = plaster('Wall', srgb('#2c2a27'))
M['ceiling'] = plaster('Ceiling', srgb('#262422'), bump=0.02)
M['floor'] = wood('Floor', srgb('#17110d'), srgb('#3a2a1e'), scale=1.4, rough=0.42, coat=0.15, planks=True)
M['desk'] = wood('Walnut', srgb('#2a170d'), srgb('#6a4328'), scale=2.2, rough=0.34, coat=0.45)
M['black_metal'] = principled('BlackMetal', srgb('#121212'), rough=0.32, metal=1.0)
M['alu'] = principled('DarkAluminium', srgb('#3a3b3e'), rough=0.38, metal=1.0)
M['alu_light'] = principled('Aluminium', srgb('#a9abaf'), rough=0.3, metal=1.0)
M['bezel'] = principled('Bezel', srgb('#0b0b0c'), rough=0.25, spec=0.6)
M['keys'] = principled('Keycaps', srgb('#1f1f21'), rough=0.55)
M['ceramic'] = principled('Ceramic', srgb('#e9e4da'), rough=0.18, coat=0.4)
M['coffee'] = principled('Coffee', srgb('#1a0c05'), rough=0.05, spec=0.7)
M['paper'] = principled('Paper', srgb('#e6e1d6'), rough=0.85)
M['paper_print'] = image_mat('PaperPrint', os.path.join(HERE, 'tex', 'paper.png'), rough=0.85, axes='XY')
M['paper_wall'] = image_mat('PaperWall', os.path.join(HERE, 'tex', 'paper.png'), rough=0.85, axes='XZ')
M['cork'] = principled('Cork', srgb('#6b4f35'), rough=0.95)
M['fabric'] = principled('Fabric', srgb('#1c1c1e'), rough=0.95, spec=0.2)
M['leaf'] = principled('Leaf', srgb('#4a6b3c'), rough=0.4)
M['pot'] = principled('Pot', srgb('#5b5852'), rough=0.7)
M['soil'] = principled('Soil', srgb('#1c140e'), rough=1.0)
M['rubber'] = principled('Rubber', srgb('#0d0d0d'), rough=0.6)
M['lamp_inner'] = emission('LampInner', srgb('#ffd29a'), 6.0)
M['led'] = emission('LED', srgb('#ffbe7a'), 9.0)
M['frame'] = principled('WindowFrame', srgb('#1a1918'), rough=0.5)
M['slat'] = principled('Slat', srgb('#8f8a82'), rough=0.6)
BOOK_COLS = ['#5a1f1c', '#22324a', '#3e4a33', '#d8d0bf', '#7a5a2e', '#2b2b2b', '#8c3b2b', '#45506a', '#b9ad92']
M['books'] = [principled(f'Book{i}', srgb(c), rough=0.6) for i, c in enumerate(BOOK_COLS)]

# screen: emission of the page image, with a glass reflection that fades out at the end
def screen_mat(path):
    m, nt, out = node_mat('Screen')
    N = nt.nodes; L = nt.links
    tc = N.new('ShaderNodeTexCoord')
    tex = N.new('ShaderNodeTexImage')
    tex.image = bpy.data.images.load(path)
    tex.interpolation = 'Cubic'
    tex.extension = 'EXTEND'
    L.new(tc.outputs['UV'], tex.inputs['Vector'])
    em = N.new('ShaderNodeEmission')
    em.inputs['Strength'].default_value = 1.0
    L.new(tex.outputs['Color'], em.inputs['Color'])
    try:
        gl = N.new('ShaderNodeBsdfGlossy')
    except RuntimeError:
        gl = N.new('ShaderNodeBsdfAnisotropic')
    gl.inputs['Roughness'].default_value = 0.06
    fr = N.new('ShaderNodeFresnel'); fr.inputs['IOR'].default_value = 1.5
    mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.name = 'ReflAmount'
    mul.inputs[1].default_value = 1.0
    L.new(fr.outputs[0], mul.inputs[0])
    mix = N.new('ShaderNodeMixShader')
    L.new(mul.outputs[0], mix.inputs[0]); L.new(em.outputs[0], mix.inputs[1]); L.new(gl.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], out.inputs[0])
    return m

M['screen'] = screen_mat(A.screen)

# ------------------------------------------------------------------ geometry helpers
def link(ob):
    coll.objects.link(ob)
    return ob


def bm_obj(name, bm, mat, smooth=False):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    if smooth:
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    ob = bpy.data.objects.new(name, me)
    if mat is not None:
        if isinstance(mat, (list, tuple)):
            for mm in mat:
                me.materials.append(mm)
        else:
            me.materials.append(mat)
    return link(ob)


def bevel(ob, width=0.004, seg=3, angle=50):
    md = ob.modifiers.new('Bevel', 'BEVEL')
    md.width = width; md.segments = seg
    md.limit_method = 'ANGLE'; md.angle_limit = math.radians(angle)
    md.harden_normals = True
    ob.data.polygons.foreach_set('use_smooth', [True] * len(ob.data.polygons))
    return ob


def box(name, size, loc, mat, bev=0.003, rot=(0, 0, 0), seg=3):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    ob = bm_obj(name, bm, mat)
    ob.location = loc; ob.rotation_euler = rot
    if bev:
        bevel(ob, bev, seg)
    return ob


def cyl(name, r, h, loc, mat, seg=48, r2=None, rot=(0, 0, 0), bev=0.0, caps=True):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=caps, cap_tris=False, segments=seg, radius1=r,
                          radius2=r if r2 is None else r2, depth=h)
    ob = bm_obj(name, bm, mat, smooth=True)
    ob.location = loc; ob.rotation_euler = rot
    if bev:
        bevel(ob, bev, 2, 60)
    return ob


def tube(name, pts, radius, mat, res=24):
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'; cu.bevel_depth = radius; cu.bevel_resolution = 4; cu.resolution_u = res
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'
    cu.use_fill_caps = True
    ob = bpy.data.objects.new(name, cu); cu.materials.append(mat)
    return link(ob)

# ------------------------------------------------------------------ room shell
RX0, RX1, RY0, RY1, RZ = -1.35, 1.45, -3.2, 0.62, 2.65
box('Floor', (RX1 - RX0, RY1 - RY0, 0.02), ((RX0 + RX1) / 2, (RY0 + RY1) / 2, -0.01), M['floor'], bev=0)
box('Ceiling', (RX1 - RX0, RY1 - RY0, 0.02), ((RX0 + RX1) / 2, (RY0 + RY1) / 2, RZ + 0.01), M['ceiling'], bev=0)
box('BackWall', (RX1 - RX0, 0.1, RZ), ((RX0 + RX1) / 2, RY1 + 0.05, RZ / 2), M['wall'], bev=0)
box('RightWall', (0.1, RY1 - RY0, RZ), (RX1 + 0.05, (RY0 + RY1) / 2, RZ / 2), M['wall'], bev=0)
box('FrontWall', (RX1 - RX0, 0.1, RZ), ((RX0 + RX1) / 2, RY0 - 0.05, RZ / 2), M['wall'], bev=0)
# left wall with a window opening
WY0, WY1, WZ0, WZ1 = -1.05, 0.25, 0.95, 2.15
wx = RX0 - 0.05
box('LeftWallA', (0.1, WY0 - RY0, RZ), (wx, (RY0 + WY0) / 2, RZ / 2), M['wall'], bev=0)
box('LeftWallB', (0.1, RY1 - WY1, RZ), (wx, (WY1 + RY1) / 2, RZ / 2), M['wall'], bev=0)
box('LeftWallC', (0.1, WY1 - WY0, WZ0), (wx, (WY0 + WY1) / 2, WZ0 / 2), M['wall'], bev=0)
box('LeftWallD', (0.1, WY1 - WY0, RZ - WZ1), (wx, (WY0 + WY1) / 2, (WZ1 + RZ) / 2), M['wall'], bev=0)
# window frame + sill
fw = 0.045
for nm, s, l in [('FrameTop', (0.12, WY1 - WY0 + 2 * fw, fw), (wx, (WY0 + WY1) / 2, WZ1 + fw / 2)),
                 ('FrameBot', (0.16, WY1 - WY0 + 2 * fw, fw), (wx + 0.02, (WY0 + WY1) / 2, WZ0 - fw / 2)),
                 ('FrameL', (0.12, fw, WZ1 - WZ0), (wx, WY0 - fw / 2, (WZ0 + WZ1) / 2)),
                 ('FrameR', (0.12, fw, WZ1 - WZ0), (wx, WY1 + fw / 2, (WZ0 + WZ1) / 2)),
                 ('Mullion', (0.06, 0.03, WZ1 - WZ0), (wx - 0.02, (WY0 + WY1) / 2, (WZ0 + WZ1) / 2))]:
    box(nm, s, l, M['frame'], bev=0.004)
# venetian blinds, slats tilted so moonlight comes through in stripes
n_sl = 26
for i in range(n_sl):
    z = WZ0 + 0.05 + i * (WZ1 - WZ0 - 0.08) / n_sl
    box(f'Slat{i:02d}', (0.05, WY1 - WY0 - 0.03, 0.0025), (RX0 + 0.06, (WY0 + WY1) / 2, z), M['slat'], bev=0,
        rot=(0, math.radians(6), 0))
box('BlindRail', (0.06, WY1 - WY0, 0.03), (RX0 + 0.06, (WY0 + WY1) / 2, WZ1 - 0.02), M['frame'], bev=0.003)

# night outside: dark gradient sky with defocused city lights
def night_mat():
    m, nt, out = node_mat('Night')
    N = nt.nodes; L = nt.links
    tc = N.new('ShaderNodeTexCoord')
    sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs[0])
    ramp = N.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (*srgb('#141b2c'), 1)
    ramp.color_ramp.elements[1].position = 1.0; ramp.color_ramp.elements[1].color = (*srgb('#05070c'), 1)
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -1.0; mr.inputs['From Max'].default_value = 1.5
    L.new(sep.outputs['Z'], mr.inputs['Value']); L.new(mr.outputs[0], ramp.inputs[0])
    vor = N.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = 14.0
    L.new(tc.outputs['Object'], vor.inputs['Vector'])
    dots = N.new('ShaderNodeMapRange')
    dots.inputs['From Min'].default_value = 0.06; dots.inputs['From Max'].default_value = 0.0
    L.new(vor.outputs['Distance'], dots.inputs['Value'])
    mask = N.new('ShaderNodeMapRange')   # lights only in the lower half (the city)
    mask.inputs['From Min'].default_value = 0.4; mask.inputs['From Max'].default_value = -0.2
    L.new(sep.outputs['Z'], mask.inputs['Value'])
    rnd = N.new('ShaderNodeMath'); rnd.operation = 'MULTIPLY'
    L.new(dots.outputs[0], rnd.inputs[0]); L.new(mask.outputs[0], rnd.inputs[1])
    cramp = N.new('ShaderNodeValToRGB')
    cramp.color_ramp.elements[0].color = (*srgb('#ffcf8a'), 1)
    cramp.color_ramp.elements[1].color = (*srgb('#b8d0ff'), 1)
    L.new(vor.outputs['Color'], cramp.inputs[0])
    lights = N.new('ShaderNodeMix'); lights.data_type = 'RGBA'; lights.blend_type = 'MULTIPLY'
    lights.inputs['Factor'].default_value = 1.0
    L.new(cramp.outputs[0], lights.inputs[6])
    comb = N.new('ShaderNodeCombineXYZ')
    for k in ('X', 'Y', 'Z'):
        L.new(rnd.outputs[0], comb.inputs[k])
    L.new(comb.outputs[0], lights.inputs[7])
    strength = N.new('ShaderNodeMix'); strength.data_type = 'RGBA'; strength.blend_type = 'ADD'
    strength.inputs['Factor'].default_value = 2.5
    L.new(ramp.outputs[0], strength.inputs[6]); L.new(lights.outputs[2], strength.inputs[7])
    em = N.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 1.0
    L.new(strength.outputs[2], em.inputs['Color'])
    L.new(em.outputs[0], out.inputs[0])
    return m

night = box('Outside', (0.02, 6.0, 4.0), (RX0 - 2.2, -0.4, 1.4), night_mat(), bev=0)
night.visible_shadow = False

# ------------------------------------------------------------------ desk
DT = 0.04
box('DeskTop', (1.72, 0.80, DT), (0.0, -0.01, DESK_Z - DT / 2), M['desk'], bev=0.004)
for sx in (-0.80, 0.80):
    box(f'DeskLegA{sx}', (0.04, 0.70, 0.025), (sx, -0.01, 0.02), M['black_metal'], bev=0.003)
    box(f'DeskLegB{sx}', (0.04, 0.04, DESK_Z - DT - 0.03), (sx, -0.01, (DESK_Z - DT) / 2 + 0.01), M['black_metal'], bev=0.003)
box('DeskBeam', (1.56, 0.03, 0.05), (0, 0.28, DESK_Z - DT - 0.06), M['black_metal'], bev=0.002)

# ------------------------------------------------------------------ monitor (27in, thin, on a single post stand)
PZ = SCREEN_C.z
pane = bmesh.new()
pane.faces.new([pane.verts.new((sx * SCREEN_W / 2, sy * SCREEN_H / 2, 0)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
uv = pane.loops.layers.uv.new('UVMap')
for f in pane.faces:
    for lp in f.loops:
        co = lp.vert.co
        lp[uv].uv = (co.x / SCREEN_W + 0.5, co.y / SCREEN_H + 0.5)
screen = bm_obj('Screen', pane, M['screen'])
screen.rotation_euler = (math.radians(90), 0, 0)    # plane faces -Y
screen.location = SCREEN_C
BZ = 0.0065   # bezel width
box('BezelFrame', (SCREEN_W + 2 * BZ, 0.006, SCREEN_H + 2 * BZ + 0.012), (0, SCREEN_C.y + 0.0032, PZ - 0.006), M['bezel'], bev=0.0015)
box('MonitorBack', (SCREEN_W + 2 * BZ - 0.004, 0.022, SCREEN_H + 2 * BZ + 0.008), (0, SCREEN_C.y + 0.017, PZ - 0.006), M['alu'], bev=0.006)
box('StandPost', (0.045, 0.02, 0.30), (0, SCREEN_C.y + 0.06, DESK_Z + 0.16), M['alu'], bev=0.006)
box('StandNeck', (0.06, 0.05, 0.05), (0, SCREEN_C.y + 0.04, PZ - 0.05), M['alu'], bev=0.008)
box('StandBase', (0.22, 0.17, 0.008), (0, SCREEN_C.y + 0.03, DESK_Z + 0.004), M['alu'], bev=0.004)
tube('Cable', [Vector((0.0, SCREEN_C.y + 0.035, PZ - 0.11)), Vector((0.03, SCREEN_C.y + 0.10, DESK_Z + 0.12)),
               Vector((0.10, 0.36, DESK_Z + 0.004)), Vector((0.35, 0.40, DESK_Z - 0.06))], 0.0035, M['rubber'])

# ------------------------------------------------------------------ keyboard + mouse + desk mat
box('DeskMat', (0.78, 0.32, 0.003), (0.04, -0.13, DESK_Z + 0.0015), M['fabric'], bev=0.001)
kb = box('KeyboardBase', (0.36, 0.125, 0.012), (-0.02, -0.12, DESK_Z + 0.009), M['alu'], bev=0.003)
kb.rotation_euler = (math.radians(3), 0, math.radians(-1.5))
bm = bmesh.new()
rows = [15, 14, 14, 13, 12]
kw = 0.0185
for r, n in enumerate(rows):
    for c in range(n):
        g = bmesh.ops.create_cube(bm, size=1.0)
        w = kw * (1.0 if c not in (0, n - 1) or r == 0 else 1.6)
        bmesh.ops.scale(bm, vec=Vector((kw * 0.86, kw * 0.86, 0.006)), verts=g['verts'])
        x = -0.165 + c * (0.33 / (n - 1)) if n > 1 else 0
        bmesh.ops.translate(bm, vec=Vector((x, 0.045 - r * 0.0215, 0.009)), verts=g['verts'])
g = bmesh.ops.create_cube(bm, size=1.0)
bmesh.ops.scale(bm, vec=Vector((0.11, kw * 0.86, 0.006)), verts=g['verts'])
bmesh.ops.translate(bm, vec=Vector((0.0, 0.045 - 5 * 0.0215, 0.009)), verts=g['verts'])
keys = bm_obj('Keys', bm, M['keys'])
bevel(keys, 0.0018, 2)
keys.parent = kb
bm = bmesh.new()
bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=1.0)
bmesh.ops.scale(bm, vec=Vector((0.031, 0.058, 0.019)), verts=bm.verts)
mouse = bm_obj('Mouse', bm, M['keys'], smooth=True)
mouse.location = (0.33, -0.14, DESK_Z + 0.012)

# ------------------------------------------------------------------ desk lamp (left, warm)
LB = Vector((-0.68, 0.20, DESK_Z))
cyl('LampBase', 0.075, 0.018, LB + Vector((0, 0, 0.009)), M['black_metal'], bev=0.003)
J1 = LB + Vector((0.02, -0.02, 0.36))
J2 = Vector((-0.47, -0.05, 1.21))
tube('LampArm1', [LB + Vector((0, 0, 0.02)), J1], 0.007, M['black_metal'])
tube('LampArm2', [J1, J2], 0.007, M['black_metal'])
cyl('LampJoint', 0.014, 0.03, J1, M['black_metal'], rot=(math.radians(90), 0, 0))
LAMP_AIM = Vector((-0.32, -0.10, DESK_Z))
shade_dir = (LAMP_AIM - J2).normalized()
shade = cyl('LampShade', 0.075, 0.13, J2 + shade_dir * 0.05, M['black_metal'], r2=0.032, caps=False)
shade.rotation_euler = shade_dir.to_track_quat('-Z', 'Y').to_euler()
solid = shade.modifiers.new('Solid', 'SOLIDIFY'); solid.thickness = 0.002
inner = cyl('LampGlow', 0.030, 0.002, J2 + shade_dir * 0.004, M['lamp_inner'])
inner.rotation_euler = shade.rotation_euler

# ------------------------------------------------------------------ props
# mug of coffee
MG = Vector((0.47, 0.02, DESK_Z))
mug = cyl('Mug', 0.042, 0.095, MG + Vector((0, 0, 0.0475)), M['ceramic'], caps=False)
bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=48, radius=0.042)
mb = bm_obj('MugBottom', bm, M['ceramic']); mb.location = MG + Vector((0, 0, 0.002))
s = mug.modifiers.new('Solid', 'SOLIDIFY'); s.thickness = 0.004; s.offset = -1
cyl('Coffee', 0.039, 0.002, MG + Vector((0, 0, 0.078)), M['coffee'])
tube('MugHandle', [MG + Vector((0.040, 0, 0.078)), MG + Vector((0.072, 0, 0.068)),
                   MG + Vector((0.074, 0, 0.032)), MG + Vector((0.040, 0, 0.022))], 0.0055, M['ceramic'])

# stacked books on the right of the desk
z = DESK_Z
for i, (w, d, h, col, rz) in enumerate([(0.24, 0.17, 0.032, 1, 4), (0.22, 0.155, 0.026, 3, -3),
                                         (0.20, 0.14, 0.03, 0, 7), (0.18, 0.13, 0.022, 4, -2)]):
    box(f'DeskBook{i}', (w, d, h), (0.66, 0.19, z + h / 2), M['books'][col], bev=0.002, rot=(0, 0, math.radians(rz)))
    z += h

# notebook + pen + loose papers
box('Notebook', (0.17, 0.23, 0.012), (-0.36, -0.20, DESK_Z + 0.006), M['books'][1], bev=0.002, rot=(0, 0, math.radians(14)))
box('NotebookPage', (0.165, 0.225, 0.001), (-0.36, -0.20, DESK_Z + 0.0125), M['paper'], bev=0, rot=(0, 0, math.radians(14)))
pen = cyl('Pen', 0.0045, 0.14, (-0.25, -0.22, DESK_Z + 0.0045), M['black_metal'], rot=(math.radians(90), 0, math.radians(-62)))
box('Printout', (0.21, 0.297, 0.0008), (0.30, 0.10, DESK_Z + 0.0004), M['paper_print'], bev=0, rot=(0, 0, math.radians(-8)))

# snake plant
PP = Vector((0.76, -0.12, DESK_Z))
cyl('Pot', 0.058, 0.105, PP + Vector((0, 0, 0.0525)), M['pot'], r2=0.066, bev=0.004)
cyl('Soil', 0.060, 0.004, PP + Vector((0, 0, 0.095)), M['soil'])
for i in range(9):
    h = random.uniform(0.22, 0.40)
    bm = bmesh.new()
    vs = [bm.verts.new(v) for v in [(-0.024, 0, 0), (0.024, 0, 0), (0.005, 0, h), (-0.005, 0, h * 0.97)]]
    bm.faces.new(vs)
    leaf = bm_obj(f'Leaf{i}', bm, M['leaf'])
    md = leaf.modifiers.new('S', 'SOLIDIFY'); md.thickness = 0.003
    leaf.location = PP + Vector((random.uniform(-0.025, 0.025), random.uniform(-0.025, 0.025), 0.09))
    leaf.rotation_euler = (math.radians(random.uniform(-14, 14)), math.radians(random.uniform(-14, 14)), random.uniform(0, math.pi))

# ------------------------------------------------------------------ wall: shelf with books + LED, pin board
SH_Z = 1.62
box('Shelf', (0.95, 0.20, 0.025), (0.78, RY1 - 0.10, SH_Z), M['desk'], bev=0.003)
for sx in (0.42, 1.12):
    box(f'ShelfBracket{sx}', (0.012, 0.16, 0.06), (sx, RY1 - 0.09, SH_Z - 0.04), M['black_metal'], bev=0.002)
led = box('ShelfLED', (0.88, 0.008, 0.004), (0.78, RY1 - 0.04, SH_Z - 0.0145), M['led'], bev=0)
x = 0.36
while x < 1.18:
    w = random.uniform(0.022, 0.045); h = random.uniform(0.17, 0.26); d = random.uniform(0.13, 0.17)
    lean = math.radians(random.choice([0, 0, 0, 0, 6])) if x > 0.9 else 0
    box(f'ShelfBook{x:.2f}', (w, d, h), (x + w / 2, RY1 - 0.11, SH_Z + 0.0125 + h / 2), random.choice(M['books']),
        bev=0.0015, rot=(0, lean, 0))
    x += w + random.uniform(0.0, 0.006)
    if 0.78 < x < 0.86:
        x += 0.10   # gap
box('PinBoard', (0.62, 0.018, 0.42), (-0.58, RY1 - 0.009, 1.40), M['cork'], bev=0.003)
for i, (px, pz, rot, w, h) in enumerate([(-0.75, 1.47, 3, 0.15, 0.21), (-0.56, 1.42, -4, 0.21, 0.297),
                                         (-0.37, 1.48, 5, 0.12, 0.17), (-0.70, 1.27, -2, 0.13, 0.09)]):
    box(f'Pinned{i}', (w, 0.001, h), (px, RY1 - 0.019, pz), M['paper_wall'] if i in (1, 3) else M['paper'], bev=0,
        rot=(0, math.radians(rot), 0))

# ------------------------------------------------------------------ chair (foreground, out of focus)
CH = Vector((-0.30, -0.82, 0))
cyl('ChairPole', 0.025, 0.42, CH + Vector((0, 0, 0.25)), M['black_metal'])
box('ChairSeat', (0.50, 0.48, 0.08), CH + Vector((0, 0, 0.49)), M['fabric'], bev=0.03, seg=4)
box('ChairBack', (0.46, 0.06, 0.58), CH + Vector((0, -0.25, 0.86)), M['fabric'], bev=0.03, seg=4, rot=(math.radians(-8), 0, 0))
for a in range(5):
    ang = a * 2 * math.pi / 5
    box(f'ChairFoot{a}', (0.32, 0.035, 0.03), CH + Vector((math.cos(ang) * 0.16, math.sin(ang) * 0.16, 0.06)),
        M['black_metal'], bev=0.006, rot=(0, 0, ang))

# ------------------------------------------------------------------ lights
def light(name, kind, energy, color, loc, aim=None, size=0.1, size_y=None, spot=None, blend=0.3, visible=False):
    ld = bpy.data.lights.new(name, kind)
    ld.color = color
    if kind == 'SUN':
        ld.energy = energy
    else:
        ld.energy = energy
    if kind == 'AREA':
        ld.shape = 'RECTANGLE' if size_y else 'DISK'
        ld.size = size
        if size_y:
            ld.size_y = size_y
    elif kind != 'SUN':
        ld.shadow_soft_size = size
    if kind == 'SPOT':
        ld.spot_size = math.radians(spot); ld.spot_blend = blend
    ob = bpy.data.objects.new(name, ld); link(ob)
    ob.location = loc
    if aim is not None:
        ob.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    ob.visible_camera = visible
    return ob

def kelvin(k):
    # Tanner Helland approximation, returned as linear RGB
    t = k / 100.0
    r = 255 if t <= 66 else 329.698727446 * ((t - 60) ** -0.1332047592)
    g = 99.4708025861 * math.log(t) - 161.1195681661 if t <= 66 else 288.1221695283 * ((t - 60) ** -0.0755148492)
    b = 255 if t >= 66 else (0 if t <= 19 else 138.5177312231 * math.log(t - 10) - 305.0447927307)
    c = [max(0, min(255, v)) / 255 for v in (r, g, b)]
    return tuple(srgb('#%02x%02x%02x' % tuple(int(x * 255) for x in c)))

LAMP_SRC = J2 + shade_dir * 0.03
light('LampSpot', 'SPOT', 70, kelvin(2700), LAMP_SRC, aim=LAMP_AIM, size=0.02, spot=82, blend=0.6)
light('LampBounce', 'POINT', 1.2, kelvin(2700), J2 - shade_dir * 0.02, size=0.04)
moon = light('Moon', 'SUN', 11.0, (0.60, 0.73, 1.0), (RX0 - 1.0, -0.6, 2.4), aim=(0.15, 0.0, DESK_Z + 0.25), size=0.0)
moon.data.angle = math.radians(0.8)
glow = light('ScreenGlow', 'AREA', 7.0, (0.86, 0.90, 1.0), SCREEN_C + Vector((0, -0.02, 0)), aim=SCREEN_C + Vector((0, -1, 0)),
             size=SCREEN_W, size_y=SCREEN_H)
glow.visible_glossy = False
light('LEDWash', 'AREA', 6.0, kelvin(2600), (0.78, RY1 - 0.04, SH_Z - 0.02), aim=(0.78, RY1 - 0.02, 0.8), size=0.86, size_y=0.02)
light('Fill', 'AREA', 9.0, (0.55, 0.62, 0.85), (0.9, -2.6, 2.3), aim=(0, 0.1, 0.9), size=1.5)

if A.haze > 0:
    # faint dust in the air so the lamp cone and the moonlight stripes read as light
    hm, hnt, hout = node_mat('Haze')
    vs = hnt.nodes.new('ShaderNodeVolumeScatter')
    vs.inputs['Density'].default_value = A.haze
    vs.inputs['Anisotropy'].default_value = 0.45
    hnt.links.new(vs.outputs[0], hout.inputs['Volume'])
    hz = box('HazeVolume', (RX1 - RX0 - 0.02, RY1 - RY0 - 0.02, RZ - 0.02), ((RX0 + RX1) / 2, (RY0 + RY1) / 2, RZ / 2), hm, bev=0)
    hz.visible_shadow = False

world = bpy.data.worlds.new('World'); scene.world = world
world.use_nodes = True
world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.004, 0.005, 0.009, 1)

# ------------------------------------------------------------------ camera
cam_data = bpy.data.cameras.new('Cam')
cam_data.lens = 35; cam_data.sensor_width = 36; cam_data.sensor_fit = 'HORIZONTAL'
cam_data.clip_start = 0.01
cam = bpy.data.objects.new('Cam', cam_data); link(cam)
scene.camera = cam
target = bpy.data.objects.new('ScreenTarget', None); link(target)
target.location = SCREEN_C
tr = cam.constraints.new('TRACK_TO'); tr.target = target; tr.track_axis = 'TRACK_NEGATIVE_Z'; tr.up_axis = 'UP_Y'
cam_data.dof.use_dof = True
cam_data.dof.focus_object = target

# Final pose: the lit panel exactly fills the 16:9 frame (the encoder lays the page image over it).
half_fov = math.atan((cam_data.sensor_width / 2) / cam_data.lens)
D_FINAL = (SCREEN_W / 2) / math.tan(half_fov)
P_START = Vector((1.02, -2.05, 1.50))
P_IDLE = Vector((0.40, -1.12, 1.27))
P_FINAL = Vector((SCREEN_C.x, SCREEN_C.y - D_FINAL, SCREEN_C.z))


def bez(p0, p1, p2, t):
    return (1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t * t * p2


def ease_out(t):
    return 1 - (1 - t) ** 3


def ease_in_out(t):
    # smootherstep on a warped clock: gentle start, longer settle at the end, no velocity jumps
    w = t ** 0.85
    return w * w * w * (w * (6 * w - 15) + 10)


prefs = bpy.context.preferences
prefs.edit.keyframe_new_interpolation_type = 'LINEAR'

INTRO = (1, 72)
ENTER = (101, 142)
C_INTRO = Vector((0.88, -1.58, 1.38))
C_ENTER = Vector((0.10, -0.66, 1.12))
refl = M['screen'].node_tree.nodes['ReflAmount'].inputs[1]
for f in range(INTRO[0], INTRO[1] + 1):
    t = (f - INTRO[0]) / (INTRO[1] - INTRO[0])
    cam.location = bez(P_START, C_INTRO, P_IDLE, ease_out(t))
    cam.keyframe_insert('location', frame=f)
    cam_data.dof.aperture_fstop = 2.0 + 0.8 * t
    cam_data.dof.keyframe_insert('aperture_fstop', frame=f)
    refl.default_value = 1.0
    refl.keyframe_insert('default_value', frame=f)
for f in range(ENTER[0], ENTER[1] + 1):
    t = (f - ENTER[0]) / (ENTER[1] - ENTER[0])
    e = ease_in_out(t)
    cam.location = bez(P_IDLE, C_ENTER, P_FINAL, e)
    cam.keyframe_insert('location', frame=f)
    cam_data.dof.aperture_fstop = 2.8 + 13.2 * (e ** 2)
    cam_data.dof.keyframe_insert('aperture_fstop', frame=f)
    refl.default_value = max(0.0, 1.0 - max(0.0, (t - 0.45) / 0.45)) ** 2
    refl.keyframe_insert('default_value', frame=f)

# ------------------------------------------------------------------ render settings
scene.render.engine = 'CYCLES'
cy = scene.cycles
cy.samples = A.samples
cy.use_adaptive_sampling = True
cy.adaptive_threshold = 0.012
cy.use_denoising = True
cy.max_bounces = 8; cy.diffuse_bounces = 4; cy.glossy_bounces = 4; cy.transmission_bounces = 4
cy.caustics_reflective = False; cy.caustics_refractive = False
cy.blur_glossy = 1.0
cy.filter_width = 1.0
try:
    cy.use_light_tree = True
except Exception:
    pass


def setup_device():
    want = A.device.upper()
    if want == 'CPU':
        cy.device = 'CPU'
        cy.denoiser = 'OPENIMAGEDENOISE'
        return 'CPU'
    try:
        cp = prefs.addons['cycles'].preferences
        for kind in ('OPTIX', 'CUDA', 'HIP', 'ONEAPI', 'METAL'):
            try:
                cp.compute_device_type = kind
            except TypeError:
                continue
            cp.get_devices()
            gpus = [d for d in cp.devices if d.type == kind]
            if gpus:
                for d in cp.devices:
                    d.use = d.type == kind
                cy.device = 'GPU'
                cy.denoiser = 'OPTIX' if kind == 'OPTIX' else 'OPENIMAGEDENOISE'
                return kind + ':' + ','.join(d.name for d in gpus)
    except Exception as ex:
        print('GPU setup failed:', ex)
    cy.device = 'CPU'; cy.denoiser = 'OPENIMAGEDENOISE'
    return 'CPU'


print('DEVICE', setup_device())

aw, ah = (int(x) for x in A.aspect.split(':'))
scene.render.resolution_x = A.res
scene.render.resolution_y = round(A.res * ah / aw)
scene.render.resolution_percentage = 100
scene.render.fps = FPS
scene.render.use_motion_blur = bool(A.blur)
scene.render.motion_blur_shutter = 0.45
scene.view_settings.view_transform = 'AgX'
for look in ('AgX - Medium High Contrast', 'Medium High Contrast', 'None'):
    try:
        scene.view_settings.look = look
        break
    except TypeError:
        continue
scene.view_settings.exposure = A.exposure
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'
scene.render.image_settings.color_depth = '8'
try:
    scene.render.image_settings.compression = 15
except Exception:
    pass

os.makedirs(A.out, exist_ok=True)
if A.mode == 'corners':
    # Where the lit panel's corners land in the frame, per frame of the push-in (pixels, top-left
    # origin). The encoder uses them to blend the true page image into the last frames.
    import json
    from bpy_extras.object_utils import world_to_camera_view
    W, H = scene.render.resolution_x, scene.render.resolution_y
    out = {}
    for f in list(range(INTRO[0], INTRO[1] + 1)) + list(range(ENTER[0], ENTER[1] + 1)):
        scene.frame_set(f)
        pts = []
        for sx, sy in ((-1, 1), (1, 1), (1, -1), (-1, -1)):   # TL, TR, BR, BL of the image
            co = screen.matrix_world @ Vector((sx * SCREEN_W / 2, sy * SCREEN_H / 2, 0))
            v = world_to_camera_view(scene, cam, co)
            pts.append([v.x * W, (1 - v.y) * H])
        out[f] = pts
    with open(os.path.join(A.out, 'corners.json'), 'w') as fh:
        json.dump({'width': W, 'height': H, 'frames': out}, fh)
    print('CORNERS', len(out))
elif A.mode == 'save':
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(A.out, 'room.blend'))
elif A.mode == 'still':
    for f in [int(x) for x in A.frames.split(',')]:
        scene.frame_set(f)
        scene.render.filepath = os.path.join(A.out, f'still_{f:03d}.png')
        bpy.ops.render.render(write_still=True)
        print('WROTE', scene.render.filepath)
else:
    a, b = (int(x) for x in A.range.split('-'))
    scene.frame_start, scene.frame_end = a, b
    scene.render.filepath = os.path.join(A.out, 'f_')
    bpy.ops.render.render(animation=True)
    print('DONE', a, b)
