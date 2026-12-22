#!/usr/bin/env python3
from collections import deque
import itertools
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def bfs_farthest(start, adjacency, vertex_count):
    distance = [-1] * (vertex_count + 1)
    distance[start] = 0
    queue = deque([start])
    farthest_node = start
    farthest_dist = 0
    while queue:
        current = queue.popleft()
        next_dist = distance[current] + 1
        for neighbor in adjacency[current]:
            if distance[neighbor] == -1:
                distance[neighbor] = next_dist
                queue.append(neighbor)
                if next_dist > farthest_dist:
                    farthest_dist = next_dist
                    farthest_node = neighbor
    return farthest_node, farthest_dist


def tree_years_bfs(vertex_count, parents):
    if vertex_count <= 1:
        return 0
    adjacency = [[] for _ in range(vertex_count + 1)]
    for offset, parent in enumerate(parents):
        child = offset + 2
        adjacency[parent].append(child)
        adjacency[child].append(parent)
    end_a, _ = bfs_farthest(1, adjacency, vertex_count)
    _, diameter = bfs_farthest(end_a, adjacency, vertex_count)
    return (diameter + 1) // 2


def tree_years_all_pairs(vertex_count, parents):
    adjacency = [[] for _ in range(vertex_count + 1)]
    for offset, parent in enumerate(parents):
        child = offset + 2
        adjacency[parent].append(child)
        adjacency[child].append(parent)
    best = 0
    for start in range(1, vertex_count + 1):
        _, dist = bfs_farthest(start, adjacency, vertex_count)
        if dist > best:
            best = dist
    return (best + 1) // 2


def oracle(text):
    tokens = text.split()
    pos = 0
    total = len(tokens)
    out = []
    while pos < total:
        vertex_count = int(tokens[pos])
        pos += 1
        if vertex_count < 0:
            break
        if vertex_count <= 1:
            out.append("0")
            continue
        parents = [int(tokens[pos + k]) for k in range(vertex_count - 1)]
        pos += vertex_count - 1
        out.append(str(tree_years_bfs(vertex_count, parents)))
    return "\n".join(out) + ("\n" if out else "")


def fmt_case(vertex_count, parents):
    if not parents:
        return f"{vertex_count}\n"
    return f"{vertex_count}\n" + " ".join(map(str, parents)) + "\n"


def pack_cases(cases, terminator="-1\n"):
    return "".join(fmt_case(n, p) for n, p in cases) + terminator


def make_chain(n):
    return list(range(1, n))


def make_star(n, center=1):
    if center == 1:
        return [1] * (n - 1)
    parents = [1]
    for node in range(3, n + 1):
        parents.append(center if center < node else 1)
    return parents


def make_broom(hub_leaves, tail_len):
    parents = [1] * hub_leaves
    prev = 1
    next_node = hub_leaves + 2
    for _ in range(tail_len):
        parents.append(prev)
        prev = next_node
        next_node += 1
    return (hub_leaves + 1 + tail_len), parents


def make_off_root_double_chain(left_len, right_len):
    parents = [1]
    prev = 2
    next_node = 3
    for _ in range(left_len):
        parents.append(prev)
        prev = next_node
        next_node += 1
    prev = 2
    for _ in range(right_len):
        parents.append(prev)
        prev = next_node
        next_node += 1
    return (2 + left_len + right_len), parents


def make_dumbbell(left_leaves, bridge_len, right_leaves):
    parents = [1] * left_leaves
    prev = 1
    next_node = left_leaves + 2
    for _ in range(bridge_len):
        parents.append(prev)
        prev = next_node
        next_node += 1
    right_hub = prev
    for _ in range(right_leaves):
        parents.append(right_hub)
        next_node += 1
    return (1 + left_leaves + bridge_len + right_leaves), parents


def make_comb(spine_len):
    parents = []
    for k in range(2, spine_len + 1):
        parents.append(k - 1)
    for k in range(1, spine_len + 1):
        parents.append(k)
    return (2 * spine_len), parents


def make_spider(legs, leg_len):
    parents = []
    next_node = 2
    for _ in range(legs):
        prev = 1
        for _ in range(leg_len):
            parents.append(prev)
            prev = next_node
            next_node += 1
    return (1 + legs * leg_len), parents


def make_double_chain_from_root(n):
    return [1 if i <= 2 else i - 1 for i in range(1, n)]


def make_random_tree(rng, n, mode):
    if mode == 0:
        return [rng.randint(1, i) for i in range(1, n)]
    if mode == 1:
        return [rng.randint(max(1, i - 3), i) for i in range(1, n)]
    if mode == 2:
        return [rng.randint(1, min(i, 3)) for i in range(1, n)]
    if mode == 3:
        return [1 if i == 1 else (i - 1 if i > 2 and rng.random() < 0.7 else rng.randint(1, i)) for i in range(1, n)]
    return [(i + 1) // 2 if rng.random() < 0.6 else rng.randint(1, i) for i in range(1, n)]


def check_oracle():
    assert tree_years_bfs(6, [1, 2, 2, 4, 5]) == 2
    assert tree_years_bfs(7, [1, 1, 3, 3, 4, 4]) == 2
    assert tree_years_bfs(6, [1, 2, 2, 2, 2]) == 1
    assert tree_years_bfs(2, [1]) == 1
    assert tree_years_bfs(5, [1, 2, 3, 4]) == 2
    assert tree_years_bfs(4, [1, 2, 3]) == 2
    assert tree_years_bfs(8, [1, 2, 2, 3, 4, 5, 6]) == 3
    for n in range(2, 6):
        ranges = [range(1, i + 1) for i in range(1, n)]
        for parents in itertools.product(*ranges):
            assert tree_years_bfs(n, parents) == tree_years_all_pairs(n, parents)


def build_max_input():
    cases = []
    for k in range(60):
        n = 10000
        if k % 3 == 0:
            cases.append((n, make_chain(n)))
        elif k % 3 == 1:
            cases.append((n, make_double_chain_from_root(n)))
        else:
            parents = [1] + [i if i % 4 != 0 else max(1, i - 1) for i in range(2, n)]
            cases.append((n, parents))
    return pack_cases(cases)


def build_max_output():
    block = "2\n1\n" * 160000 + "-1\n"
    return block


def build_suite():
    check_oracle()
    max_input_text = build_max_input()
    max_output_text = build_max_output()
    max_input_target = len(max_input_text.encode("utf-8"))
    max_output_target = len(oracle(max_output_text).encode("utf-8"))

    suite = Suite(
        "IMPER",
        oracle,
        ROOT,
        level=2,
        min_random_seeds=32,
        max_input_bytes=max_input_target,
        max_output_bytes=max_output_target,
    )

    sample = "6\n1 2 2 4 5\n7\n1 1 3 3 4 4\n6\n1 2 2 2 2\n-1\n"
    suite.sample(sample)

    suite.add("02_tiny", "n2_pair", pack_cases([(2, [1]), (2, [1])]))
    suite.add("02_tiny", "n3_star_chain_n2", pack_cases([(3, [1, 1]), (3, [1, 2]), (2, [1])]))
    suite.add("02_tiny", "n4_star_and_chain", pack_cases([(4, [1, 1, 1]), (4, [1, 2, 3])]))

    suite.add("03_boundary", "min_and_max_n", pack_cases([
        (2, [1]),
        (10000, make_chain(10000)),
        (10000, make_star(10000, 1)),
        (9999, make_chain(9999)),
        (9998, make_chain(9998)),
    ]))
    suite.add("03_boundary", "star_center_2", pack_cases([
        (10000, make_star(10000, 2)),
        (9999, make_star(9999, 2)),
    ]))

    suite.add("04_structured", "classic_shapes", pack_cases([
        (500, [(i + 1) // 2 for i in range(1, 500)]),
        (500, make_double_chain_from_root(500)),
        make_comb(250),
        make_spider(5, 100),
        make_spider(4, 125),
        make_spider(3, 166),
        make_dumbbell(100, 50, 100),
        make_broom(200, 300),
        (1000, [1 if i % 2 == 1 else i for i in range(1, 1000)]),
        (1000, [(i + 2) // 3 for i in range(1, 1000)]),
    ]))
    suite.add("04_structured", "alternating_parity_chains", pack_cases([
        (n, make_chain(n)) for n in range(2, 60)
    ]))

    suite.add("05_adversarial", "worst_shapes", pack_cases([
        (10000, make_chain(10000)),
        make_off_root_double_chain(4998, 4998),
        make_off_root_double_chain(4999, 4997),
        make_comb(5000),
        make_dumbbell(2000, 5999, 2000),
        make_broom(5000, 4999),
        make_spider(2, 4999),
    ]))
    suite.add("05_adversarial", "large_stars_and_spiders", pack_cases([
        make_spider(10, 999),
        make_spider(99, 100),
        make_spider(3333, 3),
        (10000, make_star(10000, 1)),
        (10000, make_star(10000, 2)),
    ]))

    def make_random_block(rng, per_seed):
        cases = []
        for idx in range(per_seed):
            if idx < 150:
                n = rng.randint(2, 25)
            elif idx < 190:
                n = rng.randint(26, 80)
            else:
                n = rng.randint(81, 200)
            mode = idx % 5
            cases.append((n, make_random_tree(rng, n, mode)))
        return pack_cases(cases)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        for n in range(2, 7):
            ranges = [range(1, i + 1) for i in range(1, n)]
            cases = [(n, list(parents)) for parents in itertools.product(*ranges)]
            yield f"all_n{n}", pack_cases(cases)

    suite.exhaustive_cases(make_exhaustive)

    suite.add("08_max_input", "sixty_max_trees", max_input_text)
    suite.add("09_max_output", "many_tiny_trees", max_output_text)

    suite.add("10_format", "blank_and_spaces", (
        "\n  6  \n  1   2   2   4   5  \n\n\n"
        "7\n1  1\t3  3   4  4\n\n"
        "   6\n1 2 2 2 2   \n\n-1\n"
    ), raw=True)
    suite.add("10_format", "crlf", (
        "6\r\n1 2 2 4 5\r\n7\r\n1 1 3 3 4 4\r\n6\r\n1 2 2 2 2\r\n-1\r\n"
    ), raw=True)

    suite.add("11_state", "big_small_big_mix", pack_cases([
        (10000, make_chain(10000)),
        (2, [1]),
        (10000, make_star(10000, 1)),
        (3, [1, 1]),
        make_off_root_double_chain(4000, 4000),
        (4, [1, 2, 3]),
        (5000, make_chain(5000)),
        (2, [1]),
        (5000, make_star(5000, 2)),
    ]))
    suite.add("11_state", "repeated_identical", pack_cases([
        (100, make_chain(100)) for _ in range(25)
    ]))

    suite.add("12_numeric", "diameter_parity_edges", pack_cases([
        (2, [1]),
        (3, [1, 2]),
        (4, [1, 2, 3]),
        (5, [1, 2, 3, 4]),
        (6, [1, 2, 3, 4, 5]),
        (9997, make_chain(9997)),
        (9998, make_chain(9998)),
        (9999, make_chain(9999)),
        (10000, make_chain(10000)),
        (10000, make_star(10000, 1)),
        (10000, make_double_chain_from_root(10000)),
    ]))

    long_run_cases = []
    for k in range(55):
        kind = k % 4
        if kind == 0:
            long_run_cases.append((10000, make_chain(10000)))
        elif kind == 1:
            long_run_cases.append(make_comb(5000))
        elif kind == 2:
            long_run_cases.append(make_off_root_double_chain(4998, 4998))
        else:
            long_run_cases.append(make_dumbbell(1000, 7999, 1000))
    suite.add("13_long_run", "fifty_five_max_trees", pack_cases(long_run_cases))

    extreme_cases = [(10000, make_chain(10000)) for _ in range(45)]
    extreme_cases.extend((2, [1]) for _ in range(20000))
    extreme_cases.append(make_off_root_double_chain(4999, 4999))
    suite.add("14_extreme", "combined_max_size_and_count", pack_cases(extreme_cases))

    suite.add("15_envelope", "no_trailing_newline", (
        "6\n1 2 2 4 5\n7\n1 1 3 3 4 4\n6\n1 2 2 2 2\n-1"
    ), expected=oracle(sample), raw=True)
    suite.add("15_envelope", "leading_zeros_tabs_crlf", (
        "0006\r\n\t01\t02\t02\t04\t05  \r\n\r\n"
        "007\r\n01 01 03\n03 04 04\r\n"
        "06\r\n01 02 02 02 02\r\n-01"
    ), expected=oracle(sample), raw=True)
    suite.add("15_envelope", "multiline_split_parents", (
        "6\n1\n2\n2\n4\n5\n\t\n2\n1\n-1\n"
    ), raw=True)

    suite.add("16_recursion", "deep_chain_10000", pack_cases([
        (10000, make_chain(10000)),
    ]))
    suite.add("16_recursion", "deep_zigzag_10000", pack_cases([
        (10000, [1] + [i if i % 10 != 0 else i - 1 for i in range(2, 10000)]),
    ]))

    suite.add("17_memory", "max_n_varied_buffers", pack_cases([
        (10000, make_star(10000, 1)),
        (10000, make_double_chain_from_root(10000)),
        (10000, [(i + 1) // 2 for i in range(1, 10000)]),
        make_broom(4999, 5000),
    ]))

    suite.skip(
        "18_precision",
        "IMPER uses exact integer tree distances and ceiling division by 2 with no floating-point arithmetic.",
    )
    suite.skip(
        "19_collision",
        "IMPER indexes fortresses directly from 1 to N in flat arrays with no hash tables or associative maps.",
    )

    suite.add("20_heuristic_trap", "max_degree_fails", pack_cases([
        make_broom(50, 12),
        make_broom(1000, 200),
        make_broom(4000, 500),
    ]))
    suite.add("20_heuristic_trap", "root_depth_and_half_floor_fail", pack_cases([
        make_off_root_double_chain(5, 5),
        make_off_root_double_chain(10, 9),
        make_off_root_double_chain(400, 399),
        make_dumbbell(10, 15, 10),
        make_dumbbell(100, 1, 100),
    ]))

    return suite


if __name__ == "__main__":
    report = build_suite().write()
    print(
        f"IMPER suite level={report['suite_level']} cases={report['case_count']} "
        f"seeds={report['random_seed_count']} in={report['total_input_bytes']}B "
        f"out={report['total_output_bytes']}B"
    )
