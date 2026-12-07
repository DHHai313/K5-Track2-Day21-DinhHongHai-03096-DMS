"""Bonus C - Eye-signal checker (read-only): EAR vs eye label, and a PERCLOS proxy with coverage.

Rules
-----
X_EAR_CONFLICT          EAR (landmark image) contradicts the ``eye_left``/``eye_right`` label of the same source frame.
X_PERCLOS_INSUFFICIENT  fraction of usable eye frames (coverage) < 80 %, PERCLOS proxy not reliable.
X_PERCLOS_HIGH          PERCLOS proxy >= 0.15 with enough coverage (drowsiness *indicator*, review only).

EAR (Soukupova & Cech 2016):  EAR = (|p2-p6| + |p3-p5|) / (2 |p1-p4|),
mapped on this lab's 8-point lid contour by ``cfg.skeleton_raw["ear"]``.

References
----------
* T. Soukupova, J. Cech, "Real-Time Eye Blink Detection using Facial Landmarks", CVWW 2016.
* W. W. Wierwille et al. / Dinges & Grace 1998 PERCLOS: share of time the eyes are >= 80 % closed in a 60 s window
  (a 16 s clip is only a proxy - see README).
"""
from __future__ import annotations

import math
from collections import defaultdict

from dms_lab.report import Issue
from dms_lab.student_extensions.protocol import ExtensionContext

EAR_CLOSED = 0.15          # below -> eye geometrically closed
EAR_OPEN = 0.22            # above -> eye geometrically open (gap = half-open / uncertain, never flagged)
MIN_DENOM_PX = 2.0         # corner distance below this -> EAR is None
MIN_COVERAGE = 0.80
PERCLOS_HIGH = 0.15
LABEL_USABLE = {"open", "half", "closed"}


def _pt(rows: dict, i: int):
    r = rows.get(i)
    if not r or r.get("visibility") != "visible":
        return None
    try:
        x, y = float(r["x"]), float(r["y"])
    except (TypeError, ValueError):
        return None
    return (x, y) if math.isfinite(x) and math.isfinite(y) else None


def ear(rows: dict, side: dict) -> float | None:
    """EAR of one eye from {point_id: row}; None if any point is not visible or the denominator is tiny."""
    c1, c2 = (_pt(rows, i) for i in side["corners"])
    if c1 is None or c2 is None:
        return None
    denom = math.dist(c1, c2)
    if denom < MIN_DENOM_PX:
        return None
    vsum = 0.0
    for a, b in side["pairs"]:
        pa, pb = _pt(rows, a), _pt(rows, b)
        if pa is None or pb is None:
            return None
        vsum += math.dist(pa, pb)
    return vsum / (2.0 * denom)


def perclos(states: list[dict]) -> dict:
    """PERCLOS proxy for one clip from ``eye`` labels. ``value`` is None when no usable frame exists."""
    total = len(states)
    usable = [r for r in states if r.get("visible_track") == "1" and r.get("eye") in LABEL_USABLE]
    closed = sum(1 for r in usable if r["eye"] == "closed")
    coverage = len(usable) / total if total else 0.0
    value = closed / len(usable) if usable else None
    verdict = "no_data" if value is None else ("insufficient" if coverage < MIN_COVERAGE else "ok")
    return {"value": value, "coverage": coverage, "frames": total, "usable": len(usable), "closed": closed,
            "verdict": verdict}


class EyeSignalChecker:
    name = "eye_signal"
    rule_ids = ("X_EAR_CONFLICT", "X_PERCLOS_INSUFFICIENT", "X_PERCLOS_HIGH")

    def run(self, ctx: ExtensionContext) -> list[Issue]:
        return self._ear_issues(ctx) + self._perclos_issues(ctx)

    def _ear_issues(self, ctx: ExtensionContext) -> list[Issue]:
        mapping = ctx.cfg.skeleton_raw["ear"]
        st = {(r["clip_id"], str(r.get("source_frame", ""))): r for r in ctx.states}
        faces: dict[tuple, dict[int, dict]] = defaultdict(dict)
        for r in ctx.landmarks:
            faces[(r["clip_id"], str(r["source_frame"]), r["face_uid"])][int(r["point_id"])] = r
        out: list[Issue] = []
        for (clip, frame, uid), rows in sorted(faces.items()):
            s = st.get((clip, frame))
            if not s or s.get("visible_track") != "1":
                continue                       # real photos / frames without a state label
            for side, label_key in (("left", "eye_left"), ("right", "eye_right")):
                label, value = s.get(label_key), ear(rows, mapping[side])
                if value is None:
                    continue
                conflict = (label == "open" and value < EAR_CLOSED) or (label == "closed" and value > EAR_OPEN)
                if conflict:
                    out.append(Issue(
                        "X_EAR_CONFLICT", "review", clip_id=clip, source_frame_start=int(frame), source_frame_end=int(frame),
                        face_uid=uid, field=label_key, observed=f"label={label}, EAR={value:.3f}",
                        expected=f"open needs EAR>={EAR_CLOSED}, closed needs EAR<={EAR_OPEN}",
                        evidence_ref=f"landmarks.csv + states.csv source_frame {frame}"))
        return out

    def _perclos_issues(self, ctx: ExtensionContext) -> list[Issue]:
        by_clip: dict[str, list[dict]] = defaultdict(list)
        for r in ctx.states:
            by_clip[r["clip_id"]].append(r)
        out: list[Issue] = []
        for clip, rows in sorted(by_clip.items()):
            p = perclos(rows)
            if p["verdict"] == "no_data":
                continue
            ref = f"states.csv clip {clip}: {p['usable']}/{p['frames']} usable eye frames"
            if p["verdict"] == "insufficient":
                out.append(Issue("X_PERCLOS_INSUFFICIENT", "review", clip_id=clip, field="eye",
                                 observed=f"coverage={p['coverage']:.2f}", expected=f"coverage>={MIN_COVERAGE}", evidence_ref=ref))
            elif p["value"] >= PERCLOS_HIGH:
                out.append(Issue("X_PERCLOS_HIGH", "review", clip_id=clip, field="eye",
                                 observed=f"PERCLOS proxy={p['value']:.3f} (coverage {p['coverage']:.2f}, short clip)",
                                 expected=f"< {PERCLOS_HIGH} for an alert driver", evidence_ref=ref))
        return out


EXTENSION = EyeSignalChecker()
