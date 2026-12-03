"""
Renders any machine with any container, from the exported .glb files (so renders match the web models).

  blender -b --python blender/render_combo.py -- <machine> <cup> <level 0-1> <out.png> [samples] [percent] [drink]

  e.g. blender -b --python blender/render_combo.py -- silver mug 0.6 renders/silver-mug.png 64 60 cappuccino

The drink, the streams and the studio (floor, lights, camera) are added here, not in the models.
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
from common import ROOT, material, reset  # noqa: E402

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
machine = args[0] if len(args) > 0 else 'modern'
cup = args[1] if len(args) > 1 else 'glass'
level = float(args[2]) if len(args) > 2 else 0.6
out = os.path.abspath(args[3] if len(args) > 3 else f'renders/{machine}-{cup}.png')
samples = int(args[4]) if len(args) > 4 else 96
percent = int(args[5]) if len(args) > 5 else 100
drink = args[6] if len(args) > 6 else 'espresso'

reset()
scene = bpy.context.scene


def import_glb(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    return [o for o in bpy.data.objects if o not in before]


machine_objs = import_glb(os.path.join(ROOT, 'assets', 'machines', f'{machine}.glb'))
cup_objs = import_glb(os.path.join(ROOT, 'assets', 'cups', f'{cup}.glb'))
anchors = {o.name.split('.')[0]: o for o in machine_objs + cup_objs if o.type == 'EMPTY'}

# Put the cup on the machine's grate: move every top-level cup object by the AnchorCup position.
cup_pos = anchors['AnchorCup'].matrix_world.translation.copy()
for o in cup_objs:
    if o.parent is None:
        o.location += cup_pos
bpy.context.view_layer.update()

# ---------------------------------------------------------------- drink (frustum layers), streams
liq = anchors['AnchorLiquid']
base = liq.matrix_world.translation.copy()
r_bottom, r_top, height = liq['radiusBottom'], liq['radiusTop'], liq['height']
opaque = bool(liq.get('opaque', False))

LAYERS = {
    'espresso': [('coffee', 0.82), ('crema', 0.18)],
    'lungo': [('coffee', 0.88), ('crema', 0.12)],
    'cappuccino': [('coffee', 0.4), ('milk', 0.3), ('foam', 0.3)],
    'latte': [('milk', 0.5), ('coffee', 0.3), ('foam', 0.2)],
}
COLORS = {
    'coffee': material('Coffee', (0.035, 0.014, 0.006), roughness=0.05, coat=0.5),
    'crema': material('Crema', (0.48, 0.24, 0.08), roughness=0.6),
    'milk': material('Milk', (0.80, 0.74, 0.65), roughness=0.5),
    'foam': material('Foam', (0.92, 0.90, 0.86), roughness=0.7),
    'stream': material('Stream', (0.30, 0.13, 0.04), roughness=0.15),
}


def radius_at(z):
    return (r_bottom + (r_top - r_bottom) * (z / height)) - 0.0009


def frustum(name, z0, z1, mat):
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=1, depth=1, location=(base.x, base.y, base.z + (z0 + z1) / 2))
    o = bpy.context.active_object
    o.name = name
    for v in o.data.vertices:
        r = radius_at(z1) if v.co.z > 0 else radius_at(z0)
        n = math.hypot(v.co.x, v.co.y)
        v.co.x, v.co.y = v.co.x / n * r, v.co.y / n * r
        v.co.z *= z1 - z0
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(mat)
    return o


filled = height * min(1.0, max(0.0, level))
z = 0.0
for color, share in LAYERS.get(drink, LAYERS['espresso']):
    h = min(share * height, max(0.0, filled - z))
    if h > 1e-5:
        frustum(f'Drink_{color}', z, z + h, COLORS[color])
    z += share * height
surface = base.z + min(filled, height)
for i in (0, 1):
    a = anchors.get(f'AnchorSpout{i}')
    if not a:
        continue
    top = a.matrix_world.translation
    length = max(0.001, top.z - surface)
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.0016, depth=length, location=(top.x, top.y, top.z - length / 2))
    bpy.context.active_object.data.materials.append(COLORS['stream'])

# ---------------------------------------------------------------- studio: dark backdrop, floor, lights, camera
floor_mat = material('Floor', (0.09, 0.075, 0.065), roughness=0.35)
back_mat = material('Backdrop', (0.018, 0.02, 0.022), roughness=0.9)
bpy.ops.mesh.primitive_plane_add(size=4, location=(0, 0, 0))
bpy.context.active_object.data.materials.append(floor_mat)
bpy.ops.mesh.primitive_plane_add(size=4, location=(0, 0.6, 2), rotation=(math.pi / 2, 0, 0))
bpy.context.active_object.data.materials.append(back_mat)

world = bpy.data.worlds.new('Studio')
scene.world = world
world.use_nodes = True
env = world.node_tree.nodes.new('ShaderNodeTexEnvironment')
for root in (bpy.utils.resource_path('LOCAL'), bpy.utils.resource_path('SYSTEM')):
    exr = os.path.join(root, 'datafiles', 'studiolights', 'world', 'studio.exr')
    if os.path.exists(exr):
        env.image = bpy.data.images.load(exr)
        world.node_tree.links.new(env.outputs['Color'], world.node_tree.nodes['Background'].inputs['Color'])
world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.22


def area(name, loc, rot, energy, size, color):
    l = bpy.data.lights.new(name, 'AREA')
    l.energy, l.size, l.color = energy, size, color
    o = bpy.data.objects.new(name, l)
    o.location, o.rotation_euler = loc, rot
    scene.collection.objects.link(o)


area('Key', (-0.55, -0.6, 0.75), (math.radians(55), 0, math.radians(-40)), 90, 0.9, (1.0, 0.94, 0.86))
area('Top', (0, -0.1, 1.0), (0, 0, 0), 40, 0.6, (1.0, 0.97, 0.92))
area('Rim', (0.6, 0.5, 0.7), (math.radians(-55), 0, math.radians(140)), 140, 0.4, (0.85, 0.95, 1.0))
area('NicheTop', (cup_pos.x, cup_pos.y + 0.03, surface + 0.16), (math.pi, 0, 0), 9, 0.12, (1.0, 0.9, 0.75))
area('CupFill', (cup_pos.x - 0.1, cup_pos.y - 0.35, cup_pos.z + 0.08), (math.radians(80), 0, math.radians(-15)), 6, 0.2, (1.0, 0.95, 0.9))

cam = bpy.data.objects.new('Camera', bpy.data.cameras.new('Camera'))
cam.data.lens = 60
cam.location = (0.32, -0.88, 0.47)
scene.collection.objects.link(cam)
target = bpy.data.objects.new('Target', None)
target.location = (0, 0, 0.19)
scene.collection.objects.link(target)
track = cam.constraints.new('TRACK_TO')
track.target, track.track_axis, track.up_axis = target, 'TRACK_NEGATIVE_Z', 'UP_Y'
scene.camera = cam

# ---------------------------------------------------------------- glass as "studio glass", Cycles settings
glass = bpy.data.materials.get('Glass')
if glass:
    nt = glass.node_tree
    mat_out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    lw = nt.nodes.new('ShaderNodeLayerWeight')
    lw.inputs['Blend'].default_value = 0.42
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    front = nt.nodes.new('ShaderNodeMath')
    front.operation = 'SUBTRACT'
    front.inputs[0].default_value = 1.0
    nt.links.new(geo.outputs['Backfacing'], front.inputs[1])
    fac = nt.nodes.new('ShaderNodeMath')
    fac.operation = 'MULTIPLY'
    nt.links.new(lw.outputs['Fresnel'], fac.inputs[0])
    nt.links.new(front.outputs['Value'], fac.inputs[1])
    clear = nt.nodes.new('ShaderNodeBsdfTransparent')
    gloss = nt.nodes.new('ShaderNodeBsdfGlossy')
    gloss.inputs['Roughness'].default_value = 0.07
    mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(fac.outputs['Value'], mix.inputs['Fac'])
    nt.links.new(clear.outputs['BSDF'], mix.inputs[1])
    nt.links.new(gloss.outputs['BSDF'], mix.inputs[2])
    nt.links.new(mix.outputs['Shader'], mat_out.inputs['Surface'])
for o in bpy.data.objects:
    if o.type == 'MESH' and any(m and m.name.startswith('Glass') for m in o.data.materials):
        o.visible_shadow = False

scene.render.engine = 'CYCLES'
prefs = bpy.context.preferences.addons['cycles'].preferences
scene.cycles.device = 'CPU'
for kind in ('OPTIX', 'CUDA'):
    try:
        prefs.compute_device_type = kind
        prefs.get_devices()
        if any(d.type == kind for d in prefs.devices):
            for d in prefs.devices:
                d.use = d.type == kind
            scene.cycles.device = 'GPU'
            break
    except TypeError:
        continue
scene.cycles.samples = samples
scene.cycles.use_denoising = True
for attr in ('max_bounces', 'transmission_bounces', 'transparent_max_bounces'):
    setattr(scene.cycles, attr, 32)
scene.render.resolution_x, scene.render.resolution_y = 1200, 1500
scene.render.resolution_percentage = percent
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - Medium High Contrast'
scene.view_settings.exposure = -2.2
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = out
bpy.ops.render.render(write_still=True)
print('COMBO DONE', machine, cup, out)
