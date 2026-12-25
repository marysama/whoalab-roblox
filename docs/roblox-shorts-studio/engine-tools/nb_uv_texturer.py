"""Nano Banana UV-Guided AAA Texturing engine for blocky-project props & worlds.

Workflow:
    1. Build 3D asset / world prop in Blender with distinct flat base-color materials per part.
    2. Call export_uv_guides(obj, out_dir, prefix="prop_name") -> exports:
         - <prefix>_uv_target.png      (base color map per UV island)
         - <prefix>_uv_edge_guide.png  (crisp white sharp/bevel edge lines on black)
    3. Paint the UV atlas with Nano Banana (image-generator) using both guide images.
    4. Call apply_painted_uv(obj, painted_path, ...) to wire Base Color + Bump + optional Glow Mask.
"""
import os
import math
import bpy
import bmesh
import numpy as np


def make_guide_mat(name, hex_or_rgba):
    """Create a clean flat base-color material for UV Target baking."""
    if isinstance(hex_or_rgba, str):
        h = hex_or_rgba.lstrip("#")
        rgba = tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4)) + (1.0,)
    elif len(hex_or_rgba) == 3:
        rgba = (*hex_or_rgba, 1.0)
    else:
        rgba = tuple(hex_or_rgba)

    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = 0.6
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def _draw_line(buf, x0, y0, x1, y1, val=1.0, thickness=1):
    res = buf.shape[0]
    dx = abs(x1 - x0)
    dy = abs(y1 - y0)
    steps = max(dx, dy, 1)
    xs = np.linspace(x0, x1, steps + 1).astype(np.int32)
    ys = np.linspace(y0, y1, steps + 1).astype(np.int32)
    for ox in range(-thickness, thickness + 1):
        for oy in range(-thickness, thickness + 1):
            px = np.clip(xs + ox, 0, res - 1)
            py = np.clip(ys + oy, 0, res - 1)
            buf[py, px] = np.maximum(buf[py, px], val)


def export_uv_guides(obj, out_dir, prefix=None, res=1024, unwrap=True,
                     island_margin=0.018, angle_limit_deg=66.0, sharp_deg=28.0):
    """Unwrap obj onto 1 square UV sheet and export <prefix>_uv_target.png & <prefix>_uv_edge_guide.png.

    Returns (target_path, edge_guide_path).
    """
    os.makedirs(out_dir, exist_ok=True)
    prefix = prefix or obj.name.lower().replace(" ", "_")
    target_path = os.path.join(out_dir, f"{prefix}_uv_target.png")
    edge_path = os.path.join(out_dir, f"{prefix}_uv_edge_guide.png")

    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj

    if unwrap or not obj.data.uv_layers:
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(
            angle_limit=math.radians(angle_limit_deg),
            island_margin=island_margin,
            area_weight=0.0,
        )
        bpy.ops.object.mode_set(mode="OBJECT")

    # 1. Bake UV Target (base colors only, 1-sample Cycles CPU)
    scene = bpy.context.scene
    prev_engine = scene.render.engine
    prev_samples = scene.cycles.samples

    img = bpy.data.images.new(f"{prefix}_UVTarget", width=res, height=res, alpha=False)
    img.generated_color = (0.04, 0.04, 0.04, 1.0)

    temp_nodes = []
    for slot in obj.material_slots:
        mat = slot.material
        if not mat or not mat.use_nodes:
            continue
        nodes = mat.node_tree.nodes
        tex = nodes.new("ShaderNodeTexImage")
        tex.image = img
        for n in nodes:
            n.select = False
        tex.select = True
        nodes.active = tex
        temp_nodes.append((nodes, tex))

    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 1
    scene.render.bake.use_pass_direct = False
    scene.render.bake.use_pass_indirect = False
    scene.render.bake.use_pass_color = True
    scene.render.bake.margin = 8

    bpy.ops.object.bake(type="DIFFUSE")
    img.filepath_raw = target_path
    img.file_format = "PNG"
    img.save()

    for nodes, tex in temp_nodes:
        nodes.remove(tex)
    bpy.data.images.remove(img)

    scene.render.engine = prev_engine
    scene.cycles.samples = prev_samples

    # 2. Rasterize pixel-aligned UV Edge Guide
    mesh = obj.data
    uv_layer = mesh.uv_layers.active.data
    buf = np.zeros((res, res), dtype=np.float32)

    bm = bmesh.new()
    bm.from_mesh(mesh)
    bm.edges.ensure_lookup_table()
    sharp_keys = set()
    for e in bm.edges:
        is_sharp = e.is_boundary or len(e.link_faces) != 2
        if not is_sharp and e.calc_face_angle(0.0) > math.radians(sharp_deg):
            is_sharp = True
        if is_sharp:
            v0, v1 = e.verts[0].index, e.verts[1].index
            sharp_keys.add((min(v0, v1), max(v0, v1)))
    bm.free()

    for poly in mesh.polygons:
        loops = list(poly.loop_indices)
        n = len(loops)
        for i in range(n):
            l0, l1 = loops[i], loops[(i + 1) % n]
            v0, v1 = mesh.loops[l0].vertex_index, mesh.loops[l1].vertex_index
            key = (min(v0, v1), max(v0, v1))
            uv0, uv1 = uv_layer[l0].uv, uv_layer[l1].uv
            x0, y0 = int(uv0.x * (res - 1)), int(uv0.y * (res - 1))
            x1, y1 = int(uv1.x * (res - 1)), int(uv1.y * (res - 1))
            if key in sharp_keys:
                _draw_line(buf, x0, y0, x1, y1, val=1.0, thickness=1)
            else:
                _draw_line(buf, x0, y0, x1, y1, val=0.35, thickness=0)

    rgba = np.ones((res, res, 4), dtype=np.float32)
    rgba[:, :, 0] = buf
    rgba[:, :, 1] = buf
    rgba[:, :, 2] = buf

    edge_img = bpy.data.images.new(f"{prefix}_UVEdgeGuide", width=res, height=res, alpha=False)
    edge_img.pixels.foreach_set(rgba.ravel())
    edge_img.filepath_raw = edge_path
    edge_img.file_format = "PNG"
    edge_img.save()
    bpy.data.images.remove(edge_img)

    return target_path, edge_path


def apply_painted_uv(obj, painted_image_path, mat_name=None,
                     roughness=0.45, specular=0.50, bump_strength=0.22,
                     bump_distance=0.015, relief_path=None,
                     emission_mask_path=None, emission_strength=3.0):
    """Apply a Nano Banana painted UV atlas onto obj with auto-bump and optional relief/glow mask."""
    img = bpy.data.images.load(painted_image_path, check_existing=True)
    img.colorspace_settings.name = "sRGB"

    mat = bpy.data.materials.new(name=mat_name or f"{obj.name}_NB_Painted")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new("ShaderNodeOutputMaterial")
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Specular IOR Level"].default_value = specular

    tex = nodes.new("ShaderNodeTexImage")
    tex.image = img
    links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])

    # Bump map (from dedicated relief map if provided, otherwise derived from painted color luminance)
    if bump_strength > 0:
        bump = nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = bump_strength
        bump.inputs["Distance"].default_value = bump_distance
        if relief_path and os.path.isfile(relief_path):
            r_img = bpy.data.images.load(relief_path, check_existing=True)
            r_img.colorspace_settings.name = "Non-Color"
            r_tex = nodes.new("ShaderNodeTexImage")
            r_tex.image = r_img
            links.new(r_tex.outputs["Color"], bump.inputs["Height"])
        else:
            bw = nodes.new("ShaderNodeRGBToBW")
            links.new(tex.outputs["Color"], bw.inputs["Color"])
            links.new(bw.outputs["Val"], bump.inputs["Height"])
        links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    # Optional Emission / Glow Mask (white = glowing area, black = non-glowing)
    if emission_mask_path and os.path.isfile(emission_mask_path):
        e_img = bpy.data.images.load(emission_mask_path, check_existing=True)
        e_img.colorspace_settings.name = "Non-Color"
        e_tex = nodes.new("ShaderNodeTexImage")
        e_tex.image = e_img
        mul = nodes.new("ShaderNodeMath")
        mul.operation = "MULTIPLY"
        mul.inputs[1].default_value = emission_strength
        links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        links.new(e_tex.outputs["Color"], mul.inputs[0])
        links.new(mul.outputs["Value"], bsdf.inputs["Emission Strength"])

    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    obj.data.materials.clear()
    obj.data.materials.append(mat)
    for poly in obj.data.polygons:
        poly.material_index = 0
        poly.use_smooth = False
    return mat
