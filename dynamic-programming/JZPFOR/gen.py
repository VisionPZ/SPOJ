#!/usr/bin/env python3
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT.parents[1] / "skills" / "spoj" / "tools"
sys.path.insert(0, str(TOOLS))
from spoj_hardcases import Suite

MOD = 1000000007
MIN_COORD = -1000000000
MAX_COORD = 1000000000
MAX_INPUT_TARGET = 13662
MAX_OUTPUT_TARGET = 11

SAMPLE = (
    "8\n"
    "0 0 0\n"
    "0 0 1\n"
    "0 1 0\n"
    "0 1 1\n"
    "1 0 0\n"
    "1 0 1\n"
    "1 1 0\n"
    "1 1 1\n"
)


def parse_points(raw_text):
    tokens = raw_text.split()
    if not tokens:
        return []
    count = int(tokens[0])
    points = []
    pos = 1
    for _ in range(count):
        x = int(tokens[pos])
        y = int(tokens[pos + 1])
        z = int(tokens[pos + 2])
        points.append((x, y, z))
        pos += 3
    return points


def format_points(points):
    lines = [str(len(points))]
    for x, y, z in points:
        lines.append(f"{x} {y} {z}")
    return "\n".join(lines) + "\n"


def dfs_cycles(points):
    point_count = len(points)
    if point_count < 4:
        return 0
    index_map = {pt: idx for idx, pt in enumerate(points)}
    adj = [[] for _ in range(point_count)]
    for idx, (x, y, z) in enumerate(points):
        for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 1, 0),
                           (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            nbr = index_map.get((x + dx, y + dy, z + dz))
            if nbr is not None:
                adj[idx].append(nbr)
    total = 0
    for start in range(point_count):
        if len(adj[start]) < 2:
            continue
        visited = [False] * point_count
        visited[start] = True
        stack_nodes = [start]

        def walk(node, depth):
            nonlocal total
            for nxt in adj[node]:
                if nxt == start and depth >= 3:
                    total += 1
                elif nxt > start and not visited[nxt] and len(adj[nxt]) >= 2:
                    visited[nxt] = True
                    stack_nodes.append(nxt)
                    walk(nxt, depth + 1)
                    stack_nodes.pop()
                    visited[nxt] = False

        walk(start, 1)
    assert total % 2 == 0
    return (total // 2) % MOD


def vertex_frontier_cycles(points):
    by_x = defaultdict(list)
    for x, y, z in points:
        by_x[x].append((y, z))
    xs = sorted(by_x.keys())
    total = 0

    def connect(state, first_idx, second_idx):
        first_val = state[first_idx]
        second_val = state[second_idx]
        if first_val == -2 or second_val == -2:
            return None, False
        updated = list(state)
        if first_val == -1 and second_val == -1:
            updated[first_idx] = second_idx
            updated[second_idx] = first_idx
            return tuple(updated), False
        if first_val == -1:
            updated[second_idx] = -2
            updated[first_idx] = second_val
            updated[second_val] = first_idx
            return tuple(updated), False
        if second_val == -1:
            updated[first_idx] = -2
            updated[second_idx] = first_val
            updated[first_val] = second_idx
            return tuple(updated), False
        if first_val == second_idx:
            active = sum(1 for item in state if item >= 0)
            return (None, True) if active == 2 else (None, False)
        updated[first_idx] = -2
        updated[second_idx] = -2
        updated[first_val] = second_val
        updated[second_val] = first_val
        return tuple(updated), False

    prev_x = None
    slots = ()
    dp = {(): 1}

    for x in xs:
        cur_yz = sorted(by_x[x])
        if prev_x is None or x != prev_x + 1:
            next_dp = {}
            for state, ways in dp.items():
                if all(item < 0 for item in state):
                    next_dp[()] = (next_dp.get((), 0) + ways) % MOD
            slots = ()
            dp = next_dp
        else:
            cur_set = set(cur_yz)
            for tag in list(slots):
                if tag[1:] not in cur_set:
                    drop_idx = slots.index(tag)
                    next_dp = {}
                    for state, ways in dp.items():
                        if state[drop_idx] >= 0:
                            continue
                        shrunk = tuple(
                            (val - 1 if val > drop_idx else val) if val >= 0 else val
                            for idx, val in enumerate(state) if idx != drop_idx
                        )
                        next_dp[shrunk] = (next_dp.get(shrunk, 0) + ways) % MOD
                    dp = next_dp
                    slots = slots[:drop_idx] + slots[drop_idx + 1:]

        for y, z in cur_yz:
            left_tag = (prev_x, y, z)
            up_tag = (x, y - 1, z)
            back_tag = (x, y, z - 1)
            if left_tag in slots:
                cur_idx = slots.index(left_tag)
                slots = slots[:cur_idx] + ((x, y, z),) + slots[cur_idx + 1:]
                next_dp = {}
                for state, ways in dp.items():
                    updated = list(state)
                    if updated[cur_idx] < 0:
                        updated[cur_idx] = -1
                    key = tuple(updated)
                    next_dp[key] = (next_dp.get(key, 0) + ways) % MOD
                dp = next_dp
            else:
                cur_idx = len(slots)
                slots = slots + ((x, y, z),)
                next_dp = {}
                for state, ways in dp.items():
                    key = state + (-1,)
                    next_dp[key] = (next_dp.get(key, 0) + ways) % MOD
                dp = next_dp
            for nbr_tag in (up_tag, back_tag):
                if nbr_tag in slots:
                    nbr_idx = slots.index(nbr_tag)
                    next_dp = {}
                    for state, ways in dp.items():
                        next_dp[state] = (next_dp.get(state, 0) + ways) % MOD
                        merged, closed = connect(state, cur_idx, nbr_idx)
                        if closed:
                            total = (total + ways) % MOD
                        elif merged is not None:
                            next_dp[merged] = (next_dp.get(merged, 0) + ways) % MOD
                    dp = next_dp
        prev_x = x
    return total


def connected_components(points):
    index_map = {pt: idx for idx, pt in enumerate(points)}
    visited = [False] * len(points)
    components = []
    for start in range(len(points)):
        if visited[start]:
            continue
        stack = [start]
        visited[start] = True
        comp = []
        while stack:
            node = stack.pop()
            x, y, z = points[node]
            comp.append(points[node])
            for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 1, 0),
                               (0, -1, 0), (0, 0, 1), (0, 0, -1)):
                nbr = index_map.get((x + dx, y + dy, z + dz))
                if nbr is not None and not visited[nbr]:
                    visited[nbr] = True
                    stack.append(nbr)
        components.append(comp)
    return components


def oracle(raw_text):
    points = parse_points(raw_text)
    if len(points) < 4:
        return "0"
    total = 0
    for comp in connected_components(points):
        if len(comp) < 4:
            continue
        if len(comp) <= 12:
            total = (total + dfs_cycles(comp)) % MOD
        else:
            total = (total + vertex_frontier_cycles(comp)) % MOD
    return str(total)


def box_points(ox, oy, oz, sx, sy, sz):
    return [
        (ox + dx, oy + dy, oz + dz)
        for dx in range(sx)
        for dy in range(sy)
        for dz in range(sz)
    ]


def ladder_points(ox, oy, oz, length):
    return [(ox + dx, oy + dy, oz) for dx in range(length) for dy in range(2)]


def self_check():
    cube = box_points(0, 0, 0, 2, 2, 2)
    assert dfs_cycles(cube) == 28
    assert vertex_frontier_cycles(cube) == 28
    grid_3x3 = box_points(0, 0, 0, 3, 3, 1)
    assert dfs_cycles(grid_3x3) == 13
    assert vertex_frontier_cycles(grid_3x3) == 13
    prism = box_points(0, 0, 0, 3, 2, 2)
    assert dfs_cycles(prism) == 225
    assert vertex_frontier_cycles(prism) == 225
    assert dfs_cycles(ladder_points(0, 0, 0, 5)) == 5 * 4 // 2
    assert vertex_frontier_cycles(ladder_points(0, 0, 0, 12)) == 12 * 11 // 2


def make_random_case(rng, per_seed):
    points = []
    used_x = rng.randint(-500000000, 500000000)
    target_total = min(per_seed, 200)
    while len(points) < target_total:
        comp_kind = rng.randint(0, 3)
        remaining = target_total - len(points)
        if comp_kind == 0 and remaining >= 8:
            width = rng.randint(2, min(4, remaining // 2))
            if width == 4:
                yz_pool = [(0, 0), (0, 1), (1, 0), (1, 1), (0, 2), (1, 2)]
            else:
                yz_pool = [(y, z) for y in range(2) for z in range(2)]
            slices = rng.randint(2, min(3, remaining // max(2, min(width, len(yz_pool)))))
            for dx in range(slices):
                chosen = rng.sample(yz_pool, min(len(yz_pool), rng.randint(2, width)))
                for y, z in chosen:
                    if len(points) < target_total:
                        points.append((used_x + dx, y, z))
            used_x += slices + rng.randint(1, 3)
        elif comp_kind == 1 and remaining >= 6:
            length = min(rng.randint(2, 6), remaining // 2)
            base_y = rng.randint(-10, 10)
            base_z = rng.randint(-10, 10)
            for dx in range(length):
                points.append((used_x + dx, base_y, base_z))
                points.append((used_x + dx, base_y + 1, base_z))
            used_x += length + rng.randint(1, 4)
        else:
            count_in_slice = min(rng.randint(1, 8), remaining)
            yz_pool = [(y, z) for y in range(3) for z in range(3)]
            chosen = rng.sample(yz_pool, count_in_slice)
            for y, z in chosen:
                points.append((used_x, y, z))
            used_x += rng.randint(1, 4)
    rng.shuffle(points)
    return format_points(points)


def main():
    self_check()
    suite = Suite(
        "JZPFOR",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )

    suite.sample(SAMPLE)

    suite.add("02_tiny", "single", format_points([(0, 0, 0)]))
    suite.add("02_tiny", "edge", format_points([(0, 0, 0), (1, 0, 0)]))
    suite.add("02_tiny", "lshape", format_points([(0, 0, 0), (1, 0, 0), (1, 1, 0)]))
    suite.add("02_tiny", "square_yz", format_points([(0, 0, 0), (0, 0, 1), (0, 1, 0), (0, 1, 1)]))
    suite.add("02_tiny", "line_four", format_points([(0, 0, 0), (1, 0, 0), (2, 0, 0), (3, 0, 0)]))

    suite.add("03_boundary", "min_corner_cube", format_points(box_points(MIN_COORD, MIN_COORD, MIN_COORD, 2, 2, 2)))
    suite.add("03_boundary", "max_corner_cube", format_points(box_points(MAX_COORD - 1, MAX_COORD - 1, MAX_COORD - 1, 2, 2, 2)))
    suite.add("03_boundary", "cross_zero_cube", format_points(box_points(-1, -1, -1, 2, 2, 2)))
    suite.add("03_boundary", "max_span_pair", format_points(
        box_points(MIN_COORD, 0, 0, 2, 2, 1) + box_points(MAX_COORD - 1, 0, 0, 2, 2, 1)
    ))

    suite.add("04_structured", "grid_3x3_xz", format_points(box_points(0, 0, 0, 3, 3, 1)))
    suite.add("04_structured", "prism_3x2x2", format_points(box_points(0, 0, 0, 3, 2, 2)))
    suite.add("04_structured", "two_cubes_same_x", format_points(
        box_points(0, 0, 0, 2, 2, 2) + box_points(0, 100, 100, 2, 2, 2)
    ))
    suite.add("04_structured", "alternating_gaps", format_points(
        [pt for idx in range(10) for pt in box_points(idx * 3, 0, 0, 2, 2, 2)]
    ))
    suite.add("04_structured", "touching_corner_squares", format_points(
        [(0, 0, 0), (0, 1, 0), (0, 0, 1), (0, 1, 1), (0, 2, 1), (0, 1, 2), (0, 2, 2)]
    ))
    suite.add("04_structured", "reverse_order_cube", format_points(list(reversed(box_points(0, 0, 0, 2, 2, 2)))))

    grid_50x2x4 = box_points(0, 0, 0, 50, 2, 4)
    grid_50x2x4_ans = str(vertex_frontier_cycles(grid_50x2x4))
    suite.add("05_adversarial", "grid_50x2x4", format_points(grid_50x2x4), expected=grid_50x2x4_ans)

    yz_3x3_no_center = [(y, z) for y in range(3) for z in range(3) if (y, z) != (1, 1)]
    hollow_50 = [(x, y, z) for x in range(50) for y, z in yz_3x3_no_center]
    suite.add("05_adversarial", "hollow_tube_50x8", format_points(hollow_50), expected=str(vertex_frontier_cycles(hollow_50)))

    tube_100 = box_points(0, 0, 0, 100, 2, 2)
    suite.add("05_adversarial", "tube_100x2x2", format_points(tube_100), expected=str(vertex_frontier_cycles(tube_100)))

    suite.random_cases(make_random_case, seeds=32, per_seed=200)

    slice_zero = [(10, 0, 0), (10, 0, 1), (10, 1, 0), (10, 1, 1)]
    slice_one_opts = [(11, 0, 0), (11, 0, 1), (11, 1, 0), (11, 1, 1)]
    for mask in range(16):
        pts = list(slice_zero)
        for bit in range(4):
            if (mask >> bit) & 1:
                pts.append(slice_one_opts[bit])
        suite.add("07_exhaustive", f"cube_mask_{mask:02d}", format_points(pts))

    max_input_pts = [
        (MIN_COORD + dx, MIN_COORD, MIN_COORD + dz)
        for dx in range(50)
        for dz in range(8)
    ]
    max_input_text = format_points(max_input_pts)
    assert len(max_input_text.encode("utf-8")) == MAX_INPUT_TARGET
    max_input_ans = str(vertex_frontier_cycles(max_input_pts))
    suite.add("08_max_input", "exact_bytes_400", max_input_text, expected=max_input_ans)

    max_input_dense = box_points(MIN_COORD, MIN_COORD, MIN_COORD, 50, 2, 4)
    suite.add("08_max_input", "dense_min_corner", format_points(max_input_dense), expected=grid_50x2x4_ans)

    grid_50x4x2 = box_points(1, 0, 0, 50, 4, 2)
    assert len(grid_50x2x4_ans + "\n") >= 10
    suite.add("09_max_output", "grid_50x4x2_shifted", format_points(grid_50x4x2), expected=grid_50x2x4_ans)

    suite.add("10_format", "blank_and_spaces", "\n  8  \n\n0  0  0\n0 0 1\n  0 1 0\n0 1 1\n\n1 0 0\n1 0 1\n1 1 0\n1 1 1  \n\n")
    suite.add("10_format", "crlf_sample", SAMPLE.replace("\n", "\r\n"), raw=True, expected="28\n")
    suite.add("10_format", "single_line_tokens", "8 0 0 0 0 0 1 0 1 0 0 1 1 1 0 0 1 0 1 1 1 0 1 1 1\n")

    suite.add("11_state", "fifty_disjoint_cubes", format_points(
        [pt for idx in range(50) for pt in box_points(idx * 4, 0, 0, 2, 2, 2)]
    ), expected=str(50 * 28))
    suite.add("11_state", "mixed_blocks", format_points(
        box_points(0, 0, 0, 2, 2, 2)
        + [(5, 0, 0)]
        + box_points(7, 0, 0, 1, 2, 2)
        + box_points(10, 0, 0, 3, 2, 2)
    ))

    suite.add("12_numeric", "all_negative_prism", format_points(box_points(MIN_COORD, MIN_COORD, MIN_COORD, 3, 2, 2)))
    suite.add("12_numeric", "all_positive_prism", format_points(box_points(MAX_COORD - 2, MAX_COORD - 1, MAX_COORD - 1, 3, 2, 2)))
    suite.add("12_numeric", "wide_gap_signed", format_points(
        box_points(MIN_COORD, MIN_COORD, MAX_COORD - 1, 2, 2, 2)
        + box_points(MAX_COORD - 1, MAX_COORD - 1, MIN_COORD, 2, 2, 2)
    ), expected="56")

    grid_49x2x4 = box_points(0, 0, 0, 49, 2, 4)
    suite.add("13_long_run", "grid_49x2x4_plus_tail", format_points(
        grid_49x2x4 + [(55, y, z) for y in range(2) for z in range(4)]
    ), expected=str((vertex_frontier_cycles(grid_49x2x4) + 6) % MOD))

    grid_48x2x4 = box_points(0, 0, 0, 48, 2, 4)
    suite.add("13_long_run", "grid_48x2x4_plus_cubes", format_points(
        grid_48x2x4 + box_points(52, 0, 0, 2, 2, 2) + box_points(56, 0, 0, 2, 2, 2)
    ), expected=str((vertex_frontier_cycles(grid_48x2x4) + 56) % MOD))

    extreme_pts = box_points(MIN_COORD, MIN_COORD, MIN_COORD + 1, 50, 2, 4)
    suite.add("14_extreme", "max_n_min_coords_max_edges", format_points(extreme_pts), expected=grid_50x2x4_ans)

    suite.add("15_envelope", "no_trailing_newline", SAMPLE.rstrip("\n"), raw=True, expected="28\n")
    suite.add("15_envelope", "leading_zeros_plus", (
        "+0008\n"
        "+00 0 -000\n"
        "0 0 001\n"
        "0 +01 0\n"
        "0 1 1\n"
        "01 0 0\n"
        "1 0 1\n"
        "1 1 0\n"
        "1 1 1\n"
    ))
    suite.add("15_envelope", "tabs_crlf_spaces", (
        " \t8\t \r\n"
        "\t0\t0\t0 \r\n"
        "0\t0\t1\r\n"
        "0\t1\t0\r\n"
        "0\t1\t1\r\n"
        "1\t0\t0\r\n"
        "1\t0\t1\r\n"
        "1\t1\t0\r\n"
        "1\t1\t1\t\r\n"
    ), raw=True, expected="28\n")
    suite.add("15_envelope", "blank_separators_only", "\n \t \n8\n \n0 0 0\n\t\n0 0 1\n0 1 0\n0 1 1\n1 0 0\n1 0 1\n1 1 0\n1 1 1\n\t\n")

    suite.add("16_recursion", "ladder_200", format_points(ladder_points(0, 0, 0, 200)), expected=str(200 * 199 // 2))

    yz_3x3_no_corner = [(y, z) for y in range(3) for z in range(3) if (y, z) != (2, 2)]
    mem_pts = [(x, y, z) for x in range(50) for y, z in yz_3x3_no_corner]
    suite.add("17_memory", "full_width_8_x_50", format_points(mem_pts), expected=str(vertex_frontier_cycles(mem_pts)))

    suite.skip(
        "18_precision",
        "All coordinates and cycle counts are exact integers modulo 1000000007 with no floating point or rounding operations in the statement.",
    )

    clustered_yz = [(0, 0), (0, 1), (1, 0), (1, 1), (1024, 1024), (1024, 1025), (1025, 1024), (1025, 1025)]
    clustered_pts = [(x, y, z) for x in range(50) for y, z in clustered_yz]
    suite.add("19_collision", "two_tubes_same_x_pow2", format_points(clustered_pts), expected=str((2 * vertex_frontier_cycles(box_points(0, 0, 0, 50, 2, 2))) % MOD))
    suite.add("19_collision", "negative_pow2_offsets", format_points(
        [(MAX_COORD - 50 + dx, -1048576 + dy, 1048576 + dz)
         for dx in range(10) for dy in range(2) for dz in range(4)]
    ), expected=str(vertex_frontier_cycles(box_points(0, 0, 0, 10, 2, 4))))

    suite.add("20_heuristic_trap", "figure8_and_disjoint_squares", format_points(
        [(0, 0, 0), (0, 1, 0), (0, 0, 1), (0, 1, 1),
         (0, 10, 10), (0, 10, 11), (0, 11, 10), (0, 11, 11)]
        + [(5, 0, 0), (5, 1, 0), (5, 0, 1), (5, 1, 1),
           (5, 2, 1), (5, 1, 2), (5, 2, 2)]
    ))
    suite.add("20_heuristic_trap", "crossing_plug_2x2x3", format_points(
        box_points(0, 0, 0, 2, 2, 3) + box_points(10, 0, 0, 2, 2, 2)
    ))

    report = suite.write()
    for case in suite.cases:
        pts = parse_points(case["text"])
        assert len(pts) <= 400, f"{case['name']}: n={len(pts)} > 400"
        assert len(set(pts)) == len(pts), f"{case['name']}: duplicate points"
        by_x = defaultdict(int)
        for x, y, z in pts:
            assert MIN_COORD <= x <= MAX_COORD
            assert MIN_COORD <= y <= MAX_COORD
            assert MIN_COORD <= z <= MAX_COORD
            by_x[x] += 1
        assert all(cnt <= 8 for cnt in by_x.values()), f"{case['name']}: slice > 8"
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    main()
