"""
Builds the machines, each exported on its own:  assets/machines/modern.glb, silver.glb, litha.glb

  blender -b --python blender/build_machines.py

Each machine stands on z = 0, its front faces -Y. Anchors read by the web scene and by render_combo.py:
  AnchorCup     where a cup's base goes (top of the drip grate, under the nozzles)
  AnchorSpout0/1  the two nozzle outlets
  AnchorScreen  centre of the screen, with width / height extras
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
from common import ROOT, anchor, box, cylinder, export_collection, materials, reset, text_mesh  # noqa: E402

W, D, H = 0.30, 0.32, 0.44
FRONT = -D / 2
CUP_Y = FRONT + 0.085
GRATE_Z = 0.069  # top of the drip grate


def rbox(coll, name, size, loc, mat, rot, bevel=0.0, segments=3):
    """A box turned around its own centre (box() bakes its position into the mesh, so it is built at the origin)."""
    o = box(coll, name, size, (0, 0, 0), mat, bevel=bevel, segments=segments)
    o.rotation_euler = rot
    o.location = loc
    return o


def modern(coll, M):
    niche_bottom, niche_top, niche_w = 0.062, 0.272, 0.22
    side_w = (W - niche_w) / 2
    box(coll, 'BodyTop', (W, D, H - niche_top), (0, 0, (H + niche_top) / 2), M['body'], bevel=0.018)
    box(coll, 'BodyBase', (W, D, niche_bottom), (0, 0, niche_bottom / 2), M['body'], bevel=0.012)
    for sx in (-1, 1):
        box(coll, f'BodySide{"L" if sx < 0 else "R"}', (side_w, D, niche_top - niche_bottom + 0.02),
            (sx * (W - side_w) / 2, 0, (niche_top + niche_bottom) / 2), M['body'], bevel=0.01)
    box(coll, 'NicheBack', (niche_w, 0.02, niche_top - niche_bottom), (0, FRONT + 0.15, (niche_top + niche_bottom) / 2), M['niche'])
    box(coll, 'NicheCeiling', (niche_w, 0.15, 0.004), (0, FRONT + 0.075, niche_top - 0.002), M['niche'])
    panel_z = (H + niche_top) / 2 + 0.006
    box(coll, 'Panel', (0.25, 0.006, 0.125), (0, FRONT - 0.002, panel_z), M['panel'], bevel=0.012, segments=4)
    box(coll, 'Screen', (0.072, 0.002, 0.05), (0, FRONT - 0.0055, panel_z + 0.014), M['screen'], bevel=0.003)
    anchor(coll, 'AnchorScreen', (0, FRONT - 0.007, panel_z + 0.014), width=0.072, height=0.05)
    for i, (bx, bz) in enumerate([(-0.085, 0.032), (-0.085, 0.004), (0.085, 0.032), (0.085, 0.004)]):
        box(coll, f'ButtonDrink{i}', (0.026, 0.006, 0.02), (bx, FRONT - 0.006, panel_z + bz), M['button'], bevel=0.004)
    for i, bx in enumerate((-0.045, 0.045)):
        box(coll, f'ButtonNav{i}', (0.028, 0.006, 0.016), (bx, FRONT - 0.006, panel_z - 0.04), M['button'], bevel=0.004)
    box(coll, 'ButtonStart', (0.044, 0.006, 0.016), (0, FRONT - 0.006, panel_z - 0.04), M['button'], bevel=0.004)
    cylinder(coll, 'Led', 0.0035, 0.003, (0, FRONT - 0.0095, panel_z - 0.04), M['led'], verts=24, rot=(math.pi / 2, 0, 0))
    text_mesh(coll, 'Brand', 'LITHA ESPRESSO', (0, FRONT - 0.001, H - 0.012), 0.011, M['brand'], spacing=1.35)
    spout_z = niche_top - 0.03
    box(coll, 'Spout', (0.05, 0.05, 0.028), (0, CUP_Y, niche_top - 0.016), M['panel'], bevel=0.008)
    for i, nx in enumerate((-0.009, 0.009)):
        cylinder(coll, f'Nozzle{i}', 0.0035, 0.012, (nx, CUP_Y, spout_z + 0.004), M['chrome'], verts=24)
        anchor(coll, f'AnchorSpout{i}', (nx, CUP_Y, spout_z - 0.002))
    box(coll, 'Tray', (niche_w + 0.03, 0.15, 0.008), (0, FRONT + 0.07, niche_bottom + 0.003), M['steel'], bevel=0.002)
    for i in range(11):
        box(coll, f'Slot{i}', (0.012, 0.11, 0.0012), (-0.1 + i * 0.02, FRONT + 0.07, niche_bottom + 0.0072), M['niche'])
    box(coll, 'TrayLip', (W - 0.02, 0.012, 0.03), (0, FRONT - 0.002, 0.034), M['panel'], bevel=0.005)
    anchor(coll, 'AnchorCup', (0, CUP_Y, GRATE_Z))


def silver(coll, M):
    """Brushed-silver machine: black glass touch screen, side dial, tall chrome spout column, black grille."""
    niche_bottom, niche_top, niche_w = 0.062, 0.33, 0.22
    side_w = (W - niche_w) / 2
    box(coll, 'BodyTop', (W, D, H - niche_top), (0, 0, (H + niche_top) / 2), M['silver'], bevel=0.014)
    box(coll, 'BodyBase', (W, D, niche_bottom), (0, 0, niche_bottom / 2), M['silver'], bevel=0.01)
    for sx in (-1, 1):
        box(coll, f'BodySide{"L" if sx < 0 else "R"}', (side_w, D, niche_top - niche_bottom + 0.02),
            (sx * (W - side_w) / 2, 0, (niche_top + niche_bottom) / 2), M['silver'], bevel=0.008)
    box(coll, 'NicheBack', (niche_w, 0.02, niche_top - niche_bottom), (0, FRONT + 0.15, (niche_top + niche_bottom) / 2), M['panel'])
    box(coll, 'NicheCeiling', (niche_w, 0.15, 0.004), (0, FRONT + 0.075, niche_top - 0.002), M['panel'])
    # black glass touch screen across the top
    screen_z = (H + niche_top) / 2 + 0.004
    box(coll, 'Panel', (0.26, 0.006, 0.09), (0, FRONT - 0.002, screen_z), M['panel'], bevel=0.008, segments=4)
    box(coll, 'Screen', (0.09, 0.002, 0.05), (0, FRONT - 0.0055, screen_z + 0.006), M['screen'], bevel=0.002)
    anchor(coll, 'AnchorScreen', (0, FRONT - 0.007, screen_z + 0.006), width=0.09, height=0.05)
    for i, (bx, bz) in enumerate([(-0.095, 0.02), (-0.095, -0.012), (0.095, 0.02), (0.095, -0.012)]):
        box(coll, f'Tile{i}', (0.032, 0.004, 0.024), (bx, FRONT - 0.0055, screen_z + bz), M['button'], bevel=0.003)
    text_mesh(coll, 'Brand', 'LITHA ESPRESSO', (0, FRONT - 0.001, niche_top + 0.008), 0.009, M['brand_dark'], spacing=1.3)
    # side dial
    cylinder(coll, 'Dial', 0.016, 0.012, (W / 2 - 0.005, FRONT + 0.03, niche_top - 0.05), M['chrome'], verts=48, rot=(0, math.pi / 2, 0), bevel=0.002)
    # tall chrome spout column with a lit ring
    col_bottom = 0.19
    box(coll, 'SpoutColumn', (0.05, 0.05, niche_top - col_bottom), (0, CUP_Y, (niche_top + col_bottom) / 2), M['chrome'], bevel=0.01, segments=4)
    cylinder(coll, 'SpoutBadge', 0.009, 0.003, (0, CUP_Y - 0.026, niche_top - 0.035), M['panel'], verts=32, rot=(math.pi / 2, 0, 0))
    cylinder(coll, 'Led', 0.0055, 0.001, (0, CUP_Y - 0.0281, niche_top - 0.035), M['led'], verts=32, rot=(math.pi / 2, 0, 0))
    spout_z = col_bottom - 0.008
    for i, nx in enumerate((-0.009, 0.009)):
        cylinder(coll, f'Nozzle{i}', 0.0035, 0.012, (nx, CUP_Y, col_bottom - 0.004), M['chrome'], verts=24)
        anchor(coll, f'AnchorSpout{i}', (nx, CUP_Y, spout_z - 0.002))
    # black grille drip tray with a chrome front
    box(coll, 'Tray', (niche_w + 0.03, 0.15, 0.008), (0, FRONT + 0.07, niche_bottom + 0.003), M['panel'], bevel=0.002)
    for i in range(14):
        box(coll, f'Slot{i}', (0.008, 0.11, 0.0012), (-0.104 + i * 0.016, FRONT + 0.07, niche_bottom + 0.0072), M['steel'])
    box(coll, 'TrayLip', (W - 0.02, 0.012, 0.03), (0, FRONT - 0.002, 0.034), M['chrome'], bevel=0.005)
    anchor(coll, 'AnchorCup', (0, CUP_Y, GRATE_Z))


def litha(coll, M):
    """Litha green machine: green lacquer body, cream front panel with a screen and a pressure gauge,
    chrome cup-warmer rails, a chrome group head with a portafilter and a black handle."""
    niche_bottom, niche_top, niche_w = 0.062, 0.30, 0.22
    side_w = (W - niche_w) / 2
    green = M['litha_green']
    box(coll, 'BodyTop', (W, D, H - niche_top), (0, 0, (H + niche_top) / 2), green, bevel=0.02)
    box(coll, 'BodyBase', (W, D, niche_bottom), (0, 0, niche_bottom / 2), green, bevel=0.012)
    for sx in (-1, 1):
        box(coll, f'BodySide{"L" if sx < 0 else "R"}', (side_w, D, niche_top - niche_bottom + 0.02),
            (sx * (W - side_w) / 2, 0, (niche_top + niche_bottom) / 2), green, bevel=0.01)
    box(coll, 'NicheBack', (niche_w, 0.02, niche_top - niche_bottom), (0, FRONT + 0.15, (niche_top + niche_bottom) / 2), M['niche'])
    box(coll, 'NicheCeiling', (niche_w, 0.15, 0.004), (0, FRONT + 0.075, niche_top - 0.002), M['niche'])
    # cup-warmer rails on top
    for i, rx in enumerate((-0.11, 0.11)):
        box(coll, f'Rail{i}', (0.006, D - 0.06, 0.012), (rx, 0, H + 0.006), M['chrome'], bevel=0.002)
    box(coll, 'RailFront', (0.226, 0.006, 0.012), (0, FRONT + 0.03, H + 0.006), M['chrome'], bevel=0.002)
    # cream front panel: screen, pressure gauge, buttons
    panel_z = (H + niche_top) / 2 - 0.004
    box(coll, 'Panel', (0.25, 0.006, 0.098), (0, FRONT - 0.002, panel_z), M['cream'], bevel=0.012, segments=4)
    screen_x, screen_z = -0.05, panel_z + 0.016
    box(coll, 'ScreenFrame', (0.082, 0.003, 0.06), (screen_x, FRONT - 0.0052, screen_z), M['panel'], bevel=0.004)
    box(coll, 'Screen', (0.072, 0.002, 0.05), (screen_x, FRONT - 0.0068, screen_z), M['screen'], bevel=0.003)
    anchor(coll, 'AnchorScreen', (screen_x, FRONT - 0.0082, screen_z), width=0.072, height=0.05)
    gx, gz = 0.068, panel_z + 0.014
    cylinder(coll, 'GaugeBezel', 0.027, 0.008, (gx, FRONT - 0.006, gz), M['chrome'], verts=48, rot=(math.pi / 2, 0, 0), bevel=0.002)
    cylinder(coll, 'GaugeFace', 0.0225, 0.002, (gx, FRONT - 0.0102, gz), M['gauge_face'], verts=48, rot=(math.pi / 2, 0, 0))
    for i in range(9):  # tick marks around the top of the dial
        a = math.radians(-120 + i * 30)
        rbox(coll, f'GaugeTick{i}', (0.0016, 0.0012, 0.005), (gx + math.sin(a) * 0.0175, FRONT - 0.0118, gz + math.cos(a) * 0.0175), M['panel'], (0, a, 0))
    rbox(coll, 'GaugeNeedle', (0.002, 0.0014, 0.019), (gx + math.sin(math.radians(35)) * 0.008, FRONT - 0.0124, gz + math.cos(math.radians(35)) * 0.008), M['handle'], (0, math.radians(35), 0))
    cylinder(coll, 'GaugeHub', 0.003, 0.003, (gx, FRONT - 0.0128, gz), M['chrome'], verts=16, rot=(math.pi / 2, 0, 0))
    rbox(coll, 'GaugeZone', (0.012, 0.0008, 0.0025), (gx + 0.012, FRONT - 0.0116, gz + 0.012), M['litha_green'], (0, math.radians(45), 0))
    for i, bx in enumerate((-0.075, -0.045, -0.015)):
        box(coll, f'ButtonDrink{i}', (0.022, 0.006, 0.014), (bx, FRONT - 0.006, panel_z - 0.03), M['green_button'], bevel=0.004)
    cylinder(coll, 'Led', 0.0035, 0.003, (0.02, FRONT - 0.0075, panel_z - 0.03), M['led'], verts=24, rot=(math.pi / 2, 0, 0))
    text_mesh(coll, 'Brand', 'LITHA ESPRESSO', (0, FRONT - 0.001, H - 0.011), 0.011, M['brand'], spacing=1.35)
    # chrome group head, portafilter with a black handle, two nozzles
    cylinder(coll, 'GroupHead', 0.032, 0.022, (0, CUP_Y, niche_top - 0.011), M['chrome'], verts=48, bevel=0.003)
    cylinder(coll, 'Portafilter', 0.029, 0.018, (0, CUP_Y, niche_top - 0.031), M['steel'], verts=48, bevel=0.003)
    # the arm leaves the portafilter towards the front right, the handle continues it
    yaw = math.radians(30)  # the box's long axis (Y) turned to point to the front right

    def along(d, z):
        return (math.sin(yaw) * d, CUP_Y - math.cos(yaw) * d, z)

    rbox(coll, 'PortafilterArm', (0.012, 0.03, 0.01), along(0.038, niche_top - 0.033), M['steel'], (0, 0, yaw), bevel=0.003)
    rbox(coll, 'PortafilterHandle', (0.018, 0.1, 0.017), along(0.1, niche_top - 0.04), M['handle'], (math.radians(8), 0, yaw), bevel=0.007, segments=4)
    spout_z = niche_top - 0.052
    box(coll, 'SpoutBlock', (0.024, 0.016, 0.01), (0, CUP_Y, spout_z + 0.008), M['steel'], bevel=0.003)
    for i, nx in enumerate((-0.009, 0.009)):
        cylinder(coll, f'Nozzle{i}', 0.0035, 0.01, (nx, CUP_Y, spout_z + 0.001), M['chrome'], verts=24)
        anchor(coll, f'AnchorSpout{i}', (nx, CUP_Y, spout_z - 0.005))
    # steel grate over a green tray
    box(coll, 'Tray', (niche_w + 0.03, 0.15, 0.008), (0, FRONT + 0.07, niche_bottom + 0.003), M['steel'], bevel=0.002)
    for i in range(11):
        box(coll, f'Slot{i}', (0.012, 0.11, 0.0012), (-0.1 + i * 0.02, FRONT + 0.07, niche_bottom + 0.0072), M['niche'])
    box(coll, 'TrayLip', (W - 0.02, 0.012, 0.03), (0, FRONT - 0.002, 0.034), M['cream'], bevel=0.005)
    anchor(coll, 'AnchorCup', (0, CUP_Y, GRATE_Z))


reset()
M = materials()
for name, build in (('modern', modern), ('silver', silver), ('litha', litha)):
    coll = bpy.data.collections.new(f'Machine_{name}')
    bpy.context.scene.collection.children.link(coll)
    build(coll, M)
    export_collection(coll, os.path.join(ROOT, 'assets', 'machines', f'{name}.glb'))
    for o in list(coll.objects):
        bpy.data.objects.remove(o, do_unlink=True)
print('MACHINES OK')
