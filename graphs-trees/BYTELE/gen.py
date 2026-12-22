#!/usr/bin/env python3
import argparse
import itertools
import json
import random
import re
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_INPUT_BYTES = 6_404_005
MAX_OUTPUT_BYTES = 712_893

SAMPLE_INPUT = """4
2 1 2
4 5
1 2
2 3
3 4
1 4
2 4
1 2
4 5
1 2
2 3
3 4
1 4
2 4
2 1 2
5 8
1 2
1 3
1 4
1 5
2 4
2 5
3 4
3 5
1 1
2 1
1 2
"""

SAMPLE_OUTPUT = """city 1 Y
0 0
0 1
1 1
1 0
city 2 Y
2 0
1 1
0 2
0 0
city 3 Y
0 1
0 2
1 1
1 2
0 0
city 4 Y
0 0
0 1
"""


def parse_input_cases(text):
    tokens = text.split()
    pos = 0
    total = int(tokens[pos])
    pos += 1
    cases = []
    for _ in range(total):
        k = int(tokens[pos])
        pos += 1
        lengths = [int(tokens[pos + idx]) for idx in range(k)]
        pos += k
        node_count = int(tokens[pos])
        edge_count = int(tokens[pos + 1])
        pos += 2
        edges = []
        for _ in range(edge_count):
            edges.append((int(tokens[pos]), int(tokens[pos + 1])))
            pos += 2
        cases.append((lengths, node_count, edges))
    return cases


def verify_certificate(input_text, output_text, require_trailing_newline=True):
    if require_trailing_newline and (not output_text or not output_text.endswith("\n")):
        raise ValueError("output missing trailing newline")
    cases = parse_input_cases(input_text)
    raw_lines = output_text.splitlines()
    line_idx = 0
    total_score = 0.0
    exact_score = Fraction(0, 1)
    solved_count = 0
    case_results = []
    coord_pat = re.compile(r"^[0-9]+ [0-9]+$")
    for case_num, (lengths, node_count, edges) in enumerate(cases, start=1):
        if line_idx >= len(raw_lines):
            raise ValueError(f"case {case_num}: missing header line")
        header = raw_lines[line_idx]
        line_idx += 1
        if header == f"city {case_num} N":
            case_results.append((False, 0, 0.0))
            continue
        if header != f"city {case_num} Y":
            raise ValueError(f"case {case_num}: bad header {header!r}")
        if line_idx + node_count > len(raw_lines):
            raise ValueError(f"case {case_num}: truncated coordinate lines")
        coords = []
        seen = set()
        for idx in range(node_count):
            line = raw_lines[line_idx]
            line_idx += 1
            if not coord_pat.match(line):
                raise ValueError(f"case {case_num}: bad coordinate line {line!r}")
            px_str, py_str = line.split(" ")
            px = int(px_str)
            py = int(py_str)
            if px < 0 or px > 100 or py < 0 or py > 100:
                raise ValueError(f"case {case_num}: node {idx + 1} out of bounds ({px}, {py})")
            if (px, py) in seen:
                raise ValueError(f"case {case_num}: duplicate coordinate ({px}, {py})")
            seen.add((px, py))
            coords.append((px, py))
        allowed = set(lengths)
        dist_sum = 0
        for edge_a, edge_b in edges:
            if edge_a < 1 or edge_a > node_count or edge_b < 1 or edge_b > node_count:
                raise ValueError(f"case {case_num}: invalid edge ({edge_a}, {edge_b})")
            ax, ay = coords[edge_a - 1]
            bx, by = coords[edge_b - 1]
            dist = abs(ax - bx) + abs(ay - by)
            if dist not in allowed:
                raise ValueError(f"case {case_num}: edge ({edge_a}, {edge_b}) dist {dist} not in allowed")
            dist_sum += dist
        edge_count = len(edges)
        if edge_count > 0:
            if dist_sum <= 0:
                raise ValueError(f"case {case_num}: non-positive distance sum")
            frac = Fraction(edge_count, dist_sum) * Fraction(sum(lengths), len(lengths))
            exact_score += frac
            case_score = float(frac)
            total_score += case_score
        else:
            case_score = 0.0
        solved_count += 1
        case_results.append((True, dist_sum, case_score))
    if line_idx != len(raw_lines):
        raise ValueError(f"extra trailing output lines: {len(raw_lines) - line_idx}")
    return {
        "total_cases": len(cases),
        "solved_count": solved_count,
        "score": total_score,
        "exact_score": exact_score,
        "case_results": case_results,
    }


def format_case(lengths, node_count, edges):
    lines = [f"{len(lengths)} " + " ".join(str(val) for val in lengths), f"{node_count} {len(edges)}"]
    for edge_a, edge_b in edges:
        lines.append(f"{edge_a} {edge_b}")
    return "\n".join(lines)


def format_suite_input(case_specs):
    return str(len(case_specs)) + "\n" + "\n".join(format_case(l, n, e) for l, n, e in case_specs) + "\n"


def format_suite_output(coords_list):
    parts = []
    for case_num, coords in enumerate(coords_list, start=1):
        if coords is None:
            parts.append(f"city {case_num} N")
        else:
            parts.append(f"city {case_num} Y")
            for px, py in coords:
                parts.append(f"{px} {py}")
    return "\n".join(parts) + "\n"


def make_planted_case(rng, node_count, edge_count, extra_lengths=0, box_lo=0, box_hi=100, fixed_lengths=None, simple=True, force_max_out=False):
    coords = []
    used = set()
    if force_max_out and node_count == 100:
        coords.append((100, 100))
        used.add((100, 100))
        for val in range(99, 49, -1):
            coords.append((100, val))
            used.add((100, val))
        for val in range(99, 50, -1):
            coords.append((val, 100))
            used.add((val, 100))
    else:
        while len(coords) < node_count:
            px = rng.randint(box_lo, box_hi)
            py = rng.randint(box_lo, box_hi)
            if (px, py) not in used:
                used.add((px, py))
                coords.append((px, py))
    allowed_set = set(fixed_lengths) if fixed_lengths is not None else None
    edges = []
    edge_set = set()
    if simple and node_count >= 2:
        order = list(range(node_count))
        rng.shuffle(order)
        if edge_count >= node_count - 1 and allowed_set is None:
            for idx in range(1, node_count):
                parent_candidates = [order[p] for p in range(idx) if abs(coords[order[idx]][0] - coords[order[p]][0]) + abs(coords[order[idx]][1] - coords[order[p]][1]) <= 100]
                if not parent_candidates:
                    continue
                parent = rng.choice(parent_candidates)
                u, v = order[idx] + 1, parent + 1
                if u > v:
                    u, v = v, u
                if (u, v) not in edge_set:
                    edge_set.add((u, v))
                    edges.append((u, v))
    attempts = 0
    max_attempts = max(4000, edge_count * 20)
    while len(edges) < edge_count and attempts < max_attempts:
        attempts += 1
        u_idx = rng.randrange(node_count)
        v_idx = rng.randrange(node_count)
        if u_idx == v_idx:
            continue
        dist = abs(coords[u_idx][0] - coords[v_idx][0]) + abs(coords[u_idx][1] - coords[v_idx][1])
        if dist < 1 or dist > 100:
            continue
        if allowed_set is not None and dist not in allowed_set:
            continue
        u, v = u_idx + 1, v_idx + 1
        if u > v:
            u, v = v, u
        if simple and (u, v) in edge_set:
            continue
        edge_set.add((u, v))
        edges.append((u, v))
    if not edges:
        for i in range(node_count):
            for j in range(i + 1, node_count):
                dist = abs(coords[i][0] - coords[j][0]) + abs(coords[i][1] - coords[j][1])
                if 1 <= dist <= 100 and (allowed_set is None or dist in allowed_set):
                    edges.append((i + 1, j + 1))
                    break
            if edges:
                break
    if allowed_set is None:
        used_dists = {abs(coords[u - 1][0] - coords[v - 1][0]) + abs(coords[u - 1][1] - coords[v - 1][1]) for u, v in edges}
        lengths = sorted(used_dists)
        if extra_lengths > 0:
            pool = [val for val in range(1, 101) if val not in used_dists]
            rng.shuffle(pool)
            add_count = min(extra_lengths, 100 - len(lengths), len(pool))
            lengths.extend(pool[:add_count])
            lengths.sort()
    else:
        lengths = list(fixed_lengths)
    return (lengths, node_count, edges), coords


def make_grid_case(rows, cols, extra_lengths=None, step=1):
    coords = []
    idx_map = {}
    for row in range(rows):
        for col in range(cols):
            idx_map[(row, col)] = len(coords) + 1
            coords.append((row * step, col * step))
    edges = []
    for row in range(rows):
        for col in range(cols):
            if row + 1 < rows:
                edges.append((idx_map[(row, col)], idx_map[(row + 1, col)]))
            if col + 1 < cols:
                edges.append((idx_map[(row, col)], idx_map[(row, col + 1)]))
    lengths = [step]
    if extra_lengths:
        lengths = sorted(set(lengths + list(extra_lengths)))
    return (lengths, len(coords), edges), coords


def make_max_input_case(seed, force_max_out=False):
    rng = random.Random(seed)
    all_lengths = list(range(1, 101))
    case_specs = []
    coords_list = []
    if force_max_out:
        coords_base = [(100, 100)]
        for val in range(99, 49, -1):
            coords_base.append((100, val))
        for val in range(99, 50, -1):
            coords_base.append((val, 100))
    else:
        coords_base = [(10 + (idx // 10) * 5, 10 + (idx % 10) * 5) for idx in range(100)]
    valid_pairs = []
    for i in range(100):
        for j in range(i + 1, 100):
            dist = abs(coords_base[i][0] - coords_base[j][0]) + abs(coords_base[i][1] - coords_base[j][1])
            if 1 <= dist <= 100:
                valid_pairs.append((i + 1, j + 1))
    valid_pairs.sort(key=lambda pair: -(len(str(pair[0])) + len(str(pair[1]))))
    if force_max_out:
        top_edges = valid_pairs[:1100]
        chosen_edges = rng.sample(top_edges, 1000)
    else:
        chosen_edges = valid_pairs[:1000]
    for idx in range(1000):
        case_specs.append((all_lengths, 100, chosen_edges))
        if idx % 20 == 0 and idx > 0 and not force_max_out:
            shifted = [(px, py) for px, py in coords_base]
            coords_list.append(shifted)
        else:
            coords_list.append(coords_base)
    return format_suite_input(case_specs), format_suite_output(coords_list)


def make_long_run_case(seed):
    rng = random.Random(seed)
    case_specs = []
    coords_list = []
    for idx in range(1000):
        mode = idx % 5
        if mode == 0:
            spec, coords = make_grid_case(10, 10, extra_lengths=[2, 3, 4], step=1)
        elif mode == 1:
            spec, coords = make_planted_case(rng, 100, 1000, extra_lengths=100, box_lo=20, box_hi=65, simple=True)
        elif mode == 2:
            spec, coords = make_planted_case(rng, 100, 600, fixed_lengths=[1, 2, 3, 4, 5, 6, 7, 8, 9, 10], box_lo=40, box_hi=52, simple=True)
        elif mode == 3:
            spec, coords = make_planted_case(rng, 80, 300, fixed_lengths=[2, 4, 6, 8, 10, 12], box_lo=30, box_hi=45, simple=True)
        else:
            spec, coords = make_planted_case(rng, 100, 800, extra_lengths=20, box_lo=30, box_hi=70, simple=True)
        case_specs.append(spec)
        coords_list.append(coords)
    return format_suite_input(case_specs), format_suite_output(coords_list)


def make_extreme_case(seed):
    coords_base = [(100, 100)]
    for val in range(99, 49, -1):
        coords_base.append((100, val))
    for val in range(99, 50, -1):
        coords_base.append((val, 100))
    all_lengths = list(range(1, 101))
    valid_pairs = []
    for i in range(100):
        for j in range(i + 1, 100):
            dist = abs(coords_base[i][0] - coords_base[j][0]) + abs(coords_base[i][1] - coords_base[j][1])
            if 1 <= dist <= 100:
                valid_pairs.append((i + 1, j + 1))
    rng = random.Random(seed)
    valid_pairs.sort(key=lambda pair: -(len(str(pair[0])) + len(str(pair[1]))))
    top_edges = valid_pairs[:1200]
    case_specs = []
    coords_list = []
    for idx in range(1000):
        edges = top_edges[:1000] if idx % 2 == 0 else rng.sample(top_edges, 1000)
        case_specs.append((all_lengths, 100, edges))
        coords_list.append(coords_base)
    return format_suite_input(case_specs), format_suite_output(coords_list)


def oracle_noop(text):
    raise RuntimeError("expected certificate must be passed explicitly for challenge mode")


def build_tiny_cases():
    items = []
    c1 = ([1], 2, [(1, 2)])
    c2 = ([100], 2, [(1, 2)])
    c3 = ([1, 2], 3, [(1, 2), (2, 3), (1, 3)])
    c4 = ([2], 3, [(1, 2), (2, 3), (1, 3)])
    c5 = ([1, 2], 4, [(1, 2), (2, 3), (3, 4), (4, 1), (1, 3), (2, 4)])
    items.append(("all_tiny_bundle", format_suite_input([c1, c2, c3, c4, c5]), format_suite_output([
        [(0, 0), (0, 1)],
        [(0, 0), (0, 100)],
        [(0, 0), (0, 1), (1, 1)],
        [(0, 0), (1, 1), (2, 0)],
        [(0, 0), (0, 1), (1, 1), (1, 0)],
    ])))
    c6 = ([3], 2, [(1, 2)])
    items.append(("edge_3", format_suite_input([c6]), format_suite_output([[(0, 0), (1, 2)]])))
    c7 = ([1, 2, 3], 3, [(1, 2), (2, 3), (1, 3)])
    items.append(("tri_123", format_suite_input([c7]), format_suite_output([[(0, 0), (0, 1), (1, 1)]])))
    c8 = ([4], 2, [(1, 2)])
    items.append(("edge_4", format_suite_input([c8]), format_suite_output([[(0, 0), (2, 2)]])))
    c9 = ([1, 5], 3, [(1, 2), (2, 3)])
    items.append(("path3_15", format_suite_input([c9]), format_suite_output([[(0, 0), (0, 1), (1, 1)]])))
    c10 = ([50], 2, [(1, 2)])
    items.append(("edge_50", format_suite_input([c10]), format_suite_output([[(0, 0), (25, 25)]])))
    return items


def build_boundary_cases():
    items = []
    rng = random.Random(3001)
    c_multi = ([1, 5, 100], 2, [(1, 2)] * 1000)
    items.append(("multi_edge_1000", format_suite_input([c_multi]), format_suite_output([[(0, 0), (0, 1)]])))
    c_k100 = (list(range(1, 101)), 100, [(i, i + 1) for i in range(1, 100)])
    coords_line = [(0, i) for i in range(100)]
    items.append(("k100_path100", format_suite_input([c_k100]), format_suite_output([coords_line])))
    c_dup_p = ([1] * 100, 2, [(1, 2)])
    items.append(("dup_p100", format_suite_input([c_dup_p]), format_suite_output([[(0, 0), (0, 1)]])))
    c_min_max_p = ([1, 100], 4, [(1, 2), (3, 4)])
    items.append(("p_1_100", format_suite_input([c_min_max_p]), format_suite_output([[(0, 0), (0, 1), (10, 10), (10, 11)]])))
    c_n100_m1 = ([50], 100, [(1, 100)])
    coords_iso = [(i // 10, i % 10) for i in range(99)] + [(25, 25)]
    items.append(("n100_m1", format_suite_input([c_n100_m1]), format_suite_output([coords_iso])))
    spec_dense, coords_dense = make_planted_case(rng, 100, 1000, extra_lengths=100, box_lo=20, box_hi=65, simple=True)
    items.append(("n100_m1000_k100", format_suite_input([spec_dense]), format_suite_output([coords_dense])))
    return items


def build_structured_cases():
    items = []
    spec_g, coords_g = make_grid_case(10, 10, extra_lengths=[2, 3], step=1)
    items.append(("grid_10x10", format_suite_input([spec_g]), format_suite_output([coords_g])))
    spec_g2, coords_g2 = make_grid_case(5, 5, step=2)
    items.append(("grid_5x5_step2", format_suite_input([spec_g2]), format_suite_output([coords_g2])))
    star_edges = [(1, i) for i in range(2, 101)]
    star_coords = [(50, 50)]
    for rad in range(1, 10):
        for dx in range(-rad, rad + 1):
            dy = rad - abs(dx)
            if len(star_coords) < 100:
                star_coords.append((50 + dx, 50 + dy))
            if dy > 0 and len(star_coords) < 100:
                star_coords.append((50 + dx, 50 - dy))
    star_lens = sorted({abs(star_coords[0][0] - star_coords[i][0]) + abs(star_coords[0][1] - star_coords[i][1]) for i in range(1, 100)})
    items.append(("star_100", format_suite_input([(star_lens, 100, star_edges)]), format_suite_output([star_coords])))
    disc_edges = [(2 * i + 1, 2 * i + 2) for i in range(50)]
    disc_coords = []
    for i in range(50):
        base_x = (i % 10) * 4
        base_y = (i // 10) * 4
        disc_coords.append((base_x, base_y))
        disc_coords.append((base_x + 1, base_y))
    items.append(("disconnected_50_pairs", format_suite_input([([1], 100, disc_edges)]), format_suite_output([disc_coords])))
    cycle_edges = [(i, i + 1) for i in range(1, 100)] + [(100, 1)]
    cycle_coords = [(0, i) for i in range(50)] + [(1, 49 - i) for i in range(50)]
    items.append(("cycle_100_p1", format_suite_input([([1], 100, cycle_edges)]), format_suite_output([cycle_coords])))
    bipartite_edges = []
    left = [(0, 2 * i) for i in range(6)]
    right = [(1, 2 * i + 1) for i in range(6)]
    bip_coords = left + right
    bip_lens = set()
    for li in range(6):
        for ri in range(6):
            bipartite_edges.append((li + 1, 7 + ri))
            bip_lens.add(abs(left[li][0] - right[ri][0]) + abs(left[li][1] - right[ri][1]))
    items.append(("bipartite_k66", format_suite_input([(sorted(bip_lens), 12, bipartite_edges)]), format_suite_output([bip_coords])))
    return items


def build_adversarial_cases():
    items = []
    spec_k4m = ([2], 4, [(1, 2), (2, 3), (3, 4), (4, 1), (2, 4)])
    items.append(("exact_even_k4m", format_suite_input([spec_k4m]), format_suite_output([[(2, 0), (1, 1), (0, 2), (0, 0)]])))
    c_even_c6 = ([4], 6, [(1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 1)])
    items.append(("exact_even_c6", format_suite_input([c_even_c6]), format_suite_output([[(0, 0), (4, 0), (8, 0), (8, 4), (4, 4), (0, 4)]])))
    c_odd_c6 = ([3], 6, [(1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 1)])
    items.append(("exact_odd_c6", format_suite_input([c_odd_c6]), format_suite_output([[(0, 0), (3, 0), (6, 0), (6, 3), (3, 3), (0, 3)]])))
    c_primes = ([17, 43, 89], 4, [(1, 2), (2, 3), (3, 4), (4, 1)])
    items.append(("sparse_primes_c4", format_suite_input([c_primes]), format_suite_output([[(0, 0), (17, 0), (17, 43), (0, 43)]])))
    c_bridge = ([1, 2, 100], 6, [(1, 2), (2, 3), (1, 3), (4, 5), (5, 6), (4, 6), (3, 4)])
    coords_br = [(0, 0), (0, 1), (1, 1), (51, 51), (51, 52), (52, 52)]
    items.append(("cluster_bridge_100", format_suite_input([c_bridge]), format_suite_output([coords_br])))
    spec_big_even, coords_big_even = make_grid_case(4, 4, step=10)
    items.append(("grid_4x4_step10", format_suite_input([spec_big_even]), format_suite_output([coords_big_even])))
    rng = random.Random(5009)
    spec_tight, coords_tight = make_planted_case(rng, 25, 60, fixed_lengths=[2], box_lo=45, box_hi=52, simple=True)
    if spec_tight[2]:
        items.append(("planted_exact_2", format_suite_input([spec_tight]), format_suite_output([coords_tight])))
    spec_big_k1, coords_big_k1 = make_grid_case(6, 6, step=1)
    items.append(("grid_6x6_exact_1", format_suite_input([spec_big_k1]), format_suite_output([coords_big_k1])))
    return items


def build_exhaustive_cases():
    items = []
    idx = 0
    for node_count in (2, 3):
        all_edges = [(i + 1, j + 1) for i in range(node_count) for j in range(i + 1, node_count)]
        for mask in range(1, 1 << len(all_edges)):
            edges = [all_edges[b] for b in range(len(all_edges)) if (mask >> b) & 1]
            if node_count == 2:
                items.append((f"n2_m{mask}_p1", format_suite_input([([1], 2, edges)]), format_suite_output([[(0, 0), (0, 1)]])))
                items.append((f"n2_m{mask}_p2", format_suite_input([([2], 2, edges)]), format_suite_output([[(0, 0), (1, 1)]])))
            else:
                if mask == 7:
                    items.append((f"n3_m{mask}_p12", format_suite_input([([1, 2], 3, edges)]), format_suite_output([[(0, 0), (0, 1), (1, 1)]])))
                    items.append((f"n3_m{mask}_p2", format_suite_input([([2], 3, edges)]), format_suite_output([[(0, 0), (1, 1), (2, 0)]])))
                else:
                    items.append((f"n3_m{mask}_p12", format_suite_input([([1, 2], 3, edges)]), format_suite_output([[(0, 0), (0, 1), (0, 2)]])))
                    if edges == [(1, 3)]:
                        coords3 = [(0, 0), (0, 2), (0, 1)]
                    elif edges == [(1, 2), (1, 3)]:
                        coords3 = [(0, 0), (0, 1), (1, 0)]
                    elif edges == [(1, 3), (2, 3)]:
                        coords3 = [(0, 0), (0, 2), (0, 1)]
                    else:
                        coords3 = [(0, 0), (0, 1), (0, 2)]
                    items.append((f"n3_m{mask}_p1", format_suite_input([([1], 3, edges)]), format_suite_output([coords3])))
            idx += 1
    return items


def solve_exhaustive_small(lengths, node_count, edges):
    allowed = set(lengths)
    points = [(px, py) for px in range(5) for py in range(5)]
    best = None
    for perm in itertools.permutations(points, node_count):
        ok = True
        total = 0
        for u, v in edges:
            dist = abs(perm[u - 1][0] - perm[v - 1][0]) + abs(perm[u - 1][1] - perm[v - 1][1])
            if dist not in allowed:
                ok = False
                break
            total += dist
        if ok and (best is None or total < best):
            best = total
    return best


def verify_exhaustive_opt(solver_bin):
    tiny_tests = [
        ([1], 2, [(1, 2)]),
        ([1, 2], 3, [(1, 2), (2, 3), (1, 3)]),
        ([2], 3, [(1, 2), (2, 3), (1, 3)]),
        ([1, 2], 4, [(1, 2), (2, 3), (3, 4), (4, 1), (2, 4)]),
        ([2], 4, [(1, 2), (2, 3), (3, 4), (4, 1), (2, 4)]),
        ([1, 2, 3], 4, [(1, 2), (1, 3), (1, 4), (2, 3), (2, 4), (3, 4)]),
        ([1, 2], 4, [(1, 2), (2, 3), (3, 4), (4, 1)]),
    ]
    inp = format_suite_input(tiny_tests)
    proc = subprocess.run([solver_bin], input=inp, text=True, capture_output=True, timeout=10, check=True)
    res = verify_certificate(inp, proc.stdout)
    for idx, spec in enumerate(tiny_tests):
        opt = solve_exhaustive_small(*spec)
        solved, dist_sum, _ = res["case_results"][idx]
        if not solved:
            raise AssertionError(f"tiny opt case {idx + 1}: solver returned N (opt={opt})")
        if dist_sum != opt:
            raise AssertionError(f"tiny opt case {idx + 1}: solver sum {dist_sum} != optimal {opt}")
    print(f"tiny optimal OK ({len(tiny_tests)} cases)")


def verify_dir(got_dir):
    got_path = Path(got_dir)
    in_files = sorted((ROOT / "in").glob("*.txt"))
    total_sol_score = 0.0
    total_base_score = 0.0
    total_cases = 0
    total_sol_solved = 0
    total_base_solved = 0
    for in_file in in_files:
        name = in_file.stem
        got_file = got_path / f"{name}.txt"
        out_file = ROOT / "out" / f"{name}.out"
        if not got_file.exists():
            raise AssertionError(f"missing output for {name}")
        in_text = in_file.read_text(encoding="utf-8")
        got_text = got_file.read_text(encoding="utf-8")
        out_text = out_file.read_text(encoding="utf-8")
        sol_res = verify_certificate(in_text, got_text, require_trailing_newline=True)
        base_res = verify_certificate(in_text, out_text, require_trailing_newline=True)
        total_cases += sol_res["total_cases"]
        total_sol_solved += sol_res["solved_count"]
        total_base_solved += base_res["solved_count"]
        total_sol_score += sol_res["score"]
        total_base_score += base_res["score"]
    print(f"certificate OK: files={len(in_files)} cases={total_cases} solved={total_sol_solved}/{total_base_solved} score={total_sol_score:.3f} vs baseline={total_base_score:.3f}")


def generate_all():
    suite = Suite(
        "BYTELE",
        oracle_noop,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )
    suite.add("01_sample", "sample", SAMPLE_INPUT, expected=SAMPLE_OUTPUT, raw=True)

    for label, text, exp in build_tiny_cases():
        suite.add("02_tiny", label, text, expected=exp)

    for label, text, exp in build_boundary_cases():
        suite.add("03_boundary", label, text, expected=exp)

    for label, text, exp in build_structured_cases():
        suite.add("04_structured", label, text, expected=exp)

    for label, text, exp in build_adversarial_cases():
        suite.add("05_adversarial", label, text, expected=exp)

    for seed in range(32):
        rng = random.Random(20260000 + seed * 7919)
        case_specs = []
        coords_list = []
        items_generated = 0
        while len(case_specs) < 20 or items_generated < 200:
            node_count = rng.randint(4, 18)
            max_edges = min(40, node_count * (node_count - 1) // 2)
            edge_count = rng.randint(node_count - 1, max(node_count - 1, max_edges))
            box_span = rng.randint(4, 16)
            box_lo = rng.randint(10, 80 - box_span)
            extra = rng.choice([0, 1, 2, 5, 10, 20])
            spec, coords = make_planted_case(rng, node_count, edge_count, extra_lengths=extra, box_lo=box_lo, box_hi=box_lo + box_span, simple=True)
            case_specs.append(spec)
            coords_list.append(coords)
            items_generated += len(spec[2])
        suite.add("06_random", f"s{seed:02d}", format_suite_input(case_specs), seed=seed, expected=format_suite_output(coords_list))

    for label, text, exp in build_exhaustive_cases():
        suite.add("07_exhaustive", label, text, expected=exp)

    max_in_text, max_in_exp = make_max_input_case(8001, force_max_out=False)
    suite.add("08_max_input", "max_simple_t1000", max_in_text, expected=max_in_exp)

    max_out_text, max_out_exp = make_max_input_case(9001, force_max_out=True)
    suite.add("09_max_output", "max_coords_t1000", max_out_text, expected=max_out_exp)

    fmt_text = (
        "2\r\n\r\n"
        "  2   1   2  \r\n"
        " 4  5 \r\n"
        "1 2\r\n2 3\r\n3 4\r\n1 4\r\n2 4\r\n\r\n"
        "1 1\r\n2 1\r\n1 2\r\n"
    )
    fmt_exp = format_suite_output([[(0, 0), (0, 1), (1, 1), (1, 0)], [(0, 0), (0, 1)]])
    suite.add("10_format", "crlf_blanks_spaces", fmt_text, expected=fmt_exp, raw=True)

    repeat_spec = ([1, 2], 5, [(1, 2), (1, 3), (1, 4), (1, 5), (2, 4), (2, 5), (3, 4), (3, 5)])
    repeat_coords = [(0, 1), (0, 2), (1, 1), (1, 2), (0, 0)]
    mixed_spec_a = ([2], 4, [(1, 2), (2, 3), (3, 4), (4, 1), (2, 4)])
    mixed_coords_a = [(2, 0), (1, 1), (0, 2), (0, 0)]
    mixed_spec_b = ([1], 10, [(i, i + 1) for i in range(1, 10)])
    mixed_coords_b = [(0, i) for i in range(10)]
    state_specs = [repeat_spec, mixed_spec_a, repeat_spec, mixed_spec_b, mixed_spec_a, repeat_spec]
    state_coords = [repeat_coords, mixed_coords_a, repeat_coords, mixed_coords_b, mixed_coords_a, repeat_coords]
    suite.add("11_state", "repeated_and_mixed", format_suite_input(state_specs), expected=format_suite_output(state_coords))

    num_specs = [
        ([100], 2, [(1, 2)] * 1000),
        ([100] * 100, 2, [(1, 2)] * 500),
        ([1, 100], 3, [(1, 2)] * 500 + [(2, 3)] * 500),
    ]
    num_coords = [
        [(0, 0), (0, 100)],
        [(0, 0), (0, 100)],
        [(0, 0), (0, 1), (100, 1)],
    ]
    suite.add("12_numeric", "max_sums_multiedges", format_suite_input(num_specs), expected=format_suite_output(num_coords))

    long_in, long_exp = make_long_run_case(13001)
    suite.add("13_long_run", "heavy_mixed_t1000", long_in, expected=long_exp)

    ext_in, ext_exp = make_extreme_case(14001)
    suite.add("14_extreme", "combined_maxima_t1000", ext_in, expected=ext_exp)

    env_text = (
        "002\r\n"
        "\t02\t001\t002  \r\n"
        "  004   005\t\r\n"
        "01 02\r\n02 03\r\n03 04\r\n01 04\r\n02 04\r\n"
        " \t \r\n"
        "001 001\r\n002 001\r\n001 002"
    )
    env_exp = format_suite_output([[(0, 0), (0, 1), (1, 1), (1, 0)], [(0, 0), (0, 1)]])
    suite.add("15_envelope", "no_eof_nl_leading_zeros_tabs", env_text, expected=env_exp, raw=True)

    path_edges = [(i, i + 1) for i in range(1, 100)]
    path_coords = [(0, i) for i in range(100)]
    suite.add("16_recursion", "max_path_100", format_suite_input([([1], 100, path_edges)]), expected=format_suite_output([path_coords]))

    rng_mem = random.Random(17001)
    mem_specs = []
    mem_coords = []
    for _ in range(50):
        spec, coords = make_planted_case(rng_mem, 100, 1000, extra_lengths=100, box_lo=10, box_hi=60, simple=True)
        mem_specs.append(spec)
        mem_coords.append(coords)
    suite.add("17_memory", "dense_adj_t50", format_suite_input(mem_specs), expected=format_suite_output(mem_coords))

    prec_specs = [
        ([1, 2, 3], 4, [(1, 2), (2, 3), (3, 4), (4, 1), (1, 3)]),
        ([1, 6, 7], 3, [(1, 2), (2, 3), (1, 3)]),
        ([1, 2], 5, [(1, 2), (1, 3), (1, 4), (1, 5), (2, 4), (2, 5), (3, 4), (3, 5)]),
    ]
    prec_coords = [
        [(0, 0), (0, 1), (1, 1), (1, 0)],
        [(0, 0), (1, 0), (1, 6)],
        [(0, 1), (0, 2), (1, 1), (1, 2), (0, 0)],
    ]
    suite.add("18_precision", "rational_score_ties", format_suite_input(prec_specs), expected=format_suite_output(prec_coords))

    col_specs = [
        ([2] * 100, 4, [(1, 2), (2, 3), (3, 4), (4, 1), (2, 4)]),
        ([1] * 100, 2, [(1, 2)] * 1000),
        ([1, 2, 3, 4], 4, [(1, 2)] * 250 + [(2, 3)] * 250 + [(3, 4)] * 250 + [(4, 1)] * 250),
    ]
    col_coords = [
        [(2, 0), (1, 1), (0, 2), (0, 0)],
        [(0, 0), (0, 1)],
        [(50, 50), (50, 51), (51, 51), (51, 50)],
    ]
    suite.add("19_collision", "all_equal_p_and_multiedges", format_suite_input(col_specs), expected=format_suite_output(col_coords))

    trap_specs = [
        ([2], 4, [(1, 2), (2, 3), (3, 4), (4, 1), (2, 4)]),
        ([1, 100], 4, [(1, 2), (2, 3), (3, 4), (4, 1)]),
        ([2, 3, 10], 5, [(1, 2), (2, 3), (3, 4), (4, 5), (5, 1)]),
        ([3], 6, [(1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 1)]),
    ]
    trap_coords = [
        [(2, 0), (1, 1), (0, 2), (0, 0)],
        [(0, 0), (0, 1), (1, 1), (1, 0)],
        [(0, 0), (2, 0), (4, 0), (4, 2), (1, 2)],
        [(0, 0), (3, 0), (6, 0), (6, 3), (3, 3), (0, 3)],
    ]
    suite.add("20_heuristic_trap", "greedy_and_parity_traps", format_suite_input(trap_specs), expected=format_suite_output(trap_coords))

    report = suite.write()
    for case in report["cases"]:
        name = case["file"]
        try:
            verify_certificate(
                (ROOT / "in" / f"{name}.txt").read_text(encoding="utf-8"),
                (ROOT / "out" / f"{name}.out").read_text(encoding="utf-8"),
                require_trailing_newline=True,
            )
        except Exception as exc:
            raise ValueError(f"{name}: {exc}") from exc
    print(f"generated {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify-dir", help="verify generated outputs in directory")
    parser.add_argument("--verify-opt", help="verify tiny brute-force optimality with binary")
    args = parser.parse_args()
    if args.verify_dir:
        verify_dir(args.verify_dir)
    elif args.verify_opt:
        verify_exhaustive_opt(args.verify_opt)
    else:
        generate_all()


if __name__ == "__main__":
    main()
