from __future__ import annotations

from decimal import Decimal, getcontext
from pathlib import Path
import math
import random
import sys

getcontext().prec = 60

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

NEAR_LIMIT_SQ = Decimal(400)
MAX_INPUT_BYTES = 250_000
MAX_OUTPUT_BYTES = 100_000


def parse_tokens(text: str) -> list[str]:
    return text.split()


def build_adjacency(coords: list[tuple[Decimal, Decimal]]) -> list[int]:
    count = len(coords)
    adj = [0] * count
    for first_idx in range(count):
        first_x, first_y = coords[first_idx]
        for second_idx in range(first_idx + 1, count):
            second_x, second_y = coords[second_idx]
            diff_x = first_x - second_x
            diff_y = first_y - second_y
            if diff_x * diff_x + diff_y * diff_y <= NEAR_LIMIT_SQ:
                adj[first_idx] |= 1 << second_idx
                adj[second_idx] |= 1 << first_idx
    return adj


def max_degree(adj: list[int]) -> int:
    return max((bin(mask).count("1") for mask in adj), default=0)


def component_chromatic_dp(adj: list[int]) -> int:
    count = len(adj)
    if count <= 1:
        return count
    if all(mask == 0 for mask in adj):
        return 1
    full_mask = (1 << count) - 1
    is_indep = [False] * (full_mask + 1)
    is_indep[0] = True
    indep_by_low: list[list[int]] = [[] for _ in range(count)]
    for mask in range(1, full_mask + 1):
        low_bit = mask & -mask
        vertex = low_bit.bit_length() - 1
        rest = mask ^ low_bit
        if is_indep[rest] and (adj[vertex] & rest) == 0:
            is_indep[mask] = True
            indep_by_low[vertex].append(mask)
    for first_set in indep_by_low[0]:
        if is_indep[full_mask ^ first_set]:
            return 2
    two_colorable_cache: dict[int, bool] = {}

    def can_partition(mask: int, colors_left: int) -> bool:
        if mask == 0:
            return True
        if colors_left == 1:
            return is_indep[mask]
        if colors_left == 2:
            cached = two_colorable_cache.get(mask)
            if cached is not None:
                return cached
            low_idx = (mask & -mask).bit_length() - 1
            for indep_set in indep_by_low[low_idx]:
                if (indep_set & mask) == indep_set and is_indep[mask ^ indep_set]:
                    two_colorable_cache[mask] = True
                    return True
            two_colorable_cache[mask] = False
            return False
        low_idx = (mask & -mask).bit_length() - 1
        for indep_set in indep_by_low[low_idx]:
            if (indep_set & mask) == indep_set:
                if can_partition(mask ^ indep_set, colors_left - 1):
                    return True
        return False

    for target_k in range(3, count):
        if can_partition(full_mask, target_k):
            return target_k
    return count


def chromatic_number_dp(adj: list[int]) -> int:
    count = len(adj)
    if count == 0:
        return 0
    if all(mask == 0 for mask in adj):
        return 1
    visited = 0
    best = 1
    for start in range(count):
        if (visited >> start) & 1:
            continue
        comp_mask = 1 << start
        stack = [start]
        visited |= comp_mask
        while stack:
            cur = stack.pop()
            next_bits = adj[cur] & ~visited
            while next_bits:
                low_bit = next_bits & -next_bits
                nxt = low_bit.bit_length() - 1
                next_bits ^= low_bit
                visited |= low_bit
                comp_mask |= low_bit
                stack.append(nxt)
        verts: list[int] = []
        rem = comp_mask
        while rem:
            low_bit = rem & -rem
            verts.append(low_bit.bit_length() - 1)
            rem ^= low_bit
        if len(verts) <= best:
            continue
        remap = {v: idx for idx, v in enumerate(verts)}
        sub_adj = [0] * len(verts)
        for idx, orig_v in enumerate(verts):
            bits = adj[orig_v]
            sub_mask = 0
            while bits:
                low_bit = bits & -bits
                other_v = low_bit.bit_length() - 1
                bits ^= low_bit
                sub_mask |= 1 << remap[other_v]
            sub_adj[idx] = sub_mask
        comp_chi = component_chromatic_dp(sub_adj)
        if comp_chi > best:
            best = comp_chi
    return best


def oracle(text: str) -> str:
    tokens = parse_tokens(text)
    pos = 0
    case_idx = 0
    out_lines: list[str] = []
    while pos < len(tokens):
        tower_count = int(tokens[pos])
        pos += 1
        if tower_count == 0:
            break
        coords: list[tuple[Decimal, Decimal]] = []
        for _ in range(tower_count):
            coord_x = Decimal(tokens[pos])
            coord_y = Decimal(tokens[pos + 1])
            pos += 2
            coords.append((coord_x, coord_y))
        case_idx += 1
        freq_count = chromatic_number_dp(build_adjacency(coords))
        out_lines.append(
            f"The towers in case {case_idx} can be covered in {freq_count} frequencies."
        )
    return "\n".join(out_lines) + ("\n" if out_lines else "")


def format_case(coords: list[tuple[str | int | float, str | int | float]]) -> str:
    flat: list[str] = []
    for coord_x, coord_y in coords:
        flat.append(str(coord_x))
        flat.append(str(coord_y))
    return f"{len(coords)}\n" + " ".join(flat) + "\n"


def pack_cases(blocks: list[str]) -> str:
    return "".join(blocks) + "0\n"


def is_legal_coords(coords: list[tuple[str | int | float, str | int | float]]) -> bool:
    if not (1 <= len(coords) <= 12):
        return False
    dec_coords = [(Decimal(str(coord_x)), Decimal(str(coord_y))) for coord_x, coord_y in coords]
    return max_degree(build_adjacency(dec_coords)) <= 4


def regular_polygon(sides: int, radius: float, ox: float = 0.0, oy: float = 0.0, rot: float = 0.0) -> list[tuple[str, str]]:
    pts: list[tuple[str, str]] = []
    for idx in range(sides):
        angle = rot + 2.0 * math.pi * idx / sides
        pts.append((f"{ox + radius * math.cos(angle):.4f}", f"{oy + radius * math.sin(angle):.4f}"))
    return pts


def triangle_points(ox: float = 0.0, oy: float = 0.0) -> list[tuple[str, str]]:
    return [
        (f"{ox:.2f}", f"{oy:.2f}"),
        (f"{ox + 15:.2f}", f"{oy:.2f}"),
        (f"{ox + 7.5:.2f}", f"{oy + 12:.2f}"),
    ]


def square_k4(ox: float = 0.0, oy: float = 0.0, side: float = 14.0) -> list[tuple[str, str]]:
    return [
        (f"{ox:.4f}", f"{oy:.4f}"),
        (f"{ox + side:.4f}", f"{oy:.4f}"),
        (f"{ox + side:.4f}", f"{oy + side:.4f}"),
        (f"{ox:.4f}", f"{oy + side:.4f}"),
    ]


def pentagon_k5(ox: float = 0.0, oy: float = 0.0, radius: float = 10.0) -> list[tuple[str, str]]:
    return regular_polygon(5, radius, ox, oy)


def cycle_points(sides: int, edge_len: float = 19.0, ox: float = 0.0, oy: float = 0.0) -> list[tuple[str, str]]:
    radius = edge_len / (2.0 * math.sin(math.pi / sides))
    return regular_polygon(sides, radius, ox, oy)


def path_points(count: int, step: float = 19.5, ox: float = 0.0, oy: float = 0.0) -> list[tuple[str, str]]:
    return [(f"{ox + idx * step:.2f}", f"{oy:.2f}") for idx in range(count)]


def isolated_points(count: int, step: float = 30.0, ox: float = 0.0, oy: float = 0.0) -> list[tuple[str, str]]:
    return [(f"{ox + idx * step:.2f}", f"{oy:.2f}") for idx in range(count)]


def random_legal_coords(rng: random.Random, min_n: int = 1, max_n: int = 12,
                        spread: float = 65.0, decimals: int = 2) -> list[tuple[str, str]]:
    target_n = rng.randint(min_n, max_n)
    mode = rng.randint(0, 4)
    if mode == 0:
        scale = rng.choice([25.0, 45.0, 75.0, 120.0])
    elif mode == 1:
        scale = 38.0
    else:
        scale = spread
    for _ in range(40):
        pts: list[tuple[str, str]] = []
        dec_pts: list[tuple[Decimal, Decimal]] = []
        adj: list[int] = []
        attempts = 0
        while len(pts) < target_n and attempts < 80:
            attempts += 1
            if mode == 2 and pts:
                anchor_idx = rng.randrange(len(pts))
                ax = float(dec_pts[anchor_idx][0])
                ay = float(dec_pts[anchor_idx][1])
                ang = rng.uniform(0.0, 2.0 * math.pi)
                dist = rng.uniform(5.0, 22.0)
                raw_x = ax + dist * math.cos(ang)
                raw_y = ay + dist * math.sin(ang)
            elif mode == 3:
                raw_x = rng.randint(-60, 60)
                raw_y = rng.randint(-60, 60)
            else:
                raw_x = rng.uniform(-scale, scale)
                raw_y = rng.uniform(-scale, scale)
            if mode == 3:
                sx = str(int(raw_x))
                sy = str(int(raw_y))
            else:
                d_count = rng.choice([0, 1, 2, decimals])
                if d_count == 0:
                    sx = str(int(round(raw_x)))
                    sy = str(int(round(raw_y)))
                else:
                    sx = f"{raw_x:.{d_count}f}"
                    sy = f"{raw_y:.{d_count}f}"
            dx_dec = Decimal(sx)
            dy_dec = Decimal(sy)
            new_mask = 0
            ok = True
            new_deg = 0
            for idx, (px, py) in enumerate(dec_pts):
                diff_x = dx_dec - px
                diff_y = dy_dec - py
                if diff_x * diff_x + diff_y * diff_y <= NEAR_LIMIT_SQ:
                    if bin(adj[idx]).count("1") >= 4:
                        ok = False
                        break
                    new_mask |= 1 << idx
                    new_deg += 1
                    if new_deg > 4:
                        ok = False
                        break
            if not ok:
                continue
            new_idx = len(pts)
            for idx in range(new_idx):
                if (new_mask >> idx) & 1:
                    adj[idx] |= 1 << new_idx
            adj.append(new_mask)
            pts.append((sx, sy))
            dec_pts.append((dx_dec, dy_dec))
        if len(pts) == target_n:
            return pts
    return isolated_points(target_n, step=25.0)


def check_oracle_constants() -> None:
    sample_text = (
        "5\n"
        "0 0 5 7.5 1 -3 10.75 -20.1 12.01 -22\n"
        "6\n"
        "0 1 19 0 38 1 38 21 19 22 0 21\n"
        "0\n"
    )
    sample_expected = (
        "The towers in case 1 can be covered in 3 frequencies.\n"
        "The towers in case 2 can be covered in 2 frequencies.\n"
    )
    assert oracle(sample_text) == sample_expected
    assert oracle(pack_cases([format_case(pentagon_k5())])) == (
        "The towers in case 1 can be covered in 5 frequencies.\n"
    )
    assert oracle(pack_cases([format_case(square_k4())])) == (
        "The towers in case 1 can be covered in 4 frequencies.\n"
    )
    assert oracle(pack_cases([format_case(cycle_points(5))])) == (
        "The towers in case 1 can be covered in 3 frequencies.\n"
    )
    assert oracle(pack_cases([format_case([(0, 0), (12, 16), (24, 32)])])) == (
        "The towers in case 1 can be covered in 2 frequencies.\n"
    )


def make_dense_line(seed_offset: int, target_bytes: int, tower_count: int) -> str:
    rng = random.Random(seed_offset)
    blocks: list[str] = []
    size = 2
    while size < target_bytes:
        if tower_count == 12:
            shape = rng.randint(0, 3)
            if shape == 0:
                pts = pentagon_k5(rng.uniform(-500, 500), rng.uniform(-500, 500))
                pts += square_k4(rng.uniform(700, 1200), rng.uniform(700, 1200))
                pts += triangle_points(rng.uniform(-1200, -700), rng.uniform(700, 1200))
            elif shape == 1:
                pts = cycle_points(11, 19.2, rng.uniform(-1000, 1000), rng.uniform(-1000, 1000))
                pts += [(f"{rng.uniform(2000, 3000):.6f}", f"{rng.uniform(2000, 3000):.6f}")]
            else:
                pts = random_legal_coords(rng, min_n=12, max_n=12, spread=55.0, decimals=4)
        else:
            pts = random_legal_coords(rng, min_n=tower_count, max_n=tower_count, spread=40.0, decimals=1)
        block = format_case(pts)
        blocks.append(block)
        size += len(block.encode("utf-8"))
    return pack_cases(blocks)


def make_max_output_case(target_bytes: int) -> str:
    blocks: list[str] = []
    est_out = 0
    case_idx = 0
    while est_out < target_bytes:
        case_idx += 1
        choice = case_idx % 5
        if choice == 0:
            pts = [(0, 0)]
        elif choice == 1:
            pts = [(0, 0), (10, 0)]
        elif choice == 2:
            pts = [(0, 0), (20, 0)]
        elif choice == 3:
            pts = [(0, 0), (15, 0), (7.5, 12)]
        else:
            pts = [(0, 0), (100, 0)]
        blocks.append(format_case(pts))
        est_out += len(f"The towers in case {case_idx} can be covered in 3 frequencies.\n")
    return pack_cases(blocks)


def make_hard_long_run(case_count: int) -> str:
    blocks: list[str] = []
    for idx in range(case_count):
        kind = idx % 6
        if kind == 0:
            pts = pentagon_k5(0, 0) + pentagon_k5(100, 0) + [(200, 0), (210, 0)]
        elif kind == 1:
            pts = square_k4(0, 0) + square_k4(100, 0) + square_k4(200, 0)
        elif kind == 2:
            pts = cycle_points(11, 19.5, 0, 0) + [(100, 0)]
        elif kind == 3:
            pts = pentagon_k5(0, 0) + cycle_points(7, 19.0, 100, 0)
        elif kind == 4:
            pts = cycle_points(5, 19.0, 0, 0) + cycle_points(7, 19.0, 100, 0)
        else:
            pts = square_k4(0, 0, 14.0) + cycle_points(5, 19.0, 100, 0) + [(200, 0), (210, 0), (205, 10)]
        assert is_legal_coords(pts)
        blocks.append(format_case(pts))
    return pack_cases(blocks)


def make_extreme_combined(target_in: int, target_out: int) -> str:
    rng = random.Random(20261222)
    blocks: list[str] = []
    in_size = 2
    out_size = 0
    case_idx = 0
    while in_size < target_in or out_size < target_out:
        case_idx += 1
        ox = -100000000.0 + (case_idx % 200) * 1000.25
        oy = 100000000.0 - (case_idx % 173) * 1000.75
        if case_idx % 3 == 0:
            pts = pentagon_k5(ox, oy, 9.95) + square_k4(ox + 100, oy, 14.1) + triangle_points(ox + 200, oy)
        elif case_idx % 3 == 1:
            pts = cycle_points(11, 19.8, ox, oy) + [(f"{ox + 50:.4f}", f"{oy + 50:.4f}")]
        else:
            pts = square_k4(ox, oy, 14.1421) + square_k4(ox + 60, oy, 14.1421) + square_k4(ox + 120, oy, 14.1421)
        block = format_case(pts)
        blocks.append(block)
        in_size += len(block.encode("utf-8"))
        out_size += len(f"The towers in case {case_idx} can be covered in 5 frequencies.\n")
        if in_size >= target_in * 1.15 and out_size >= target_out:
            break
    return pack_cases(blocks)


def make_exhaustive_small() -> list[tuple[str, str]]:
    cases: list[tuple[str, str]] = []
    two_cases = [
        [(0, 0), (0, 0)],
        [(0, 0), (1, 0)],
        [(0, 0), (20, 0)],
        [(0, 0), (20.01, 0)],
        [(0, 0), (12, 16)],
        [(0, 0), (12, 16.01)],
    ]
    cases.append(("n2_all", pack_cases([format_case(pts) for pts in two_cases])))
    three_cases = [
        [(0, 0), (50, 0), (100, 0)],
        [(0, 0), (15, 0), (100, 0)],
        [(0, 0), (15, 0), (30, 0)],
        [(0, 0), (10, 0), (5, 8)],
        [(0, 0), (20, 0), (40, 0)],
        [(0, 0), (20, 0), (10, 17.32)],
        [(0, 0), (20, 0), (10, 17.33)],
    ]
    cases.append(("n3_all", pack_cases([format_case(pts) for pts in three_cases])))
    four_cases = [
        isolated_points(4),
        [(0, 0), (15, 0), (50, 0), (100, 0)],
        [(0, 0), (15, 0), (50, 0), (65, 0)],
        path_points(4, 15.0),
        [(0, 0), (15, 0), (-15, 0), (0, 15)],
        [(0, 0), (15, 0), (7.5, 12), (100, 0)],
        [(0, 0), (15, 0), (7.5, 12), (30, 0)],
        [(0, 0), (19, 0), (19, 19), (0, 19)],
        [(0, 0), (14, 0), (14, 14), (0, 14)],
        [(0, 0), (19, 0), (10, 10), (10, -10)],
    ]
    for pts in four_cases:
        assert is_legal_coords(pts)
    cases.append(("n4_all_graphs", pack_cases([format_case(pts) for pts in four_cases])))
    return cases


def build_suite() -> Suite:
    check_oracle_constants()
    suite = Suite(
        "OU7",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample(
        "5\n"
        "0 0 5 7.5 1 -3 10.75 -20.1 12.01 -22\n"
        "6\n"
        "0 1 19 0 38 1 38 21 19 22 0 21\n"
        "0\n"
    )

    suite.add("02_tiny", "single_tower", pack_cases([format_case([(0, 0)])]))
    suite.add("02_tiny", "pair_same_point", pack_cases([format_case([(3.5, -4.25), (3.5, -4.25)])]))
    suite.add("02_tiny", "pair_exact_20", pack_cases([format_case([(0, 0), (20, 0)])]))
    suite.add("02_tiny", "pair_just_over_20", pack_cases([format_case([(0, 0), (20.001, 0)])]))
    suite.add("02_tiny", "pair_pythagorean_20", pack_cases([format_case([(0, 0), (12, 16)])]))

    suite.add("03_boundary", "n12_isolated", pack_cases([format_case(isolated_points(12, 20.01))]))
    suite.add("03_boundary", "n12_exact_chain", pack_cases([format_case(path_points(12, 20.0))]))
    suite.add("03_boundary", "exact_triangle_border", pack_cases([format_case([(0, 0), (20, 0), (10, 17.3205)])]))
    suite.add("03_boundary", "five_coincident_k5", pack_cases([format_case([(7, -7)] * 5)]))
    suite.add("03_boundary", "pythagorean_4_quadrants", pack_cases([
        format_case([(0, 0), (12, 16), (-12, 16), (-12, -16), (12, -16)])
    ]))

    c12_pts = cycle_points(12, 19.0)
    c11_pts = cycle_points(11, 19.0)
    c5_pts = cycle_points(5, 19.0)
    c3_pts = triangle_points()
    claw_pts = [(0, 0), (15, 0), (-15, 0), (0, 15), (0, -15)]
    disconn_mix = pentagon_k5(0, 0) + square_k4(80, 0) + triangle_points(160, 0)
    assert all(is_legal_coords(g) for g in [c12_pts, c11_pts, c5_pts, c3_pts, claw_pts, disconn_mix])
    suite.add("04_structured", "even_cycle_12", pack_cases([format_case(c12_pts)]))
    suite.add("04_structured", "odd_cycle_11", pack_cases([format_case(c11_pts)]))
    suite.add("04_structured", "odd_cycle_5", pack_cases([format_case(c5_pts)]))
    suite.add("04_structured", "star_k14", pack_cases([format_case(claw_pts)]))
    suite.add("04_structured", "mixed_components", pack_cases([format_case(disconn_mix)]))
    suite.add("04_structured", "grid_3x4", pack_cases([
        format_case([(row * 19.5, col * 19.5) for row in range(3) for col in range(4)])
    ]))

    k5_plus_k5 = pentagon_k5(0, 0, 9.99) + pentagon_k5(50, 0, 10.4) + [(100, 0), (112, 16)]
    k4_diag_edge = square_k4(0, 0, 14.1421)
    k4_diag_break = square_k4(0, 0, 14.1422)
    c5_plus_c7 = cycle_points(5, 19.5, 0, 0) + cycle_points(7, 19.5, 100, 0)
    prism_pts = [
        (0, 0), (14, 0), (7, 12),
        (30, 0), (44, 0), (37, 12),
    ]
    deg4_cluster = (
        pentagon_k5(0, 0, 10.0)
        + [(50, 0), (69, 0), (88, 0), (69, 19), (69, -19), (120, 0), (130, 0)]
    )
    assert all(is_legal_coords(g) for g in [k5_plus_k5, k4_diag_edge, k4_diag_break, c5_plus_c7, prism_pts, deg4_cluster])
    suite.add("05_adversarial", "double_k5", pack_cases([format_case(k5_plus_k5)]))
    suite.add("05_adversarial", "k4_diag_tight", pack_cases([format_case(k4_diag_edge)]))
    suite.add("05_adversarial", "k4_diag_broken", pack_cases([format_case(k4_diag_break)]))
    suite.add("05_adversarial", "odd_cycles_5_7", pack_cases([format_case(c5_plus_c7)]))
    suite.add("05_adversarial", "deg4_cluster_12", pack_cases([format_case(deg4_cluster)]))

    def make_random_block(rng: random.Random, per_seed: int) -> str:
        blocks: list[str] = []
        for _ in range(per_seed):
            pts = random_legal_coords(rng, min_n=1, max_n=12, spread=55.0, decimals=2)
            blocks.append(format_case(pts))
        return pack_cases(blocks)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(make_exhaustive_small)

    suite.add("08_max_input", "dense_n12", make_dense_line(20260801, MAX_INPUT_BYTES + 2000, 12))
    suite.add("09_max_output", "many_small_cases", make_max_output_case(MAX_OUTPUT_BYTES + 2000))

    suite.add(
        "10_format",
        "multiline_and_blanks",
        "\n  3  \n\n  0   0\n  12\t16   \n  6   8\n\n"
        "   5\n  0  0  9  0   4.5  7  50  0  65  0   \n\n"
        "  0  \n",
    )

    state_block = (
        format_case(pentagon_k5())
        + format_case(isolated_points(6))
        + format_case(square_k4())
        + format_case(cycle_points(6))
        + format_case(triangle_points())
        + format_case([(0, 0)])
        + format_case(cycle_points(5))
    )
    suite.add("11_state", "repeated_mixed_blocks", state_block * 12 + "0\n")

    suite.add(
        "12_numeric",
        "huge_coords_and_neg_zero",
        pack_cases([
            format_case([("1000000000.1", "-1000000000.2"), ("1000000020.1", "-1000000000.2")]),
            format_case([("1000000000.1", "0.0"), ("1000000020.100001", "0.0")]),
            format_case([("-100000000000.5", "100000000000.5"), ("-100000000012.5", "100000000016.5")]),
            format_case([("-0.0", "+0.0"), ("0.000000", "-20.000000")]),
            format_case([("0.1", "0.3"), ("20.1", "0.3"), ("10.1", "17.6")]),
            format_case([("10000000000000000", "0"), ("10000000000000020", "0")]),
            format_case([("10000000000000000", "0"), ("10000000000000021", "0")]),
        ]),
    )

    suite.add("13_long_run", "hard_n12_mix", make_hard_long_run(600))
    suite.add("14_extreme", "combined_max", make_extreme_combined(MAX_INPUT_BYTES, MAX_OUTPUT_BYTES))

    suite.add(
        "15_envelope",
        "crlf_tabs_no_trailing_nl",
        "03\r\n+00.00\t0\t12.\t16\t24\t32.000\r\n"
        "04\r\n-.5\t-.5\t13.5\t-.5\t13.5\t13.5\t-.5\t13.5\r\n"
        "   \r\n0",
        raw=True,
        expected=(
            "The towers in case 1 can be covered in 2 frequencies.\n"
            "The towers in case 2 can be covered in 4 frequencies.\n"
        ),
    )

    suite.add(
        "16_recursion",
        "max_depth_12",
        pack_cases([
            format_case(path_points(12, 19.99)),
            format_case(cycle_points(12, 19.5)),
            format_case(cycle_points(11, 19.5) + [(100, 0)]),
            format_case(square_k4(0, 0, 14.0) + square_k4(60, 0, 14.0) + square_k4(120, 0, 14.0)),
            format_case(pentagon_k5(0, 0, 10.0) + pentagon_k5(60, 0, 10.0) + [(120, 0), (130, 0)]),
        ]),
    )

    suite.add(
        "17_memory",
        "buffer_refill_crossing",
        make_dense_line(20261717, 300_000, 12),
    )

    suite.add(
        "18_precision",
        "exact_and_near_20",
        pack_cases([
            format_case([("0.1", "0"), ("20.1", "0")]),
            format_case([("0.1", "0"), ("20.10000001", "0")]),
            format_case([("0.1", "0"), ("20.09999999", "0")]),
            format_case([("0", "0"), ("12.00000001", "16")]),
            format_case([("0", "0"), ("11.99999999", "16")]),
            format_case([("0", "0"), ("20.0000000000000", "0")]),
            format_case([("0", "0"), ("1.2e1", "1.6e1")]),
            format_case([("0", "0"), ("2e1", "0")]),
            format_case([("0", "0"), ("2.000000001e1", "0")]),
            format_case([("0.12345678", "0.87654321"), ("12.12345678", "16.87654321")]),
            format_case([("0.12345678", "0.87654321"), ("12.12345679", "16.87654321")]),
            format_case([("0", "0"), ("14.14213562", "0"), ("14.14213562", "14.14213562"), ("0", "14.14213562")]),
            format_case([("0", "0"), ("14.14213563", "0"), ("14.14213563", "14.14213563"), ("0", "14.14213563")]),
        ]),
    )

    suite.skip(
        "19_collision",
        "No hash container or key lookup exists because tower count is at most 12 with fixed arrays.",
    )

    greedy_trap_p4 = [(0, 0), (50, 0), (19, 0), (38, 0)]
    greedy_trap_c6 = [(0, 1), (38, 1), (19, 22), (19, 0), (38, 21), (0, 21)]
    greedy_trap_p6 = [(0, 0), (95, 0), (38, 0), (57, 0), (19, 0), (76, 0)]
    brooks_k5 = pentagon_k5(0, 0, 10.0)
    assert all(is_legal_coords(g) for g in [greedy_trap_p4, greedy_trap_c6, greedy_trap_p6, brooks_k5])
    suite.add(
        "20_heuristic_trap",
        "greedy_order_and_brooks_k5",
        pack_cases([
            format_case(greedy_trap_p4),
            format_case(greedy_trap_c6),
            format_case(greedy_trap_p6),
            format_case(brooks_k5),
        ]),
    )

    return suite


def main() -> None:
    suite = build_suite()
    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, "
        f"level {report['suite_level']}, "
        f"seeds {report['random_seed_count']}, "
        f"max_in {report['max_input_bytes']}B, "
        f"max_out {report['max_output_bytes']}B"
    )


if __name__ == "__main__":
    main()
