"""Reusable AAA Asset Bank Loader for Blocky Roblox Shorts.

Reads D:\blocky-project\tools\asset_catalog.json (943 Poly Haven 4K HDRIs,
843 AmbientCG/TextureCan/CGBookcase 2K PBR texture sets, 161 3D Props, 4 OpenVDBs).

Usage:
    from tools.pbr_library import apply_polyhaven_hdri, load_pbr_mat, import_asset_prop
    apply_polyhaven_hdri(scene, "kloofendal_48d_partly_cloudy_puresky", strength=1.1, rot_z_deg=20)
    m_marble = load_pbr_mat("Mat_CounterMarble", "Marble012", scale=0.14, coat=0.55)
    m_tiles  = load_pbr_mat("Mat_SubwayTiles",   "Tiles036",  scale=0.18, coat=0.35)
    m_oak    = load_pbr_mat("Mat_KitchenOak",    "Wood026",   scale=0.16, coat=0.20)
"""
import os, json, math
import bpy
from mathutils import Vector

CATALOG_PATH = r"D:\blocky-project\tools\asset_catalog.json"
_CATALOG = None


def _get_catalog():
    global _CATALOG
    if _CATALOG is None:
        with open(CATALOG_PATH, "r", encoding="utf-8") as f:
            _CATALOG = json.load(f)
    return _CATALOG


def _hex_rgb(h):
    h = h.lstrip("#")
    return tuple((int(h[i:i+2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))


def find_hdri(query):
    cat = _get_catalog()
    q = query.lower()
    for p in cat["hdris"]:
        if q in os.path.basename(p).lower():
            return p
    for p in cat["hdris"]:
        if q in p.lower():
            return p
    return None


def apply_polyhaven_hdri(scene, query="kloofendal_48d_partly_cloudy_puresky", strength=1.0, rot_z_deg=0.0):
    """Load a 4K Poly Haven HDRI into scene.world with clean Environment Texture + Z-rotation."""
    hdr_path = query if os.path.isfile(query) else find_hdri(query)
    if not hdr_path:
        print(f"[PBR] HDRI not found for query: {query}")
        return None
    world = scene.world or bpy.data.worlds.new("StudioHDRIWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg  = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = strength
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    img = bpy.data.images.load(hdr_path, check_existing=True)
    env.image = img
    tc  = nt.nodes.new("ShaderNodeTexCoord")
    mp  = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(rot_z_deg))

    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
    nt.links.new(env.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    print(f"[PBR] Applied 4K HDRI: {os.path.basename(hdr_path)} (strength={strength}, rotZ={rot_z_deg})")
    return hdr_path


def find_pbr_dir(query):
    cat = _get_catalog()
    q = query.lower()
    # Exact folder-name match first
    for d in cat["pbr_dirs"]:
        if os.path.basename(d).lower() == q:
            return d, cat["pbr_dirs"][d]
    for d in cat["pbr_dirs"]:
        if q in os.path.basename(d).lower():
            return d, cat["pbr_dirs"][d]
    return None, []


def load_pbr_mat(
    name, query, scale=0.25,
    box_project=True, box_blend=0.2,
    rough_mult=1.0, normal_strength=0.65,
    coat=0.0, metal_override=None, tint_hex=None,
):
    """Build a full Principled BSDF material from any AmbientCG/TextureCan 2K PBR folder:
    Connects Color + AmbientOcclusion + Roughness + Metalness + NormalGL with Box Projection!
    """
    pdir, files = find_pbr_dir(query)
    if not pdir:
        print(f"[PBR] PBR set not found for query: {query}")
        return None

    def pick(*keys):
        for f in files:
            fl = f.lower()
            if any(k in fl for k in keys) and not fl.endswith(".png"):
                return os.path.join(pdir, f)
        for f in files:
            fl = f.lower()
            if any(k in fl for k in keys):
                return os.path.join(pdir, f)
        return None

    f_col  = pick("_color", "albedo", "diffuse", "_col.")
    f_ao   = pick("ambientocclusion", "_ao.")
    f_rgh  = pick("roughness", "_rgh.")
    f_met  = pick("metalness", "metallic", "_met.")
    f_nrm  = pick("normalgl", "normal_gl", "_normal.")

    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out  = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    if coat > 0.0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    sc = scale if isinstance(scale, (tuple, list)) else (scale, scale, scale)
    mp.inputs["Scale"].default_value = sc
    nt.links.new(tc.outputs["Object" if box_project else "UV"], mp.inputs["Vector"])

    def add_tex(path, non_color=False):
        t = nt.nodes.new("ShaderNodeTexImage")
        img = bpy.data.images.load(path, check_existing=True)
        img.colorspace_settings.name = "Non-Color" if non_color else "sRGB"
        t.image = img
        if box_project:
            t.projection = "BOX"
            t.projection_blend = box_blend
        nt.links.new(mp.outputs["Vector"], t.inputs["Vector"])
        return t

    col_out = None
    if f_col:
        t_col = add_tex(f_col, non_color=False)
        col_out = t_col.outputs["Color"]
        if f_ao:
            t_ao = add_tex(f_ao, non_color=True)
            mix_ao = nt.nodes.new("ShaderNodeMix")
            mix_ao.data_type = "RGBA"; mix_ao.blend_type = "MULTIPLY"
            mix_ao.inputs["Factor"].default_value = 0.65
            nt.links.new(col_out, mix_ao.inputs[6])
            nt.links.new(t_ao.outputs["Color"], mix_ao.inputs[7])
            col_out = mix_ao.outputs[2]
        if tint_hex:
            mix_t = nt.nodes.new("ShaderNodeMix")
            mix_t.data_type = "RGBA"; mix_t.blend_type = "MULTIPLY"
            mix_t.inputs["Factor"].default_value = 0.75
            mix_t.inputs[7].default_value = (*_hex_rgb(tint_hex), 1.0)
            nt.links.new(col_out, mix_t.inputs[6])
            col_out = mix_t.outputs[2]
        nt.links.new(col_out, bsdf.inputs["Base Color"])

    if f_rgh:
        t_rgh = add_tex(f_rgh, non_color=True)
        if abs(rough_mult - 1.0) > 1e-3:
            mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.use_clamp = True
            mul.inputs[1].default_value = rough_mult
            nt.links.new(t_rgh.outputs["Color"], mul.inputs[0])
            nt.links.new(mul.outputs["Value"], bsdf.inputs["Roughness"])
        else:
            nt.links.new(t_rgh.outputs["Color"], bsdf.inputs["Roughness"])

    if metal_override is not None:
        bsdf.inputs["Metallic"].default_value = metal_override
    elif f_met:
        t_met = add_tex(f_met, non_color=True)
        nt.links.new(t_met.outputs["Color"], bsdf.inputs["Metallic"])

    if f_nrm:
        t_nrm = add_tex(f_nrm, non_color=True)
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = normal_strength
        nt.links.new(t_nrm.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])

    print(f"[PBR] Loaded 2K PBR: {name} <- {os.path.basename(pdir)}")
    return m


def import_asset_prop(query, col, location=(0, 0, 0), target_height=None, rot_deg=(0, 0, 0), name_prefix=None):
    """Import a real 3D prop (.glb/.blend) from props_polyhaven/props_sketchfab/props_khronos,
    normalize to target_height, base on Z=0, and place cleanly at location!"""
    cat = _get_catalog()
    q = query.lower()
    path = next((p for p in cat["props"] if q in p.lower()), None)
    if not path:
        print(f"[PBR] 3D prop not found for query: {query}")
        return None

    before = set(bpy.data.objects)
    if path.lower().endswith((".glb", ".gltf")):
        bpy.ops.import_scene.gltf(filepath=path)
    elif path.lower().endswith(".blend"):
        with bpy.data.libraries.load(path, link=False) as (df, dt):
            dt.objects = [n for n in df.objects if not n.startswith(("Camera", "Light", "Sun"))]
        for o in dt.objects:
            if o is not None:
                bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    added = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in added if o.type == "MESH"]
    if not meshes:
        return None

    root = bpy.data.objects.new(name_prefix or f"Prop_{os.path.splitext(os.path.basename(path))[0][:18]}", None)
    col.objects.link(root)
    # Find top-level roots of imported hierarchy
    top = [o for o in added if o.parent not in added]
    # Measure world bbox
    pts = [m.matrix_world @ Vector(b) for m in meshes for b in m.bound_box]
    min_x, max_x = min(v.x for v in pts), max(v.x for v in pts)
    min_y, max_y = min(v.y for v in pts), max(v.y for v in pts)
    min_z, max_z = min(v.z for v in pts), max(v.z for v in pts)
    cx, cy = 0.5 * (min_x + max_x), 0.5 * (min_y + max_y)
    raw_h = max(1e-4, max_z - min_z)
    scale = (target_height / raw_h) if target_height else 1.0

    for o in top:
        o.location = (o.location.x - cx, o.location.y - cy, o.location.z - min_z)
        o.parent = root
    for o in added:
        for c in list(o.users_collection):
            if c != col:
                c.objects.unlink(o)
        if o.name not in col.objects:
            col.objects.link(o)

    root.scale = (scale, scale, scale)
    root.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    root.location = location
    print(f"[PBR] Imported 3D prop: {os.path.basename(path)} -> {root.name} (h={target_height})")
    return root
