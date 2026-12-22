#!/usr/bin/env python3
import itertools
import random
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

INT32_MIN = -2147483648
INT32_MAX = 2147483647
SAMPLE_INPUT = "2\n3 5\n6 5\n5 3\n7 3\n0\n"


def knight_distance_oracle(start_x, start_y, target_x, target_y):
    delta_x = abs(start_x - target_x)
    delta_y = abs(start_y - target_y)
    if delta_x < delta_y:
        delta_x, delta_y = delta_y, delta_x
    if delta_x == 1 and delta_y == 0:
        return 3
    if delta_x == 2 and delta_y == 2:
        return 4
    gap = delta_x - delta_y
    if delta_y > gap:
        return gap - 2 * ((gap - delta_y) // 3)
    return gap - 2 * ((gap - delta_y) // 4)


def min_cost_matching_spfa(cost_matrix):
    count = len(cost_matrix)
    source = 2 * count
    sink = source + 1
    vertex_count = sink + 1
    graph = [[] for _ in range(vertex_count)]

    def add_edge(src, dst, capacity, weight):
        graph[src].append([dst, capacity, weight, len(graph[dst])])
        graph[dst].append([src, 0, -weight, len(graph[src]) - 1])

    for i in range(count):
        add_edge(source, i, 1, 0)
        add_edge(count + i, sink, 1, 0)
        for j in range(count):
            add_edge(i, count + j, 1, cost_matrix[i][j])

    infinity = 1 << 62
    total_cost = 0
    for _ in range(count):
        dist = [infinity] * vertex_count
        in_queue = [False] * vertex_count
        prev_node = [-1] * vertex_count
        prev_edge = [-1] * vertex_count
        dist[source] = 0
        queue = deque([source])
        in_queue[source] = True
        while queue:
            node = queue.popleft()
            in_queue[node] = False
            base_dist = dist[node]
            for edge_index, edge in enumerate(graph[node]):
                neighbor, capacity, weight, _ = edge
                if capacity > 0:
                    candidate = base_dist + weight
                    if candidate < dist[neighbor]:
                        dist[neighbor] = candidate
                        prev_node[neighbor] = node
                        prev_edge[neighbor] = edge_index
                        if not in_queue[neighbor]:
                            queue.append(neighbor)
                            in_queue[neighbor] = True
        total_cost += dist[sink]
        cur = sink
        while cur != source:
            parent = prev_node[cur]
            edge_index = prev_edge[cur]
            edge = graph[parent][edge_index]
            rev_index = edge[3]
            edge[1] -= 1
            graph[cur][rev_index][1] += 1
            cur = parent
    return total_cost


def brute_force_matching(cost_matrix):
    count = len(cost_matrix)
    best = 1 << 62
    for perm in itertools.permutations(range(count)):
        total = 0
        for row_index, col_index in enumerate(perm):
            total += cost_matrix[row_index][col_index]
        if total < best:
            best = total
    return best


def verify_oracle():
    seen = {(0, 0): 0}
    bfs_queue = deque([(0, 0)])
    while bfs_queue:
        cur_x, cur_y = bfs_queue.popleft()
        cur_dist = seen[(cur_x, cur_y)]
        if cur_dist >= 16:
            continue
        for step_x, step_y in (
            (1, 2), (2, 1), (-1, 2), (-2, 1),
            (1, -2), (2, -1), (-1, -2), (-2, -1),
        ):
            nxt = (cur_x + step_x, cur_y + step_y)
            if nxt not in seen:
                seen[nxt] = cur_dist + 1
                bfs_queue.append(nxt)
    for dx in range(13):
        for dy in range(13):
            assert knight_distance_oracle(0, 0, dx, dy) == seen[(dx, dy)]
    assert knight_distance_oracle(0, 0, 1, 0) == 3
    assert knight_distance_oracle(0, 0, 2, 2) == 4
    assert knight_distance_oracle(INT32_MIN, INT32_MIN, INT32_MAX, INT32_MAX) == 2863311530
    sample_matrix = [
        [knight_distance_oracle(3, 5, 5, 3), knight_distance_oracle(3, 5, 7, 3)],
        [knight_distance_oracle(6, 5, 5, 3), knight_distance_oracle(6, 5, 7, 3)],
    ]
    assert min_cost_matching_spfa(sample_matrix) == brute_force_matching(sample_matrix) == 3


def oracle(text):
    tokens = text.split()
    pos = 0
    case_number = 0
    lines = []
    while pos < len(tokens):
        knight_count = int(tokens[pos])
        pos += 1
        if knight_count <= 0:
            break
        case_number += 1
        knights = []
        for _ in range(knight_count):
            coord_x = int(tokens[pos])
            coord_y = int(tokens[pos + 1])
            pos += 2
            knights.append((coord_x, coord_y))
        targets = []
        for _ in range(knight_count):
            coord_x = int(tokens[pos])
            coord_y = int(tokens[pos + 1])
            pos += 2
            targets.append((coord_x, coord_y))
        cost_matrix = [
            [
                knight_distance_oracle(kx, ky, tx, ty)
                for tx, ty in targets
            ]
            for kx, ky in knights
        ]
        answer = min_cost_matching_spfa(cost_matrix)
        lines.append(f"{case_number}. {answer}")
    return "\n".join(lines) + ("\n" if lines else "")


def format_case(knights, targets):
    assert len(knights) == len(targets)
    assert len(set(knights)) == len(knights)
    assert len(set(targets)) == len(targets)
    lines = [str(len(knights))]
    for coord_x, coord_y in knights:
        lines.append(f"{coord_x} {coord_y}")
    for coord_x, coord_y in targets:
        lines.append(f"{coord_x} {coord_y}")
    return "\n".join(lines)


def format_stream(cases):
    return "\n".join(format_case(knights, targets) for knights, targets in cases) + "\n0\n"


def distinct_points(rng, count, low, high):
    chosen = set()
    points = []
    while len(points) < count:
        point = (rng.randint(low, high), rng.randint(low, high))
        if point not in chosen:
            chosen.add(point)
            points.append(point)
    return points


def distinct_cluster(count, base_x, base_y, step_x, step_y):
    points = []
    for idx in range(count):
        points.append((base_x + (idx % 4) * step_x, base_y + (idx // 4) * step_y))
    return points


def make_random_stream(rng, case_total):
    cases = []
    for index in range(case_total):
        knight_count = rng.randint(1, 15)
        mode = index % 4
        if mode == 0:
            low, high = -6, 6
        elif mode == 1:
            low, high = -1000, 1000
        elif mode == 2:
            low, high = -1000000, 1000000
        else:
            low, high = INT32_MIN, INT32_MAX
        knights = distinct_points(rng, knight_count, low, high)
        targets = distinct_points(rng, knight_count, low, high)
        cases.append((knights, targets))
    return format_stream(cases)


def main():
    verify_oracle()
    suite = Suite(
        "ACPC10G",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=120000,
        max_output_bytes=3000,
    )
    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "same_square", format_stream([([(0, 0)], [(0, 0)])]))
    suite.add("02_tiny", "offset_1_0", format_stream([([(0, 0)], [(1, 0)])]))
    suite.add("02_tiny", "offset_0_1", format_stream([([(0, 0)], [(0, 1)])]))
    suite.add("02_tiny", "offset_1_1", format_stream([([(0, 0)], [(1, 1)])]))
    suite.add("02_tiny", "offset_2_0", format_stream([([(0, 0)], [(2, 0)])]))
    suite.add("02_tiny", "offset_2_1", format_stream([([(0, 0)], [(2, 1)])]))
    suite.add("02_tiny", "offset_2_2", format_stream([([(0, 0)], [(2, 2)])]))
    suite.add("02_tiny", "two_exact_match", format_stream([([(5, 5), (-5, -5)], [(-5, -5), (5, 5)])]))

    suite.add(
        "03_boundary",
        "int32_diagonal_pair",
        format_stream([
            ([(INT32_MIN, INT32_MIN)], [(INT32_MAX, INT32_MAX)]),
            ([(INT32_MAX, INT32_MIN)], [(INT32_MIN, INT32_MAX)]),
            ([(INT32_MIN, 0)], [(INT32_MAX, 0)]),
            ([(0, INT32_MIN)], [(0, INT32_MAX)]),
            ([(INT32_MIN, INT32_MIN)], [(INT32_MIN + 1, INT32_MIN)]),
            ([(INT32_MAX, INT32_MAX)], [(INT32_MAX - 2, INT32_MAX - 2)]),
        ]),
    )
    suite.add(
        "03_boundary",
        "max_n_unit_shift",
        format_stream([
            (distinct_cluster(15, 0, 0, 3, 3), distinct_cluster(15, 1, 0, 3, 3)),
            (distinct_cluster(15, -100, -100, 4, 4), distinct_cluster(15, -98, -98, 4, 4)),
        ]),
    )
    suite.add(
        "03_boundary",
        "int32_border_15",
        format_stream([
            (distinct_cluster(15, INT32_MIN, INT32_MIN, 1, 1), distinct_cluster(15, INT32_MAX - 10, INT32_MAX - 10, 1, 1)),
            (distinct_cluster(15, INT32_MAX - 10, INT32_MIN, 1, 1), distinct_cluster(15, INT32_MIN, INT32_MAX - 10, 1, 1)),
        ]),
    )

    line_knights = [(idx, 0) for idx in range(15)]
    line_targets_rev = [(14 - idx, 1) for idx in range(15)]
    diag_knights = [(idx, idx) for idx in range(15)]
    diag_targets = [(idx + 2, idx + 2) for idx in range(15)]
    grid_knights = [(idx // 5, idx % 5) for idx in range(15)]
    grid_targets = [(idx // 5 + 1, idx % 5 + 1) for idx in range(15)]
    suite.add(
        "04_structured",
        "lines_diagonals_grids",
        format_stream([
            (line_knights, line_targets_rev),
            (diag_knights, diag_targets),
            (grid_knights, grid_targets),
            (line_knights, [(idx, 0) for idx in range(15)]),
            (line_knights, [(idx + 7, 0) for idx in range(15)]),
            (diag_knights, [(idx, -idx) for idx in range(15)]),
        ]),
    )
    suite.add(
        "04_structured",
        "checkerboard_same_color",
        format_stream([
            ([(2 * idx, 2 * idx) for idx in range(15)], [(2 * idx, -2 * idx) for idx in range(15)]),
            ([(2 * idx, 0) for idx in range(15)], [(0, 2 * idx) for idx in range(15)]),
        ]),
    )
    suite.add(
        "04_structured",
        "shifted_copies_overlap",
        format_stream([
            ([(idx, 0) for idx in range(15)], [(idx + 3, 0) for idx in range(15)]),
            ([(0, idx) for idx in range(15)], [(0, idx + 1) for idx in range(15)]),
        ]),
    )

    trap_knights = [(idx * 4, 0) for idx in range(15)]
    trap_targets_10 = [(idx * 4 + 1, 0) for idx in range(15)]
    trap_targets_22 = [(idx * 4 + 2, 2) for idx in range(15)]
    parity_knights = [(2 * idx, 0) for idx in range(15)]
    parity_targets = [(2 * idx + 1, 0) for idx in range(15)]
    suite.add(
        "05_adversarial",
        "special_offset_clusters",
        format_stream([
            (trap_knights, trap_targets_10),
            (trap_knights, trap_targets_22),
            (parity_knights, parity_targets),
            (
                [(idx * 3, idx * 3) for idx in range(15)],
                [(idx * 3 + 2, idx * 3 + 2) for idx in range(15)],
            ),
            (
                [(idx, 0) for idx in range(15)],
                [(1000000000 - idx, 1000000000 - idx) for idx in range(15)],
            ),
        ]),
    )
    suite.add(
        "05_adversarial",
        "all_equal_cost_ring",
        format_stream([
            (
                [(idx * 10, 0) for idx in range(15)],
                [(idx * 10 + 1, 2) for idx in range(15)],
            ),
            (
                [(idx * 10, 0) for idx in range(15)],
                [(idx * 10 + 2, 2) for idx in range(15)],
            ),
        ]),
    )
    suite.add(
        "05_adversarial",
        "antipodal_interleaved",
        format_stream([
            (
                [(INT32_MIN + idx, INT32_MIN + idx) if idx % 2 == 0 else (INT32_MAX - idx, INT32_MAX - idx) for idx in range(15)],
                [(INT32_MAX - idx, INT32_MIN + idx) if idx % 2 == 0 else (INT32_MIN + idx, INT32_MAX - idx) for idx in range(15)],
            ),
        ]),
    )

    suite.random_cases(lambda rng, per_seed: make_random_stream(rng, 10), seeds=32, per_seed=10)

    exhaustive_cases = []
    for dx in range(5):
        for dy in range(5):
            exhaustive_cases.append(([(0, 0)], [(dx, dy)]))
    suite.add("07_exhaustive", "offsets_0_to_4", format_stream(exhaustive_cases))
    exhaustive_pairs = []
    for dx1, dy1 in ((0, 0), (1, 0), (2, 2)):
        for dx2, dy2 in ((1, 1), (2, 1), (3, 0)):
            exhaustive_pairs.append(([(0, 0), (4, 4)], [(dx1, dy1), (4 + dx2, 4 + dy2)]))
    suite.add("07_exhaustive", "small_pairs", format_stream(exhaustive_pairs))

    rng_max = random.Random(20261008)
    max_input_cases = [
        (
            distinct_points(rng_max, 15, INT32_MIN, INT32_MIN + 100000),
            distinct_points(rng_max, 15, INT32_MAX - 100000, INT32_MAX),
        )
        for _ in range(175)
    ]
    suite.add("08_max_input", "full_width_175_cases", format_stream(max_input_cases))

    rng_out = random.Random(20261009)
    max_output_cases = [
        (
            distinct_points(rng_out, 15, INT32_MIN, INT32_MIN + 10000),
            distinct_points(rng_out, 15, INT32_MAX - 10000, INT32_MAX),
        )
        for _ in range(210)
    ]
    suite.add("09_max_output", "many_max_distance_cases", format_stream(max_output_cases))

    format_text = (
        "\n  2  \n"
        "  3   5\n\n"
        "6\t5   \n"
        "5    3\n"
        "   7\t3\n"
        "\n"
        "1\n"
        "00000  -0000\n"
        "00001   00000\n"
        "  0  \n"
    )
    suite.add("10_format", "blank_lines_tabs_zeros", format_text)

    state_cases = []
    rng_state = random.Random(20261011)
    for size in (15, 1, 15, 2, 14, 1, 13, 3, 15, 1, 12, 4, 15):
        state_cases.append((
            distinct_points(rng_state, size, -50, 50),
            distinct_points(rng_state, size, -50, 50),
        ))
    suite.add("11_state", "alternating_sizes", format_stream(state_cases))

    suite.add(
        "12_numeric",
        "overflow_guard_sum",
        format_stream([
            (distinct_cluster(15, INT32_MIN, INT32_MIN, 1, 1), distinct_cluster(15, INT32_MAX - 10, INT32_MAX - 10, 1, 1)),
            (distinct_cluster(15, INT32_MIN, INT32_MAX - 10, 1, 1), distinct_cluster(15, INT32_MAX - 10, INT32_MIN, 1, 1)),
            ([(0, 0), (1, 0)], [(INT32_MIN, INT32_MIN), (INT32_MAX, INT32_MAX)]),
            ([(INT32_MIN, 0)], [(INT32_MAX, 0)]),
        ]),
    )

    rng_long = random.Random(20261013)
    long_run_cases = [
        (
            distinct_points(rng_long, 15, INT32_MIN, INT32_MAX),
            distinct_points(rng_long, 15, INT32_MIN, INT32_MAX),
        )
        for _ in range(180)
    ]
    suite.add("13_long_run", "random_180_max_n", format_stream(long_run_cases))

    extreme_cases = [
        (
            distinct_cluster(15, INT32_MIN, INT32_MIN, 1, 1),
            distinct_cluster(15, INT32_MAX - 3, INT32_MAX - 3, 1, 1),
        )
        for _ in range(10)
    ]
    suite.add("14_extreme", "antipodal_max_sum", format_stream(extreme_cases))

    envelope_text = (
        "00002\t\r\n"
        "00003\t00005  \r\n"
        "00006 00005\r\n"
        "00005\t00003\r\n"
        "00007 00003\r\n"
        "\r\n"
        "00001\r\n"
        "-00002147483648\t-00002147483648\r\n"
        "00002147483647\t00002147483647\r\n"
        "00000   \r\n"
    )
    suite.add("15_envelope", "crlf_tabs_leading_zeros", envelope_text, raw=True)

    suite.skip(
        "16_recursion",
        "Statement bounds N to at most 15 on an infinite board with no recursive tree or chain input structure",
    )
    suite.skip(
        "17_memory",
        "Statement bounds N to at most 15 knights and 15 targets so the full cost matrix holds only 225 entries",
    )
    suite.skip(
        "18_precision",
        "All coordinates and knight step counts are exact integers with no floating point or rounding in the statement",
    )
    suite.skip(
        "19_collision",
        "No hash table or keyed lookup is needed because each test case matches at most 15 knights to 15 targets",
    )

    greedy_trap_1 = ([(0, 0), (5, 0)], [(2, 1), (-100, 0)])
    greedy_trap_2 = ([(0, 0), (3, 1)], [(1, 0), (2, 1)])
    greedy_trap_3 = ([(0, 0), (10, 0)], [(2, 1), (-1000, 0)])
    greedy_trap_4 = ([(0, 0), (1, 1), (4, 1)], [(2, 1), (1, 0), (-100, 0)])
    suite.add("20_heuristic_trap", "greedy_nearest_and_manhattan", format_stream([greedy_trap_1, greedy_trap_2, greedy_trap_3, greedy_trap_4]))
    suite.add("20_heuristic_trap", "diagonal_vs_offset_2_2", format_stream([([(0, 0), (2, 2)], [(2, 2), (1, 1)]), ([(0, 0), (2, 1), (1, 2)], [(1, 0), (0, 1), (2, 2)])]))
    suite.add("20_heuristic_trap", "reverse_chain_escape", format_stream([([(0, 0), (4, 0), (8, 0)], [(2, 1), (6, 1), (-1000, 0)])]))

    suite.write()


if __name__ == "__main__":
    main()
