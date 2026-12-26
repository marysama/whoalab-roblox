"""WhoaLab Roblox-style 3D proof: reverse waterfall (Kinder Downfall).
Blender EEVEE, 720x1280, 24fps. Uses REAL curated assets from this repo:
- HD face textures (assets/roblox/starter-rigs/faces)
- Hair meshes from Old Roblox Items.glb (auto-fitted to heads)
- Kenney particle sprites for spray glow
Env: FRAMES (default 192=8s), STILL=1 renders frame 1+132 only via frame list.
Output: out/frames/f####.png
"""
import bpy, os, math, random
from mathutils import Vector

random.seed(7)
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
FRAMES = int(os.environ.get("FRAMES", "192"))
FPS = 24

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE_NEXT" if hasattr(sc, "eevee") else "BLENDER_EEVEE"
try:
    sc.eevee.taa_render_samples = 8
    sc.eevee.use_bloom = False
    sc.eevee.bloom_threshold = 0.85
    sc.eevee.bloom_intensity = 0.35
    sc.eevee.use_shadow = True
except Exception as e:
    print("eevee opts", e)
sc.render.resolution_x, sc.render.resolution_y = 720, 1280
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, FRAMES
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.compression = 0
sc.render.filepath = os.path.join(ROOT, "out", "frames", "f")
os.makedirs(os.path.dirname(sc.render.filepath), exist_ok=True)
sc.view_settings.view_transform = "Standard"
world = bpy.data.worlds.new("W"); sc.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.22, 0.60, 1.0, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.62

def mat(name, rgb, rough=0.38, alpha=1.0, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    bs = m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (*rgb, 1)
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Alpha"].default_value = alpha
    if emit:
        bs.inputs["Emission Color"].default_value = (*rgb, 1)
        bs.inputs["Emission Strength"].default_value = emit
    if alpha < 1:
        m.surface_render_method = "BLENDED" if hasattr(m, "surface_render_method") else m.blend_method
        try: m.blend_method = "BLEND"
        except Exception: pass
    return m

def tex_mat(name, path):
    m = bpy.data.materials.new(name); m.use_nodes = True; m.use_backface_culling = False
    nt = m.node_tree; bs = nt.nodes["Principled BSDF"]
    bs.inputs["Roughness"].default_value = 0.45
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(path)
    nt.links.new(tex.outputs["Color"], bs.inputs["Base Color"])
    nt.links.new(tex.outputs["Alpha"], bs.inputs["Alpha"])
    try: m.blend_method = "BLEND"
    except Exception: pass
    if hasattr(m, "surface_render_method"):
        try: m.surface_render_method = "BLENDED"
        except Exception: pass
    return m

def box(name, loc, scale, material, bevel=0.035, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        mod = o.modifiers.new("bev", "BEVEL"); mod.width = bevel; mod.segments = 2
    if material: o.data.materials.append(material)
    return o

def cyl(name, loc, radius, depth, material, verts=28, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name
    if material: o.data.materials.append(material)
    return o

def ball(name, loc, scale, material):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, location=loc)
    o = bpy.context.object; o.name = name; o.scale = scale
    bpy.ops.object.shade_smooth()
    if material: o.data.materials.append(material)
    return o

def ground_mat():
    m = bpy.data.materials.new("grass_tex"); m.use_nodes = True
    nt = m.node_tree; bs = nt.nodes["Principled BSDF"]; bs.inputs["Roughness"].default_value = 0.62
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (7, 7, 7)
    tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = bpy.data.images.load(os.path.join(ROOT, "assets/textures/grass_roblox_green.png"))
    tex.extension = "REPEAT"
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], bs.inputs["Base Color"])
    return m

# ---------- materials ----------
GREEN = ground_mat()
GREEN_D = mat("grass_dark", (0.10, 0.55, 0.18), 0.55)
GRAY = mat("cliff", (0.42, 0.45, 0.52), 0.6)
GRAY_L = mat("cliff_l", (0.55, 0.58, 0.65), 0.6)
WATER = mat("water", (0.04, 0.45, 0.98), 0.12, alpha=0.68)
WATER_D = mat("pool", (0.05, 0.42, 0.95), 0.08)
DROP = mat("droplet", (0.62, 0.86, 1.0), 0.1, alpha=0.85, emit=0.25)
FOAM = mat("foam", (0.96, 0.99, 1.0), 0.35, alpha=0.92)
WHITE = mat("cloud", (1, 1, 1), 0.7)
YELLOW = mat("skin_y", (0.98, 0.80, 0.10), 0.4)
SKIN = mat("skin", (0.98, 0.76, 0.55), 0.45)
BLUE = mat("shirt_blue", (0.05, 0.35, 0.95), 0.45)
PINK = mat("shirt_pink", (0.98, 0.30, 0.55), 0.45)
LEGS_G = mat("legs_green", (0.10, 0.68, 0.22), 0.5)
LEGS_P = mat("legs_purple", (0.48, 0.20, 0.85), 0.5)
ORANGE = mat("obby_orange", (0.98, 0.55, 0.10), 0.45)
TRUNK = mat("trunk", (0.42, 0.24, 0.10), 0.65)
LEAF = mat("leaf", (0.12, 0.62, 0.25), 0.55)
SUNM = mat("sun", (1.0, 0.85, 0.25), 0.3, emit=1.6)

# ---------- baseplate with studs ----------
box("baseplate", (0, -0.6, -0.22), (16, 15, 0.45), GREEN, bevel=0.06)
stud = cyl("stud", (-6.3, -6.6, 0.06), 0.16, 0.12, GREEN_D, verts=16)
for axis, count, off in (("X", 15, 0.9), ("Y", 14, 0.9)):
    mod = stud.modifiers.new("arr" + axis, "ARRAY")
    mod.count = count; mod.relative_offset_displace = (0, 0, 0)
    mod.constant_offset_displace = (off if axis == "X" else 0, off if axis == "Y" else 0, 0)
    mod.use_constant_offset = True; mod.use_relative_offset = False

# ---------- cliff + plateau (right) ----------
for i, (z, w) in enumerate([(0.7, 3.4), (2.1, 3.1), (3.5, 2.8), (4.9, 2.5)]):
    box(f"cliff{i}", (3.55 - i * 0.12, 1.6, z), (w, 3.6, 1.5), GRAY if i % 2 == 0 else GRAY_L, bevel=0.09)
box("plateau", (3.3, 1.6, 5.85), (3.4, 4.0, 0.5), GREEN, bevel=0.07)
# stream on plateau toward edge
box("stream", (3.0, 0.55, 6.13), (1.1, 2.2, 0.08), WATER_D, bevel=0.03)
# blocky tree on plateau
cyl("trunk", (4.5, 2.6, 6.7), 0.22, 1.3, TRUNK, verts=10)
for j, (dx, dy, dz, s) in enumerate([(0, 0, 7.8, 1.25), (-0.75, 0, 7.3, 0.9), (0.75, 0.2, 7.35, 0.95), (0, -0.6, 7.4, 0.85)]):
    box(f"leaf{j}", (4.5 + dx, 2.6 + dy, dz), (s, s, s), LEAF, bevel=0.16)

# ---------- pool + rings ----------
pool = cyl("pool", (2.55, -0.7, 0.10), 2.05, 0.22, WATER_D, verts=40)
rings = []
for i in range(3):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.55 + i * 0.42, minor_radius=0.035,
                                     major_segments=40, minor_segments=8, location=(2.55, -0.7, 0.24))
    r = bpy.context.object; r.name = f"ring{i}"; r.data.materials.append(FOAM); rings.append(r)

# ---------- waterfall column climbing UP ----------
col = cyl("fall_column", (2.55, 0.05, 3.05), 0.78, 5.9, WATER, verts=28)
col.scale = (1.0, 0.62, 1.0)
# white streaks inside column, moving up
streaks = []
for i in range(18):
    a = random.uniform(0, math.tau); rr = random.uniform(0.12, 0.5)
    x, y = 2.55 + math.cos(a) * rr, 0.05 + math.sin(a) * rr * 0.6
    s = box(f"streak{i}", (x, y, 0.4), (0.07, 0.07, random.uniform(0.5, 0.95)), FOAM, bevel=0.03)
    streaks.append((s, random.uniform(0, 5.6)))
# droplets climbing + spray at top
drops = []
for i in range(64):
    a = random.uniform(0, math.tau); rr = random.uniform(0.25, 0.95)
    x, y = 2.55 + math.cos(a) * rr, 0.05 + math.sin(a) * rr * 0.62
    sz = random.uniform(0.055, 0.16)
    d = ball(f"drop{i}", (x, y, 0.3), (sz, sz, sz * 1.25), DROP)
    drops.append((d, random.uniform(0, 6.1), random.uniform(0.85, 1.25)))
spray = []
for i in range(24):
    a = random.uniform(0, math.tau); rr = random.uniform(0.15, 1.15)
    sz = random.uniform(0.10, 0.30)
    s = ball(f"spray{i}", (2.55 + math.cos(a) * rr, 0.1 + math.sin(a) * rr * 0.6, 6.25 + random.uniform(0, 0.55)),
             (sz, sz, sz * 0.8), FOAM)
    spray.append(s)
# Kenney sprites omitted: read as giant bubble in still v1
sprites = []

# ---------- floating obby islands + clouds + sun ----------
islands = []
for i, (loc, m) in enumerate([((-3.4, 2.2, 4.6), ORANGE), ((-1.5, 3.0, 6.1), GREEN), ((-4.6, 3.4, 6.8), PINK)]):
    isl = box(f"island{i}", loc, (1.7, 1.7, 0.42), m, bevel=0.08)
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=1.05, radius2=0.0, depth=0.95,
                                    location=(loc[0], loc[1], loc[2] - 0.68), rotation=(math.pi, 0, math.radians(45)))
    cone = bpy.context.object; cone.name = f"island_tip{i}"; cone.data.materials.append(GRAY_L)
    for sx in (-0.5, 0, 0.5):
        for sy in (-0.5, 0.5):
            cyl(f"istud{i}", (loc[0] + sx, loc[1] + sy, loc[2] + 0.27), 0.13, 0.12, m, verts=12)
    islands.append((isl, cone, loc[2]))
clouds = []
for i, loc in enumerate([(-4.2, 4.5, 8.3), (0.4, 5.0, 9.0), (4.8, 4.8, 8.6), (-1.8, 4.2, 7.4)]):
    grp = []
    for dx, s in [(-0.85, 0.62), (0, 0.85), (0.85, 0.6)]:
        grp.append(ball(f"cloud{i}", (loc[0] + dx, loc[1], loc[2]), (s * 1.5, s * 0.8, s * 0.62), WHITE))
    clouds.append(grp)
ball("sun", (-4.9, 5.5, 9.3), (0.85, 0.3, 0.85), SUNM)


# ---------- obby dressing: path, checkpoint, trees, platforms, flowers ----------
RED = mat("obby_red", (0.95, 0.16, 0.20), 0.42)
CYANM = mat("obby_cyan", (0.05, 0.75, 0.95), 0.42)
PURPLEM = mat("obby_purple", (0.55, 0.25, 0.95), 0.42)
YELLOWM = mat("obby_yellow", (1.0, 0.78, 0.08), 0.42)
DARKG = mat("shadow_blob", (0.05, 0.42, 0.14), 0.7)
# checker path toward pool
for i in range(7):
    box(f"path{i}", (-3.6 + i * 0.92, -0.75 + i * 0.22, 0.055), (0.86, 0.86, 0.11),
        YELLOWM if i % 2 == 0 else ORANGE, bevel=0.045, rot=(0, 0, math.radians(18)))
# foreground obby blocks (fill bottom corners, clear of caption centre)
for i, (x, m) in enumerate([(-4.7, RED), (-3.55, CYANM), (3.9, PURPLEM), (5.0, YELLOWM)]):
    box(f"fgblock{i}", (x, -4.55, 0.28), (1.05, 1.05, 0.56), m, bevel=0.07)
    cyl(f"fgstud{i}", (x, -4.55, 0.62), 0.20, 0.13, m, verts=14)
# checkpoint arch, left background
for sx in (-5.15, -3.35):
    box("arch_post", (sx, 2.9, 1.55), (0.42, 0.42, 3.1), RED, bevel=0.05)
box("arch_top", (-4.25, 2.9, 3.28), (2.25, 0.46, 0.48), YELLOWM, bevel=0.06)
for i in range(5):
    box(f"arch_sq{i}", (-5.0 + i * 0.38, 2.64, 3.28), (0.30, 0.06, 0.34), WHITE if i % 2 else mat("chk", (0.08,0.08,0.12), 0.5), bevel=0.01)
# blocky trees scattered with scene logic (edges, plateau, background)
def block_tree(x, y, z, sc_):
    cyl("tree_trunk", (x, y, z + 0.55 * sc_), 0.16 * sc_, 1.1 * sc_, TRUNK, verts=10)
    for dx, dy, dz, ss in [(0,0,1.55,1.15),(-0.55,0,1.2,0.8),(0.55,0.1,1.25,0.85),(0,-0.4,1.3,0.75)]:
        box("tree_leaf", (x + dx*sc_, y + dy*sc_, z + dz*sc_), (ss*sc_, ss*sc_, ss*sc_), LEAF, bevel=0.14*sc_)
block_tree(-4.9, 1.7, 0, 1.25)
block_tree(5.4, 1.4, 0, 1.1)
block_tree(0.95, 3.1, 0, 0.95)
block_tree(-4.7, 3.3, 0, 1.05)
# distant plastic mountains
for i, (x, h, m) in enumerate([(-6.2, 3.4, GRAY_L), (-3.8, 2.5, CYANM), (6.4, 3.0, GRAY)]):
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=1.7, radius2=0.0, depth=h,
                                    location=(x, 5.2, h/2), rotation=(0, 0, math.radians(45)))
    mo = bpy.context.object; mo.name = f"mountain{i}"; mo.data.materials.append(m)
# flowers + grass tufts spread over baseplate
FLOWER = [RED, PINK, YELLOWM, PURPLEM, WHITE]
for i in range(26):
    x, y = random.uniform(-6.2, 6.2), random.uniform(-4.6, 2.6)
    if abs(x - 2.55) < 2.2 and abs(y + 0.7) < 2.2: continue
    if -4.6 < x < 0.4 and -3.8 < y < -1.2: continue
    cyl(f"stem{i}", (x, y, 0.16), 0.025, 0.32, GREEN_D, verts=6)
    ball(f"flower{i}", (x, y, 0.38), (0.11, 0.11, 0.09), FLOWER[i % len(FLOWER)])
# upward chevron arrows inside waterfall (reads FALLING UP instantly)
arrows = []
for i in range(5):
    bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.21, radius2=0.0, depth=0.42,
                                    location=(2.55, -0.62, 0.9 + i * 1.15))
    a = bpy.context.object; a.name = f"uparrow{i}"; a.scale = (1, 0.35, 1)
    a.data.materials.append(mat(f"arrowm{i}", (0.78,0.96,1.0), 0.25, alpha=0.85, emit=0.18))
    arrows.append((a, i * 1.15))
# fake contact shadows under characters
for x, y, r in [(-0.55, -2.35, 1.05), (-2.72, -2.85, 0.95)]:
    sh = cyl("blob_shadow", (x, y, 0.045), r, 0.05, DARKG, verts=24)
    sh.scale = (1.25, 0.72, 1)

# ---------- characters: REAL starter rigs from Drive pack ----------
# Provenance: Drive ASSET ROBLOX VIDEO / starter-rigs / Roblox Starter Rigs v1.2.zip
#   -> Rigs/Starter_Boy_Rig.blend (hero), Rigs/Starter_Girl_Rig.blend (friend)
# Faces: starter-rigs / Roblox HD Faces. No procedural box characters.
FACES = os.path.join(ROOT, "assets/roblox/starter-rigs/faces/Roblox HD Faces")
RIGS = os.path.join(ROOT, "assets/roblox/starter-rigs/rigs")

DEBUG = []
def load_rig(name, blend_file, x, y, face_file, target_h=3.35, yaw_deg=18, shirt=None, legs=None, skin=None, hair_c=None):
    path = os.path.join(RIGS, blend_file)
    with bpy.data.libraries.load(path) as (data_from, data_to):
        data_to.objects = list(data_from.objects)
    objs = [o for o in data_to.objects if o is not None]
    DEBUG.append(f"RIG {name} objects: {[(o.name, o.type) for o in objs]}")
    keep = []
    for o in objs:
        if o.type in ("CAMERA", "LIGHT"):
            bpy.data.objects.remove(o, do_unlink=True); continue
        bpy.context.scene.collection.objects.link(o)
        keep.append(o)
    arm = next((o for o in keep if o.type == "ARMATURE"), None)
    if arm:
        DEBUG.append(f"RIG {name} bones: {[b.name for b in arm.data.bones]}")
        for pb in arm.pose.bones:
            if pb.constraints:
                DEBUG.append(f"CONSTRAINT {name} {pb.name} {[(c.name,c.type) for c in pb.constraints]}")
            for c in pb.constraints:
                if c.type == "IK":
                    c.mute = True
        arm.hide_render = True
    for o in keep:
        if o.type not in ("MESH", "ARMATURE"):
            o.hide_render = True
        if o.type == "MESH":
            n = o.name.lower()
            if any(n.startswith(p) for p in ("plane", "cube", "circle", "gear", "icosphere", "woman head", "man head")):
                o.hide_render = True
            m = None
            if "hair" in n: m = mat(name+"_hairm", hair_c or (0.35,0.18,0.08), 0.42)
            elif "head" in n or "arm" in n or "hand" in n: m = skin
            elif "leg" in n or "foot" in n: m = legs
            elif "torso" in n or "body" in n or "shirt" in n: m = shirt
            if m:
                o.data.materials.clear(); o.data.materials.append(m)
    bpy.context.view_layer.update()
    def bbox():
        pts = []
        for o in keep:
            if o.type == "MESH" and not o.hide_render:
                pts += [o.matrix_world @ Vector(c) for c in o.bound_box]
        return Vector(map(min, zip(*pts))), Vector(map(max, zip(*pts)))
    mn, mx = bbox()
    DEBUG.append(f"RIG {name} raw bbox {tuple(mn)} {tuple(mx)}")
    k = target_h / max(mx.z - mn.z, 0.001)
    cx, cy = (mn.x + mx.x) / 2, (mn.y + mx.y) / 2
    bpy.ops.object.empty_add(location=(0, 0, 0))
    root = bpy.context.object; root.name = name + "_root"
    for o in keep:
        if o.parent is None:
            mw = o.matrix_world.copy()
            o.parent = root
            o.matrix_parent_inverse = root.matrix_world.inverted()
            o.matrix_world = mw
    for o in keep:
        if o.parent is root:
            o.location.x -= cx; o.location.y -= cy; o.location.z -= mn.z
    root.location = (x, y, 0)
    root.scale = (k, k, k)
    root.rotation_euler = (0, 0, math.radians(yaw_deg))
    bpy.context.view_layer.update()
    mn, mx = bbox()
    DEBUG.append(f"RIG {name} final bbox {tuple(mn)} {tuple(mx)} k={k}")
    head_z = mx.z - target_h * 0.15
    bpy.ops.mesh.primitive_plane_add(location=(x, y, head_z))
    face = bpy.context.object; face.name = name + "_face"
    face.rotation_euler = (math.radians(90), 0, 0)
    fw = 0.70
    face.scale = (fw, fw * 0.92, 1)
    face.location = (x + 0.03, y - 0.66, head_z + target_h * 0.035)
    face.data.materials.append(tex_mat(name + "_facemat", os.path.join(FACES, face_file)))
    return {"root": root, "arm": arm, "objs": keep, "face": face}

def pose_bone(rig, keywords, euler_deg):
    arm = rig["arm"]
    if not arm: return None
    for pb in arm.pose.bones:
        n = pb.name.lower()
        if all(kw in n for kw in keywords):
            pb.rotation_mode = "XYZ"
            pb.rotation_euler = tuple(math.radians(a) for a in euler_deg)
            DEBUG.append(f"POSE {pb.name} {euler_deg}")
            return pb
    DEBUG.append(f"POSE MISS {keywords}")
    return None

hero = load_rig("hero", "Starter_Blocky_Rig.blend", -0.55, -2.35, "Epic Face.png", target_h=3.95, yaw_deg=196, shirt=BLUE, legs=LEGS_G, skin=YELLOW, hair_c=(0.55,0.28,0.10))
friend = load_rig("friend", "Starter_Blocky_Rig.blend", -2.72, -2.85, "Crazy Happy.png", target_h=3.55, yaw_deg=190, shirt=PINK, legs=LEGS_P, skin=mat("skin2", (0.96, 0.62, 0.38), 0.45), hair_c=(0.16,0.08,0.05))
hero_arm = pose_bone(hero, ["upperarm", "l"], (0, 0, -174))
pose_bone(hero, ["upperarm", "r"], (0, 0, 6))
friend_arm = pose_bone(friend, ["upperarm", "r"], (0, 0, 172))
pose_bone(friend, ["upperarm", "l"], (0, 0, -168))
pose_bone(hero, ["head"], (-18, 0, 0))
pose_bone(friend, ["head"], (-14, 0, 0))


GLB = os.path.join(ROOT, "assets/roblox/old-roblox-items/source/Old Roblox Items/Old Roblox Items.glb")
def add_hair(rig, want, x, y, top_z, color, width=1.10, seat=0.30):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=GLB)
    imported = [o for o in bpy.data.objects if o not in before]
    keep = next((o for o in imported if o.name.strip().startswith(want)), None)
    for o in imported:
        if o is not keep: bpy.data.objects.remove(o, do_unlink=True)
    if not keep:
        DEBUG.append(f"HAIR MISS {want} {[o.name for o in imported]}"); return
    keep.data.materials.clear(); keep.data.materials.append(mat(want+"_m", color, 0.42))
    bpy.context.view_layer.update()
    pts = [keep.matrix_world @ Vector(c) for c in keep.bound_box]
    mn = Vector(map(min, zip(*pts))); mx = Vector(map(max, zip(*pts)))
    k = width / max(mx.x - mn.x, 0.001)
    keep.scale = tuple(v * k for v in keep.scale)
    bpy.context.view_layer.update()
    pts = [keep.matrix_world @ Vector(c) for c in keep.bound_box]
    mn = Vector(map(min, zip(*pts))); mx = Vector(map(max, zip(*pts)))
    keep.location.x += x - (mn.x + mx.x) / 2
    keep.location.y += (y + 0.05) - (mn.y + mx.y) / 2
    keep.location.z += (top_z - seat) - mn.z
    rig.setdefault("extra", []).append(keep)
    bpy.context.view_layer.update()
    pts = [keep.matrix_world @ Vector(c) for c in keep.bound_box]
    DEBUG.append(f"HAIR {want} bbox {tuple(map(min, zip(*pts)))} {tuple(map(max, zip(*pts)))}")
add_hair(hero, "Bacon Hair Boy", -0.55, -2.35, 3.95, (0.55, 0.28, 0.10), width=1.52, seat=0.42)
add_hair(friend, "BrownHair1", -2.72, -2.85, 3.55, (0.16, 0.08, 0.05), width=1.38, seat=0.50)


# ---------- v3: clothing texture panels (original artwork, catalog technique) ----------
def clothing_panel(rig, x, y, z, w, h, texfile, name):
    bpy.ops.mesh.primitive_plane_add(location=(x, y, z))
    o = bpy.context.object; o.name = name
    o.rotation_euler = (math.radians(90), 0, 0); o.scale = (w/2, h/2, 1)
    o.data.materials.append(tex_mat(name+"_mat", os.path.join(ROOT, "assets/textures", texfile)))
    rig.setdefault("extra", []).append(o); return o
# torso fronts (characters face -Y toward camera)
clothing_panel(hero, -0.55, -2.98, 2.18, 1.62, 1.72, "hero_hoodie.png", "hero_shirt")
clothing_panel(friend, -2.72, -3.42, 1.96, 1.45, 1.55, "friend_hoodie.png", "friend_shirt")
clothing_panel(hero, -0.55, -2.92, 0.82, 1.42, 1.55, "hero_jeans.png", "hero_pants")
clothing_panel(friend, -2.72, -3.36, 0.74, 1.28, 1.40, "friend_jeans.png", "friend_pants")
# sleeve cuffs
for rig, x, y, m in ((hero,-0.55,-2.35,BLUE),(friend,-2.72,-2.85,PINK)):
    for dx in (-1.02, 1.02):
        c = cyl("cuff", (x+dx, y, 1.55), 0.30, 0.42, WHITE, verts=14)
        rig.setdefault("extra", []).append(c)

# ---------- v3: face flipbook expressions per beat ----------
def face_variant(rig, x, y, z, face_file, name):
    bpy.ops.mesh.primitive_plane_add(location=(x, y, z))
    o = bpy.context.object; o.name = name
    o.rotation_euler = (math.radians(90), 0, 0); o.scale = (0.70, 0.64, 1)
    o.data.materials.append(tex_mat(name+"_mat", os.path.join(FACES, face_file)))
    rig.setdefault("extra", []).append(o); return o
hero_faces = [hero["face"],
              face_variant(hero, -0.52, -3.01, 3.42, "Absolutely Shocked.png", "hero_face_shock"),
              face_variant(hero, -0.52, -3.01, 3.42, "Cheerful Grin.png", "hero_face_grin")]
friend_faces = [friend["face"],
                face_variant(friend, -2.69, -3.51, 3.06, "Absolutely Shocked.png", "friend_face_shock"),
                face_variant(friend, -2.69, -3.51, 3.06, "Crazy Happy.png", "friend_face_happy")]
FACE_BEATS = [(1, 0), (49, 1), (121, 2)]  # frame -> variant index

# ---------- v3: denser obby set ----------
# stair platforms up left side
for i in range(6):
    box(f"stair{i}", (-5.6 + i*0.15, 0.4 - i*0.55, 0.35 + i*0.55), (1.25, 1.25, 0.32),
        [RED, ORANGE, YELLOWM, GREEN_D, CYANM, PURPLEM][i], bevel=0.06)
    cyl(f"stair_stud{i}", (-5.6 + i*0.15, 0.4 - i*0.55, 0.58 + i*0.55), 0.20, 0.14, WHITE, verts=12)
# trampoline + rings right foreground
cyl("tramp_base", (4.9, -3.3, 0.30), 0.95, 0.55, RED, verts=24)
cyl("tramp_top", (4.9, -3.3, 0.62), 0.80, 0.12, CYANM, verts=24)
for i, (x, z, m) in enumerate([(5.3, 2.4, YELLOWM), (5.3, 4.1, PINK), (-5.9, 5.2, CYANM)]):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.62, minor_radius=0.11, major_segments=28, minor_segments=10,
                                     location=(x, 1.9, z))
    r = bpy.context.object; r.name = f"obby_ring{i}"; r.data.materials.append(m)
# fence posts along back + sign board
for i in range(9):
    box(f"fence{i}", (-6.0 + i*1.5, 3.9, 0.55), (0.16, 0.16, 1.1), WHITE, bevel=0.03)
box("fence_rail", (0, 3.9, 0.92), (12.4, 0.10, 0.16), WHITE, bevel=0.03)
box("sign_post", (-4.15, -1.15, 0.75), (0.18, 0.18, 1.5), TRUNK, bevel=0.03)
box("sign_board", (-4.15, -1.15, 1.72), (1.55, 0.12, 0.85), YELLOWM, bevel=0.05)
box("sign_arrow", (-4.15, -1.24, 1.72), (0.95, 0.06, 0.30), RED, bevel=0.03)
# extra block trees + lava-style obby strips foreground edges
block_tree(6.1, -0.6, 0, 1.0); block_tree(-6.2, -2.2, 0, 0.9)
for i in range(5):
    box(f"strip{i}", (-5.9 + i*0.05, -4.9 + i*0.0, 0.10), (0.8, 0.8, 0.2), RED if i % 2 else ORANGE, bevel=0.04)

# ---------- lights + camera ----------
bpy.ops.object.light_add(type="SUN", location=(-6, -4, 12))
sun = bpy.context.object; sun.data.energy = 6.5
sun.data.angle = 0.02
sun.rotation_euler = (math.radians(52), math.radians(8), math.radians(-32))
bpy.ops.object.light_add(type="AREA", location=(0, -9, 6))
fill = bpy.context.object; fill.data.energy = 90; fill.data.size = 7
fill.rotation_euler = (math.radians(72), 0, 0)

bpy.ops.object.empty_add(location=(0.15, 0.2, 2.75))
target = bpy.context.object
bpy.ops.object.camera_add(location=(-0.7, -15.2, 4.55))
cam = bpy.context.object; sc.camera = cam; cam.data.lens = 40
con = cam.constraints.new("TRACK_TO"); con.target = target
con.track_axis = "TRACK_NEGATIVE_Z"; con.up_axis = "UP_Y"

# ---------- animation ----------
def key(o, frame):
    o.keyframe_insert("location", frame=frame)
    o.keyframe_insert("rotation_euler", frame=frame)
    o.keyframe_insert("scale", frame=frame)

Z0 = {}
BASE_K = {id(hero["root"]): hero["root"].scale.x, id(friend["root"]): friend["root"].scale.x}
for f in range(1, FRAMES + 1, 4):
    t = (f - 1) / FPS
    # droplets + streaks climb upward, wrap
    for d, off, sp in drops:
        d.location.z = 0.3 + ((off + t * 2.6 * sp) % 6.1)
        d.keyframe_insert("location", frame=f)
    for s, off in streaks:
        s.location.z = 0.45 + ((off + t * 3.4) % 5.6)
        s.keyframe_insert("location", frame=f)
    for a, off in arrows:
        a.location.z = 0.85 + ((off + t * 2.3) % 5.4)
        a.keyframe_insert("location", frame=f)
    for i, r in enumerate(rings):
        ph = ((t * 0.55 + i / 3) % 1.0)
        r.scale = (0.55 + ph * 1.15,) * 2 + (1,)
        r.keyframe_insert("scale", frame=f)
    for isl, cone, z0 in islands:
        dz = math.sin(t * 1.1 + z0) * 0.14
        isl.location.z = z0 + dz; cone.location.z = z0 - 0.68 + dz
        isl.keyframe_insert("location", frame=f); cone.keyframe_insert("location", frame=f)
    for grp in clouds:
        for c in grp:
            c.location.x += 0.0  # base stored below via offset
    # hero point up + bounce, friend wave (real rig bones)
    if hero_arm:
        hero_arm.rotation_euler = (0, 0, math.radians(-174 + math.sin(t * 5.2) * 13))
        hero_arm.keyframe_insert("rotation_euler", frame=f)
    if friend_arm:
        friend_arm.rotation_euler = (0, 0, math.radians(172 + math.sin(t * 7.4) * 16))
        friend_arm.keyframe_insert("rotation_euler", frame=f)
    for rig, ph in ((hero, 0.0), (friend, 1.4)):
        sp = math.sin(t * 5.2 + ph)
        bz = abs(sp) * 0.17
        rig["root"].location.z = bz
        rig["root"].keyframe_insert("location", frame=f)
        base_k = BASE_K[id(rig["root"])]
        rig["root"].scale = (base_k*(1+0.045*sp), base_k*(1+0.045*sp), base_k*(1-0.06*sp))
        rig["root"].keyframe_insert("scale", frame=f)
        rig["root"].rotation_euler.z = rig["root"].rotation_euler.z  # yaw kept
        rig["root"].rotation_euler.x = math.radians(math.sin(t*5.2+ph)*3.5)
        rig["root"].keyframe_insert("rotation_euler", frame=f)
        for o in [rig["face"]] + rig.get("extra", []):
            o.location.z = Z0.setdefault(o.name, o.location.z) + bz
            o.keyframe_insert("location", frame=f)
    # camera: 3 fast-cut shots, never static, faces big (snx-style numbers)
    if f < 61:      # shot 1 close on faces, dolly-in
        cam.location = (-1.45 + t*0.10, -13.4 + t*0.55, 3.85 + math.sin(t*1.4)*0.10)
        target.location = (-0.55, -1.2, 2.70)
    elif f < 121:   # shot 2 whip to waterfall wide
        u = t - 2.5
        cam.location = (0.9 - u*0.35, -14.6 + u*0.45, 4.9 + math.sin(u*1.2)*0.15)
        target.location = (1.15, 0.1, 3.15)
    else:           # shot 3 crash push back to faces
        u = t - 5.0
        cam.location = (-1.60 + u*0.16, -14.0 + u*0.85, 3.95 - u*0.12)
        target.location = (-0.55, -1.2, 2.75)
    cam.keyframe_insert("location", frame=f)
    target.keyframe_insert("location", frame=f)
    for i, s in enumerate(spray):
        s.location.z = Z0.setdefault(s.name, s.location.z) + math.sin(t * 2.4 + i) * 0.10
        s.keyframe_insert("location", frame=f)

for faces in (hero_faces, friend_faces):
    for bf, idx in FACE_BEATS:
        for i, fo in enumerate(faces):
            fo.hide_render = (i != idx)
            fo.keyframe_insert("hide_render", frame=bf)
            if bf > 1:
                fo.hide_render = (i != FACE_BEATS[FACE_BEATS.index((bf, idx))-1][1])
                fo.keyframe_insert("hide_render", frame=bf-1)
    for i, fo in enumerate(faces): fo.hide_render = (i != 0)

# linear interpolation everywhere (no ease weirdness on wraps)
for o in bpy.data.objects:
    if o.animation_data and o.animation_data.action:
        for fc in o.animation_data.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation = "LINEAR"

open(os.path.join(ROOT, "out", "debug.txt"), "w").write("\n".join(DEBUG))
if os.environ.get("STILL"):
    for fr in [1, 72, 132, FRAMES]:
        sc.frame_set(fr)
        sc.render.filepath = os.path.join(ROOT, "out", f"still-{fr:04d}.png")
        bpy.ops.render.render(write_still=True)
        print("STILL DONE", fr)
else:
    sc.render.filepath = os.path.join(ROOT, "out", "frames", "f")
    bpy.ops.render.render(animation=True)
    print("ANIMATION DONE", FRAMES)
