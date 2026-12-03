"""
Renders blender/litha-machine.blend with Cycles on the GPU (OptiX, then CUDA, then CPU).

  blender -b blender/litha-machine.blend --python blender/render.py -- still  renders/hero.png  [samples] [percent]
  blender -b blender/litha-machine.blend --python blender/render.py -- pour   renders/frames/   [samples] [percent]

"still" renders one image. "pour" renders the coffee filling the glass (frame sequence, assembled with ffmpeg).
"""

import os
import sys

import bpy

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
mode = args[0] if args else 'still'
out = args[1] if len(args) > 1 else 'renders/hero.png'
samples = int(args[2]) if len(args) > 2 else 128
percent = int(args[3]) if len(args) > 3 else 100

scene = bpy.context.scene
scene.render.engine = 'CYCLES'
prefs = bpy.context.preferences.addons['cycles'].preferences
device = 'CPU'
for kind in ('OPTIX', 'CUDA'):
    try:
        prefs.compute_device_type = kind
        prefs.get_devices()
        gpus = [d for d in prefs.devices if d.type == kind]
        if gpus:
            for d in prefs.devices:
                d.use = d.type == kind
            device = kind
            break
    except TypeError:
        continue
scene.cycles.device = 'GPU' if device != 'CPU' else 'CPU'
scene.cycles.samples = samples
scene.cycles.use_denoising = True
# A double-wall glass with coffee inside needs many transmission bounces, or it renders black.
for attr in ('max_bounces', 'transmission_bounces', 'transparent_max_bounces'):
    setattr(scene.cycles, attr, 32)
scene.cycles.glossy_bounces = 8
scene.cycles.caustics_refractive = False
scene.cycles.caustics_reflective = False
# Render the thin double-wall glass as "studio glass": fully see-through, with Fresnel reflections.
# (Physical refraction through two thin shells hid the coffee; the exported .glb keeps its own material.)
glass_mat = bpy.data.materials.get('Glass')
if glass_mat:
    nt = glass_mat.node_tree
    mat_out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    fresnel = nt.nodes.new('ShaderNodeLayerWeight')  # stronger reflections towards the edges, like real glass
    fresnel.inputs['Blend'].default_value = 0.42
    clear = nt.nodes.new('ShaderNodeBsdfTransparent')
    gloss = nt.nodes.new('ShaderNodeBsdfGlossy')
    gloss.inputs['Roughness'].default_value = 0.07
    mix = nt.nodes.new('ShaderNodeMixShader')
    # Reflections on front faces only: on back faces the Fresnel node flips the IOR and returns total
    # internal reflection, which turned the inside of the shells into a black mirror.
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    front = nt.nodes.new('ShaderNodeMath')
    front.operation = 'SUBTRACT'
    front.inputs[0].default_value = 1.0
    nt.links.new(geo.outputs['Backfacing'], front.inputs[1])
    fac = nt.nodes.new('ShaderNodeMath')
    fac.operation = 'MULTIPLY'
    nt.links.new(fresnel.outputs['Fresnel'], fac.inputs[0])
    nt.links.new(front.outputs['Value'], fac.inputs[1])
    nt.links.new(fac.outputs['Value'], mix.inputs['Fac'])
    nt.links.new(clear.outputs['BSDF'], mix.inputs[1])
    nt.links.new(gloss.outputs['BSDF'], mix.inputs[2])
    nt.links.new(mix.outputs['Shader'], mat_out.inputs['Surface'])
# Glass must not cast shadows, or the coffee inside only gets light through (disabled) caustics and renders black.
for obj in bpy.data.objects:
    if obj.type == 'MESH' and any(m and m.name == 'Glass' for m in obj.data.materials):
        obj.visible_shadow = False
scene.render.resolution_x = 1200
scene.render.resolution_y = 1500
scene.render.resolution_percentage = percent
scene.render.film_transparent = False
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - Medium High Contrast'
scene.view_settings.exposure = float(os.environ.get('EXPOSURE', '-2.2'))
print('RENDER DEVICE', device)

if mode == 'still':
    scene.render.image_settings.file_format = 'PNG'
    scene.render.filepath = os.path.abspath(out)
    bpy.ops.render.render(write_still=True)
else:
    # Pour: the liquid rises from empty to 90 %, streams shorten accordingly, then stop for the last frames.
    liquid = bpy.data.objects['CoffeeLiquid']
    crema = bpy.data.objects['CoffeeCrema']
    streams = [bpy.data.objects['Stream0'], bpy.data.objects['Stream1']]
    # Base sizes at scale 1, measured once (scaling from the current, already scaled size compounds every frame).
    liquid_base_h = liquid.dimensions.z / liquid.scale.z
    stream_base = streams[0].dimensions.z / streams[0].scale.z
    bottom = liquid.location.z - liquid.dimensions.z / 2
    spout_z = streams[0].location.z + streams[0].dimensions.z / 2
    # The screen shows a moving bar only: the "58 %" text of the still image would stay frozen.
    for name in ('ScreenText',):
        if name in bpy.data.objects:
            bpy.data.objects[name].hide_render = True
    bar = bpy.data.objects.get('ScreenBar')
    bar_left = bar.location.x - bar.dimensions.x / 2 if bar else 0
    bar_full = 0.05
    frames = 96
    scene.frame_start, scene.frame_end = 1, frames
    for f in range(1, frames + 1):
        level = min(1.0, (f - 1) / (frames - 16)) * 0.9
        h = max(1e-4, liquid_base_h / 0.58 * level)  # 0.58 is the level modelled in build_scene.py
        liquid.scale.z = h / liquid_base_h
        liquid.location.z = bottom + h / 2
        crema.location.z = bottom + h - 0.002
        length = max(1e-4, spout_z - (bottom + h))
        for s in streams:
            s.scale.z = length / stream_base
            s.location.z = spout_z - length / 2
            s.hide_render = f > frames - 12
            s.keyframe_insert('hide_render', frame=f)
        if bar:
            w = max(1e-4, bar_full * min(1.0, level / 0.9))
            bar.scale.x = w / (bar.dimensions.x / bar.scale.x)
            bar.location.x = bar_left + w / 2
            bar.keyframe_insert('location', frame=f)
            bar.keyframe_insert('scale', frame=f)
        for o in (liquid, crema, *streams):
            o.keyframe_insert('location', frame=f)
            o.keyframe_insert('scale', frame=f)
    scene.render.image_settings.file_format = 'PNG'
    scene.render.filepath = os.path.join(os.path.abspath(out), 'f_')
    bpy.ops.render.render(animation=True)
print('RENDER DONE')
