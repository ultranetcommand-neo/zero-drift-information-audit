"""Exact rigidity audit of the open triangular lattice. Python 3.9+, no packages.
SPDX-License-Identifier: Apache-2.0
"""
import argparse
import json
from collections import Counter
from math import gcd
from pathlib import Path

REFERENCE = Path(__file__).with_name("results.json")


def check(ok, message):
    if not ok:
        raise ValueError(message)


def neighbors(p):
    r, j = p
    return ((r, j-1), (r, j+1), (r-1, j-1), (r-1, j),
            (r+1, j), (r+1, j+1))


def xy(p):
    r, j = p
    return 2*j-r-1, r  # physical coordinates (X/2, sqrt(3) Y/2)


def add_row(pivots, row):
    """Sparse fraction-free elimination. The largest remaining index leads."""
    while row:
        k = max((j for j in row if j in pivots), default=None)
        if k is None:
            k = max(row)
            d = gcd(*row.values())
            pivots[k] = {j: v // d for j, v in row.items()}
            return
        p = pivots[k]
        a, b = p[k], row[k]
        row = {j: a*row.get(j, 0) - b*p.get(j, 0) for j in row.keys() | p.keys()}
        row = {j: v for j, v in row.items() if v}


def solve_open(n, frame, h):
    """Include every bar. Pinned velocities have no columns in the matrix."""
    # Ordering limits fill-in. Build lower rows from the base, then the upper
    # patch from its tip, visiting inner points of each row before its ends.
    def order(p):
        r, j = p
        return (0, -r, j) if r > h else (1, r, j in (1, r), j)

    base = {p for p in frame if p[0] == n}
    free = sorted(frame - base, key=order)
    cols = {}
    pivots = {}
    bars = 0
    crossing = 0
    for i, p in enumerate(free):
        x, y = xy(p)
        for q in neighbors(p):
            if q not in cols and q not in base:
                continue
            a, b = xy(q)
            row = {2*i: x-a, 2*i+1: y-b}
            if q in cols:
                k = cols[q]
                row.update({k: a-x, k+1: b-y})
            add_row(pivots, {j: v for j, v in row.items() if v})
            bars += 1
            crossing += int(p[0] == h and q[0] == h+1)
        cols[p] = 2*i
    size = 2*len(free)
    check(size-len(pivots) == 1, f"Unexpected nullity at n={n}")
    # Back-substitute an exact integral vector spanning the one-dimensional kernel.
    solution = [0]*size
    for i in range(size):
        if i not in pivots:
            solution[i] = 1
            continue
        row = pivots[i]
        rhs = -sum(v*solution[j] for j, v in row.items() if j != i)
        factor = abs(row[i]) // gcd(row[i], rhs)
        if factor != 1:
            solution = [s*factor for s in solution]
        solution[i] = rhs*factor // row[i]
    vel = {p: (solution[k], solution[k+1]) for p, k in cols.items()}
    vel.update({p: (0, 0) for p in base})
    check(any(v != (0, 0) for p, v in vel.items() if p[0] <= h), "Missing upper motion")
    check(all(v == (0, 0) for p, v in vel.items() if p[0] > h), "Moving support")
    return vel, bars, len(pivots), crossing


def repair(n, p, vel):
    """Test the existing kernel plus the two new velocities if p is unpinned."""
    x, y = xy(p)
    pivots = {}
    for q in neighbors(p):
        if q not in vel:
            continue
        a, b = xy(q)
        u, v = vel[q]
        row = {0: -(x-a)*u - (y-b)*v}
        if p[0] != n:
            row.update({1: x-a, 2: y-b})
        add_row(pivots, {j: w for j, w in row.items() if w})
    # Column 0 is last in the elimination order. If it pivots, rocking stops.
    return 0 in pivots, (1 if p[0] == n else 3)-len(pivots)


def run_case(n):
    check(n >= 5 and n % 2 == 1, "Use an odd number of rows >= 5")
    m = (n-1)//2
    h = m+1
    full = {(r, j) for r in range(1, n+1) for j in range(1, r+1)}
    gap = {(r, j) for r, j in full if r > h and r-h < j <= h}
    check(len(gap) == m*(m+1)//2, "Gap size")
    frame = full-gap
    vel, bars, rank, crossing = solve_open(n, frame, h)
    check(crossing == 2, "Expected exactly two supports")
    # Cross-check the full null vector against the analytic rigid-body motion.
    scale = -vel[(h, 1)][0]
    for p in frame:
        r, j = p
        x, y = xy(p)
        u, v = vel[p]
        if r <= h:
            check((m*u, m*v) == (-(m+y-h)*scale, x*scale), "Analytic mode mismatch")
    check(scale != 0, "Trivial solution")
    repairs = []
    distribution = Counter()
    for p in sorted(gap):
        locked, dof = repair(n, p, vel)
        distribution[str(dof)] += 1
        if locked:
            check(dof == 0, "Residual free motion after repair")
            repairs.append(list(p))
    check(repairs == [[h+1, 2], [h+1, h]], f"Unexpected repairs at n={n}")
    return dict(rows=n, missing=len(gap), open_joints=len(frame),
                bars_excluding_base_to_base=bars, open_rank=rank, open_dof=1,
                repairs=repairs, total_dof_after_one_restoration=dict(distribution))


def evaluate():
    cases = [run_case(n) for n in range(5, 102, 2)]
    return dict(frames=len(cases), placements=sum(c["missing"] for c in cases),
                successful_repairs=sum(len(c["repairs"]) for c in cases), cases=cases)


def verify():
    result = evaluate()
    check(result == json.loads(REFERENCE.read_text(encoding="utf-8")), "Geometry results changed")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="Print fresh results without checking the reference")
    args = parser.parse_args()
    if args.json:
        print(json.dumps(evaluate(), indent=2, sort_keys=True))
    else:
        result = verify()
        print(f'PASS geometry: {result["frames"]} frames, {result["placements"]} placements, '
              f'{result["successful_repairs"]} single-joint repairs.')
