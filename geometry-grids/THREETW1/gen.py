#!/usr/bin/env python3
from decimal import Decimal, ROUND_HALF_UP, getcontext
from itertools import permutations
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT
while TOOLS != TOOLS.parent and not (TOOLS / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    TOOLS = TOOLS.parent
sys.path.insert(0, str(TOOLS / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

getcontext().prec = 60
SQRT3 = Decimal(3).sqrt()
HALF = Decimal("0.5")
NINE_PLACES = Decimal("0.000000001")
MAX_INPUT_BYTES = 3 + 99 * 24
MAX_OUTPUT_BYTES = 99 * 26


def dist_dec(px, py, qx, qy):
    dx = px - qx
    dy = py - qy
    return (dx * dx + dy * dy).sqrt()


def total_dist(px, py, pts):
    return sum(dist_dec(px, py, Decimal(x), Decimal(y)) for x, y in pts)


def torricelli_intersection(pts):
    (ax, ay), (bx, by), (cx, cy) = [(Decimal(x), Decimal(y)) for x, y in pts]
    cross = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
    if cross < 0:
        bx, by, cx, cy = cx, cy, bx, by
    cos60 = HALF
    sin60 = SQRT3 * HALF

    def rot_cw60(vx, vy):
        return (vx * cos60 + vy * sin60, -vx * sin60 + vy * cos60)

    r1x, r1y = rot_cw60(bx - ax, by - ay)
    cpx, cpy = ax + r1x, ay + r1y
    r2x, r2y = rot_cw60(cx - bx, cy - by)
    apx, apy = bx + r2x, by + r2y

    d1x, d1y = cpx - cx, cpy - cy
    d2x, d2y = apx - ax, apy - ay
    denom = d1x * d2y - d1y * d2x
    t = ((ax - cx) * d2y - (ay - cy) * d2x) / denom
    return cx + t * d1x, cy + t * d1y


def solve_one(pts):
    (ax, ay), (bx, by), (cx, cy) = pts
    abx, aby = bx - ax, by - ay
    acx, acy = cx - ax, cy - ay
    bcx, bcy = cx - bx, cy - by
    side_c2 = abx * abx + aby * aby
    side_b2 = acx * acx + acy * acy
    side_a2 = bcx * bcx + bcy * bcy
    dot_a = abx * acx + aby * acy
    dot_b = (-abx) * bcx + (-aby) * bcy
    dot_c = acx * bcx + acy * bcy

    if dot_a <= 0 and 4 * dot_a * dot_a >= side_b2 * side_c2:
        px, py = Decimal(ax), Decimal(ay)
        snapped = True
    elif dot_b <= 0 and 4 * dot_b * dot_b >= side_a2 * side_c2:
        px, py = Decimal(bx), Decimal(by)
        snapped = True
    elif dot_c <= 0 and 4 * dot_c * dot_c >= side_a2 * side_b2:
        px, py = Decimal(cx), Decimal(cy)
        snapped = True
    else:
        px, py = torricelli_intersection(pts)
        snapped = False
        ux = sum((Decimal(x) - px) / dist_dec(px, py, Decimal(x), Decimal(y)) for x, y in pts)
        uy = sum((Decimal(y) - py) / dist_dec(px, py, Decimal(x), Decimal(y)) for x, y in pts)
        assert abs(ux) < Decimal("1e-45") and abs(uy) < Decimal("1e-45"), (pts, ux, uy)

    best_f = total_dist(px, py, pts)
    for vx, vy in pts:
        assert best_f <= total_dist(Decimal(vx), Decimal(vy), pts) + Decimal("1e-45")
    step = Decimal("1e-6")
    for dx, dy in ((step, 0), (-step, 0), (0, step), (0, -step)):
        assert best_f <= total_dist(px + dx, py + dy, pts) + Decimal("1e-45")

    return px, py, snapped


def format_coord(value):
    quantized = value.quantize(NINE_PLACES, rounding=ROUND_HALF_UP)
    if quantized == 0:
        return "0"
    text = f"{quantized:.9f}".rstrip("0").rstrip(".")
    if text == "-0":
        return "0"
    return text


def oracle(text):
    tokens = text.split()
    t = int(tokens[0])
    assert len(tokens) == 1 + 6 * t
    lines = []
    idx = 1
    for _ in range(t):
        vals = [int(tokens[idx + k]) for k in range(6)]
        idx += 6
        for v in vals:
            assert 0 <= v <= 100
        pts = [(vals[0], vals[1]), (vals[2], vals[3]), (vals[4], vals[5])]
        px, py, snapped = solve_one(pts)
        if snapped:
            lines.append(f"{int(px)} {int(py)}")
        else:
            lines.append(f"{format_coord(px)} {format_coord(py)}")
    return "\n".join(lines) + ("\n" if lines else "")


def pack_cases(triples):
    assert 1 <= len(triples) < 100
    lines = [str(len(triples))]
    for (ax, ay), (bx, by), (cx, cy) in triples:
        lines.append(f"{ax} {ay} {bx} {by} {cx} {cy}")
    return "\n".join(lines) + "\n"


def make_random_block(rng, count):
    mode = rng.randrange(4)
    triples = []
    for _ in range(count):
        if mode == 0:
            pts = [(rng.randint(0, 100), rng.randint(0, 100)) for _ in range(3)]
        elif mode == 1:
            ax, ay = rng.randint(0, 100), rng.randint(0, 100)
            dx, dy = rng.randint(-20, 20), rng.randint(-20, 20)
            bx = min(100, max(0, ax + dx))
            by = min(100, max(0, ay + dy))
            cx = min(100, max(0, ax + rng.randint(-30, 30)))
            cy = min(100, max(0, ay + rng.randint(-30, 30)))
            pts = [(ax, ay), (bx, by), (cx, cy)]
        elif mode == 2:
            pick = rng.randrange(5)
            if pick == 0:
                p = (rng.randint(0, 100), rng.randint(0, 100))
                pts = [p, p, p]
            elif pick == 1:
                p = (rng.randint(0, 100), rng.randint(0, 100))
                q = (rng.randint(0, 100), rng.randint(0, 100))
                pts = [p, p, q]
                rng.shuffle(pts)
            elif pick == 2:
                ax, ay = rng.randint(0, 50), rng.randint(0, 50)
                dx, dy = rng.randint(1, 20), rng.randint(0, 20)
                pts = [(ax, ay), (ax + dx, ay + dy), (ax + 2 * dx, ay + 2 * dy)]
                rng.shuffle(pts)
            else:
                pts = [(rng.randint(0, 100), rng.randint(0, 100)) for _ in range(3)]
        else:
            cx, cy = rng.randint(15, 85), rng.randint(15, 85)
            r = rng.randint(1, 15)
            pts = [
                (cx + r, cy),
                (cx - r // 2, min(100, cy + r)),
                (cx - r // 2, max(0, cy - r)),
            ]
        triples.append(tuple(pts))
    return pack_cases(triples)


def make_max_output_triples():
    rng = random.Random(31415926)
    seen = set()
    chosen = []
    while len(chosen) < 99:
        pts = tuple((rng.randint(10, 100), rng.randint(10, 100)) for _ in range(3))
        if pts in seen:
            continue
        px, py, snapped = solve_one(pts)
        if snapped:
            continue
        line = f"{format_coord(px)} {format_coord(py)}"
        if len(line) == 25:
            seen.add(pts)
            chosen.append(pts)
    return chosen


def main():
    suite = Suite(
        "THREETW1",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("2\n2 2 1 1 2 1\n1 0 0 0 2 1\n")

    tiny_cases = [
        ("all_zero", [((0, 0), (0, 0), (0, 0))]),
        ("dup_ab", [((0, 0), (0, 0), (1, 0))]),
        ("dup_ac", [((0, 0), (1, 0), (0, 0))]),
        ("dup_bc", [((1, 0), (0, 0), (0, 0))]),
        ("unit_right", [((0, 0), (1, 0), (0, 1))]),
        ("unit_collinear", [((0, 0), (1, 0), (2, 0))]),
    ]
    for label, triples in tiny_cases:
        suite.add("02_tiny", label, pack_cases(triples))

    boundary_cases = [
        ("all_max", [((100, 100), (100, 100), (100, 100))]),
        ("two_max_one_zero", [((100, 100), (0, 0), (100, 100))]),
        ("corners_bl", [((0, 0), (100, 0), (0, 100))]),
        ("corners_tr", [((100, 100), (0, 100), (100, 0))]),
        ("corners_diag", [((0, 0), (100, 100), (0, 100))]),
        ("max_acute", [((0, 0), (100, 50), (50, 100))]),
        ("near_border", [((1, 1), (99, 1), (50, 99))]),
        ("t99_boundary", [((0, 0), (100, i), (i, 100)) for i in range(1, 100)]),
    ]
    for label, triples in boundary_cases:
        suite.add("03_boundary", label, pack_cases(triples))

    collinear_h = [tuple(p) for p in permutations([(0, 50), (37, 50), (100, 50)])]
    collinear_v = [tuple(p) for p in permutations([(42, 0), (42, 19), (42, 100)])]
    collinear_d = [tuple(p) for p in permutations([(0, 0), (33, 33), (100, 100)])]
    right_perms = [tuple(p) for p in permutations([(20, 20), (80, 20), (20, 70)])]
    eq_like = [
        ((0, 0), (100, 0), (50, 87)),
        ((0, 0), (56, 0), (28, 48)),
        ((10, 10), (90, 10), (50, 79)),
        ((0, 100), (100, 100), (50, 13)),
        ((100, 0), (100, 100), (13, 50)),
        ((0, 0), (0, 100), (87, 50)),
    ]
    dups_mixed = []
    for k in range(10):
        a = (k * 10, k * 9)
        b = (100 - k * 7, k * 10)
        dups_mixed.extend([(a, a, b), (a, b, a), (b, a, a)])
    suite.add("04_structured", "collinear_perms", pack_cases(collinear_h + collinear_v + collinear_d))
    suite.add("04_structured", "right_and_equilateral", pack_cases(right_perms + eq_like))
    suite.add("04_structured", "duplicates_and_equal", pack_cases(dups_mixed + [((i, i), (i, i), (i, i)) for i in range(15)]))

    pell_lt = [tuple(p) for p in permutations([(56, 0), (100, 0), (0, 97)])]
    pell_gt = [tuple(p) for p in permutations([(41, 0), (100, 0), (0, 71)])]
    gap1_lt = [tuple(p) for p in permutations([(4, 0), (5, 0), (0, 7)])]
    thin = [
        ((0, 0), (100, 99), (99, 98)),
        ((0, 0), (100, 99), (1, 1)),
        ((0, 0), (100, 1), (99, 1)),
        ((0, 1), (100, 0), (50, 1)),
        ((0, 0), (99, 100), (98, 99)),
        ((100, 0), (0, 99), (1, 98)),
    ]
    suite.add("05_adversarial", "near_120_and_thin", pack_cases(pell_lt + pell_gt + gap1_lt + thin))

    suite.random_cases(lambda rng, n: make_random_block(rng, 99), seeds=32, per_seed=99)

    grid_pts = [(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1), (0, 2), (1, 2), (2, 2)]
    all_pairs = []
    for b in grid_pts:
        for c in grid_pts:
            all_pairs.append(((0, 0), b, c))
    for chunk_idx in range(0, len(all_pairs), 81):
        suite.add("07_exhaustive", f"grid_{chunk_idx // 81}", pack_cases(all_pairs[chunk_idx:chunk_idx + 81]))

    suite.add("08_max_input", "all_100", pack_cases([((100, 100), (100, 100), (100, 100))] * 99))

    suite.add("09_max_output", "interior_99", pack_cases(make_max_output_triples()))

    format_text = "\n  3  \n\n  2   2   1   1   2   1  \n\n  1  0  0  0  2  1 \n\n  56  0  100  0  0  97  \n\n"
    suite.add("10_format", "blank_and_spaces", format_text)

    state_triples = []
    for i in range(99):
        if i % 4 == 0:
            state_triples.append(((i, i), (i, i), (100 - i, i)))
        elif i % 4 == 1:
            state_triples.append(((i, 0), (i + 1, 0), (i, 1)))
        elif i % 4 == 2:
            state_triples.append(((56, 0), (100, 0), (0, 97)))
        else:
            state_triples.append(((41, 0), (100, 0), (0, 71)))
    suite.add("11_state", "alternating_99", pack_cases(state_triples))

    numeric_triples = [
        ((0, 0), (100, 100), (0, 100)),
        ((0, 0), (100, 100), (100, 0)),
        ((4, 0), (5, 0), (0, 7)),
        ((56, 0), (100, 0), (0, 97)),
        ((41, 0), (100, 0), (0, 71)),
        ((57, 0), (100, 0), (0, 99)),
        ((55, 0), (100, 0), (0, 95)),
        ((0, 0), (99, 100), (100, 99)),
        ((0, 0), (100, 99), (1, 1)),
    ]
    suite.add("12_numeric", "extreme_geom", pack_cases(numeric_triples))

    long_rng = random.Random(998244353)
    long_triples = []
    while len(long_triples) < 99:
        pts = tuple((long_rng.randint(0, 100), long_rng.randint(0, 100)) for _ in range(3))
        _, _, snapped = solve_one(pts)
        if not snapped:
            long_triples.append(pts)
    suite.add("13_long_run", "t99_interior", pack_cases(long_triples))

    extreme_triples = pell_lt + pell_gt + gap1_lt + thin + [
        ((100, 100), (100, 100), (100, 100)),
        ((100, 99), (99, 100), (98, 98)),
        ((100, 0), (0, 100), (100, 100)),
    ]
    while len(extreme_triples) < 99:
        k = len(extreme_triples)
        extreme_triples.append(((100 - k % 30, 100), (100, 100 - k % 25), (10 + k % 40, 10 + k % 35)))
    suite.add("14_extreme", "combined_99", pack_cases(extreme_triples[:99]))

    env_triples = [
        ((2, 2), (1, 1), (2, 1)),
        ((1, 0), (0, 0), (2, 1)),
        ((56, 0), (100, 0), (0, 97)),
        ((41, 0), (100, 0), (0, 71)),
        ((100, 100), (0, 0), (50, 50)),
    ]
    env_lines = ["005\t  "]
    for (ax, ay), (bx, by), (cx, cy) in env_triples:
        env_lines.append(f"{ax:03d}\t{ay:03d}  {bx:03d}\t{by:03d} {cx:03d}  {cy:03d}   ")
    env_body = "\r\n".join(env_lines)
    suite.add("15_envelope", "crlf_tabs_zeros_eof", env_body, expected=oracle(env_body), raw=True)

    suite.skip(
        "16_recursion",
        "The closed-form solution processes each triangle independently with zero recursion or graph depth.",
    )
    suite.skip(
        "17_memory",
        "The statement limits T to under 100 triples and uses only constant scalar memory per case.",
    )

    precision_triples = []
    for dx, dy in ((56, 97), (41, 71), (57, 99), (55, 95), (15, 26), (11, 19), (4, 7), (3, 5)):
        precision_triples.append(((dx, 0), (100, 0), (0, dy)))
        precision_triples.append(((100 - dx, 100), (0, 100), (100, 100 - dy)))
        precision_triples.append(((0, dx), (0, 100), (dy, 0)))
    for bx, by, cx, cy in ((100, 1, 0, 99), (99, 100, 1, 99), (4, 0, 5, 0), (1, 0, 2, 0)):
        precision_triples.append(((0, 0), (bx, by), (cx, cy)))
    suite.add("18_precision", "angle_120_boundaries", pack_cases(precision_triples))

    suite.skip(
        "19_collision",
        "Each test case computes a triangle geometric median with no hashing or keyed lookups.",
    )

    trap_triples = [
        ((0, 0), (100, 0), (10, 80)),
        ((0, 0), (100, 0), (1, 20)),
        ((56, 0), (100, 0), (0, 97)),
        ((41, 0), (100, 0), (0, 71)),
        ((0, 0), (30, 0), (100, 0)),
        ((0, 0), (99, 0), (100, 0)),
        ((0, 0), (100, 0), (50, 1)),
        ((0, 0), (100, 0), (50, 28)),
        ((0, 0), (100, 0), (50, 29)),
        ((4, 0), (5, 0), (0, 7)),
    ]
    suite.add("20_heuristic_trap", "centroid_and_angle_traps", pack_cases(trap_triples))

    report = suite.write()
    print(f"generated {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    main()
