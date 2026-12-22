#!/usr/bin/env python3
import itertools
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_N = 10000
MAX_T = 10
MAX_INPUT_BYTES = 3 + MAX_T * (6 + sum(3 + len(str(i)) for i in range(1, MAX_N)))
MAX_OUTPUT_BYTES = MAX_T * len(f"{MAX_N - 1}\n")


def build_adj(city_count, ops):
    adj = [0] * city_count
    for step, (link_type, helper) in enumerate(ops):
        node = step + 1
        helper_idx = helper - 1
        if link_type == 1:
            mask = 1 << helper_idx
        elif link_type == 2:
            mask = adj[helper_idx]
        else:
            mask = adj[helper_idx] | (1 << helper_idx)
        adj[node] = mask
        bits = mask
        while bits:
            low = bits & -bits
            nbr = low.bit_length() - 1
            adj[nbr] |= 1 << node
            bits ^= low
    return adj


def brute_min_bomb(city_count, ops):
    adj = build_adj(city_count, ops)
    memo = {0: 0}

    def max_indep(available):
        cached = memo.get(available)
        if cached is not None:
            return cached
        pivot = (available & -available).bit_length() - 1
        without_pivot = available ^ (1 << pivot)
        best = max_indep(without_pivot)
        with_pivot = 1 + max_indep(without_pivot & ~adj[pivot])
        if with_pivot > best:
            best = with_pivot
        memo[available] = best
        return best

    return city_count - max_indep((1 << city_count) - 1)


def greedy_max_degree_vc(city_count, ops):
    adj = build_adj(city_count, ops)
    alive = (1 << city_count) - 1
    removed = 0
    while True:
        best_node = -1
        best_deg = 0
        rem = alive
        while rem:
            low = rem & -rem
            node = low.bit_length() - 1
            deg = (adj[node] & alive).bit_count()
            if deg > best_deg:
                best_deg = deg
                best_node = node
            rem ^= low
        if best_deg == 0:
            return removed
        alive ^= 1 << best_node
        removed += 1


def vertex_cover_dual(city_count, ops):
    cover_all = [1] * (city_count + 1)
    cover_leave = [0] * (city_count + 1)
    for idx in range(city_count - 1, 0, -1):
        link_type, helper = ops[idx - 1]
        node = idx + 1
        all_child = cover_all[node]
        leave_child = cover_leave[node]
        all_helper = cover_all[helper]
        leave_helper = cover_leave[helper]
        if link_type == 1:
            best_child = all_child if all_child < leave_child else leave_child
            cover_all[helper] = all_helper + best_child
            cover_leave[helper] = leave_helper + all_child
        elif link_type == 2:
            cover_all[helper] = all_helper + all_child
            best_child = all_child if all_child < leave_child else leave_child
            opt_one = leave_helper + best_child
            opt_two = all_helper + leave_child
            cover_leave[helper] = opt_one if opt_one < opt_two else opt_two
        else:
            cover_all[helper] = all_helper + all_child
            opt_one = leave_helper + all_child
            opt_two = all_helper + leave_child
            cover_leave[helper] = opt_one if opt_one < opt_two else opt_two
    return cover_all[1] if cover_all[1] < cover_leave[1] else cover_leave[1]


def solve_case(city_count, ops):
    if city_count <= 14:
        return brute_min_bomb(city_count, ops)
    return vertex_cover_dual(city_count, ops)


def oracle(text):
    tokens = text.split()
    pos = 0
    case_count = int(tokens[pos])
    pos += 1
    answers = []
    for _ in range(case_count):
        city_count = int(tokens[pos])
        pos += 1
        ops = []
        for _ in range(city_count - 1):
            link_type = int(tokens[pos])
            helper = int(tokens[pos + 1])
            pos += 2
            ops.append((link_type, helper))
        answers.append(str(solve_case(city_count, ops)))
    return "\n".join(answers) + "\n"


def format_cases(cases):
    lines = [str(len(cases))]
    for city_count, ops in cases:
        lines.append(str(city_count))
        for link_type, helper in ops:
            lines.append(f"{link_type} {helper}")
    return "\n".join(lines) + "\n"


def format_case(city_count, ops):
    return format_cases([(city_count, ops)])


def self_check():
    assert oracle("2\n2\n1 1\n3\n1 1\n3 1\n") == "1\n2\n"
    assert solve_case(1, []) == 0
    assert solve_case(2, [(1, 1)]) == 1
    assert solve_case(2, [(2, 1)]) == 0
    assert solve_case(2, [(3, 1)]) == 1
    assert solve_case(3, [(1, 1), (2, 1)]) == 1
    assert solve_case(4, [(1, 1), (1, 1), (2, 1)]) == 2
    assert solve_case(5, [(1, 1), (1, 1), (1, 1), (2, 1)]) == 2
    rng = random.Random(20261222)
    for _ in range(500):
        city_count = rng.randint(1, 12)
        ops = [(rng.randint(1, 3), rng.randint(1, idx + 1)) for idx in range(city_count - 1)]
        assert brute_min_bomb(city_count, ops) == vertex_cover_dual(city_count, ops)
    trap_ops = [
        (1, 1), (1, 1), (1, 1), (1, 1),
        (1, 2), (1, 2),
        (1, 3), (1, 3),
        (1, 4), (1, 4),
        (1, 5), (1, 5),
    ]
    assert greedy_max_degree_vc(13, trap_ops) == 5
    assert brute_min_bomb(13, trap_ops) == 4


def build_greedy_trap_chain(copies):
    ops = []
    for block in range(copies):
        base = block * 13 + 1
        if block > 0:
            ops.append((1, base - 1))
        for _ in range(4):
            ops.append((1, base))
        for offset in range(1, 5):
            ops.append((1, base + offset))
            ops.append((1, base + offset))
    return 13 * copies, ops


def build_suite():
    self_check()
    suite = Suite(
        "MYQ9",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("2\n2\n1 1\n3\n1 1\n3 1\n")

    suite.add("02_tiny", "n1", format_case(1, []))
    suite.add("02_tiny", "n2_pendant", format_case(2, [(1, 1)]))
    suite.add("02_tiny", "n2_false_twin", format_case(2, [(2, 1)]))
    suite.add("02_tiny", "n2_true_twin", format_case(2, [(3, 1)]))
    suite.add("02_tiny", "n3_path_false_twin", format_case(3, [(1, 1), (2, 1)]))
    suite.add("02_tiny", "n3_empty", format_case(3, [(2, 1), (2, 2)]))
    suite.add("02_tiny", "n3_star", format_case(3, [(1, 1), (1, 1)]))
    suite.add("02_tiny", "n3_pendant_true_twin", format_case(3, [(1, 1), (3, 2)]))

    suite.add("03_boundary", "t10_all_n1", format_cases([(1, []) for _ in range(10)]))
    suite.add("03_boundary", "t1_max_n_c1", format_case(MAX_N, [(1, 1) for _ in range(MAX_N - 1)]))
    suite.add("03_boundary", "t1_max_n_ci", format_case(MAX_N, [(1, i) for i in range(1, MAX_N)]))
    suite.add("03_boundary", "t1_max_n_type2_c1", format_case(MAX_N, [(2, 1) for _ in range(MAX_N - 1)]))
    suite.add("03_boundary", "t1_max_n_type3_ci", format_case(MAX_N, [(3, i) for i in range(1, MAX_N)]))
    suite.add(
        "03_boundary",
        "mixed_extremes",
        format_cases([
            (1, []),
            (2, [(1, 1)]),
            (2, [(2, 1)]),
            (2, [(3, 1)]),
            (MAX_N, [(1, 1) for _ in range(MAX_N - 1)]),
            (MAX_N, [(2, i) for i in range(1, MAX_N)]),
            (MAX_N, [(3, 1) for _ in range(MAX_N - 1)]),
            (1, []),
            (100, [(1, i) for i in range(1, 100)]),
            (100, [(3, 1) for _ in range(99)]),
        ]),
    )

    suite.add("04_structured", "path_1000", format_case(1000, [(1, i) for i in range(1, 1000)]))
    suite.add("04_structured", "star_1000", format_case(1000, [(1, 1) for _ in range(999)]))
    suite.add("04_structured", "clique_1000", format_case(1000, [(3, 1) for _ in range(999)]))
    suite.add("04_structured", "independent_1000", format_case(1000, [(2, 1) for _ in range(999)]))
    biclique_ops = [(1, 1)] * 500 + [(2, 1)] * 499
    suite.add("04_structured", "biclique_500_500", format_case(1000, biclique_ops))
    suite.add("04_structured", "alt_123_c1", format_case(1000, [((i % 3) + 1, 1) for i in range(999)]))
    suite.add("04_structured", "alt_123_ci", format_case(1000, [((i % 3) + 1, i + 1) for i in range(999)]))
    suite.add("04_structured", "alt_23_ci", format_case(1000, [(2 if i % 2 == 0 else 3, i + 1) for i in range(999)]))
    suite.add(
        "04_structured",
        "block_phases",
        format_case(
            1200,
            [(1, 1)] * 300 + [(2, 1)] * 300 + [(3, 1)] * 300 + [(1, 601 + (i % 300)) for i in range(299)],
        ),
    )

    suite.add("05_adversarial", "deep_pendant_chain", format_case(MAX_N, [(1, 1 if i == 1 else i - 1) for i in range(1, MAX_N)]))
    suite.add("05_adversarial", "deep_false_twin_chain", format_case(MAX_N, [(2, i) for i in range(1, MAX_N)]))
    suite.add("05_adversarial", "deep_true_twin_chain", format_case(MAX_N, [(3, 1 if i == 1 else i - 1) for i in range(1, MAX_N)]))
    suite.add(
        "05_adversarial",
        "half_star_half_twins",
        format_case(MAX_N, [(1, 1)] * 4999 + [(2 if i % 2 == 0 else 3, (i % 5000) + 1) for i in range(5000)]),
    )
    suite.add(
        "05_adversarial",
        "layered_twin_pendant",
        format_case(MAX_N, [((i % 3) + 1, max(1, i // 2)) for i in range(1, MAX_N)]),
    )
    suite.add(
        "05_adversarial",
        "binary_tree_plus_twins",
        format_case(MAX_N, [(1 if i % 3 == 0 else (2 if i % 3 == 1 else 3), (i + 1) // 2) for i in range(1, MAX_N)]),
    )

    def make_random_block(rng, per_seed):
        cases = []
        small_count = 5
        for _ in range(small_count):
            city_count = rng.randint(2, 12)
            ops = [(rng.randint(1, 3), rng.randint(1, i + 1)) for i in range(city_count - 1)]
            cases.append((city_count, ops))
        remaining = max(5, per_seed - sum(c[0] for c in cases))
        big_count = 5
        for idx in range(big_count):
            if idx == big_count - 1:
                city_count = min(MAX_N, max(2, remaining))
            elif idx % 2 == 0:
                city_count = rng.randint(20, 400)
            else:
                city_count = rng.randint(10, 60)
            mode = rng.randint(0, 3)
            ops = []
            for step in range(1, city_count):
                if mode == 0:
                    helper = rng.randint(1, step)
                    link_type = rng.randint(1, 3)
                elif mode == 1:
                    helper = rng.randint(max(1, step - 3), step)
                    link_type = rng.choice([1, 2, 3])
                elif mode == 2:
                    helper = rng.randint(1, min(step, 5))
                    link_type = rng.choice([1, 2, 3])
                else:
                    helper = rng.randint(1, step)
                    link_type = rng.choice([1, 1, 2, 3])
                ops.append((link_type, helper))
            cases.append((city_count, ops))
            remaining = max(2, remaining - city_count)
        return format_cases(cases)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        all_cases = [(1, [])]
        for n in (2, 3, 4):
            choices = []
            for step in range(1, n):
                choices.append([(link_type, helper) for link_type in (1, 2, 3) for helper in range(1, step + 1)])
            for seq in itertools.product(*choices):
                all_cases.append((n, list(seq)))
        items = []
        for idx in range(0, len(all_cases), 10):
            batch = all_cases[idx : idx + 10]
            items.append((f"batch{idx // 10:02d}", format_cases(batch)))
        return items

    suite.exhaustive_cases(make_exhaustive)

    max_input_ops = [(1 if i % 3 == 0 else (2 if i % 3 == 1 else 3), i) for i in range(1, MAX_N)]
    suite.add("08_max_input", "t10_n10000_ci", format_cases([(MAX_N, max_input_ops) for _ in range(MAX_T)]))
    suite.add(
        "09_max_output",
        "t10_n10000_clique",
        format_cases([(MAX_N, [(3, 1) for _ in range(MAX_N - 1)]) for _ in range(MAX_T)]),
    )

    suite.add(
        "10_format",
        "blank_lines_and_spaces",
        "\n  3  \n\n  2\n   1   1  \n\n 3 \n 1  1 \n 3  1 \n\n 4 \n  2  1 \n  1  2 \n  3  2 \n",
    )
    suite.add("10_format", "crlf", "2\r\n2\r\n1 1\r\n3\r\n1 1\r\n3 1\r\n", raw=False)

    suite.add(
        "11_state",
        "repeated_alternating_sizes",
        format_cases([
            (1, []),
            (1000, [(3, 1) for _ in range(999)]),
            (1, []),
            (1000, [(2, 1) for _ in range(999)]),
            (500, [(1, i) for i in range(1, 500)]),
            (500, [(1, 1) for _ in range(499)]),
            (1, []),
            (500, [(3, i) for i in range(1, 500)]),
            (2, [(2, 1)]),
            (1000, [((i % 3) + 1, i) for i in range(1, 1000)]),
        ]),
    )

    suite.add(
        "12_numeric",
        "zero_and_max_answers",
        format_cases([
            (1, []),
            (MAX_N, [(2, 1) for _ in range(MAX_N - 1)]),
            (MAX_N, [(3, 1) for _ in range(MAX_N - 1)]),
            (MAX_N, [(1, 1) for _ in range(MAX_N - 1)]),
            (MAX_N, [(1, i) for i in range(1, MAX_N)]),
            (MAX_N - 1, [(3, i) for i in range(1, MAX_N - 1)]),
            (MAX_N - 1, [(2, i) for i in range(1, MAX_N - 1)]),
            (2, [(1, 1)]),
            (2, [(2, 1)]),
            (2, [(3, 1)]),
        ]),
    )

    suite.add(
        "13_long_run",
        "t10_n10000_alt_chain",
        format_cases([(MAX_N, [((i + 1) % 3 + 1, i) for i in range(1, MAX_N)]) for _ in range(MAX_T)]),
    )
    rng_lr = random.Random(20269999)
    long_run_cases = [
        (MAX_N, [(rng_lr.randint(1, 3), rng_lr.randint(1, i)) for i in range(1, MAX_N)])
        for _ in range(MAX_T)
    ]
    suite.add("13_long_run", "t10_n10000_random_dense", format_cases(long_run_cases))

    suite.add(
        "14_extreme",
        "t10_n10000_ci_type3",
        format_cases([(MAX_N, [(3, i) for i in range(1, MAX_N)]) for _ in range(MAX_T)]),
    )

    suite.add("15_envelope", "no_trailing_nl", "2\n2\n1 1\n3\n1 1\n3 1", expected="1\n2\n", raw=True)
    suite.add("15_envelope", "leading_zeros_tabs", "\t0002\t\n\n0002 \n01\t0001 \n0003\n 01 0001\n03\t0001  \n", expected="1\n2\n", raw=True)
    suite.add("15_envelope", "crlf_no_final_nl", "2\r\n\r\n02\r\n01 01\r\n\r\n03\r\n01 01\r\n02 01", expected="1\n1\n", raw=True)

    suite.add(
        "16_recursion",
        "t10_depth_10000_chain",
        format_cases([(MAX_N, [(1, i) for i in range(1, MAX_N)]) for _ in range(MAX_T)]),
    )
    suite.add(
        "17_memory",
        "t10_n10000_complete_graph",
        format_cases([(MAX_N, [(3, 1 if i % 2 == 1 else 2) for i in range(1, MAX_N)]) for _ in range(MAX_T)]),
    )

    suite.skip("18_precision", "MYQ9 uses exact integer city counts with no floating-point values, division, or rounding.")
    suite.skip("19_collision", "MYQ9 indexes cities densely from 1 to n with no hash containers or arbitrary keys.")

    trap_n, trap_ops = build_greedy_trap_chain(700)
    suite.add("20_heuristic_trap", "greedy_vc_tree_chain", format_case(trap_n, trap_ops))
    suite.add(
        "20_heuristic_trap",
        "greedy_vc_small_and_biclique",
        format_cases([
            (13, [(1, 1), (1, 1), (1, 1), (1, 1), (1, 2), (1, 2), (1, 3), (1, 3), (1, 4), (1, 4), (1, 5), (1, 5)]),
            (8, [(1, 1), (1, 1), (1, 1), (2, 1), (1, 2), (1, 3), (1, 4)]),
            (10, [(1, 1), (1, 2), (1, 3), (1, 2), (1, 3), (1, 4), (1, 5), (1, 4), (1, 5)]),
        ]),
    )
    suite.add(
        "20_heuristic_trap",
        "false_twin_vs_true_twin_trap",
        format_case(
            1000,
            [(1, 1)] * 200
            + [(2, 1)] * 100
            + [(3, 1)] * 100
            + [(1, 201 + (i % 100)) for i in range(300)]
            + [(1, 301 + (i % 100)) for i in range(299)],
        ),
    )

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, "
        f"in={report['max_input_bytes']}/{MAX_INPUT_BYTES}B, "
        f"out={report['max_output_bytes']}/{MAX_OUTPUT_BYTES}B"
    )


if __name__ == "__main__":
    build_suite()
