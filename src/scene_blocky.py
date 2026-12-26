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
    sc.eevee.use_shadow = False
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
world.node_tree.nodes["Background"].inputs[0].default_value = (0.36, 0.66, 0.98, 1)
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

# ---------- materials ----------
GREEN = mat("baseplate", (0.16, 0.72, 0.22), 0.5)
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
LEGS_G = mat("legs_green", (0.25, 0.75, 0.30), 0.5)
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
    fw = 0.44
    face.scale = (fw, fw * 0.92, 1)
    face.location = (x + 0.04, y - 0.58, head_z)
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

hero = load_rig("hero", "Starter_Blocky_Rig.blend", -1.35, -1.55, "Epic Face.png", yaw_deg=202, shirt=BLUE, legs=LEGS_G, skin=YELLOW, hair_c=(0.55,0.28,0.10))
friend = load_rig("friend", "Starter_Blocky_Rig.blend", -3.05, -2.15, "Cheerful Grin.png", target_h=3.15, yaw_deg=194, shirt=PINK, legs=LEGS_P, skin=mat("skin2", (0.96, 0.62, 0.38), 0.45), hair_c=(0.16,0.08,0.05))
hero_arm = pose_bone(hero, ["upperarm", "l"], (0, 0, -155))
friend_arm = pose_bone(friend, ["upperarm", "r"], (0, 0, 165))
pose_bone(hero, ["head"], (-18, 0, 0))
pose_bone(friend, ["head"], (-14, 0, 0))


GLB = os.path.join(ROOT, "assets/roblox/old-roblox-items/source/Old Roblox Items/Old Roblox Items.glb")
def add_hair(rig, want, x, y, top_z, color):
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
    k = 1.02 / max(mx.x - mn.x, 0.001)
    keep.scale = tuple(v * k for v in keep.scale)
    bpy.context.view_layer.update()
    pts = [keep.matrix_world @ Vector(c) for c in keep.bound_box]
    mn = Vector(map(min, zip(*pts))); mx = Vector(map(max, zip(*pts)))
    keep.location.x += x - (mn.x + mx.x) / 2
    keep.location.y += (y + 0.05) - (mn.y + mx.y) / 2
    keep.location.z += (top_z - 0.28) - mn.z
    rig.setdefault("extra", []).append(keep)
    bpy.context.view_layer.update()
    pts = [keep.matrix_world @ Vector(c) for c in keep.bound_box]
    DEBUG.append(f"HAIR {want} bbox {tuple(map(min, zip(*pts)))} {tuple(map(max, zip(*pts)))}")
add_hair(hero, "Bacon Hair Boy", -1.35, -1.55, 3.35, (0.55, 0.28, 0.10))
add_hair(friend, "BrownHair1", -3.05, -2.15, 3.15, (0.16, 0.08, 0.05))

# ---------- lights + camera ----------
bpy.ops.object.light_add(type="SUN", location=(-6, -4, 12))
sun = bpy.context.object; sun.data.energy = 4.2
sun.rotation_euler = (math.radians(52), math.radians(8), math.radians(-32))
bpy.ops.object.light_add(type="AREA", location=(0, -9, 6))
fill = bpy.context.object; fill.data.energy = 110; fill.data.size = 7
fill.rotation_euler = (math.radians(72), 0, 0)

bpy.ops.object.empty_add(location=(0.1, 0.4, 2.55))
target = bpy.context.object
bpy.ops.object.camera_add(location=(-1.1, -16.2, 4.9))
cam = bpy.context.object; sc.camera = cam; cam.data.lens = 34
con = cam.constraints.new("TRACK_TO"); con.target = target
con.track_axis = "TRACK_NEGATIVE_Z"; con.up_axis = "UP_Y"

# ---------- animation ----------
def key(o, frame):
    o.keyframe_insert("location", frame=frame)
    o.keyframe_insert("rotation_euler", frame=frame)
    o.keyframe_insert("scale", frame=frame)

Z0 = {}
for f in range(1, FRAMES + 1, 4):
    t = (f - 1) / FPS
    # droplets + streaks climb upward, wrap
    for d, off, sp in drops:
        d.location.z = 0.3 + ((off + t * 2.6 * sp) % 6.1)
        d.keyframe_insert("location", frame=f)
    for s, off in streaks:
        s.location.z = 0.45 + ((off + t * 3.4) % 5.6)
        s.keyframe_insert("location", frame=f)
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
        hero_arm.rotation_euler = (0, 0, math.radians(-155 + math.sin(t * 3.2) * 10))
        hero_arm.keyframe_insert("rotation_euler", frame=f)
    if friend_arm:
        friend_arm.rotation_euler = (0, 0, math.radians(165 + math.sin(t * 6.0) * 24))
        friend_arm.keyframe_insert("rotation_euler", frame=f)
    for rig, ph in ((hero, 0.0), (friend, 1.4)):
        bz = abs(math.sin(t * 3.2 + ph)) * 0.08
        rig["root"].location.z = bz
        rig["root"].keyframe_insert("location", frame=f)
        for o in [rig["face"]] + rig.get("extra", []):
            o.location.z = Z0.setdefault(o.name, o.location.z) + bz
            o.keyframe_insert("location", frame=f)
    # camera slow push + drift (never static)
    cam.location = (-1.1 + t * 0.18, -16.2 + t * 0.38, 4.9 + math.sin(t * 0.7) * 0.22)
    cam.keyframe_insert("location", frame=f)
    for i, s in enumerate(spray):
        s.location.z = Z0.setdefault(s.name, s.location.z) + math.sin(t * 2.4 + i) * 0.10
        s.keyframe_insert("location", frame=f)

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
