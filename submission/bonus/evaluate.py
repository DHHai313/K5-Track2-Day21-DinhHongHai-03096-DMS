"""Seeded-fault evaluation of the bonus checkers (Precision / Recall, FP/FN listing).

Run from the repo root:  python -m submission.bonus.evaluate  [--seed 21] [--out submission/bonus/results.md]

Every case is generated from ``synth.py`` (no real faces). A *positive* case carries exactly one seeded fault; a
*control* case is a valid face that is tricky for a naive checker (closed eyes/lips, noise, other scales, occlusion).
A case counts as predicted-positive when the checker emits >= 1 flag of the target rule on that case.
"""
from __future__ import annotations

import argparse
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from dms_lab.config import load_config  # noqa: E402
from dms_lab.student_extensions.protocol import ExtensionContext  # noqa: E402
from submission.bonus import synth as S  # noqa: E402
from submission.bonus import x_eye_signal as eye  # noqa: E402
from submission.bonus import x_geometry as geo  # noqa: E402

CFG = load_config()


def _ctx(lm, st=()):
    return ExtensionContext(Path("."), CFG, list(st), list(lm), [], [])


def _base(rng, **kw):
    return S.face_rows(scale=rng.choice([0.4, 0.7, 1.0, 1.6, 2.5]), ear=kw.get("ear", rng.uniform(0.22, 0.34)),
                       mouth=kw.get("mouth", rng.uniform(0.15, 0.45)), ox=rng.uniform(200, 440), oy=rng.uniform(150, 300))


def geometry_cases(rng, n):
    cases = []
    for k in range(n):
        # ---- seeded faults
        swaps = [(16, 20), (15, 21), (17, 19), (24, 28), (23, 29), (25, 27)]
        a, b = rng.choice(swaps)
        cases.append((f"swap-eye-{a}-{b}#{k}", S.swap_points(_base(rng), a, b), "X_GEOM_CROSSING", True))
        a, b = rng.choice([(33, 39), (32, 40), (34, 38), (31, 41)])
        cases.append((f"swap-lip-{a}-{b}#{k}", S.swap_points(_base(rng, mouth=0.4), a, b), "X_GEOM_CROSSING", True))
        r = _base(rng, mouth=0.4)
        pid = rng.choice([43, 44, 45, 47, 48, 49])
        S.move_point(r, pid, dy=(-1 if pid < 46 else 1) * 0.5 * (float(S.row_of(r, 36)["x"]) - float(S.row_of(r, 30)["x"])))
        cases.append((f"inner-out-{pid}#{k}", r, "X_GEOM_INNER_OUTSIDE", True))
        # ---- controls (must NOT be flagged)
        cases.append((f"closed-eyes+lips#{k}", S.jitter(_base(rng, ear=0.0, mouth=0.0), 0.002 * 126, rng), "X_GEOM_CROSSING", False))
        cases.append((f"open-face#{k}", _base(rng), "X_GEOM_CROSSING", False))
        cases.append((f"inner-lip-on-edge#{k}", _base(rng, mouth=0.0), "X_GEOM_INNER_OUTSIDE", False))
        r = S.swap_points(_base(rng), 16, 20)
        cases.append((f"swapped-but-occluded#{k}", S.occlude(r, [16, 20]), "X_GEOM_CROSSING", False))
        # ---- hard positives (documented limits): fault exists but produces no PROPER crossing / is below tolerance
        a, b = rng.choice([(15, 16), (16, 17), (24, 25), (32, 33), (34, 35)])
        cases.append((f"swap-adjacent-{a}-{b}#{k}", S.swap_points(_base(rng, mouth=0.4), a, b), "X_GEOM_CROSSING", True))
        r = _base(rng, mouth=0.4)
        # inner point pushed 1.5 % of the eye span beyond the outer lip: inside the 2 % tolerance -> FN by design
        scale = float(S.row_of(r, 26)["x"]) - float(S.row_of(r, 14)["x"])
        ytop = float(S.row_of(r, 33)["y"])
        S.row_of(r, 44)["y"] = repr(ytop - 0.015 * scale)
        S.row_of(r, 44)["x"] = S.row_of(r, 33)["x"]
        cases.append((f"inner-barely-out#{k}", r, "X_GEOM_INNER_OUTSIDE", True))
    return cases


def eye_cases(rng, n):
    cases = []
    for k in range(n):
        s = [S.state_row(eye_left="open", eye_right="open")]
        cases.append((f"label-open-geom-closed#{k}", S.face_rows(ear=rng.uniform(0.0, 0.10)), s, "X_EAR_CONFLICT", True))
        s = [S.state_row(eye_left="closed", eye_right="closed")]
        cases.append((f"label-closed-geom-open#{k}", S.face_rows(ear=rng.uniform(0.27, 0.40)), s, "X_EAR_CONFLICT", True))
        s = [S.state_row(eye_left="open", eye_right="open")]
        cases.append((f"open-consistent#{k}", S.face_rows(ear=rng.uniform(0.24, 0.40)), s, "X_EAR_CONFLICT", False))
        s = [S.state_row(eye_left="closed", eye_right="closed")]
        cases.append((f"closed-consistent#{k}", S.face_rows(ear=rng.uniform(0.0, 0.10)), s, "X_EAR_CONFLICT", False))
        s = [S.state_row(eye_left="half", eye_right="half")]
        cases.append((f"half-any-ear#{k}", S.face_rows(ear=rng.uniform(0.0, 0.40)), s, "X_EAR_CONFLICT", False))
        r = S.occlude(S.face_rows(ear=0.0), [15, 23])
        cases.append((f"open-label-occluded-lid#{k}", r, [S.state_row()], "X_EAR_CONFLICT", False))
        # hard positive: label closed but EAR only 0.17-0.21 (grey zone) -> not flagged (FN by design, avoids FP on blinks)
        s = [S.state_row(eye_left="closed", eye_right="closed")]
        cases.append((f"label-closed-grey-ear#{k}", S.face_rows(ear=rng.uniform(0.17, 0.21)), s, "X_EAR_CONFLICT", True))
        # EAR/label borderline: label open with EAR in the grey zone 0.15..0.22 -> must not be flagged
        cases.append((f"open-grey-zone#{k}", S.face_rows(ear=rng.uniform(0.16, 0.21)), [S.state_row()], "X_EAR_CONFLICT", False))
    return cases


def prf(results):
    tp = sum(1 for _, pred, truth in results if pred and truth)
    fp = [n for n, pred, truth in results if pred and not truth]
    fn = [n for n, pred, truth in results if not pred and truth]
    p = tp / (tp + len(fp)) if tp + len(fp) else float("nan")
    r = tp / (tp + len(fn)) if tp + len(fn) else float("nan")
    return tp, fp, fn, p, r


def evaluate(seed=21, n=40):
    rng = random.Random(seed)
    out = {}
    res = {}
    for name, rows, rule, truth in geometry_cases(rng, n):
        flagged = any(i.rule_id == rule for i in geo.EXTENSION.run(_ctx(rows)))
        res.setdefault(rule, []).append((name, flagged, truth))
    for name, rows, st, rule, truth in eye_cases(rng, n):
        flagged = any(i.rule_id == rule for i in eye.EXTENSION.run(_ctx(rows, st)))
        res.setdefault(rule, []).append((name, flagged, truth))
    for rule, items in res.items():
        out[rule] = prf(items) + (len(items),)
    return out


def render(res, seed, n) -> str:
    lines = [f"| Rule | cases | TP | FP | FN | Precision | Recall |", "|---|---|---|---|---|---|---|"]
    for rule, (tp, fp, fn, p, r, tot) in sorted(res.items()):
        lines.append(f"| `{rule}` | {tot} | {tp} | {len(fp)} | {len(fn)} | {p:.3f} | {r:.3f} |")
    lines += ["", f"seed={seed}, n={n} per template, synthetic faces only (`synth.py`)."]
    for rule, (_, fp, fn, *_rest) in sorted(res.items()):
        if fp:
            lines.append(f"- FP `{rule}`: {', '.join(fp[:10])}")
        if fn:
            lines.append(f"- FN `{rule}`: {', '.join(fn[:10])}")
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=21)
    ap.add_argument("--n", type=int, default=40)
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    text = render(evaluate(a.seed, a.n), a.seed, a.n)
    print(text)
    if a.out:
        Path(a.out).write_text(text + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
