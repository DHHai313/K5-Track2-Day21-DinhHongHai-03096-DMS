"""Bonus A - Geometry checker (read-only).

Rules
-----
X_GEOM_CROSSING      two NON-adjacent edges of a closed cluster properly cross (swapped / mis-ordered ids).
X_GEOM_INNER_OUTSIDE a visible inner-lip point (``moitrong``) lies outside the outer-lip polygon (``moingoai``).

Design notes
------------
* Only points with ``visibility == "visible"`` and finite coordinates are used. An edge needs both ends visible.
* All tolerances are *normalised* by the distance between the two outer eye corners (points 14 and 26),
  not by a fixed pixel value, so the checker behaves the same on a 480p clip and a 1080p photo.
* "Proper" crossing = strict orientation sign change on both segments. Touching endpoints and collinear
  overlap (what a closed eye or closed lips look like) are NOT crossings -> false positives stay at 0 (T06).
"""
from __future__ import annotations

import math
from collections import defaultdict

from dms_lab.report import Issue
from dms_lab.student_extensions.protocol import ExtensionContext

OUTER_EYE_CORNERS = (14, 26)
EPS_ORIENT = 0.01      # fraction of scale: |cross| / (|a||b|) style slack is applied via distance, see _orient
EPS_BOUNDARY = 0.02    # fraction of scale: inner lip may touch/sit on the outer lip boundary


def _finite(v) -> float | None:
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return f if math.isfinite(f) else None


def _face_points(rows: list[dict]) -> dict[int, tuple[float, float]]:
    """point_id -> (x, y) for visible, finite points only."""
    pts = {}
    for r in rows:
        if r.get("visibility") != "visible":
            continue
        x, y = _finite(r.get("x")), _finite(r.get("y"))
        if x is None or y is None:
            continue
        pts[int(r["point_id"])] = (x, y)
    return pts


def eye_scale(pts: dict[int, tuple[float, float]]) -> float | None:
    a, b = (pts.get(i) for i in OUTER_EYE_CORNERS)
    if a is None or b is None:
        return None
    d = math.dist(a, b)
    return d if d > 1e-6 else None


def _side(p, a, b, tol: float) -> int:
    """Side of p wrt line a->b: +1 / -1, or 0 when p is within ``tol`` (distance) of the line."""
    ab = math.dist(a, b)
    if ab < 1e-9:
        return 0
    cross = (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
    dist = cross / ab
    if abs(dist) <= tol:
        return 0
    return 1 if dist > 0 else -1


def proper_cross(p1, p2, p3, p4, tol: float) -> bool:
    """True iff segments p1p2 and p3p4 cross strictly in their interiors (beyond tolerance)."""
    return (_side(p3, p1, p2, tol) * _side(p4, p1, p2, tol) < 0 and
            _side(p1, p3, p4, tol) * _side(p2, p3, p4, tol) < 0)


def point_in_polygon(pt, poly: list[tuple[float, float]]) -> bool:
    x, y = pt
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            inside = not inside
    return inside


def dist_to_segment(p, a, b) -> float:
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    L2 = dx * dx + dy * dy
    if L2 == 0:
        return math.dist(p, a)
    t = max(0.0, min(1.0, ((p[0] - ax) * dx + (p[1] - ay) * dy) / L2))
    return math.dist(p, (ax + t * dx, ay + t * dy))


def crossings(ids: list[int], pts: dict, tol: float) -> list[tuple[tuple[int, int], tuple[int, int]]]:
    """Proper crossings between non-adjacent edges of the closed polygon ``ids`` (visible edges only)."""
    n = len(ids)
    edges = [(ids[i], ids[(i + 1) % n]) for i in range(n)]
    ok = [e for e in edges if e[0] in pts and e[1] in pts]
    out = []
    for i in range(len(ok)):
        for j in range(i + 1, len(ok)):
            a, b = ok[i], ok[j]
            if set(a) & set(b):          # adjacent / sharing a vertex
                continue
            if proper_cross(pts[a[0]], pts[a[1]], pts[b[0]], pts[b[1]], tol):
                out.append((a, b))
    return out


class GeometryChecker:
    name = "geometry"
    rule_ids = ("X_GEOM_CROSSING", "X_GEOM_INNER_OUTSIDE")

    def run(self, ctx: ExtensionContext) -> list[Issue]:
        sk = ctx.cfg.skeletons
        closed = {k: list(v.ids) for k, v in sk.items() if v.closed}
        by_face: dict[tuple, list[dict]] = defaultdict(list)
        for r in ctx.landmarks:
            by_face[(r["clip_id"], r["source_frame"], r["face_uid"], r["group_id"])].append(r)
        issues: list[Issue] = []
        for (clip, frame, uid, _g), rows in sorted(by_face.items()):
            pts = _face_points(rows)
            scale = eye_scale(pts)
            if scale is None:
                continue
            img = rows[0].get("image_name", "")
            ref = f"landmarks.csv {img or clip} source_frame {frame}"
            tol = EPS_ORIENT * scale
            for name, ids in closed.items():
                for a, b in crossings(ids, pts, tol):
                    issues.append(Issue(
                        "X_GEOM_CROSSING", "review", clip_id=clip, source_frame_start=int(frame), source_frame_end=int(frame),
                        face_uid=uid, point_id=f"{a[0]}-{a[1]}x{b[0]}-{b[1]}", field=name,
                        observed=f"edge {a[0]}-{a[1]} crosses edge {b[0]}-{b[1]}",
                        expected="edges of a closed cluster do not cross (check id order)", evidence_ref=ref))
            issues += self._inner_outside(clip, frame, uid, pts, scale, closed, ref)
        return issues

    @staticmethod
    def _inner_outside(clip, frame, uid, pts, scale, closed, ref) -> list[Issue]:
        outer, inner = closed.get("moingoai"), closed.get("moitrong")
        if not outer or not inner or any(i not in pts for i in outer):
            return []          # need the whole outer lip to build a polygon
        poly = [pts[i] for i in outer]
        tol = EPS_BOUNDARY * scale
        out = []
        for pid in inner:
            if pid not in pts:
                continue
            p = pts[pid]
            if point_in_polygon(p, poly):
                continue
            d = min(dist_to_segment(p, poly[i], poly[(i + 1) % len(poly)]) for i in range(len(poly)))
            if d > tol:
                out.append(Issue(
                    "X_GEOM_INNER_OUTSIDE", "review", clip_id=clip, source_frame_start=int(frame), source_frame_end=int(frame),
                    face_uid=uid, point_id=pid, field="moitrong",
                    observed=f"inner lip point {pid} is {d / scale:.3f} x eye-span outside outer lip",
                    expected="moitrong inside moingoai polygon", evidence_ref=ref))
        return out


EXTENSION = GeometryChecker()
