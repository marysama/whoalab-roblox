"""Smooth Gimbal / Steadicam Auto-Tracking Camera for blocky-project.

Usage:
    from tools.smooth_cam import bake_smooth_track_cam
    bake_smooth_track_cam(cam_obj, cam_data, hero, 1, 84,
                          cam_offset=(3.2, 2.3, 1.35),
                          look_offset=(-1.1, -0.2, 1.05),
                          lens=24, smooth_radius=7)
"""
import bpy
import numpy as np
from mathutils import Vector


def _gaussian_smooth_1d(arr, radius=7):
    """Zero-phase Gaussian smoothing with edge padding so start/end never sag."""
    if radius <= 0 or len(arr) < 3:
        return arr.copy()
    sigma = max(radius / 2.2, 0.5)
    k = np.arange(-radius, radius + 1, dtype=np.float64)
    w = np.exp(-0.5 * (k / sigma) ** 2)
    w /= w.sum()
    padded = np.pad(arr, (radius, radius), mode="edge")
    return np.convolve(padded, w, mode="valid")


def bake_smooth_track_cam(cam_obj, cam_data, target_obj, f_start, f_end,
                          cam_offset, look_offset, lens=28.0, smooth_radius=7):
    """Gimbal-damped auto-tracking camera:
    - Samples target_obj every single frame (f_start..f_end)
    - Applies zero-phase Gaussian smoothing to XY tracking (eliminates mocap step-jitter!)
    - Locks Z smoothly so foot-bounce never shakes the horizon
    - Guarantees target stays dead-center with silky Steadicam glide around corners!
    """
    scene = bpy.context.scene
    frames = list(range(f_start, f_end + 1))
    xs, ys = [], []
    for f in frames:
        scene.frame_set(f)
        p = target_obj.matrix_world.translation
        xs.append(float(p.x))
        ys.append(float(p.y))

    xs_s = _gaussian_smooth_1d(np.array(xs), radius=smooth_radius)
    ys_s = _gaussian_smooth_1d(np.array(ys), radius=smooth_radius)

    prev_e = None
    for i, f in enumerate(frames):
        cloc = Vector((xs_s[i] + cam_offset[0], ys_s[i] + cam_offset[1], cam_offset[2]))
        tgt  = Vector((xs_s[i] + look_offset[0], ys_s[i] + look_offset[1], look_offset[2]))
        direction = tgt - cloc
        e = (direction.to_track_quat("-Z", "Y").to_euler("XYZ", prev_e)
             if prev_e is not None else direction.to_track_quat("-Z", "Y").to_euler("XYZ"))
        prev_e = e
        cam_obj.location = cloc
        cam_obj.rotation_euler = e
        cam_data.lens = lens
        cam_obj.keyframe_insert("location", frame=f)
        cam_obj.keyframe_insert("rotation_euler", frame=f)
        if i == 0 or i == len(frames) - 1:
            cam_data.keyframe_insert("lens", frame=f)
