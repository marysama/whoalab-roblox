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
    sc.eevee.taa_render_samples = 32
    sc.eevee.use_bloom = True
    sc.eevee.bloom_threshold = 0.85
    sc.eevee.bloom_intensity = 0.35
    sc.eevee.use_shadow = True
except Exception as e:
    print("eevee opts", e)
sc.render.resolution_x, sc.render.resolution_y = 720, 1280
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, FRAMES
sc.render.image_settings.file_format = "PNG"
sc.render.filepath = os.path.join(ROOT, "out", "frames", "f")
os.makedirs(os.path.dirname(sc.render.filepath), exist_ok=True)
sc.view_settings.view_transform = "Standard"
world = bpy.data.worlds.new("W"); sc.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.36, 0.66, 0.98, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.75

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
    m = bpy.data.materials.new(name); m.use_nodes = True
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
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, location=loc)
    o = bpy.context.object; o.name = name; o.scale = scale
    bpy.ops.object.shade_smooth()
    if material: o.data.materials.append(material)
    return o

# ---------- materials ----------
GREEN = mat("baseplate", (0.16, 0.72, 0.22), 0.5)
GREEN_D = mat("grass_dark", (0.10, 0.55, 0.18), 0.55)
GRAY = mat("cliff", (0.42, 0.45, 0.52), 0.6)
GRAY_L = mat("cliff_l", (0.55, 0.58, 0.65), 0.6)
WATER = mat("water", (0.10, 0.55, 0.98), 0.12, alpha=0.55)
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
box("baseplate", (0, 1.2, -0.22), (15, 11, 0.45), GREEN, bevel=0.06)
stud = cyl("stud", (-6.3, -3.4, 0.06), 0.16, 0.12, GREEN_D, verts=16)
for axis, count, off in (("X", 15, 0.9), ("Y", 10, 0.9)):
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
col = cyl("fall_column", (2.55, 0.05, 3.05), 0.62, 5.9, WATER, verts=28)
col.scale = (1.0, 0.62, 1.0)
# white streaks inside column, moving up
streaks = []
for i in range(26):
    a = random.uniform(0, math.tau); rr = random.uniform(0.12, 0.5)
    x, y = 2.55 + math.cos(a) * rr, 0.05 + math.sin(a) * rr * 0.6
    s = box(f"streak{i}", (x, y, 0.4), (0.07, 0.07, random.uniform(0.5, 0.95)), FOAM, bevel=0.03)
    streaks.append((s, random.uniform(0, 5.6)))
# droplets climbing + spray at top
drops = []
for i in range(110):
    a = random.uniform(0, math.tau); rr = random.uniform(0.25, 0.95)
    x, y = 2.55 + math.cos(a) * rr, 0.05 + math.sin(a) * rr * 0.62
    sz = random.uniform(0.055, 0.16)
    d = ball(f"drop{i}", (x, y, 0.3), (sz, sz, sz * 1.25), DROP)
    drops.append((d, random.uniform(0, 6.1), random.uniform(0.85, 1.25)))
spray = []
for i in range(34):
    a = random.uniform(0, math.tau); rr = random.uniform(0.15, 1.15)
    sz = random.uniform(0.10, 0.30)
    s = ball(f"spray{i}", (2.55 + math.cos(a) * rr, 0.1 + math.sin(a) * rr * 0.6, 6.25 + random.uniform(0, 0.55)),
             (sz, sz, sz * 0.8), FOAM)
    spray.append(s)
# Kenney VFX sprite glow at spray + pool splash
vfx_dir = os.path.join(ROOT, "assets/roblox/vfx_kenney_particle_pack")
circle = None
for dp, _, fs in os.walk(vfx_dir):
    if "circle_01.png" in fs: circle = os.path.join(dp, "circle_01.png")
sprites = []
if circle:
    sm = tex_mat("kenney_circle", circle)
    for i, (loc, sc_) in enumerate([((2.55, -0.55, 6.45), 3.4), ((2.55, -0.75, 0.65), 2.6)]):
        bpy.ops.mesh.primitive_plane_add(location=loc)
        p = bpy.context.object; p.name = f"vfx{i}"; p.scale = (sc_, sc_, sc_)
        p.rotation_euler = (math.radians(90), 0, 0); p.data.materials.append(sm)
        sprites.append(p)

# ---------- floating obby islands + clouds + sun ----------
islands = []
for i, (loc, m) in enumerate([((-3.4, 2.2, 4.6), ORANGE), ((-1.5, 3.0, 6.1), GREEN), ((-4.6, 3.4, 6.8), PINK)]):
    isl = box(f"island{i}", loc, (1.7, 1.7, 0.42), m, bevel=0.08)
    cone = cyl(f"island_tip{i}", (loc[0], loc[1], loc[2] - 0.62), 0.02, 0.85, GRAY_L, verts=4)
    cone.scale = (28, 28, 1); cone.rotation_euler = (math.pi, 0, math.radians(45))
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

# ---------- characters (R6 blocky) with real HD faces + GLB hair ----------
FACES = os.path.join(ROOT, "assets/roblox/starter-rigs/faces/Roblox HD Faces")
GLB = os.path.join(ROOT, "assets/roblox/old-roblox-items/source/Old Roblox Items/Old Roblox Items.glb")

HAIR_INDEX = {"Bacon Hair Boy": 0, "RedHair": 4}  # node order in GLB; importer renames objects
def import_hair(want_name):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=GLB)
    imported = [o for o in bpy.data.objects if o not in before]
    print("GLB imported:", [o.name for o in imported])
    keep = imported[HAIR_INDEX[want_name]] if len(imported) > HAIR_INDEX[want_name] else None
    for o in imported:
        if o is not keep: bpy.data.objects.remove(o, do_unlink=True)
    return keep

def fit_hair(hair, head_center, head_w=1.02):
    bpy.context.view_layer.update()
    corners = [hair.matrix_world @ Vector(c) for c in hair.bound_box]
    mn = Vector(map(min, zip(*corners))); mx = Vector(map(max, zip(*corners)))
    size = mx - mn
    k = (head_w * 1.22) / max(size.x, 0.001)
    hair.scale = tuple(s * k for s in hair.scale)
    bpy.context.view_layer.update()
    corners = [hair.matrix_world @ Vector(c) for c in hair.bound_box]
    mn = Vector(map(min, zip(*corners))); mx = Vector(map(max, zip(*corners)))
    hair.location.x += head_center[0] - (mn.x + mx.x) / 2
    hair.location.y += head_center[1] + 0.06 - (mn.y + mx.y) / 2
    hair.location.z += (head_center[2] + 0.18) - mn.z
    return hair

def character(name, x, y, shirt, legs, skin, face_file, hair_name, scale=1.0):
    parts = {}
    parts["legL"] = box(name + "_legL", (x - 0.27 * scale, y, 0.52 * scale), (0.46, 0.5, 1.04), legs, 0.05)
    parts["legR"] = box(name + "_legR", (x + 0.27 * scale, y, 0.52 * scale), (0.46, 0.5, 1.04), legs, 0.05)
    parts["torso"] = box(name + "_torso", (x, y, 1.62 * scale), (1.16, 0.58, 1.16), shirt, 0.06)
    # arms pivot at shoulder: origin shifted via geometry translate
    for side, sx in (("armL", -1), ("armR", 1)):
        arm = box(name + "_" + side, (x + sx * 0.82 * scale, y, 2.12 * scale), (0.44, 0.5, 1.1), skin, 0.06)
        arm.data.transform(__import__("mathutils").Matrix.Translation((0, 0, -0.5 * scale)))
        parts[side] = arm
    parts["head"] = box(name + "_head", (x, y, 2.72 * scale), (1.02, 0.92, 0.98), skin, 0.09)
    bpy.ops.mesh.primitive_plane_add(location=(x, y - 0.475 * scale, 2.72 * scale))
    face = bpy.context.object; face.name = name + "_face"
    face.rotation_euler = (math.radians(90), 0, math.radians(180))
    face.scale = (0.46 * scale, 0.44 * scale, 1)
    face.data.materials.append(tex_mat(name + "_facemat", os.path.join(FACES, face_file)))
    parts["face"] = face
    hair = import_hair(hair_name)
    if hair:
        hair.name = name + "_hair"
        fit_hair(hair, (x, y, 2.72 * scale + 0.49 * scale))
        parts["hair"] = hair
    if scale != 1.0:
        for o in parts.values():
            o.scale = tuple(s * scale if o.name.endswith("_face") is False else s for s in o.scale)
    return parts

hero = character("hero", -1.55, -1.55, BLUE, LEGS_G, YELLOW, "Absolutely Shocked.png", "Bacon Hair Boy")
friend = character("friend", -3.05, -1.95, PINK, LEGS_P, SKIN, "Cheerful Grin.png", "RedHair")

# ---------- lights + camera ----------
bpy.ops.object.light_add(type="SUN", location=(-6, -4, 12))
sun = bpy.context.object; sun.data.energy = 3.2
sun.rotation_euler = (math.radians(52), math.radians(8), math.radians(-32))
bpy.ops.object.light_add(type="AREA", location=(0, -9, 6))
fill = bpy.context.object; fill.data.energy = 260; fill.data.size = 7
fill.rotation_euler = (math.radians(72), 0, 0)

bpy.ops.object.empty_add(location=(0.55, 0.4, 3.1))
target = bpy.context.object
bpy.ops.object.camera_add(location=(-0.7, -13.5, 4.6))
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
        isl.location.z = z0 + dz; cone.location.z = z0 - 0.62 + dz
        isl.keyframe_insert("location", frame=f); cone.keyframe_insert("location", frame=f)
    for grp in clouds:
        for c in grp:
            c.location.x += 0.0  # base stored below via offset
    # hero: point up at fall, excited bounce; friend wave
    hero["armR"].rotation_euler = (math.radians(-138 + math.sin(t * 3.2) * 9), 0, math.radians(-24))
    hero["armL"].rotation_euler = (math.radians(14 + math.sin(t * 3.2 + 1) * 8), 0, math.radians(16))
    friend["armR"].rotation_euler = (math.radians(-165 + math.sin(t * 6.0) * 26), 0, math.radians(-12))
    friend["armL"].rotation_euler = (math.radians(10), 0, math.radians(20))
    for parts, ph in ((hero, 0.0), (friend, 1.4)):
        bounce = abs(math.sin(t * 3.2 + ph)) * 0.07
        for k in ("torso", "head", "face", "hair"):
            if k in parts:
                z0 = Z0.setdefault(parts[k].name, parts[k].location.z)
                parts[k].location.z = z0 + bounce
                parts[k].keyframe_insert("location", frame=f)
        for k in ("armL", "armR"):
            parts[k].keyframe_insert("rotation_euler", frame=f)
    # camera slow push + drift (never static)
    cam.location = (-0.7 + t * 0.16, -13.5 + t * 0.34, 4.6 + math.sin(t * 0.7) * 0.22)
    cam.keyframe_insert("location", frame=f)
    for i, s in enumerate(spray):
        s.location.z = Z0.setdefault(s.name, s.location.z) + math.sin(t * 2.4 + i) * 0.10
        s.keyframe_insert("location", frame=f)

# linear interpolation everywhere (no ease weirdness on wraps)
for o in bpy.data.objects:
    if o.animation_data and o.animation_data.action:
        for fc in o.animation_data.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation = "LINEAR"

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
