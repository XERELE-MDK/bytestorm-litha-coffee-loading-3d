"""
Builds the Litha coffee machine scene from scratch (no downloaded model), then:
  - exports the machine + glass as assets/litha-machine.glb for the real-time WebGL loader
  - saves blender/litha-machine.blend for rendering (render.py)

Run:  blender -b --python blender/build_scene.py
Units are metres, Z up (the glTF exporter converts to Y up).
The liquid, streams and steam are NOT exported: the web loader draws them so it can animate them.
Anchor empties (names starting with "Anchor") give the web loader their positions and sizes.
"""

import math
import os

import bpy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---------------------------------------------------------------- dimensions (metres)
W, D, H = 0.30, 0.32, 0.44  # body width (x), depth (y), height (z)
FRONT = -D / 2  # front face is at negative y
NICHE_BOTTOM, NICHE_TOP = 0.062, 0.272
NICHE_W = 0.22
GLASS_R, GLASS_H, GLASS_Z = 0.034, 0.092, 0.066  # outer radius, height, base height
GLASS_Y = FRONT + 0.085  # glass centre, inside the niche
INNER_R, INNER_BOTTOM, INNER_TOP = 0.0285, GLASS_Z + 0.012, GLASS_Z + GLASS_H - 0.004
SPOUT_Z = NICHE_TOP - 0.03

# ---------------------------------------------------------------- reset
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'


def collection(name, parent=None):
    c = bpy.data.collections.new(name)
    (parent or scene.collection).children.link(c)
    return c


EXPORT = collection('Export')
RENDER = collection('RenderOnly')


def link(obj, coll):
    for c in obj.users_collection:
        c.objects.unlink(obj)
    coll.objects.link(obj)
    return obj


# ---------------------------------------------------------------- materials
def material(name, color, metallic=0.0, roughness=0.5, transmission=0.0, ior=1.45, emission=None, strength=0.0, coat=0.0, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (*color, 1)
    p.inputs['Metallic'].default_value = metallic
    p.inputs['Roughness'].default_value = roughness
    p.inputs['IOR'].default_value = ior
    p.inputs['Transmission Weight'].default_value = transmission
    p.inputs['Coat Weight'].default_value = coat
    if emission:
        p.inputs['Emission Color'].default_value = (*emission, 1)
        p.inputs['Emission Strength'].default_value = strength
    if alpha < 1:
        p.inputs['Alpha'].default_value = alpha
    return m


# Linear colours. Anthracite body, Litha green accents (logo green #006638).
M = {
    'body': material('Anthracite', (0.03, 0.034, 0.034), metallic=0.35, roughness=0.3, coat=0.4),
    'panel': material('Panel', (0.006, 0.008, 0.008), roughness=0.12, coat=1.0),
    'niche': material('Niche', (0.010, 0.012, 0.012), roughness=0.6),
    'chrome': material('Chrome', (0.85, 0.87, 0.88), metallic=1.0, roughness=0.12),
    'steel': material('BrushedSteel', (0.62, 0.64, 0.66), metallic=1.0, roughness=0.32),
    'button': material('Button', (0.03, 0.035, 0.035), roughness=0.35),
    'screen': material('Screen', (0.0, 0.01, 0.004), roughness=0.15, emission=(0.0, 0.06, 0.025), strength=1.0),
    'led': material('LedGreen', (0.15, 0.9, 0.45), emission=(0.15, 0.9, 0.45), strength=6.0),
    'brand': material('BrandText', (0.95, 0.92, 0.86), roughness=0.4, emission=(0.95, 0.92, 0.86), strength=0.3),
    'glass': material('Glass', (1, 1, 1), roughness=0.02, transmission=1.0, ior=1.5),
    # render-only
    'coffee': material('Coffee', (0.035, 0.014, 0.006), roughness=0.05, coat=0.5),
    'crema': material('Crema', (0.48, 0.24, 0.08), roughness=0.6),
    'stream': material('Stream', (0.30, 0.13, 0.04), roughness=0.15),
    'floor': material('Floor', (0.09, 0.075, 0.065), roughness=0.35),
    'backdrop': material('Backdrop', (0.018, 0.02, 0.022), roughness=0.9),
    'screentext': material('ScreenText', (0.4, 1.0, 0.6), emission=(0.4, 1.0, 0.6), strength=4.0),
}


def assign(obj, mat):
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    return obj


def smooth(obj, angle=35):
    for p in obj.data.polygons:
        p.use_smooth = True
    obj.modifiers.new('Weighted', 'WEIGHTED_NORMAL').keep_sharp = True
    return obj


def box(name, size, loc, mat, bevel=0.0, coll=EXPORT, segments=3):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        b = o.modifiers.new('Bevel', 'BEVEL')
        b.width = bevel
        b.segments = segments
        b.limit_method = 'ANGLE'
    smooth(o)
    return link(assign(o, mat), coll)


def cylinder(name, r, h, loc, mat, verts=48, coll=EXPORT, rot=(0, 0, 0), bevel=0.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    if bevel:
        b = o.modifiers.new('Bevel', 'BEVEL')
        b.width = bevel
        b.segments = 2
        b.limit_method = 'ANGLE'
    smooth(o)
    return link(assign(o, mat), coll)


def anchor(name, loc, **props):
    e = bpy.data.objects.new(name, None)
    e.location = loc
    e.empty_display_size = 0.01
    for k, v in props.items():
        e[k] = v
    EXPORT.objects.link(e)
    return e


# ---------------------------------------------------------------- machine body
side_w = (W - NICHE_W) / 2
box('BodyTop', (W, D, H - NICHE_TOP), (0, 0, (H + NICHE_TOP) / 2), M['body'], bevel=0.018)
box('BodyBase', (W, D, NICHE_BOTTOM), (0, 0, NICHE_BOTTOM / 2), M['body'], bevel=0.012)
for sx in (-1, 1):
    box(f'BodySide{"L" if sx < 0 else "R"}', (side_w, D, NICHE_TOP - NICHE_BOTTOM + 0.02),
        (sx * (W - side_w) / 2, 0, (NICHE_TOP + NICHE_BOTTOM) / 2), M['body'], bevel=0.01)
box('NicheBack', (NICHE_W, 0.02, NICHE_TOP - NICHE_BOTTOM), (0, FRONT + 0.15, (NICHE_TOP + NICHE_BOTTOM) / 2), M['niche'])
box('NicheCeiling', (NICHE_W, 0.15, 0.004), (0, FRONT + 0.075, NICHE_TOP - 0.002), M['niche'])

# control panel on the front of the top block
PANEL_Z = (H + NICHE_TOP) / 2 + 0.006
box('Panel', (0.25, 0.006, 0.125), (0, FRONT - 0.002, PANEL_Z), M['panel'], bevel=0.012, segments=4)
box('Screen', (0.072, 0.002, 0.05), (0, FRONT - 0.0055, PANEL_Z + 0.014), M['screen'], bevel=0.003)
anchor('AnchorScreen', (0, FRONT - 0.007, PANEL_Z + 0.014), width=0.072, height=0.05)
for i, (bx, bz) in enumerate([(-0.085, 0.032), (-0.085, 0.004), (0.085, 0.032), (0.085, 0.004)]):
    box(f'ButtonDrink{i}', (0.026, 0.006, 0.02), (bx, FRONT - 0.006, PANEL_Z + bz), M['button'], bevel=0.004)
for i, bx in enumerate((-0.045, 0.045)):
    box(f'ButtonNav{i}', (0.028, 0.006, 0.016), (bx, FRONT - 0.006, PANEL_Z - 0.04), M['button'], bevel=0.004)
box('ButtonStart', (0.044, 0.006, 0.016), (0, FRONT - 0.006, PANEL_Z - 0.04), M['button'], bevel=0.004)
cylinder('Led', 0.0035, 0.003, (0, FRONT - 0.0095, PANEL_Z - 0.04), M['led'], verts=24, rot=(math.pi / 2, 0, 0))

# brand on the top bezel
bpy.ops.object.text_add(location=(0, FRONT - 0.001, H - 0.012), rotation=(math.pi / 2, 0, 0))
t = bpy.context.active_object
t.name = 'Brand'
t.data.body = 'LITHA ESPRESSO'
t.data.align_x = 'CENTER'
t.data.align_y = 'CENTER'
t.data.size = 0.011
t.data.space_character = 1.35
t.data.extrude = 0.0004
bpy.ops.object.convert(target='MESH')
link(assign(bpy.context.active_object, M['brand']), EXPORT)

# spout block with two chrome nozzles
box('Spout', (0.05, 0.05, 0.028), (0, GLASS_Y, NICHE_TOP - 0.016), M['panel'], bevel=0.008)
for i, nx in enumerate((-0.009, 0.009)):
    cylinder(f'Nozzle{i}', 0.0035, 0.012, (nx, GLASS_Y, SPOUT_Z + 0.004), M['chrome'], verts=24)
    anchor(f'AnchorSpout{i}', (nx, GLASS_Y, SPOUT_Z - 0.002))

# drip tray: brushed steel grate with slots, glossy front lip
box('Tray', (NICHE_W + 0.03, 0.15, 0.008), (0, FRONT + 0.07, NICHE_BOTTOM + 0.003), M['steel'], bevel=0.002)
for i in range(11):
    box(f'Slot{i}', (0.012, 0.11, 0.0012), (-0.1 + i * 0.02, FRONT + 0.07, NICHE_BOTTOM + 0.0072), M['niche'])
box('TrayLip', (W - 0.02, 0.012, 0.03), (0, FRONT - 0.002, 0.034), M['panel'], bevel=0.005)

# ---------------------------------------------------------------- double-wall glass with handle
def glass_shell(name, r, z0, z1, thickness):
    cylinder(name, r, z1 - z0, (0, GLASS_Y, (z0 + z1) / 2), M['glass'], verts=64)
    o = bpy.context.active_object
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='DESELECT')
    bpy.ops.object.mode_set(mode='OBJECT')
    top = max(o.data.polygons, key=lambda p: p.center.z)
    top.select = True
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.delete(type='FACE')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    # Plain smooth shading only: the weighted-normal modifier breaks refraction on thin glass shells.
    for m in list(o.modifiers):
        o.modifiers.remove(m)
    s = o.modifiers.new('Solidify', 'SOLIDIFY')
    s.thickness = thickness
    s.offset = -1
    s.use_even_offset = True
    return o


glass_shell('GlassOuter', GLASS_R, GLASS_Z, GLASS_Z + GLASS_H, 0.0018)
glass_shell('GlassInner', INNER_R + 0.0012, INNER_BOTTOM, INNER_TOP, 0.0012)
bpy.ops.mesh.primitive_torus_add(major_radius=0.024, minor_radius=0.0045, location=(GLASS_R + 0.012, GLASS_Y, GLASS_Z + GLASS_H * 0.55), rotation=(math.pi / 2, 0, 0))
handle = bpy.context.active_object
handle.name = 'GlassHandle'
handle.scale = (0.55, 1, 1)
bpy.ops.object.transform_apply(scale=True)
for p in handle.data.polygons:
    p.use_smooth = True
link(assign(handle, M['glass']), EXPORT)
anchor('AnchorLiquid', (0, GLASS_Y, INNER_BOTTOM), radius=INNER_R, height=INNER_TOP - INNER_BOTTOM)

# ---------------------------------------------------------------- render-only: drink, streams, floor, lights, camera
LEVEL = 0.58
liquid_h = (INNER_TOP - INNER_BOTTOM) * LEVEL
cylinder('CoffeeLiquid', INNER_R - 0.0009, liquid_h, (0, GLASS_Y, INNER_BOTTOM + liquid_h / 2), M['coffee'], verts=64, coll=RENDER)
cylinder('CoffeeCrema', INNER_R - 0.0011, 0.0055, (0, GLASS_Y, INNER_BOTTOM + liquid_h - 0.0022), M['crema'], verts=64, coll=RENDER)
stream_len = SPOUT_Z - (INNER_BOTTOM + liquid_h)
for i, nx in enumerate((-0.009, 0.009)):
    cylinder(f'Stream{i}', 0.0016, stream_len, (nx, GLASS_Y, SPOUT_Z - stream_len / 2 - 0.002), M['stream'], verts=16, coll=RENDER)

bpy.ops.mesh.primitive_plane_add(size=4, location=(0, 0, 0))
link(assign(bpy.context.active_object, M['floor']), RENDER).name = 'Floor'
bpy.ops.mesh.primitive_plane_add(size=4, location=(0, 0.6, 2), rotation=(math.pi / 2, 0, 0))
link(assign(bpy.context.active_object, M['backdrop']), RENDER).name = 'Backdrop'
# what the screen shows in the render (the web loader draws its own text)
bpy.ops.object.text_add(location=(0, FRONT - 0.0072, PANEL_Z + 0.019), rotation=(math.pi / 2, 0, 0))
st = bpy.context.active_object
st.data.body = '58 %'
st.data.align_x = 'CENTER'
st.data.align_y = 'CENTER'
st.data.size = 0.016
bpy.ops.object.convert(target='MESH')
link(assign(bpy.context.active_object, M['screentext']), RENDER).name = 'ScreenText'
box('ScreenBarTrack', (0.05, 0.001, 0.003), (0, FRONT - 0.0068, PANEL_Z + 0.001), M['button'], coll=RENDER)
box('ScreenBar', (0.029, 0.001, 0.003), (-0.0105, FRONT - 0.0072, PANEL_Z + 0.001), M['screentext'], coll=RENDER)

world = bpy.data.worlds.new('Studio')
scene.world = world
world.use_nodes = True
env = world.node_tree.nodes.new('ShaderNodeTexEnvironment')
studio = [p for p in bpy.utils.script_paths() if p]  # locate Blender's bundled studio lights
exr = None
for base in [bpy.utils.resource_path('LOCAL'), bpy.utils.resource_path('SYSTEM')]:
    cand = os.path.join(base, 'datafiles', 'studiolights', 'world', 'studio.exr')
    if os.path.exists(cand):
        exr = cand
if exr:
    env.image = bpy.data.images.load(exr)
    world.node_tree.links.new(env.outputs['Color'], world.node_tree.nodes['Background'].inputs['Color'])
world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.22


def area_light(name, loc, rot, energy, size, color=(1, 1, 1)):
    l = bpy.data.lights.new(name, 'AREA')
    l.energy = energy
    l.size = size
    l.color = color
    o = bpy.data.objects.new(name, l)
    o.location = loc
    o.rotation_euler = rot
    RENDER.objects.link(o)


area_light('Key', (-0.55, -0.6, 0.75), (math.radians(55), 0, math.radians(-40)), 90, 0.9, (1.0, 0.94, 0.86))
area_light('Top', (0, -0.1, 1.0), (0, 0, 0), 40, 0.6, (1.0, 0.97, 0.92))
area_light('Rim', (0.6, 0.5, 0.7), (math.radians(-55), 0, math.radians(140)), 140, 0.4, (0.85, 0.95, 1.0))
area_light('NicheFill', (0, FRONT - 0.15, NICHE_TOP - 0.02), (math.radians(80), 0, 0), 6, 0.15, (1.0, 0.92, 0.8))
# soft light under the niche ceiling, as in real machines: it reveals the glass and the coffee
area_light('NicheTop', (0, GLASS_Y + 0.03, NICHE_TOP - 0.008), (math.pi, 0, 0), 9, 0.12, (1.0, 0.9, 0.75))

cam_data = bpy.data.cameras.new('Camera')
cam_data.lens = 60
cam = bpy.data.objects.new('Camera', cam_data)
cam.location = (0.32, -0.88, 0.47)
RENDER.objects.link(cam)
target = bpy.data.objects.new('CamTarget', None)
target.location = (0, 0, 0.19)
RENDER.objects.link(target)
track = cam.constraints.new('TRACK_TO')
track.target = target
track.track_axis = 'TRACK_NEGATIVE_Z'
track.up_axis = 'UP_Y'
scene.camera = cam

# ---------------------------------------------------------------- export the machine for the web, save the .blend
os.makedirs(os.path.join(ROOT, 'assets'), exist_ok=True)
for o in RENDER.objects:
    o.hide_set(True)
    o.hide_viewport = True
bpy.ops.export_scene.gltf(
    filepath=os.path.join(ROOT, 'blender', 'litha-machine-legacy.glb'),
    export_format='GLB',
    use_visible=True,
    export_apply=True,
    export_extras=True,
    export_yup=True,
    export_cameras=False,
    export_lights=False,
)
for o in RENDER.objects:
    o.hide_viewport = False
    o.hide_set(False)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'blender', 'litha-machine.blend'))
print('BUILD OK', 'studio light:', bool(exr))
