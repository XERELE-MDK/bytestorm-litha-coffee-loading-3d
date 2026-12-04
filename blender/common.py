"""
Shared building blocks for the Blender scripts: materials, primitives, anchors and glTF export.
Units are metres, Z up (the glTF exporter converts to Y up).
"""

import math
import os

import bmesh
import bpy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = 'METRIC'


def material(name, color, metallic=0.0, roughness=0.5, transmission=0.0, ior=1.45, emission=None, strength=0.0, coat=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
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
    return m


def materials():
    """The palette, in linear colours. Material names are read by the web scene (e.g. 'Glass')."""
    return {
        'body': material('Anthracite', (0.03, 0.034, 0.034), metallic=0.35, roughness=0.3, coat=0.4),
        'silver': material('BrushedSilver', (0.72, 0.74, 0.76), metallic=1.0, roughness=0.28),
        'panel': material('Panel', (0.006, 0.008, 0.008), roughness=0.12, coat=1.0),
        'niche': material('Niche', (0.010, 0.012, 0.012), roughness=0.6),
        'chrome': material('Chrome', (0.85, 0.87, 0.88), metallic=1.0, roughness=0.12),
        'steel': material('BrushedSteel', (0.62, 0.64, 0.66), metallic=1.0, roughness=0.32),
        'button': material('Button', (0.03, 0.035, 0.035), roughness=0.35),
        'screen': material('Screen', (0.0, 0.01, 0.004), roughness=0.15, emission=(0.0, 0.06, 0.025), strength=1.0),
        'led': material('LedGreen', (0.15, 0.9, 0.45), emission=(0.15, 0.9, 0.45), strength=6.0),
        'brand': material('BrandText', (0.95, 0.92, 0.86), roughness=0.4, emission=(0.95, 0.92, 0.86), strength=0.3),
        'brand_dark': material('BrandTextDark', (0.05, 0.05, 0.05), roughness=0.4),
        'glass': material('Glass', (1, 1, 1), roughness=0.02, transmission=1.0, ior=1.5),
        'porcelain': material('Porcelain', (0.86, 0.85, 0.82), roughness=0.22, coat=0.7),
        'badge': material('Badge', (0.02, 0.02, 0.02), roughness=0.5),
        'badge_text': material('BadgeText', (0.95, 0.95, 0.95), roughness=0.5),
        # Litha Espresso palette: green #165c2e and cream #fef6ec (converted to linear)
        'litha_green': material('LithaGreen', (0.006, 0.08, 0.021), metallic=0.15, roughness=0.24, coat=0.9),
        'cream': material('LithaCream', (0.93, 0.86, 0.76), roughness=0.3, coat=0.6),
        'green_button': material('GreenButton', (0.004, 0.06, 0.016), roughness=0.3, coat=0.5),
        'gauge_face': material('GaugeFace', (0.92, 0.91, 0.88), roughness=0.25),
        'handle': material('Handle', (0.012, 0.010, 0.009), roughness=0.35, coat=0.6),
        'brand_green': material('BrandTextGreen', (0.006, 0.08, 0.021), roughness=0.4),
        'paper_green': material('PaperGreen', (0.006, 0.08, 0.021), roughness=0.62),
        'paper_white': material('PaperWhite', (0.88, 0.88, 0.86), roughness=0.55),
    }


def link(obj, coll):
    for c in obj.users_collection:
        c.objects.unlink(obj)
    coll.objects.link(obj)
    return obj


def assign(obj, mat):
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    return obj


def smooth(obj, weighted=True):
    for p in obj.data.polygons:
        p.use_smooth = True
    if weighted:
        obj.modifiers.new('Weighted', 'WEIGHTED_NORMAL').keep_sharp = True
    return obj


def box(coll, name, size, loc, mat, bevel=0.0, segments=3):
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


def cylinder(coll, name, r, h, loc, mat, verts=48, rot=(0, 0, 0), bevel=0.0, weighted=True):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    if bevel:
        b = o.modifiers.new('Bevel', 'BEVEL')
        b.width = bevel
        b.segments = 2
        b.limit_method = 'ANGLE'
    smooth(o, weighted)
    return link(assign(o, mat), coll)


def vessel(coll, name, r_bottom, r_top, height, z0, mat, thickness, verts=64, ribs=0, y=0.0):
    """Open-top container shell (a frustum with a bottom), e.g. a cup or a glass. Optional vertical ribs."""
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=1, depth=height, location=(0, y, z0 + height / 2))
    o = bpy.context.active_object
    o.name = name
    for v in o.data.vertices:
        r = r_top if v.co.z > 0 else r_bottom
        angle = math.atan2(v.co.y, v.co.x)
        # Ribbed glass: every other vertex pushed out by 5 % gives vertical flutes.
        rib = 1.0 + (0.05 if ribs and round(angle / (2 * math.pi / verts)) % 2 == 0 else 0.0)
        length = math.hypot(v.co.x, v.co.y)
        if length > 1e-9:
            v.co.x = v.co.x / length * r * rib
            v.co.y = v.co.y / length * r * rib
    # Remove the top cap with bmesh (holding a polygon across edit-mode switches crashes Blender).
    bm = bmesh.new()
    bm.from_mesh(o.data)
    top = max(bm.faces, key=lambda f: f.calc_center_median().z)
    bmesh.ops.delete(bm, geom=[top], context='FACES_ONLY')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(o.data)
    bm.free()
    for p in o.data.polygons:
        p.use_smooth = True
    s = o.modifiers.new('Solidify', 'SOLIDIFY')
    s.thickness = thickness
    s.offset = -1
    s.use_even_offset = True
    return link(assign(o, mat), coll)


def handle_ring(coll, name, center, major, minor, mat, squash=0.55, half=False):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor, location=center, rotation=(math.pi / 2, 0, 0))
    o = bpy.context.active_object
    o.name = name
    o.scale = (squash, 1, 1)
    bpy.ops.object.transform_apply(scale=True)
    for p in o.data.polygons:
        p.use_smooth = True
    return link(assign(o, mat), coll)


# Litha Espresso's website font (Poppins, SIL Open Font License, see blender/fonts/OFL.txt).
BRAND_FONT = os.path.join(ROOT, 'blender', 'fonts', 'Poppins-Bold.ttf')


def brand_font():
    if not os.path.exists(BRAND_FONT):
        return None
    return bpy.data.fonts.get('Poppins-Bold') or bpy.data.fonts.load(BRAND_FONT)


def text_mesh(coll, name, body, loc, size, mat, rot=(math.pi / 2, 0, 0), spacing=1.0, extrude=0.0004):
    bpy.ops.object.text_add(location=loc, rotation=rot)
    t = bpy.context.active_object
    t.name = name
    font = brand_font()
    if font:
        t.data.font = font
    t.data.body = body
    t.data.align_x = 'CENTER'
    t.data.align_y = 'CENTER'
    t.data.size = size
    t.data.space_character = spacing
    t.data.extrude = extrude
    t.data.resolution_u = 4  # fewer points per curve: Poppins' curves are dense, the letters stay smooth
    bpy.ops.object.convert(target='MESH')
    o = bpy.context.active_object
    o.name = name
    return link(assign(o, mat), coll)


def anchor(coll, name, loc, **props):
    e = bpy.data.objects.new(name, None)
    e.location = loc
    e.empty_display_size = 0.01
    for k, v in props.items():
        e[k] = v
    coll.objects.link(e)
    return e


def export_collection(coll, path):
    """Exports only the objects of one collection to a .glb."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    for o in bpy.context.scene.objects:
        o.select_set(o.name in coll.all_objects)
    bpy.ops.export_scene.gltf(
        filepath=path,
        export_format='GLB',
        use_selection=True,
        export_apply=True,
        export_extras=True,
        export_yup=True,
        export_cameras=False,
        export_lights=False,
    )


def wrap_on_cone(obj, r_bottom, r_top, z0, height, offset=0.0003):
    """Bends a flat text mesh (in the XZ plane, facing -Y) onto a tapered cup wall: x becomes an angle."""
    for v in obj.data.vertices:
        co = obj.matrix_world @ v.co
        r = r_bottom + (r_top - r_bottom) * (co.z - z0) / height
        depth = -co.y - r  # extrusion depth in front of the wall
        a = co.x / r
        rr = r + offset + max(0.0, depth)
        co.x, co.y = math.sin(a) * rr, -math.cos(a) * rr
        v.co = obj.matrix_world.inverted() @ co
    return obj
