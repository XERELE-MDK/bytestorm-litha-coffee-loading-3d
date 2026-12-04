"""
Builds the containers, each exported on its own:  assets/cups/{glass,ribbed,mug,cup,latte,paper}.glb

  blender -b --python blender/build_cups.py

Each container stands on z = 0, centred on the origin, handle towards +X. Anchor read by the web scene:
  AnchorLiquid  bottom centre of the inside, extras: radiusBottom, radiusTop, height, opaque (porcelain)
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
from common import ROOT, anchor, box, cylinder, export_collection, handle_ring, materials, reset, text_mesh, vessel, wrap_on_cone  # noqa: E402


def badge(coll, M, z, radius, size=1.0):
    """Black brand badge on the front of a porcelain cup (towards -Y), with 'Litha' in white."""
    w, h = 0.022 * size, 0.019 * size
    box(coll, 'Badge', (w, 0.0012, h), (0, -radius - 0.0004, z), M['badge'], bevel=0.0015)
    text_mesh(coll, 'BadgeText', 'Litha', (0, -radius - 0.0012, z + 0.002 * size), 0.0075 * size, M['badge_text'], extrude=0.0002)


def glass(coll, M):
    vessel(coll, 'GlassOuter', 0.034, 0.034, 0.092, 0.0, M['glass'], 0.0018)
    vessel(coll, 'GlassInner', 0.0297, 0.0297, 0.076, 0.012, M['glass'], 0.0012)
    handle_ring(coll, 'GlassHandle', (0.046, 0, 0.05), 0.024, 0.0045, M['glass'])
    anchor(coll, 'AnchorLiquid', (0, 0, 0.012), radiusBottom=0.0285, radiusTop=0.0285, height=0.074, opaque=False)


def ribbed(coll, M):
    vessel(coll, 'GlassRibbed', 0.029, 0.031, 0.072, 0.0, M['glass'], 0.0022, verts=48, ribs=True)
    cylinder(coll, 'GlassBase', 0.028, 0.004, (0, 0, 0.002), M['glass'], verts=48, weighted=False)
    anchor(coll, 'AnchorLiquid', (0, 0, 0.004), radiusBottom=0.026, radiusTop=0.028, height=0.064, opaque=False)


def mug(coll, M):
    vessel(coll, 'MugBody', 0.036, 0.036, 0.088, 0.0, M['porcelain'], 0.004)
    handle_ring(coll, 'MugHandle', (0.05, 0, 0.046), 0.022, 0.0065, M['porcelain'], squash=0.7)
    badge(coll, M, 0.046, 0.036, 1.25)
    anchor(coll, 'AnchorLiquid', (0, 0, 0.006), radiusBottom=0.0315, radiusTop=0.0315, height=0.078, opaque=True)


def cup(coll, M):
    # saucer
    cylinder(coll, 'Saucer', 0.072, 0.006, (0, 0, 0.003), M['porcelain'], verts=64, bevel=0.002)
    cylinder(coll, 'SaucerWell', 0.03, 0.0012, (0, 0, 0.0062), M['porcelain'], verts=48)
    vessel(coll, 'CupBody', 0.022, 0.044, 0.046, 0.006, M['porcelain'], 0.0035)
    handle_ring(coll, 'CupHandle', (0.047, 0, 0.034), 0.012, 0.0042, M['porcelain'], squash=0.8)
    badge(coll, M, 0.03, 0.035, 0.85)
    anchor(coll, 'AnchorLiquid', (0, 0, 0.0115), radiusBottom=0.0195, radiusTop=0.0405, height=0.037, opaque=True)


def latte(coll, M):
    vessel(coll, 'LatteBody', 0.025, 0.042, 0.084, 0.0, M['porcelain'], 0.0035)
    handle_ring(coll, 'LatteHandle', (0.045, 0, 0.06), 0.012, 0.0045, M['porcelain'], squash=0.8)
    badge(coll, M, 0.046, 0.034, 1.0)
    anchor(coll, 'AnchorLiquid', (0, 0, 0.0055), radiusBottom=0.0225, radiusTop=0.0385, height=0.075, opaque=True)


def paper(coll, M):
    """Green take-away paper cup with a white rolled rim and 'Litha' in white, in Litha's font (Poppins)."""
    rb, rt, h = 0.026, 0.037, 0.095
    vessel(coll, 'PaperBody', rb, rt, h, 0.0, M['paper_green'], 0.0012)
    bpy.ops.mesh.primitive_torus_add(major_radius=rt - 0.0002, minor_radius=0.0019, major_segments=64, minor_segments=12, location=(0, 0, h))
    rim = bpy.context.active_object
    rim.name = 'PaperRim'
    for p in rim.data.polygons:
        p.use_smooth = True
    from common import assign, link
    link(assign(rim, M['paper_white']), coll)
    cylinder(coll, 'PaperBottomBand', rb + 0.0004, 0.004, (0, 0, 0.002), M['paper_white'], verts=64, weighted=False)

    def on_wall(name, body, z, size, spacing=1.0):
        r = rb + (rt - rb) * z / h
        t = text_mesh(coll, name, body, (0, -r, z), size, M['paper_white'], spacing=spacing, extrude=0.00015)
        bpy.context.view_layer.update()
        return wrap_on_cone(t, rb, rt, 0.0, h)

    on_wall('PaperBrand', 'Litha', 0.052, 0.024)
    on_wall('PaperBrandSub', 'ESPRESSO', 0.034, 0.0062, spacing=1.5)
    anchor(coll, 'AnchorLiquid', (0, 0, 0.004), radiusBottom=rb - 0.0012, radiusTop=rt - 0.0014, height=0.088, opaque=True)


reset()
M = materials()
for name, build in (('glass', glass), ('ribbed', ribbed), ('mug', mug), ('cup', cup), ('latte', latte), ('paper', paper)):
    coll = bpy.data.collections.new(f'Cup_{name}')
    bpy.context.scene.collection.children.link(coll)
    build(coll, M)
    export_collection(coll, os.path.join(ROOT, 'assets', 'cups', f'{name}.glb'))
    for o in list(coll.objects):
        bpy.data.objects.remove(o, do_unlink=True)
print('CUPS OK')
