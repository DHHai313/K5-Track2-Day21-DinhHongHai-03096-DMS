"""Tests for Bonus A (geometry) and C (eye signal): every rule has VALID (no flag) and INVALID (flag) cases."""
import csv
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

import pytest  # noqa: E402

from dms_lab.config import load_config  # noqa: E402
from dms_lab.student_extensions import Extension, ExtensionContext  # noqa: E402
from dms_lab.student_extensions.run import main as run_main  # noqa: E402
from submission.bonus import synth as S  # noqa: E402
from submission.bonus import x_eye_signal as eye  # noqa: E402
from submission.bonus import x_geometry as geo  # noqa: E402

CFG = load_config()


def ctx(landmarks=(), states=()):
    return ExtensionContext(Path("."), CFG, list(states), list(landmarks), [], [])


def ids(issues, rule=None):
    return [i for i in issues if rule is None or i.rule_id == rule]


# ------------------------------------------------------------------ protocol
@pytest.mark.parametrize("ext", [geo.EXTENSION, eye.EXTENSION])
def test_extensions_implement_protocol_and_x_prefix(ext):
    assert isinstance(ext, Extension)
    assert all(r.startswith("X_") for r in ext.rule_ids)


# ------------------------------------------------------------------ Bonus A: geometry
def test_valid_open_face_no_flag():
    assert geo.EXTENSION.run(ctx(S.face_rows(mouth=0.35))) == []


def test_valid_closed_eyes_and_closed_lips_not_flagged_T06():
    assert geo.EXTENSION.run(ctx(S.face_rows(ear=0.0, mouth=0.0))) == []


def test_valid_tiny_noise_on_closed_eye_not_flagged():
    rng = random.Random(1)
    rows = S.jitter(S.face_rows(ear=0.0, mouth=0.0), 0.4, rng)     # 0.4 px << 1% of 126 px
    assert geo.EXTENSION.run(ctx(rows)) == []


@pytest.mark.parametrize("scale", [0.4, 1.0, 2.5])
def test_valid_scale_invariance(scale):
    assert geo.EXTENSION.run(ctx(S.face_rows(ear=0.28, mouth=0.3, scale=scale))) == []


def test_valid_occluded_points_are_ignored():
    rows = S.swap_points(S.face_rows(), 16, 20)          # would cross ...
    S.occlude(rows, [16, 20])                            # ... but both points are not visible
    assert geo.EXTENSION.run(ctx(rows)) == []


def test_valid_nan_and_missing_scale_do_not_crash():
    rows = S.face_rows()
    S.row_of(rows, 14)["x"] = "nan"
    assert geo.EXTENSION.run(ctx(rows)) == []             # eye scale unknown -> skipped, no exception


def test_invalid_swapped_ids_cross_T07():
    rows = S.swap_points(S.face_rows(), 16, 20)           # upper-lid mid <-> lower-lid mid
    out = ids(geo.EXTENSION.run(ctx(rows)), "X_GEOM_CROSSING")
    assert out and all(i.field == "mattrai" and i.severity == "review" for i in out)


def test_invalid_swapped_lip_ids_cross():
    rows = S.swap_points(S.face_rows(mouth=0.35), 33, 39)
    out = ids(geo.EXTENSION.run(ctx(rows)), "X_GEOM_CROSSING")
    assert out and {i.field for i in out} == {"moingoai"}


def test_invalid_inner_lip_outside_outer_T08():
    rows = S.move_point(S.face_rows(mouth=0.35), 44, dy=-40)
    out = ids(geo.EXTENSION.run(ctx(rows)), "X_GEOM_INNER_OUTSIDE")
    assert [i.point_id for i in out] == [44]


def test_valid_inner_lip_on_boundary_is_tolerated():
    rows = S.move_point(S.face_rows(mouth=0.35), 44, dy=-0.5)   # about 0.4% of the eye span, inside 2% tolerance
    assert ids(geo.EXTENSION.run(ctx(rows)), "X_GEOM_INNER_OUTSIDE") == []


def test_primitives():
    assert geo.proper_cross((0, 0), (2, 2), (0, 2), (2, 0), 0.01)
    assert not geo.proper_cross((0, 0), (2, 0), (2, 0), (4, 0), 0.01)         # touching / collinear
    assert not geo.proper_cross((0, 0), (2, 0), (1, 0), (3, 0), 0.01)         # collinear overlap
    assert geo.point_in_polygon((1, 1), [(0, 0), (2, 0), (2, 2), (0, 2)])
    assert not geo.point_in_polygon((3, 1), [(0, 0), (2, 0), (2, 2), (0, 2)])


# ------------------------------------------------------------------ Bonus C: EAR
def test_ear_matches_construction():
    rows = {int(r["point_id"]): r for r in S.face_rows(ear=0.30)}
    assert eye.ear(rows, CFG.skeleton_raw["ear"]["left"]) == pytest.approx(0.30, abs=1e-6)
    assert eye.ear(rows, CFG.skeleton_raw["ear"]["right"]) == pytest.approx(0.30, abs=1e-6)


def test_ear_none_when_point_invisible_or_denominator_tiny():
    rows = {int(r["point_id"]): r for r in S.face_rows()}
    side = CFG.skeleton_raw["ear"]["left"]
    rows[15]["visibility"] = "occluded"
    assert eye.ear(rows, side) is None
    rows = {int(r["point_id"]): r for r in S.face_rows()}
    rows[18]["x"], rows[18]["y"] = rows[14]["x"], rows[14]["y"]
    assert eye.ear(rows, side) is None


def test_valid_label_matches_geometry():
    out = eye.EXTENSION.run(ctx(S.face_rows(ear=0.30), [S.state_row()]))
    assert ids(out, "X_EAR_CONFLICT") == []
    out = eye.EXTENSION.run(ctx(S.face_rows(ear=0.02), [S.state_row(eye_left="closed", eye_right="closed")]))
    assert ids(out, "X_EAR_CONFLICT") == []


def test_valid_half_label_never_conflicts():
    for e in (0.02, 0.18, 0.30):
        out = eye.EXTENSION.run(ctx(S.face_rows(ear=e), [S.state_row(eye_left="half", eye_right="half")]))
        assert ids(out, "X_EAR_CONFLICT") == []


def test_valid_occluded_label_or_points_or_no_state_skipped():
    rows = S.face_rows(ear=0.0)
    assert ids(eye.EXTENSION.run(ctx(rows, [S.state_row(eye_left="occluded", eye_right="occluded")])), "X_EAR_CONFLICT") == []
    S.occlude(rows, [15, 23])
    assert ids(eye.EXTENSION.run(ctx(rows, [S.state_row()])), "X_EAR_CONFLICT") == []
    assert ids(eye.EXTENSION.run(ctx(S.face_rows(ear=0.0), [])), "X_EAR_CONFLICT") == []        # real photo: no state row
    assert ids(eye.EXTENSION.run(ctx(S.face_rows(ear=0.0), [S.state_row(visible="0")])), "X_EAR_CONFLICT") == []


def test_invalid_open_label_but_closed_geometry():
    out = ids(eye.EXTENSION.run(ctx(S.face_rows(ear=0.02), [S.state_row()])), "X_EAR_CONFLICT")
    assert {i.field for i in out} == {"eye_left", "eye_right"}


def test_invalid_closed_label_but_open_geometry_one_eye_only():
    out = ids(eye.EXTENSION.run(ctx(S.face_rows(ear=0.30), [S.state_row(eye_left="closed", eye_right="open")])), "X_EAR_CONFLICT")
    assert [i.field for i in out] == ["eye_left"]


# ------------------------------------------------------------------ Bonus C: PERCLOS
def _clip_states(n, closed=0, unusable=0):
    rows = [{"clip_id": "c1", "visible_track": "1", "eye": "open"} for _ in range(n)]
    for r in rows[:closed]:
        r["eye"] = "closed"
    for r in rows[n - unusable:]:
        r["eye"] = "unknown"
    return rows


def test_perclos_value_and_coverage():
    p = eye.perclos(_clip_states(480, closed=96))
    assert p["value"] == pytest.approx(0.2) and p["coverage"] == 1.0 and p["verdict"] == "ok"


def test_perclos_invalid_denominator_is_none():
    assert eye.perclos(_clip_states(10, unusable=10))["value"] is None
    assert eye.perclos([])["value"] is None


def test_perclos_low_coverage_is_insufficient_not_high():
    states = _clip_states(480, closed=200, unusable=150)           # coverage 0.6875
    out = eye.EXTENSION.run(ctx(states=states))
    assert [i.rule_id for i in out] == ["X_PERCLOS_INSUFFICIENT"]


def test_perclos_valid_alert_driver_not_flagged_and_high_flagged():
    assert eye.EXTENSION.run(ctx(states=_clip_states(480, closed=20))) == []
    out = eye.EXTENSION.run(ctx(states=_clip_states(480, closed=96)))
    assert [i.rule_id for i in out] == ["X_PERCLOS_HIGH"]


# ------------------------------------------------------------------ end to end through the lab runner
def _write(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


@pytest.mark.parametrize("module,rows_fn,expected", [
    ("submission.bonus.x_geometry", lambda: S.swap_points(S.face_rows(), 16, 20), "X_GEOM_CROSSING"),
    ("submission.bonus.x_eye_signal", lambda: S.face_rows(ear=0.0), "X_EAR_CONFLICT"),
])
def test_runner_cli_end_to_end(tmp_path, module, rows_fn, expected):
    _write(tmp_path / "landmarks.csv", rows_fn())
    _write(tmp_path / "states.csv", [S.state_row()])
    out = tmp_path / "rep"
    assert run_main(["--module", module, "--input", str(tmp_path), "--out", str(out)]) == 0
    assert expected in (out / "issues.csv").read_text(encoding="utf-8")
