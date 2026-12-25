r"""Nano Banana 3x3 (or NxM) Face Flipbook engine for blocky-project / inmytoilet.

Usage in any episode script:
    from tools.nb_face_flipbook import (
        slice_face_sheet, enable_abs_face_paths,
        build_blink_timeline, make_face_swaps_stepped,
    )
    enable_abs_face_paths(bd)
    fmap = slice_face_sheet(r"...\ep11_faces_3x3.jpg", r"...\faces_ep11")
    faces = build_blink_timeline(
        [(fmap["nb_happy.png"], 1), (fmap["nb_shocked.png"], 45)],
        happy_png=fmap["nb_happy.png"],
        half_png=fmap["nb_half_blink.png"],
        blink_png=fmap["nb_blink.png"],
    )
    arm = spawn_inmytoilet(col, faces=faces)
    make_face_swaps_stepped()
"""
import os
import bpy
import numpy as np

DEFAULT_3X3_NAMES = [
    # Row 0 (top): Blink cycle
    "nb_happy.png", "nb_half_blink.png", "nb_blink.png",
    # Row 1 (mid): High-energy comedy / shock
    "nb_shocked.png", "nb_angry.png", "nb_crying.png",
    # Row 2 (bot): Reactions / punchline
    "nb_smug.png", "nb_laughing.png", "nb_dizzy.png",
]


def slice_face_sheet(sheet_path, out_dir, names=None, cols=3, rows=3,
                     key_threshold=0.14, key_softness=0.18, border_trim=6):
    """Slice a uniform-background NxM Nano Banana face flipbook into transparent RGBA PNGs.

    Returns dict mapping filename -> absolute PNG path.
    """
    os.makedirs(out_dir, exist_ok=True)
    if names is None:
        if cols == 3 and rows == 3:
            names = DEFAULT_3X3_NAMES
        else:
            names = [f"face_r{r}_c{c}.png" for r in range(rows) for c in range(cols)]

    img = bpy.data.images.load(sheet_path, check_existing=True)
    w, h = img.size
    arr = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(arr)
    arr = arr.reshape((h, w, 4))  # row 0 = bottom in Blender

    # Sample uniform background color from top-left corner
    bg_rgb = arr[h - 10, 10, :3].copy()

    cw, ch = w // cols, h // rows
    out_paths = {}

    idx = 0
    for row in range(rows):
        for col in range(cols):
            if idx >= len(names):
                break
            fname = names[idx]
            idx += 1

            y1 = h - row * ch
            y0 = y1 - ch
            x0 = col * cw
            x1 = x0 + cw

            cell = arr[y0:y1, x0:x1, :].copy()
            diff = np.linalg.norm(cell[..., :3] - bg_rgb[None, None, :], axis=-1)
            alpha = np.clip((diff - key_threshold) / max(key_softness, 1e-4), 0.0, 1.0)

            if border_trim > 0:
                alpha[:border_trim, :] = 0.0
                alpha[-border_trim:, :] = 0.0
                alpha[:, :border_trim] = 0.0
                alpha[:, -border_trim:] = 0.0

            cell[..., 3] = alpha

            out_path = os.path.join(out_dir, fname)
            out_img = bpy.data.images.new(fname, width=cw, height=ch, alpha=True)
            out_img.pixels.foreach_set(cell.ravel())
            out_img.filepath_raw = out_path
            out_img.file_format = "PNG"
            out_img.save()
            bpy.data.images.remove(out_img)
            out_paths[fname] = out_path

    return out_paths


def enable_abs_face_paths(bd_module):
    """Patch bd.face_image so absolute PNG paths work seamlessly with bd.face_chain()."""
    if getattr(bd_module, "_nb_abs_patched", False):
        return
    orig_fn = bd_module.face_image

    def _patched(f):
        if isinstance(f, str) and os.path.isfile(f):
            im = bpy.data.images.load(f, check_existing=True)
            im.colorspace_settings.name = "sRGB"
            return im
        return orig_fn(f)

    bd_module.face_image = _patched
    bd_module._nb_abs_patched = True


def build_blink_timeline(events, happy_png, half_png, blink_png,
                         end_frame=None, blink_every=68, blink_on_faces=None):
    """Insert natural 3-frame blink cycles (half -> closed -> half -> back) into a face timeline.

    events: list of (face_file_or_path, start_frame) sorted by start_frame.
    blink_on_faces: set of face keys/paths allowed to blink (defaults to {happy_png}).
    """
    if not events:
        return []
    events = sorted(events, key=lambda x: x[1])
    if blink_on_faces is None:
        blink_on_faces = {happy_png}

    result = []
    for i, (face, f_start) in enumerate(events):
        result.append((face, f_start))
        f_next = events[i + 1][1] if i + 1 < len(events) else (end_frame or f_start + 120)
        if face in blink_on_faces:
            t = f_start + int(blink_every * 0.55)
            while t + 8 < f_next:
                result.append((half_png, t))
                result.append((blink_png, t + 2))
                result.append((half_png, t + 4))
                result.append((face, t + 6))
                t += blink_every
    return sorted(result, key=lambda x: x[1])


def make_face_swaps_stepped():
    """Force CONSTANT interpolation on all material face-swap keyframes (no ghosting)."""
    for mat in bpy.data.materials:
        if not mat.use_nodes or not mat.node_tree.animation_data or not mat.node_tree.animation_data.action:
            continue
        act = mat.node_tree.animation_data.action
        fcurves = []
        if hasattr(act, "layers"):
            for layer in act.layers:
                for strip in layer.strips:
                    for bag in strip.channelbags:
                        fcurves.extend(bag.fcurves)
        elif hasattr(act, "fcurves"):
            fcurves.extend(act.fcurves)
        for fc in fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"
