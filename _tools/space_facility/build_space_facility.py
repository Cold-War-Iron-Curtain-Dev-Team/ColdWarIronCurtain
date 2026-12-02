"""Builds the three space map models:
  cwic_space_facility   generic space facility building (any country): rocket on a lattice gantry, hangar, bunker
  cwic_space_pad_usa    Cape Canaveral, LC-39: NASA Mobile Launcher + Saturn V on the Pad 39 hardstand
  cwic_space_pad_sov    Baikonur, Gagarin's Start: R-7 / Vostok in its support arms over the open flame pit

Cape Canaveral uses public-domain NASA models (github.com/nasa/NASA-3D-Resources: "3D Models/Mobile Launcher",
"3D Models/Saturn V"), downloaded into _tools/space_facility/source/ on first run. The other two are modelled here.
Every model is baked to one 1024 px diffuse atlas and exported with the io_pdx_mesh extension.

Run (Blender 5.2 with io_pdx_mesh):
  "F:/Blender Foundation/Blender 5.2/blender.exe" -b -P _tools/space_facility/build_space_facility.py [-- usa sov generic]
  python _tools/space_facility/make_dds.py                     (PNG -> DDS into gfx/models/buildings)
  "F:/Blender Foundation/Blender 5.2/blender.exe" -b -P _tools/space_facility/preview.py -- cwic_space_pad_usa ...
"""
import bpy, bmesh, addon_utils, math, os, sys, urllib.request, urllib.parse
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.join(HERE, "..", "..", "Cold War Iron Curtain")
SRC, OUT = os.path.join(HERE, "source"), os.path.join(HERE, "out")
NASA = "https://raw.githubusercontent.com/nasa/NASA-3D-Resources/master/3D%20Models/"
FILES = {"ml.glb": "Mobile Launcher/Mobile Launcher (assembled).glb", "saturn_v.glb": "Saturn V/Saturn V.glb",
         "vab.glb": "Vehicle Assembly Building (VAB)/Vehicle Assembly Building (VAB).glb"}
TEX = 1024
LIFT = 0.3
TONE = 0.78   # overall darkening: the first versions read too bright and clean in game
# all models: about 5.5 x 3.8 x 3.5 units, like the vanilla nuclear facility (pdxmesh scale 0.6 in game)

CONCRETE, DARK, GRAVEL, STEEL, WHITE, GREY = (0.42, 0.41, 0.39), (0.06, 0.06, 0.06), (0.55, 0.52, 0.46), (0.22, 0.24, 0.22), (0.86, 0.86, 0.84), (0.62, 0.63, 0.62)
_mats = {}


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    addon_utils.enable("bl_ext.user_default.io_pdx_mesh", default_set=True)
    _mats.clear()


WALL = (0.70, 0.69, 0.64)   # building walls: get rows of windows


def rgba_sockets(node):
    """ShaderNodeMix has float/vector/colour sockets that share names: pick the colour ones."""
    i = [x for x in node.inputs if x.type == "RGBA"]
    return i[0], i[1], next(o for o in node.outputs if o.type == "RGBA")


def mat(rgb):
    """Flat colour + subtle noise (weathering); WALL also gets window rows."""
    if rgb not in _mats:
        m = bpy.data.materials.new("c%d" % len(_mats)); m.use_nodes = True
        nt = m.node_tree; bsdf = nt.nodes["Principled BSDF"]
        coord = nt.nodes.new("ShaderNodeTexCoord")
        noise = nt.nodes.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 18; noise.inputs["Detail"].default_value = 6
        nt.links.new(coord.outputs["Object"], noise.inputs["Vector"])
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "OVERLAY"
        mix.inputs["Factor"].default_value = 0.55
        a, b, out = rgba_sockets(mix); a.default_value = (*rgb, 1)
        nt.links.new(noise.outputs["Color"], b)
        if rgb == WALL:   # windows: dark bricks in wide mortar, laid along the wall (x + y) and up (z)
            sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(coord.outputs["Object"], sep.inputs[0])
            add = nt.nodes.new("ShaderNodeMath"); nt.links.new(sep.outputs[0], add.inputs[0]); nt.links.new(sep.outputs[1], add.inputs[1])
            comb = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(add.outputs[0], comb.inputs[0]); nt.links.new(sep.outputs[2], comb.inputs[1])
            brick = nt.nodes.new("ShaderNodeTexBrick"); nt.links.new(comb.outputs[0], brick.inputs["Vector"])
            brick.inputs["Scale"].default_value = 1.0; brick.inputs["Brick Width"].default_value = 0.09
            brick.inputs["Row Height"].default_value = 0.09; brick.inputs["Mortar Size"].default_value = 0.035
            brick.offset = 0.0; brick.squash = 1.0
            brick.inputs["Color1"].default_value = brick.inputs["Color2"].default_value = (0.08, 0.09, 0.11, 1)
            nt.links.new(out, brick.inputs["Mortar"]); out = brick.outputs["Color"]
        nt.links.new(out, bsdf.inputs["Base Color"])
        _mats[rgb] = m
    return _mats[rgb]


def finish(o, rgb):
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    o.data.materials.append(mat(rgb))
    return o


def box(x0, x1, y0, y1, z0, z1, rgb, rot_z=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), rotation=(0, 0, rot_z))
    o = bpy.context.active_object; o.scale = (x1 - x0, y1 - y0, z1 - z0)
    return finish(o, rgb)


def cyl(x, y, z0, z1, r, rgb, n=12, r_top=None, axis="Z"):
    """Cylinder or cone from z0 to z1 along Z at (x, y); along X, (x, y) are the axis' (y, z) and z0..z1 its x range."""
    rt = r if r_top is None else r_top
    bpy.ops.mesh.primitive_cone_add(vertices=n, radius1=r, radius2=rt, depth=z1 - z0)
    o = bpy.context.active_object
    if axis == "Z": o.location = (x, y, (z0 + z1) / 2)
    elif axis == "X": o.rotation_euler = (0, math.pi / 2, 0); o.location = ((z0 + z1) / 2, x, y)
    return finish(o, rgb)


def loft(c0, r0, c1, r1, rgb, n=10):
    """Truncated cone between two arbitrary circle centres (horizontal rings): R-7 strap-on boosters."""
    bm = bmesh.new()
    rings = [[bm.verts.new((c[0] + r * math.cos(2 * math.pi * i / n), c[1] + r * math.sin(2 * math.pi * i / n), c[2])) for i in range(n)]
             for c, r in ((c0, r0), (c1, r1))]
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((rings[0][i], rings[0][j], rings[1][j], rings[1][i]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[1])
    me = bpy.data.meshes.new("loft"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("loft", me); bpy.context.scene.collection.objects.link(o)
    return finish(o, rgb)


def strut(p0, p1, w, rgb):
    """Square beam from p0 to p1."""
    p0, p1 = Vector(p0), Vector(p1)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(p0 + p1) / 2)
    o = bpy.context.active_object; o.scale = (w, w, (p1 - p0).length)
    o.rotation_euler = (p1 - p0).to_track_quat("Z", "Y").to_euler()
    return finish(o, rgb)


def lattice_tower(x, y, w, h, rgb, levels):
    """Open lattice tower: 4 legs, a cross-brace and a ring per level."""
    parts, hw = [], w / 2
    for dx, dy in ((-hw, -hw), (hw, -hw), (hw, hw), (-hw, hw)):
        parts.append(box(x + dx - 0.025, x + dx + 0.025, y + dy - 0.025, y + dy + 0.025, 0, h, rgb))
    for k in range(levels):
        z0, z1 = h * k / levels, h * (k + 1) / levels
        for a, b in (((-hw, -hw), (hw, -hw)), ((hw, -hw), (hw, hw)), ((hw, hw), (-hw, hw)), ((-hw, hw), (-hw, -hw))):
            parts.append(strut((x + a[0], y + a[1], z0), (x + b[0], y + b[1], z1), 0.02, rgb))
        parts.append(box(x - hw, x + hw, y - hw, y + hw, z1 - 0.02, z1, rgb))
    return parts


def light_mast(x, y, h):
    """Lightning / floodlight mast: thin lattice pole with a lamp platform."""
    pole = (0.45, 0.46, 0.45)
    return [cyl(x, y, 0.0, h, 0.03, pole, n=6, r_top=0.018), box(x - 0.07, x + 0.07, y - 0.07, y + 0.07, h, h + 0.03, pole)]


def truck(x, y, rot, rgb=(0.32, 0.36, 0.26)):
    """Small lorry (cab + body), rotated about its centre."""
    c, s_ = math.cos(rot), math.sin(rot)
    parts = []
    for dx, size, h, col in ((-0.07, 0.1, 0.07, rgb), (0.05, 0.14, 0.08, (0.45, 0.45, 0.42))):
        o = box(-size / 2, size / 2, -0.04, 0.04, 0.0, h, col)
        o.rotation_euler = (0, 0, rot); o.location = (x + dx * c, y + dx * s_, 0)
        parts.append(finish(o, col)); o.data.materials.pop()
    return parts


def nozzles(x, y, z, r, count, spread):
    """Engine bells under a stage."""
    if count == 1: return [cyl(x, y, z - 0.08, z, r, DARK, n=8, r_top=r * 0.6)]
    return [cyl(x + spread * math.cos(2 * math.pi * k / count + math.pi / 4), y + spread * math.sin(2 * math.pi * k / count + math.pi / 4),
                z - 0.08, z, r, DARK, n=8, r_top=r * 0.6) for k in range(count)]


# ------------------------------------------------------------------ scenes
def scene_usa():
    """Cape Canaveral LC-39: Mobile Launcher + Saturn V (NASA, public domain)."""
    os.makedirs(SRC, exist_ok=True)
    for f, path in FILES.items():
        if not os.path.exists(os.path.join(SRC, f)):
            urllib.request.urlretrieve(NASA + urllib.parse.quote(path), os.path.join(SRC, f))

    def imported(path, name):
        bpy.ops.object.select_all(action="DESELECT")
        bpy.ops.import_scene.gltf(filepath=path)
        meshes = [o for o in bpy.context.selected_objects if o.type == "MESH"]
        bpy.ops.object.select_all(action="DESELECT")
        for o in meshes: o.select_set(True)
        bpy.context.view_layer.objects.active = meshes[0]
        if len(meshes) > 1: bpy.ops.object.join()
        o = bpy.context.view_layer.objects.active; o.parent = None; o.name = name
        for m in o.data.materials:   # some NASA materials import with alpha < 1: Cycles bake rays then pass through
            for n in m.node_tree.nodes if m and m.use_nodes else []:
                if n.type == "BSDF_PRINCIPLED":
                    for l in list(n.inputs["Alpha"].links): m.node_tree.links.remove(l)
                    n.inputs["Alpha"].default_value = 1.0
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        return o

    ml = imported(os.path.join(SRC, "ml.glb"), "ml")
    bm = bmesh.new(); bm.from_mesh(ml.data)  # drop the alpha-blended railings, invisible at map scale
    rail = [i for i, s in enumerate(ml.material_slots) if "railings" in s.material.name]
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in rail], context="FACES")
    bm.to_mesh(ml.data); bm.free()
    verts = [v.co for v in ml.data.vertices]
    deck = max(v.z for v in verts if v.z < 0.45)          # top of the launch platform
    arms = min(v.x for v in verts if 1.2 < v.z < 1.8)     # swing arms reach towards the rocket

    sv = imported(os.path.join(SRC, "saturn_v.glb"), "sv")  # real scale: platform 49 m wide = 1.02 units
    lo = Vector([min((sv.matrix_world @ Vector(c))[i] for c in sv.bound_box) for i in range(3)])
    hi = Vector([max((sv.matrix_world @ Vector(c))[i] for c in sv.bound_box) for i in range(3)])
    s = (110.6 * 1.02 / 49) / (hi.z - lo.z)
    sv.location = (-(lo.x + hi.x) / 2 * s + arms - 5.0 * 1.02 / 49, -(lo.y + hi.y) / 2 * s, deck + 0.05 - lo.z * s * 0.4)
    sv.scale = (s, s, s)
    finish(sv, WHITE); sv.data.materials.pop()  # apply transforms only

    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=1.0, depth=0.4, location=(0.2, 0, -0.2), rotation=(0, 0, math.pi / 8))
    pad = bpy.context.active_object; pad.scale = (1.35, 1.05, 1); finish(pad, CONCRETE)
    def place(o, height, cx, cy, z0=0.0):   # scale to a height, centre on (cx, cy), stand on z0
        lo = Vector([min((o.matrix_world @ Vector(c))[i] for c in o.bound_box) for i in range(3)])
        hi = Vector([max((o.matrix_world @ Vector(c))[i] for c in o.bound_box) for i in range(3)])
        k = height / (hi.z - lo.z)
        o.scale = (k, k, k); o.location = (cx - (lo.x + hi.x) / 2 * k, cy - (lo.y + hi.y) / 2 * k, z0 - lo.z * k)
        finish(o, WHITE); o.data.materials.pop()
        return o

    # Vehicle Assembly Building at the end of a shortened crawlerway (not to scale: it would dwarf the pad)
    vab = place(imported(os.path.join(SRC, "vab.glb"), "vab"), 1.5, 3.2, 0.0)
    parts = [ml, sv, pad, vab,
             box(-0.275, -0.025, -1.0, 1.0, -0.005, 0.015, DARK),                       # flame trench
             box(1.3, 2.5, -0.275, 0.275, -0.4, -0.02, GRAVEL),                         # crawlerway
             box(2.2, 4.2, -1.3, 1.3, -0.4, -0.01, CONCRETE),                           # VAB apron
             cyl(0.75, 0.8, 0.0, 0.32, 0.16, WHITE, n=12),                               # LH2 sphere (squat tank)
             box(0.65, 0.85, 0.7, 0.9, -0.01, 0.03, CONCRETE)]
    K = 1.3
    for o in parts:
        o.scale = (K, K, K); o.location = o.location * K
        finish(o, CONCRETE); o.data.materials.pop()
    turn = Matrix.Rotation(math.pi, 4, "Z")   # pad faces the sea (east, +x in game); the VAB stands inland
    for o in parts: o.data.transform(turn)
    return parts, {"ml": 0.3, "sv": 0.08}


def r7(x, y, z):
    """R-7 / Vostok: core with Block E and fairing, four tapered strap-ons. About 3.1 units tall."""
    p = [cyl(x, y, z, z + 2.2, 0.13, GREY, n=14, r_top=0.15),                 # core (Block A) widens at the top
         cyl(x, y, z + 2.2, z + 2.32, 0.15, STEEL, n=14, r_top=0.11),          # interstage truss
         cyl(x, y, z + 2.32, z + 2.68, 0.11, GREY, n=14),                     # Block E
         cyl(x, y, z + 2.68, z + 2.95, 0.12, WHITE, n=14),                    # Vostok fairing
         cyl(x, y, z + 2.95, z + 3.15, 0.12, WHITE, n=14, r_top=0.0),
         cyl(x, y, z + 3.15, z + 3.3, 0.015, STEEL, n=6),                     # escape spike / antenna
         cyl(x, y, z + 1.05, z + 1.1, 0.138, STEEL, n=14),                    # core bands
         cyl(x, y, z + 1.95, z + 2.0, 0.148, STEEL, n=14)]
    p += nozzles(x, y, z, 0.05, 4, 0.06)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        d0, d1 = 0.27, 0.15
        p.append(loft((x + d0 * math.cos(a), y + d0 * math.sin(a), z), 0.15,
                      (x + d1 * math.cos(a), y + d1 * math.sin(a), z + 1.45), 0.035, GREY))
        bx, by = x + d0 * math.cos(a), y + d0 * math.sin(a)
        p += nozzles(bx, by, z, 0.045, 4, 0.06)                                                   # 4 chambers each
        p.append(loft((x + 0.21 * math.cos(a), y + 0.21 * math.sin(a), z + 0.75), 0.104,         # booster band
                      (x + 0.205 * math.cos(a), y + 0.205 * math.sin(a), z + 0.8), 0.1, STEEL))
    return p


def scene_sov():
    """Baikonur, Site 1 (Gagarin's Start)."""
    pit = (-0.7, 2.75, -0.75, 0.75)   # open flame pit, running out to +x
    p = [box(-2.75, pit[0], -1.9, 1.9, -0.6, 0.0, CONCRETE),               # pad around the pit
         box(pit[0], 2.75, pit[3], 1.9, -0.6, 0.0, CONCRETE),
         box(pit[0], 2.75, -1.9, pit[2], -0.6, 0.0, CONCRETE),
         box(pit[0], 2.75, pit[2], pit[3], -0.6, -0.18, DARK),               # pit floor, kept above the terrain (LIFT)
         box(-0.62, 0.62, -0.75, 0.75, -0.08, 0.06, STEEL)]                  # launch table bridging the pit
    p += r7(0, 0, 0.16)
    for k in range(4):                                                      # the "tulip": support arms under the boosters
        a = math.pi / 4 + k * math.pi / 2
        c, s = math.cos(a), math.sin(a)
        p.append(strut((0.55 * c, 0.55 * s, 0.06), (0.36 * c, 0.36 * s, 1.05), 0.05, STEEL))
        p.append(strut((0.36 * c, 0.36 * s, 1.05), (0.25 * c, 0.25 * s, 1.15), 0.04, STEEL))
    p += lattice_tower(-0.15, 1.05, 0.22, 1.9, STEEL, 6)                    # cable mast
    p.append(strut((-0.15, 0.95, 1.6), (-0.02, 0.14, 1.6), 0.03, STEEL))    # umbilical to the core
    p += [box(-2.6, -1.0, 0.95, 1.75, 0.0, 0.55, WALL),       # assembly building (MIK, simplified)
          box(-2.6, -1.0, 0.95, 1.75, 0.55, 0.6, (0.50, 0.52, 0.50)),
          box(-1.0, -0.62, -0.09, 0.09, 0.0, 0.03, DARK),                    # rail line from the MIK to the pad
          box(-1.0, -0.82, -0.09, 1.35, 0.0, 0.03, DARK),
          cyl(-1.35, 0.16, -2.3, -1.3, 0.16, WHITE, n=12, axis="X"),         # horizontal LOX tanks
          cyl(-1.0, 0.16, -2.3, -1.3, 0.16, WHITE, n=12, axis="X"),
          box(1.4, 2.2, 1.0, 1.6, 0.0, 0.25, (0.55, 0.55, 0.5)),           # bunker
          box(-2.75, 2.75, -1.75, -1.55, 0.0, 0.01, (0.30, 0.30, 0.28)),     # perimeter road
          box(-0.7, 2.75, -0.75, -0.72, -0.18, 0.0, (0.25, 0.25, 0.24)),      # pit walls (scorched)
          box(-0.7, 2.75, 0.72, 0.75, -0.18, 0.0, (0.25, 0.25, 0.24))]
    for k in (-1, 1):                                                       # service towers, half raised
        p.append(strut((0.0, 0.62 * k, 0.06), (0.0, 0.34 * k, 1.9), 0.09, STEEL))
        p.append(strut((0.18, 0.62 * k, 0.06), (0.18, 0.34 * k, 1.9), 0.09, STEEL))
        for zz in (0.5, 1.0, 1.5):
            t = zz / 1.9
            p.append(strut((0.0, (0.62 - 0.28 * t) * k, zz), (0.18, (0.62 - 0.28 * t) * k, zz), 0.03, STEEL))
    for mx, my in ((-1.3, -1.3), (1.3, -1.3), (-1.3, 1.3), (1.3, 1.3)):      # four lightning masts round the pad
        p += light_mast(mx, my, 3.4)
    p += truck(-1.6, -1.65, 0) + truck(-1.2, -1.65, 0) + truck(1.8, 0.95, math.pi / 2)
    return p, {}


def scene_generic():
    """Generic space facility: a plain rocket on a lattice gantry, hangar, control bunker, tank."""
    p = [box(-2.75, 2.75, -1.9, 1.9, -0.5, 0.0, CONCRETE),
         box(-0.6, 0.6, -0.6, 0.6, 0.0, 0.08, (0.32, 0.32, 0.3)),          # pad
         box(-0.15, 0.15, 0.6, 1.9, -0.01, 0.01, DARK)]                    # flame deflector trench
    z = 0.08
    p += [cyl(0, 0, z, z + 0.15, 0.18, DARK, n=12, r_top=0.14),             # engine skirt
          cyl(0, 0, z + 0.15, z + 1.6, 0.16, WHITE, n=14),
          cyl(0, 0, z + 1.6, z + 1.68, 0.16, DARK, n=14),                    # stage band
          cyl(0, 0, z + 1.68, z + 2.5, 0.13, WHITE, n=14, r_top=0.12),
          cyl(0, 0, z + 2.5, z + 2.95, 0.12, WHITE, n=14, r_top=0.0)]
    for k in range(4):                                                      # fins
        a = k * math.pi / 2
        o = box(-0.02, 0.02, -0.11, 0.11, z, z + 0.35, DARK)
        o.rotation_euler = (0, 0, a); o.location = (0.25 * -math.sin(a), 0.25 * math.cos(a), 0)
        p.append(finish(o, DARK)); o.data.materials.pop()
    p += nozzles(0, 0, z, 0.08, 1, 0)
    p += [cyl(0, 0, z + 0.9, z + 0.95, 0.165, DARK, n=14),                  # roll pattern bands
          cyl(0, 0, z + 2.2, z + 2.25, 0.125, DARK, n=14)]
    p += lattice_tower(-0.6, 0, 0.36, 2.7, (0.55, 0.16, 0.12), 8)          # service gantry, red
    p += [strut((-0.42, 0, 1.2), (-0.16, 0, 1.2), 0.04, (0.55, 0.16, 0.12)),
          strut((-0.42, 0, 2.2), (-0.13, 0, 2.2), 0.04, (0.55, 0.16, 0.12)),
          box(-2.5, -1.1, -1.7, -0.6, 0.0, 0.75, WALL),       # assembly hangar
          box(-2.5, -1.1, -1.7, -0.6, 0.75, 0.82, (0.45, 0.47, 0.46)),
          box(-1.1, -1.08, -1.4, -0.9, 0.0, 0.6, DARK),                     # hangar door
          cyl(1.7, 1.1, 0.0, 0.3, 0.45, (0.55, 0.55, 0.5), n=16, r_top=0.25),  # control bunker
          cyl(1.6, -1.1, 0.0, 0.55, 0.22, WHITE, n=12),                      # tank
          box(0.6, 2.75, -0.08, 0.08, 0.0, 0.02, DARK),                    # road
          box(-1.1, 0.6, -1.25, -1.05, 0.0, 0.02, DARK),                    # hangar road
          cyl(2.2, -0.2, 0.0, 0.4, 0.2, WHITE, n=12),                       # second tank
          box(1.3, 2.6, -1.75, -1.25, 0.0, 0.35, WALL),                     # offices
          box(1.3, 2.6, -1.75, -1.25, 0.35, 0.39, (0.45, 0.47, 0.46)),
          box(-2.75, 2.75, 1.85, 1.88, 0.0, 0.08, STEEL),                   # fence
          box(-2.75, 2.75, -1.88, -1.85, 0.0, 0.08, STEEL)]
    for mx, my in ((-1.6, 1.4), (1.6, 1.4)):
        p += light_mast(mx, my, 2.9)
    p += truck(0.9, -1.15, 0) + truck(1.3, 0.3, math.pi / 2, (0.75, 0.75, 0.72)) + truck(-0.8, -1.15, 0)
    return p, {}


SCENES = {"usa": ("cwic_space_pad_usa", scene_usa), "sov": ("cwic_space_pad_sov", scene_sov),
          "generic": ("cwic_space_facility", scene_generic)}


# ------------------------------------------------------------------ bake + export
def bake_export(name, sources, decimate):
    scene = bpy.context.scene
    pts = [o.matrix_world @ v.co for o in sources for v in o.data.vertices]   # centre the footprint
    cx, cy = (min(p.x for p in pts) + max(p.x for p in pts)) / 2, (min(p.y for p in pts) + max(p.y for p in pts)) / 2
    # vanilla facilities put the ground plate at +0.25..0.35 with sides down to -0.5, so the terrain can't cover it
    for o in sources: o.location -= Vector((cx, cy, -LIFT))

    lows = []
    for o in sources:   # low-poly bake target: decimated copies joined, one fresh UV atlas
        c = o.copy(); c.data = o.data.copy(); scene.collection.objects.link(c)
        if decimate.get(o.name):
            d = c.modifiers.new("dec", "DECIMATE"); d.ratio = decimate[o.name]
            bpy.ops.object.select_all(action="DESELECT"); c.select_set(True); bpy.context.view_layer.objects.active = c
            bpy.ops.object.modifier_apply(modifier="dec")
        for uv in list(c.data.uv_layers)[1:]: c.data.uv_layers.remove(uv)
        (c.data.uv_layers[0] if c.data.uv_layers else c.data.uv_layers.new()).name = "orig"   # the part's own UVs
        lows.append(c)
    bpy.ops.object.select_all(action="DESELECT")
    for c in lows: c.select_set(True)
    bpy.context.view_layer.objects.active = lows[0]
    bpy.ops.object.join()
    low = bpy.context.view_layer.objects.active; low.name = name; low.data.name = name + "Shape"
    atlas = low.data.uv_layers.new(name="UVMap"); low.data.uv_layers.active = atlas
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.003)
    bpy.ops.object.mode_set(mode="OBJECT")

    # Bake each part's own colour (texture through its "orig" UVs, or procedural) onto the atlas as emission.
    # No rays: selected-to-active baking missed several NASA models entirely (they came out black).
    img = bpy.data.images.new(name + "_diffuse", TEX, TEX)
    for sm in {m for m in low.data.materials if m}:
        nt = sm.node_tree
        for n in nt.nodes:
            if n.type == "UVMAP": n.uv_map = "orig"
        uvn = nt.nodes.new("ShaderNodeUVMap"); uvn.uv_map = "orig"
        for n in list(nt.nodes):
            if n.type == "TEX_IMAGE" and not n.inputs["Vector"].is_linked: nt.links.new(uvn.outputs["UV"], n.inputs["Vector"])
        bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        emit = nt.nodes.new("ShaderNodeEmission")
        if bsdf.inputs["Base Color"].is_linked: nt.links.new(bsdf.inputs["Base Color"].links[0].from_socket, emit.inputs["Color"])
        else: emit.inputs["Color"].default_value = bsdf.inputs["Base Color"].default_value
        out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
        nt.links.new(emit.outputs[0], out.inputs["Surface"])
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = img; nt.nodes.active = t
    scene.render.engine = "CYCLES"; scene.cycles.samples = 4; scene.cycles.device = "CPU"
    for o in sources: bpy.data.objects.remove(o)
    bpy.ops.object.select_all(action="DESELECT"); low.select_set(True); bpy.context.view_layer.objects.active = low
    bpy.ops.object.bake(type="EMIT", margin=6)

    low.data.materials.clear()
    low.data.uv_layers.remove(low.data.uv_layers["orig"])
    m = bpy.data.materials.new(name); m.use_nodes = True
    tex = m.node_tree.nodes.new("ShaderNodeTexImage"); tex.image = img; m.node_tree.nodes.active = tex
    low.data.materials.append(m)
    ao = bpy.data.images.new(name + "_ao", TEX, TEX); tex.image = ao
    scene.cycles.samples = 64
    bpy.ops.object.select_all(action="DESELECT"); low.select_set(True)
    bpy.ops.object.bake(type="AO", margin=6)
    ao.filepath_raw = os.path.join(OUT, name + "_ao.png"); ao.file_format = "PNG"; ao.save()
    tex.image = img
    px, occ = list(img.pixels), list(ao.pixels)
    import random; rnd = random.Random(7)   # low-frequency dirt so large surfaces aren't uniform
    blobs = [(rnd.random() * TEX, rnd.random() * TEX, rnd.uniform(20, 90), rnd.uniform(0.06, 0.16)) for _ in range(90)]
    dirt = [1.0] * (TEX * TEX)
    for bx, by, br, depth in blobs:
        for y in range(max(0, int(by - br)), min(TEX, int(by + br))):
            for x in range(max(0, int(bx - br)), min(TEX, int(bx + br))):
                d = ((x - bx) ** 2 + (y - by) ** 2) / br ** 2
                if d < 1: dirt[y * TEX + x] *= 1 - depth * (1 - d)
    for i in range(0, len(px), 4):   # contact shadows (30% light in the darkest corners), darker tone, grime
        f = (0.3 + 0.7 * occ[i]) * TONE * dirt[i // 4]
        px[i], px[i + 1], px[i + 2] = px[i] * f, px[i + 1] * f, px[i + 2] * f
    img.pixels = px
    os.makedirs(OUT, exist_ok=True)
    img.filepath_raw = os.path.join(OUT, name + "_diffuse.png"); img.file_format = "PNG"; img.save()

    m["shader"] = "PdxMeshAdvanced"
    m["diff"], m["n"], m["spec"] = f"{name}_diffuse.dds", f"{name}_normal.dds", f"{name}_specular.dds"
    low.data["meshindex"] = 0
    bpy.ops.object.select_all(action="DESELECT"); low.select_set(True); bpy.context.view_layer.objects.active = low
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bm = bmesh.new(); bm.from_mesh(low.data)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges[:])           # zero-area faces give NaN normals in game
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_area() < 1e-9 or                       # degenerate, or
                               (f.normal.z < -0.9 and f.calc_center_median().z < LIFT + 0.02)], context="FACES")  # bottoms resting on the ground or slab: never seen, cast stray shadows
    bm.to_mesh(low.data); bm.free()
    pts = [v.co for v in low.data.vertices]
    print(f"## {name}: tris {len(low.data.polygons)} size {[round(max(p[i] for p in pts) - min(p[i] for p in pts), 2) for i in range(3)]}")
    from bl_ext.user_default.io_pdx_mesh.pdx_blender import blender_import_export as pdx
    pdx.export_meshfile(os.path.join(MOD, "gfx/models/buildings", name + ".mesh"), exp_mesh=True, exp_skel=False, exp_locs=False)


wanted = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else list(SCENES)
for key in wanted:
    name, build = SCENES[key]
    reset()
    bake_export(name, *build())
print("## done")
