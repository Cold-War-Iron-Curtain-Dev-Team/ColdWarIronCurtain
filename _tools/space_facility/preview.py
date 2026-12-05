"""Renders previews of exported space pad meshes, read back from the .mesh files (what the game loads).
  "F:/Blender Foundation/Blender 5.2/blender.exe" -b -P _tools/space_facility/preview.py -- cwic_space_pad_usa [...]
"""
import bpy, addon_utils, os, sys
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
MESHES = os.path.join(HERE, "..", "..", "Cold War Iron Curtain", "gfx", "models", "buildings")
for name in sys.argv[sys.argv.index("--") + 1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    addon_utils.enable("bl_ext.user_default.io_pdx_mesh", default_set=True)
    bpy.ops.io_pdx_mesh.import_mesh(filepath=os.path.join(MESHES, name + ".mesh"))
    o = [x for x in bpy.context.scene.objects if x.type == "MESH"][0]
    m = bpy.data.materials.new("p"); m.use_nodes = True
    t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(HERE, "out", name + "_diffuse.png"))
    m.node_tree.links.new(t.outputs["Color"], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    o.data.materials.clear(); o.data.materials.append(m)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"; sc.display.shading.color_type = "TEXTURE"
    sc.display.shading.show_shadows = True; sc.render.film_transparent = False
    sc.render.resolution_x, sc.render.resolution_y = 800, 600
    for tag, loc in (("a", (7, -7, 6)), ("b", (-6, -8, 4))):
        bpy.ops.object.camera_add(location=loc); cam = bpy.context.active_object; sc.camera = cam
        cam.rotation_euler = (Vector((0, 0, 1.2)) - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(HERE, "out", f"{name}_preview_{tag}.png")
        bpy.ops.render.render(write_still=True)
