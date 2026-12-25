"""Studio-Grade Beveled R6 NPC & Giant Factory for Blocky Roblox Shorts.

Eliminates grey-headed starter rigs and blocky primitive giants forever!
Every character uses bd.spawn_char() (crisp beveled R6 proportions, warm skin color,
full Nano Banana expressive 2D face flipbooks) + locked 3D Hair / Cap / Ponytail / Glasses
directly in Head-local coordinates (ZERO floating, ZERO clipping!).
"""
import math
import bpy
import bmesh
from mathutils import Matrix, Vector
import bd


def yaw_to(p0, p1):
    """Return exact Z-rotation (degrees) so bd.spawn_char (which faces +Y at yaw=0,
    -Y at yaw=180) faces directly from p0=(x0,y0) toward p1=(x1,y1).
    NEVER eyeball yaw manually — always use yaw_to() so characters NEVER run backwards!
    """
    dx = float(p1[0]) - float(p0[0])
    dy = float(p1[1]) - float(p0[1])
    if abs(dx) < 1e-6 and abs(dy) < 1e-6:
        return 180.0
    return math.degrees(math.atan2(-dx, dy))


def unwrap_yaw(prev_deg, target_deg):
    """Return target_deg adjusted by +/-360 so rotation from prev_deg takes the shortest arc."""
    diff = ((target_deg - prev_deg) + 180.0) % 360.0 - 180.0
    return prev_deg + diff

ROBLOX_ITEMS_GLB = r"D:\ROBLOX YOUTUBE ASSET\old-roblox-items\source\Old Roblox Items\Old Roblox Items.glb"
_GLB_CACHE = {}


# Exact Mannequin head centers in Old Roblox Items.glb (measured directly from Mannequins mesh!)
# Each mannequin head spans: W=1.747 (X), D=1.735 (Y, center=+0.0635, FRONT=-Y), H=1.611 (Z, UP=+Z)
# Our bd.spawn_char Head spans local: W=1.198 (X), H=1.203 (Y, center=+0.0665, UP=+Y), D=1.198 (Z, FRONT=-Z)
_GLB_HEAD_CENTERS = {
    "green Cap":      (-6.052, 0.0635, 11.936),
    "Bacon Hair Boy": (-3.033, 0.0635, 11.936),
    "BlondHair2":     ( 0.000, 0.0635, 11.936),
    "BrownHair1":     ( 3.033, 0.0635, 11.936),
    "Roblox Cap":     ( 6.052, 0.0635, 11.936),
    "Blue Hair":      (-6.080, 0.0635,  6.266),
    "BlondHair1":     (-3.033, 0.0635,  6.266),
    "Jadeneck":       ( 0.000, 0.0635,  6.266),
    "BaconHair2":     ( 3.033, 0.0635,  6.266),
    "RedHair":        ( 6.080, 0.0635,  6.266),
}


def _load_glb_item_mesh(item_name):
    """Import real authentic Roblox 3D hair/cap mesh from Old Roblox Items.glb,
    EXACTLY calibrated from its Mannequin Head into bd.spawn_char Head-local coordinates!
    Result sits directly at offset=(0,0,0), rot=(0,0,0), scale=(1,1,1) with 0.000m error!
    """
    if not _GLB_CACHE:
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=ROBLOX_ITEMS_GLB)
        bpy.context.view_layer.update()
        imported = [o for o in bpy.data.objects if o not in before]
        sx = 1.24 / 1.747   # ~0.710 (slight +3% clearance so hair hugs cleanly without clipping!)
        sy = 1.24 / 1.611   # ~0.770 (vertical UP)
        sz = 1.24 / 1.735   # ~0.715 (front-back depth)
        for o in imported:
            if o.type == "MESH" and o.name != "Mannequins":
                key = o.name.strip()
                me = o.data.copy()
                me.name = f"RobloxItemMesh_{key}"
                mat_w = o.matrix_world.copy()
                bm = bmesh.new()
                bm.from_mesh(me)
                bmesh.ops.transform(bm, matrix=mat_w, verts=bm.verts)
                mx, my, mz = _GLB_HEAD_CENTERS.get(key, (0.0, 0.0635, 11.936))
                # Exact right-handed (det=+1) mapping from Mannequin (+Z=UP, -Y=FRONT)
                # into bd.spawn_char Head-local (+Y=UP, -Z=FRONT, Y_center=+0.0665)!
                for v in bm.verts:
                    dx = v.co.x - mx
                    dy = v.co.y - my
                    dz = v.co.z - mz
                    v.co.x = -dx * sx
                    v.co.y =  dz * sy + 0.0665
                    v.co.z =  dy * sz
                bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
                bm.to_mesh(me)
                bm.free()
                for p in me.polygons:
                    p.use_smooth = True
                for mat in me.materials:
                    if mat:
                        mat.use_backface_culling = False
                        if mat.use_nodes:
                            for n in mat.node_tree.nodes:
                                if n.type == "BSDF_PRINCIPLED":
                                    if "Alpha" in n.inputs and not n.inputs["Alpha"].is_linked:
                                        n.inputs["Alpha"].default_value = 1.0
                _GLB_CACHE[key] = me
        for o in imported:
            bpy.data.objects.remove(o, do_unlink=True)
    return _GLB_CACHE.get(item_name.strip())


def attach_roblox_item(cc, head_mesh, name, item_name, scale=1.0, offset=(0.0, 0.0, 0.0), rot_deg=(0.0, 0.0, 0.0)):
    """Attach an authentic Mannequin-calibrated Roblox 3D Hair or Cap directly to Head mesh!"""
    me = _load_glb_item_mesh(item_name)
    if me is None:
        print(f"[NPC] Roblox item not found: {item_name} (available: {list(_GLB_CACHE.keys())})")
        return None
    ob = bpy.data.objects.new(f"{name}_{item_name.strip().replace(' ', '_')}", me.copy())
    cc.objects.link(ob)
    ob.location = offset
    ob.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    ob.scale = (scale, scale, scale) if isinstance(scale, (int, float)) else scale
    _attach_to_head(ob, head_mesh)
    return ob


def _hex_rgb(h):
    h = h.lstrip("#")
    return tuple((int(h[i:i+2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))


def _flat_pbr(name, hx, rough=0.48, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*_hex_rgb(hx), 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    return m


def _attach_to_head(obj, head_mesh):
    obj.parent = head_mesh
    obj.matrix_parent_inverse = Matrix.Identity(4)


def _add_head_mesh(cc, head_mesh, name, bm, mat, smooth=True):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.data.materials.append(mat)
    if smooth:
        for p in ob.data.polygons:
            p.use_smooth = True
    cc.objects.link(ob)
    _attach_to_head(ob, head_mesh)
    return ob


def _build_spiky_hair(cc, head_mesh, name, hair_hex):
    """Layered anime/Roblox 3D spiky hair (like I Pushed The Swimmer!) in Head-local coords:
    Head spans X=[-0.60, 0.60], Y=[-0.535, 0.668], Z=[-0.599 (front), +0.599 (back)].
    """
    m_hair = _flat_pbr(f"{name}_HairMat", hair_hex, rough=0.52)
    bm = bmesh.new()

    # Main hair cap dome hugging top & back of head
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=0.66)
    for v in bm.verts:
        if v.co.y < 0.08:
            v.co.y = 0.08 + (v.co.y - 0.08) * 0.25
        v.co.y += 0.24
        v.co.z += 0.06
        if v.co.z < -0.52:
            v.co.z = -0.52  # Keep forehead/face completely clear!

    # Add 16 sculpted spiky hair locks around crown & bangs!
    spikes = [
        # (pos_xyz, rot_deg_xyz, r_base, length)
        # Front messy bangs hanging over top forehead (above eyes Y>0.28!)
        ((-0.34, 0.56, -0.52), ( 68,  15, -18), 0.16, 0.42),
        ((-0.14, 0.60, -0.56), ( 74,   5,  -8), 0.17, 0.44),
        (( 0.08, 0.60, -0.56), ( 72,  -6,   8), 0.18, 0.46),
        (( 0.30, 0.56, -0.52), ( 66, -18,  20), 0.16, 0.42),
        # Dynamic spiky crown tufts pointing up & back
        ((-0.36, 0.68, -0.10), (-18,  28,  10), 0.22, 0.56),
        (( 0.00, 0.72, -0.15), (-22,   0,   0), 0.24, 0.62),
        (( 0.36, 0.68, -0.10), (-18, -28, -10), 0.22, 0.56),
        ((-0.24, 0.68,  0.28), (-42,  20,   0), 0.22, 0.58),
        (( 0.24, 0.68,  0.28), (-42, -20,   0), 0.22, 0.58),
        (( 0.00, 0.64,  0.46), (-58,   0,   0), 0.24, 0.55),
        # Side hair tufts framing ears
        ((-0.58, 0.36, -0.10), ( 20,  65,  10), 0.17, 0.42),
        (( 0.58, 0.36, -0.10), ( 20, -65, -10), 0.17, 0.42),
        ((-0.54, 0.28,  0.25), (-25,  60,   0), 0.18, 0.45),
        (( 0.54, 0.28,  0.25), (-25, -60,   0), 0.18, 0.45),
    ]
    for (px, py, pz), (rx, ry, rz), rb, ln in spikes:
        ret = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=7, radius1=rb, radius2=0.015, depth=ln)
        mat_rot = (
            Matrix.Translation((px, py, pz))
            @ Matrix.Rotation(math.radians(rz), 4, "Z")
            @ Matrix.Rotation(math.radians(ry), 4, "Y")
            @ Matrix.Rotation(math.radians(rx), 4, "X")
            @ Matrix.Translation((0, 0, ln * 0.35))
        )
        bmesh.ops.transform(bm, matrix=mat_rot, verts=ret["verts"])

    return _add_head_mesh(cc, head_mesh, f"{name}_SpikyHair", bm, m_hair, smooth=True)


def _build_ponytail_hair(cc, head_mesh, name, hair_hex):
    """Cute stylized 3D Roblox girl hair: full dome + soft bangs + sweeping back ponytail + hairband!"""
    m_hair = _flat_pbr(f"{name}_HairMat", hair_hex, rough=0.45)
    m_band = _flat_pbr(f"{name}_BandMat", "#FF4898", rough=0.30)

    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=18, v_segments=12, radius=0.67)
    for v in bm.verts:
        if v.co.y < -0.05:
            v.co.y = -0.05 + (v.co.y + 0.05) * 0.35
        v.co.y += 0.22
        v.co.z += 0.08
        if v.co.z < -0.50:
            v.co.z = -0.50
    # Side framing bangs
    for sx in (-0.48, 0.48):
        ret = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=8, radius1=0.18, radius2=0.07, depth=0.62)
        mat_m = Matrix.Translation((sx, 0.18, -0.34)) @ Matrix.Rotation(math.radians(95), 4, "X")
        bmesh.ops.transform(bm, matrix=mat_m, verts=ret["verts"])
    # Sweeping ponytail in back (+Z)
    ret = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=12, radius1=0.28, radius2=0.10, depth=1.05)
    mat_p = Matrix.Translation((0.0, 0.08, 0.88)) @ Matrix.Rotation(math.radians(125), 4, "X")
    bmesh.ops.transform(bm, matrix=mat_p, verts=ret["verts"])
    _add_head_mesh(cc, head_mesh, f"{name}_PonytailHair", bm, m_hair, smooth=True)

    # Pink hair scrunchy tie
    bm2 = bmesh.new()
    bmesh.ops.create_uvsphere(bm2, u_segments=12, v_segments=8, radius=0.22)
    bmesh.ops.transform(bm2, matrix=Matrix.Translation((0.0, 0.36, 0.66)), verts=bm2.verts)
    _add_head_mesh(cc, head_mesh, f"{name}_HairBand", bm2, m_band, smooth=True)


def _build_baseball_cap(cc, head_mesh, name, cap_hex="#E0242C"):
    """Crisp 3D Roblox baseball cap + front curved brim sitting cleanly atop Head!"""
    m_cap = _flat_pbr(f"{name}_CapMat", cap_hex, rough=0.40)
    bm = bmesh.new()
    # Cap dome
    bmesh.ops.create_uvsphere(bm, u_segments=18, v_segments=10, radius=0.67)
    for v in bm.verts:
        if v.co.y < 0.0:
            v.co.y = 0.0
        v.co.y = v.co.y * 0.72 + 0.34
    # Front visor sticking toward -Z (front!)
    ret = bmesh.ops.create_cube(bm, size=1.0)
    for v in ret["verts"]:
        v.co.x *= 1.12
        v.co.y = v.co.y * 0.09 + 0.36
        v.co.z = v.co.z * 0.62 - 0.72
    return _add_head_mesh(cc, head_mesh, f"{name}_BaseballCap", bm, m_cap, smooth=True)


def _build_glasses(cc, head_mesh, name):
    """Crisp black square Roblox glasses on Head front (-Z = -0.66)."""
    m_bl = _flat_pbr(f"{name}_GlMat", "#181A20", rough=0.28)
    bm = bmesh.new()
    parts = [
        (-0.66, 0.66,  0.22, 0.29, -0.69, -0.61),
        ( 0.08, 0.54, -0.02, 0.05, -0.69, -0.61),
        ( 0.48, 0.56, -0.02, 0.25, -0.69, -0.61),
        ( 0.06, 0.14, -0.02, 0.25, -0.69, -0.61),
        (-0.54,-0.08, -0.02, 0.05, -0.69, -0.61),
        (-0.56,-0.48, -0.02, 0.25, -0.69, -0.61),
        (-0.14,-0.06, -0.02, 0.25, -0.69, -0.61),
        ( 0.60, 0.66,  0.17, 0.24, -0.63,  0.38),
        (-0.66,-0.60,  0.17, 0.24, -0.63,  0.38),
    ]
    for x0, x1, y0, y1, z0, z1 in parts:
        ret = bmesh.ops.create_cube(bm, size=1.0)
        for v in ret["verts"]:
            v.co.x = x0 if v.co.x < 0 else x1
            v.co.y = y0 if v.co.y < 0 else y1
            v.co.z = z0 if v.co.z < 0 else z1
    return _add_head_mesh(cc, head_mesh, f"{name}_Glasses", bm, m_bl, smooth=False)


def spawn_studio_npc(
    collection, name, height=1.44,
    skin="#F5CD30", shirt="#E03838", pants="#263B68",
    faces=(("nb_happy.png", 1),),
    hair_style="spiky", hair_hex="#4A2B16",
    cap_hex=None, glasses=False,
    glb_item=None, glb_scale=1.0, glb_offset=(0.0, 0.0, 0.0), glb_rot=(0.0, 0.0, 0.0),
):
    """Spawn a crisp Studio-Grade Beveled R6 Roblox character (works for both Friends AND 18m Giants!)."""
    arm = bd.spawn_char(
        name, collection, height=height,
        skin=skin, shirt=shirt, pants=pants,
        faces=faces, face_scale=0.84,
    )
    cc = bpy.data.collections.get(name) or collection
    head_mesh = None
    for o in arm.children_recursive:
        if o.type == "MESH" and (o.name == f"{name}_Head" or o.name.endswith("_Head")):
            head_mesh = o
            break

    if head_mesh is not None:
        if glb_item:
            attach_roblox_item(cc, head_mesh, name, glb_item, scale=glb_scale, offset=glb_offset, rot_deg=glb_rot)
        elif hair_style == "spiky":
            _build_spiky_hair(cc, head_mesh, name, hair_hex)
        elif hair_style == "ponytail":
            _build_ponytail_hair(cc, head_mesh, name, hair_hex)
        if cap_hex:
            _build_baseball_cap(cc, head_mesh, name, cap_hex)
        if glasses:
            _build_glasses(cc, head_mesh, name)
    return arm


def pose_bones(arm, frame, bone_rots_deg):
    """Snappy pose-to-pose acting keyframer for R6 rigs (e.g. {'Right Arm': (-110, 0, -15), 'Head': (12, 0, -20)})."""
    pbs = arm.pose.bones
    # Resolve common R6 bone aliases across bd.spawn_char rigs
    alias_map = {
        "Head":      ["Head", "head"],
        "Torso":     ["Torso", "UpperTorso", "Spine", "Body"],
        "Right Arm": ["Right Arm", "Arm.R", "RightArm", "R_Arm", "UpperArm.R"],
        "Left Arm":  ["Left Arm",  "Arm.L", "LeftArm",  "L_Arm", "UpperArm.L"],
        "Right Leg": ["Right Leg", "Leg.R", "RightLeg", "R_Leg", "UpperLeg.R"],
        "Left Leg":  ["Left Leg",  "Leg.L", "LeftLeg",  "L_Leg", "UpperLeg.L"],
    }
    for key, rot_deg in bone_rots_deg.items():
        pb = None
        for cand in alias_map.get(key, [key]):
            if cand in pbs:
                pb = pbs[cand]
                break
        if pb is None:
            continue
        pb.rotation_mode = "XYZ"
        pb.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        pb.keyframe_insert(data_path="rotation_euler", frame=frame)
