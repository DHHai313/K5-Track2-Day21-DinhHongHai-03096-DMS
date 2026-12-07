"""Synthetic landmark-row generator for the bonus tests / evaluation (coordinates only, no images, no real faces).

Rows have the same columns as ``landmarks.csv`` written by ``python -m dms_lab normalize``.
Layout follows ``config/skeleton50.yaml``: point ids, left/right "theo anh", EAR pairs 15-21 / 17-19 / 23-29 / 25-27.
"""
from __future__ import annotations

import math

EYE_SPAN = 126.0                 # distance between outer eye corners 14 and 26 at scale 1


def _row(clip, frame, uid, pid, x, y, vis="visible", reason="none", skeleton=""):
    return {"clip_id": clip, "source_frame": str(frame), "face_uid": uid, "role": "driver", "group_id": "1",
            "skeleton": skeleton, "point_id": str(pid), "x": repr(float(x)), "y": repr(float(y)), "visibility": vis,
            "visibility_reason": reason, "source_object_id": f"{frame}:{pid}", "image_name": f"{clip}_f{int(frame):05d}.png",
            "task_id": "1", "width": "640", "height": "480"}


def face_rows(clip="g01-c1", frame=24, uid="g01-c1-drv", *, ear=0.30, mouth=0.0, scale=1.0, ox=320.0, oy=240.0) -> list[dict]:
    """A plausible 50-point face. ``ear`` = EAR of both eyes (0 = closed), ``mouth`` = outer-lip height / width."""
    s = scale
    pts: dict[int, tuple[float, float]] = {}
    ew = 36.0 * s
    ey = oy - 0.0
    # left eye 14..21: outer corner 14 (left), inner corner 18
    x0 = ox - EYE_SPAN / 2 * s
    pts[14] = (x0, ey)
    pts[18] = (x0 + ew, ey)
    fx = (0.25, 0.5, 0.75)
    prof = (1.0, 1.15, 1.0)
    H = ear * ew
    for k in range(3):
        pts[15 + k] = (x0 + fx[k] * ew, ey - H / 2 * prof[k])         # upper lid, outer -> inner
        pts[21 - k] = (x0 + fx[k] * ew, ey + H / 2 * prof[k])         # lower lid: 21 near outer ... 19 near inner
    # right eye 22..29: inner corner 22, outer corner 26
    x1 = ox + EYE_SPAN / 2 * s - ew
    pts[22] = (x1, ey)
    pts[26] = (x1 + ew, ey)
    for k in range(3):
        pts[23 + k] = (x1 + fx[k] * ew, ey - H / 2 * prof[k])         # upper lid, inner -> outer
        pts[29 - k] = (x1 + fx[k] * ew, ey + H / 2 * prof[k])         # lower lid: 29 near inner ... 27 near outer
    # eyebrows 0..4 (left), 5..9 (right), nose 10..13
    for k in range(5):
        pts[k] = (x0 - 4 * s + k * 11 * s, ey - 28 * s - 2 * math.sin(k / 4 * math.pi) * s)
        pts[5 + k] = (x1 + 4 * s + k * 11 * s, ey - 28 * s - 2 * math.sin(k / 4 * math.pi) * s)
    for k in range(4):
        pts[10 + k] = (ox, ey + (12 + 17 * k) * s)
    # mouth: outer 30..41, inner 42..49
    my = oy + 80 * s
    ow = 70.0 * s
    oh = mouth * ow

    def lip(base_upper, base_lower, left, right, w, h):
        pts[left] = (ox - w / 2, my)
        pts[right] = (ox + w / 2, my)
        for k in range(5 if base_upper == 31 else 3):
            n = 5 if base_upper == 31 else 3
            t = (k + 1) / (n + 1)
            x = ox - w / 2 + t * w
            dy = h / 2 * math.sin(t * math.pi)
            pts[base_upper + k] = (x, my - dy)
            pts[base_lower + (n - 1 - k)] = (x, my + dy)

    lip(31, 37, 30, 36, ow, oh)
    lip(43, 47, 42, 46, ow * 0.6, oh * 0.55)
    names = {}
    for name, ids in (("longmaytrai", range(0, 5)), ("longmayphai", range(5, 10)), ("songmui", range(10, 14)),
                      ("mattrai", range(14, 22)), ("matphai", range(22, 30)), ("moingoai", range(30, 42)),
                      ("moitrong", range(42, 50))):
        for i in ids:
            names[i] = name
    return [_row(clip, frame, uid, i, *pts[i], skeleton=names[i]) for i in range(50)]


def row_of(rows, pid) -> dict:
    return next(r for r in rows if int(r["point_id"]) == pid)


def swap_points(rows, a, b):
    ra, rb = row_of(rows, a), row_of(rows, b)
    ra["x"], rb["x"] = rb["x"], ra["x"]
    ra["y"], rb["y"] = rb["y"], ra["y"]
    return rows


def move_point(rows, pid, dx=0.0, dy=0.0):
    r = row_of(rows, pid)
    r["x"], r["y"] = repr(float(r["x"]) + dx), repr(float(r["y"]) + dy)
    return rows


def occlude(rows, ids, vis="occluded", reason="hand"):
    for i in ids:
        r = row_of(rows, i)
        r["visibility"], r["visibility_reason"] = vis, reason
    return rows


def jitter(rows, amp, rng):
    for r in rows:
        r["x"] = repr(float(r["x"]) + rng.uniform(-amp, amp))
        r["y"] = repr(float(r["y"]) + rng.uniform(-amp, amp))
    return rows


def state_row(clip="g01-c1", frame=24, *, eye_left="open", eye_right="open", visible="1") -> dict:
    eye = eye_left if eye_left == eye_right else "unknown"
    return {"clip_id": clip, "driver_id": "drv-g01", "task_frame": str(frame), "source_frame": str(frame), "pts_ms": "", "end_pts_ms": "",
            "visible_track": visible, "obs": "1", "explicit": "1", "eye_left": eye_left, "eye_right": eye_right, "eye": eye}
