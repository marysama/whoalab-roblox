"""Reusable Studio-Grade VFX & Compositor Library for Blocky Roblox Shorts.

Provides:
- create_metaball_milk_splash(): Organic Metaball fluid splash crown + ballistic droplets + expanding ripples
- create_toaster_fire_fx(): Rising glowing ember sparks + steam wisps + pulsing fiery lighting
- create_crumb_trail(): Flying toast crumbs trailing a fast projectile
- create_sunbeam_dust_motes(): Ambient floating sunlit kitchen dust motes
- setup_studio_compositor(): Blender 5.3 Compositor Fog Glow (Bloom) + Filmic polish
"""
import math
import random
import bpy
from mathutils import Vector


def _hex_rgb(h):
    h = h.lstrip("#")
    return tuple((int(h[i:i+2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))


def _make_emissive_mat(name, hx, strength=18.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    rgb = _hex_rgb(hx)
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Emission Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Emission Strength"].default_value = strength
    return m


def _make_translucent_steam_mat(name="Mat_VFX_Steam"):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.96, 0.94, 0.92, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.95
    bsdf.inputs["Alpha"].default_value = 0.22
    m.blend_method = "BLEND" if hasattr(m, "blend_method") else "OPAQUE"
    return m


def _kf_vis(obj, f, vis):
    obj.hide_viewport = not vis
    obj.hide_render = not vis
    obj.keyframe_insert("hide_viewport", frame=f)
    obj.keyframe_insert("hide_render", frame=f)


def setup_studio_compositor(scene, bloom_threshold=1.15, bloom_size=7):
    """Enable Blender 5.3 Compositor Fog Glow (real Pixar Bloom on glowing coils, sparks & sunlit edges!)."""
    try:
        if hasattr(scene, "compositing_node_group"):
            ng = bpy.data.node_groups.new("StudioComp", "CompositorNodeTree")
            scene.compositing_node_group = ng
            ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
            rl = ng.nodes.new("CompositorNodeRLayers")
            gl = ng.nodes.new("CompositorNodeGlare")
            if "Type" in gl.inputs:
                gl.inputs["Type"].default_value = "Bloom"
            if "Quality" in gl.inputs:
                gl.inputs["Quality"].default_value = "High"
            if "Threshold" in gl.inputs:
                gl.inputs["Threshold"].default_value = bloom_threshold
            if "Size" in gl.inputs:
                gl.inputs["Size"].default_value = bloom_size
            if "Strength" in gl.inputs:
                gl.inputs["Strength"].default_value = 0.55
            out_n = ng.nodes.new("NodeGroupOutput")
            ng.links.new(rl.outputs["Image"], gl.inputs["Image"])
            ng.links.new(gl.outputs["Image"], out_n.inputs["Image"])
            print("[VFX] Blender 5.3 Fog Glow Bloom compositor ACTIVE!")
    except Exception as e:
        if hasattr(scene, "compositing_node_group"):
            scene.compositing_node_group = None
        print(f"[VFX] Compositor setup skipped (non-fatal): {e}")


def create_metaball_milk_splash(col, center, f_impact, duration=46, milk_mat=None, seed=42):
    """Organic Blender Metaball liquid splash crown + 180 ballistic milk droplets + 3 concentric ripples!"""
    rng = random.Random(seed)
    cx, cy, cz = center
    if milk_mat is None:
        milk_mat = bpy.data.materials.new("Mat_VFX_MilkLiquid")
        milk_mat.use_nodes = True
        bsdf = milk_mat.node_tree.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = (0.98, 0.97, 0.94, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.06
        bsdf.inputs["Specular IOR Level"].default_value = 0.95
        if "Coat Weight" in bsdf.inputs:
            bsdf.inputs["Coat Weight"].default_value = 0.85

    # --- 1. ORGANIC METABALL FLUID CROWN (smoothly merges like real liquid!) ---
    # Use 24 individual MetaBall objects with the same base prefix ("MilkSplashMB") so Blender
    # automatically merges ALL of them into one silky continuous organic fluid mesh!
    mb_objs = []
    n_crown = 24
    for i in range(n_crown):
        ang = (i / float(n_crown)) * math.tau + rng.uniform(-0.08, 0.08)
        tier = i % 2  # 0 = lower crown base, 1 = tall arching tendril tip
        mb_data = bpy.data.metaballs.new(f"MilkSplashMB_Data_{i}")
        mb_data.resolution = 0.14
        mb_data.render_resolution = 0.09
        mb_data.threshold = 0.42
        el = mb_data.elements.new(type="ELLIPSOID" if tier == 1 else "BALL")
        el.radius = rng.uniform(0.46, 0.62) if tier == 0 else rng.uniform(0.36, 0.48)
        if tier == 1:
            el.size_x = 0.85; el.size_y = 0.85; el.size_z = 1.75

        ob_name = "MilkSplashMB" if i == 0 else f"MilkSplashMB.{i:03d}"
        ob = bpy.data.objects.new(ob_name, mb_data)
        ob.data.materials.append(milk_mat)
        col.objects.link(ob)
        mb_objs.append(ob)

        # Hide before impact & after splash settles
        _kf_vis(ob, 1, False)
        _kf_vis(ob, f_impact - 1, False)
        _kf_vis(ob, f_impact, True)
        _kf_vis(ob, f_impact + duration, False)

        # Ballistic fluid burst curve
        r0 = 0.35 if tier == 0 else 0.55
        vr = rng.uniform(2.0, 3.0) if tier == 0 else rng.uniform(2.8, 4.2)
        vz = rng.uniform(3.6, 5.2) if tier == 0 else rng.uniform(6.2, 8.6)
        g = 11.5
        for df in range(0, duration + 1, 2):
            t = df / 30.0
            r = r0 + vr * t
            z = cz - 0.15 + vz * t - 0.5 * g * t * t
            # Gently shrink as crown collapses
            u = df / float(duration)
            sc = max(0.05, math.sin(min(1.0, u * 1.15) * math.pi) * 1.15)
            ob.location = (cx + math.cos(ang) * r, cy + math.sin(ang) * r, max(cz - 0.55, z))
            ob.scale = (sc, sc, sc)
            ob.rotation_euler = (-math.sin(ang) * 0.45, math.cos(ang) * 0.45, 0.0)
            ob.keyframe_insert("location", frame=f_impact + df)
            ob.keyframe_insert("scale", frame=f_impact + df)
            ob.keyframe_insert("rotation_euler", frame=f_impact + df)

    # --- 2. 180 BALLISTIC VARIED-SIZE SMOOTH MILK DROPLETS ---
    # Share 1 smooth sphere mesh for lightning-fast EEVEE rendering!
    bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6, radius=1.0)
    proto = bpy.context.active_object
    for p in proto.data.polygons:
        p.use_smooth = True
    drop_mesh = proto.data
    drop_mesh.materials.append(milk_mat)
    bpy.data.objects.remove(proto, do_unlink=True)

    for i in range(180):
        ob = bpy.data.objects.new(f"MilkDrop_{i:03d}", drop_mesh)
        col.objects.link(ob)
        ang = rng.uniform(0.0, math.tau)
        r0 = rng.uniform(0.15, 0.95)
        vr = rng.uniform(1.2, 5.2)
        vz = rng.uniform(3.2, 10.5)
        g = 12.8
        rad = rng.uniform(0.035, 0.125)
        delay = rng.randint(0, 6)
        f0 = f_impact + delay
        f_end_d = f_impact + duration + 10

        _kf_vis(ob, 1, False)
        _kf_vis(ob, f0 - 1, False)
        _kf_vis(ob, f0, True)
        _kf_vis(ob, f_end_d, False)

        for df in range(0, (f_end_d - f0) + 1, 3):
            t = df / 30.0
            x = cx + math.cos(ang) * (r0 + vr * t)
            y = cy + math.sin(ang) * (r0 + vr * t)
            z = cz + 0.05 + vz * t - 0.5 * g * t * t
            # Stretch droplet subtly along velocity vector!
            vel_z = vz - g * t
            stretch = min(2.2, 1.0 + abs(vel_z) * 0.08)
            ob.location = (x, y, max(cz - 0.35, z))
            ob.scale = (rad, rad, rad * stretch)
            ob.keyframe_insert("location", frame=f0 + df)
            ob.keyframe_insert("scale", frame=f0 + df)

    # --- 3. 3 CONCENTRIC EXPANDING MILK SURFACE RIPPLE RINGS ---
    for r_idx in range(3):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=1.0, minor_radius=0.055, major_segments=36, minor_segments=10,
            location=(cx, cy, cz + 0.02),
        )
        ring = bpy.context.active_object
        ring.name = f"MilkRipple_{r_idx}"
        for p in ring.data.polygons:
            p.use_smooth = True
        ring.data.materials.append(milk_mat)
        for c in list(ring.users_collection):
            c.objects.unlink(ring)
        col.objects.link(ring)

        f0 = f_impact + r_idx * 7
        f1 = f0 + 36
        _kf_vis(ring, 1, False)
        _kf_vis(ring, f0 - 1, False)
        _kf_vis(ring, f0, True)
        _kf_vis(ring, f1, False)

        ring.scale = (0.35, 0.35, 1.3); ring.keyframe_insert("scale", frame=f0)
        ring.scale = (2.85, 2.85, 0.12); ring.keyframe_insert("scale", frame=f1)

    return mb_objs


def create_toaster_fire_fx(col, center, f_ignite, f_launch, seed=77):
    """60 rising glowing orange-red ember sparks + 12 rising steam wisps + pulsing fiery glow!"""
    rng = random.Random(seed)
    cx, cy, cz = center
    m_spark1 = _make_emissive_mat("Mat_VFX_SparkGold", "#FFBE28", strength=26.0)
    m_spark2 = _make_emissive_mat("Mat_VFX_SparkRed",  "#FF3B08", strength=30.0)
    m_steam  = _make_translucent_steam_mat("Mat_VFX_ToastSteam")

    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1.0)
    proto = bpy.context.active_object
    sp_mesh = proto.data
    bpy.data.objects.remove(proto, do_unlink=True)

    # 60 glowing ember sparks drifting upward out of the toaster slot
    for i in range(60):
        ob = bpy.data.objects.new(f"ToasterSpark_{i:02d}", sp_mesh.copy())
        ob.data.materials.append(m_spark1 if i % 2 == 0 else m_spark2)
        col.objects.link(ob)

        x0 = cx + rng.uniform(-1.75, 1.75)
        y0 = cy + rng.uniform(-0.42, 0.42)
        z0 = cz + rng.uniform(-0.8, 0.2)
        vz = rng.uniform(1.6, 3.6)
        phase = rng.uniform(0, math.tau)
        amp = rng.uniform(0.08, 0.24)
        rad = rng.uniform(0.022, 0.055)
        offset = rng.randint(0, max(1, (f_launch - f_ignite) // 2))
        f0 = f_ignite + offset
        f1 = min(f_launch + 12, f0 + rng.randint(24, 52))

        _kf_vis(ob, 1, False)
        _kf_vis(ob, f0 - 1, False)
        _kf_vis(ob, f0, True)
        _kf_vis(ob, f1, False)

        for df in range(0, (f1 - f0) + 1, 4):
            t = df / 30.0
            u = df / max(1.0, float(f1 - f0))
            sc = rad * math.sin(u * math.pi)
            ob.location = (x0 + math.sin(phase + t * 7.0) * amp, y0 + math.cos(phase + t * 5.0) * amp * 0.5, z0 + vz * t)
            ob.scale = (sc, sc, sc * 1.4)
            ob.keyframe_insert("location", frame=f0 + df)
            ob.keyframe_insert("scale", frame=f0 + df)

    # 12 soft subtle rising heat steam wisps
    for i in range(12):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.16)
        st = bpy.context.active_object; st.name = f"ToasterSteam_{i:02d}"
        for p in st.data.polygons: p.use_smooth = True
        st.data.materials.append(m_steam)
        for c in list(st.users_collection): c.objects.unlink(st)
        col.objects.link(st)

        x0 = cx + rng.uniform(-1.3, 1.3)
        y0 = cy + rng.uniform(-0.25, 0.25)
        f0 = f_ignite + (i * 5) % max(1, (f_launch - f_ignite))
        f1 = min(f_launch + 15, f0 + 42)
        _kf_vis(st, 1, False); _kf_vis(st, f0 - 1, False); _kf_vis(st, f0, True); _kf_vis(st, f1, False)
        for df in range(0, (f1 - f0) + 1, 6):
            u = df / max(1.0, float(f1 - f0))
            st.location = (x0 + math.sin(u * 4.0 + i) * 0.25, y0, cz + 0.35 + u * 2.6)
            s = (0.30 + u * 0.85) * math.sin(u * math.pi)
            st.scale = (s * 0.85, s * 0.85, s * 1.35)
            st.keyframe_insert("location", frame=f0 + df)
            st.keyframe_insert("scale", frame=f0 + df)


def create_crumb_trail(col, traj_fn, f_start, f_end, crumb_mat=None, count=42, seed=99):
    """42 tumbling toast crumbs trailing behind a high-speed rocket launch!"""
    rng = random.Random(seed)
    if crumb_mat is None:
        crumb_mat = bpy.data.materials.new("Mat_VFX_Crumb")
        crumb_mat.use_nodes = True
        bsdf = crumb_mat.node_tree.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = (*_hex_rgb("#D89E4A"), 1.0)
        bsdf.inputs["Roughness"].default_value = 0.85

    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1.0)
    proto = bpy.context.active_object
    cmesh = proto.data; cmesh.materials.append(crumb_mat)
    bpy.data.objects.remove(proto, do_unlink=True)

    for i in range(count):
        ob = bpy.data.objects.new(f"RocketCrumb_{i:02d}", cmesh)
        col.objects.link(ob)
        f0 = f_start + int((i / float(count)) * max(1, (f_end - f_start - 4)))
        f1 = min(f_end + 18, f0 + 26)
        p0 = traj_fn(f0)
        vx = rng.uniform(-1.8, 0.8)
        vy = rng.uniform(-1.2, 1.2)
        vz = rng.uniform(-1.0, 2.0)
        rad = rng.uniform(0.05, 0.14)

        _kf_vis(ob, 1, False); _kf_vis(ob, f0 - 1, False); _kf_vis(ob, f0, True); _kf_vis(ob, f1, False)
        for df in range(0, (f1 - f0) + 1, 4):
            t = df / 30.0
            ob.location = (p0[0] + vx * t, p0[1] + vy * t, max(0.08, p0[2] + vz * t - 4.5 * t * t))
            ob.rotation_euler = (t * 8.0, t * 6.0, t * 5.0)
            ob.scale = (rad * 1.2, rad * 0.9, rad * 0.7)
            ob.keyframe_insert("location", frame=f0 + df)
            ob.keyframe_insert("rotation_euler", frame=f0 + df)
            ob.keyframe_insert("scale", frame=f0 + df)


def create_sunbeam_dust_motes(col, bounds=(-14, 14, -6, 8, 0.5, 11.0), f_end=450, count=55, seed=123):
    """Floating warm sunlit dust motes drifting across the giant kitchen for Pixar depth!"""
    rng = random.Random(seed)
    m_mote = _make_emissive_mat("Mat_VFX_DustMote", "#FFF4D2", strength=3.5)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.032)
    proto = bpy.context.active_object; mmesh = proto.data; mmesh.materials.append(m_mote)
    bpy.data.objects.remove(proto, do_unlink=True)

    x0, x1, y0, y1, z0, z1 = bounds
    for i in range(count):
        ob = bpy.data.objects.new(f"SunMote_{i:02d}", mmesh)
        col.objects.link(ob)
        bx, by, bz = rng.uniform(x0, x1), rng.uniform(y0, y1), rng.uniform(z0, z1)
        dx, dz = rng.uniform(-0.8, 0.8), rng.uniform(-0.4, 0.6)
        ob.location = (bx, by, bz); ob.keyframe_insert("location", frame=1)
        ob.location = (bx + dx, by + rng.uniform(-0.4, 0.4), bz + dz); ob.keyframe_insert("location", frame=f_end)
