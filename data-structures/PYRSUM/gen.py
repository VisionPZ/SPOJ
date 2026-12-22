#!/usr/bin/env python3
from bisect import bisect_left
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_COL = 1_000_000
MAX_T = 20
MAX_N = 1_000
MAX_INPUT_BYTES = 20 * (5 + 1000 * 21) + 3
MAX_OUTPUT_BYTES = 20 * (960 * 15) + 19

SAMPLE = (
    "4\n"
    "3\n"
    "build 5 3\n"
    "build 6 5\n"
    "count 4 7\n"
    "2\n"
    "build 200 99\n"
    "count 151 151\n"
    "4\n"
    "build 2 1\n"
    "count 1 1\n"
    "count 2 2\n"
    "count 1 2\n"
    "6\n"
    "build 5000 3999\n"
    "count 1 10000\n"
    "build 2 1\n"
    "build 3 1\n"
    "count 2 2\n"
    "count 2 3\n"
)


class Fenwick:
    def __init__(self, size):
        self.size = size
        self.tree = [0] * (size + 2)

    def add(self, index, delta):
        tree = self.tree
        size = self.size
        while index <= size:
            tree[index] += delta
            index += index & -index

    def range_add(self, left_idx, right_idx, delta):
        if left_idx <= right_idx:
            self.add(left_idx, delta)
            self.add(right_idx + 1, -delta)

    def prefix(self, index):
        total = 0
        tree = self.tree
        while index > 0:
            total += tree[index]
            index -= index & -index
        return total


def solve_case_fenwick(ops):
    coords = set()
    for op, first, second in ops:
        if op == "build":
            height = (second + 1) // 2
            left_edge = first - height + 1
            right_edge = first + height - 1
            coords.add(left_edge)
            coords.add(first)
            coords.add(first + 1)
            coords.add(right_edge)
            coords.add(right_edge + 1)
        else:
            coords.add(first - 1)
            coords.add(second)
    if not coords:
        return []
    ordered = sorted(coords)
    size = len(ordered)
    index_of = {value: idx + 1 for idx, value in enumerate(ordered)}
    bit2 = Fenwick(size)
    bit1 = Fenwick(size)
    bit0 = Fenwick(size)

    def add_linear(seg_left, seg_right, slope, intercept):
        if seg_left > seg_right:
            return
        left_idx = index_of[seg_left]
        right_idx = index_of[seg_right]
        d2 = slope
        d1 = slope + 2 * intercept
        prev = seg_left - 1
        d0 = -2 * intercept * prev - slope * prev * seg_left
        bit2.range_add(left_idx, right_idx, d2)
        bit1.range_add(left_idx, right_idx, d1)
        bit0.range_add(left_idx, right_idx, d0)
        if right_idx < size:
            tail_const = (
                slope * (seg_right * (seg_right + 1) - prev * seg_left)
                + 2 * intercept * (seg_right - seg_left + 1)
            )
            bit0.add(right_idx + 1, tail_const)

    def eval_prefix(col):
        idx = bisect_left(ordered, col)
        if idx >= size or ordered[idx] != col:
            return 0
        pos = idx + 1
        twice = bit2.prefix(pos) * col * col + bit1.prefix(pos) * col + bit0.prefix(pos)
        return twice // 2

    results = []
    for op, first, second in ops:
        if op == "build":
            height = (second + 1) // 2
            left_edge = first - height + 1
            right_edge = first + height - 1
            add_linear(left_edge, first, 1, 1 - left_edge)
            add_linear(first + 1, right_edge, -1, right_edge + 1)
        else:
            if first > second:
                results.append("0")
            else:
                results.append(str(eval_prefix(second) - eval_prefix(first - 1)))
    return results


def solve_case_bruteforce(ops):
    columns = {}
    results = []
    for op, first, second in ops:
        if op == "build":
            height = (second + 1) // 2
            for col in range(first - height + 1, first + height):
                columns[col] = columns.get(col, 0) + (height - abs(col - first))
        else:
            total = 0
            for col in range(first, second + 1):
                total += columns.get(col, 0)
            results.append(str(total))
    return results


def oracle(text):
    tokens = text.split()
    pos = 0
    test_count = int(tokens[pos])
    pos += 1
    blocks = []
    for _ in range(test_count):
        op_count = int(tokens[pos])
        pos += 1
        ops = []
        for _ in range(op_count):
            kind = tokens[pos].lower()
            first = int(tokens[pos + 1])
            second = int(tokens[pos + 2])
            pos += 3
            ops.append((kind, first, second))
        blocks.append("".join(f"{val}\n" for val in solve_case_fenwick(ops)))
    return "\n".join(blocks)


def format_input(cases):
    lines = [str(len(cases))]
    for ops in cases:
        lines.append(str(len(ops)))
        for kind, first, second in ops:
            lines.append(f"{kind} {first} {second}")
    return "\n".join(lines) + "\n"


def verify_oracle():
    assert oracle(SAMPLE) == "12\n\n1\n\n0\n1\n1\n\n4000000\n1\n2\n"
    rng = random.Random(42)
    for _ in range(25):
        ops = []
        for _ in range(40):
            if rng.random() < 0.5:
                center = rng.randint(5, 95)
                max_h = min(center, 100 - center + 1, 10)
                height = rng.randint(1, max_h)
                ops.append(("build", center, 2 * height - 1))
            else:
                left = rng.randint(1, 100)
                right = rng.randint(left, 100)
                ops.append(("count", left, right))
        assert solve_case_fenwick(ops) == solve_case_bruteforce(ops)


def random_pyramid(rng, low=1, high=MAX_COL):
    center = rng.randint(low, high)
    max_h = min(center - low + 1, high - center + 1)
    height = rng.randint(1, max_h)
    return ("build", center, 2 * height - 1)


def make_random_block(rng, per_seed):
    test_count = 4
    ops_per_case = max(1, per_seed // test_count)
    cases = []
    for mode in range(test_count):
        ops = []
        if mode == 0:
            for _ in range(ops_per_case):
                if rng.random() < 0.5:
                    ops.append(random_pyramid(rng, 1, 40))
                else:
                    left = rng.randint(1, 40)
                    right = rng.randint(left, 40)
                    ops.append(("count", left, right))
        elif mode == 1:
            for _ in range(ops_per_case):
                if rng.random() < 0.55:
                    ops.append(random_pyramid(rng, 1, 5000))
                else:
                    left = rng.randint(1, 5000)
                    right = rng.randint(left, 5000)
                    ops.append(("count", left, right))
        elif mode == 2:
            for _ in range(ops_per_case):
                if rng.random() < 0.5:
                    ops.append(random_pyramid(rng, 1, MAX_COL))
                else:
                    left = rng.randint(1, MAX_COL)
                    right = rng.randint(left, MAX_COL)
                    ops.append(("count", left, right))
        else:
            for _ in range(ops_per_case):
                if rng.random() < 0.45:
                    center = rng.randint(400_000, 600_000)
                    max_h = min(center, MAX_COL - center + 1)
                    height = rng.randint(max(1, max_h // 2), max_h)
                    ops.append(("build", center, 2 * height - 1))
                else:
                    left = rng.randint(1, 500_000)
                    right = rng.randint(500_000, MAX_COL)
                    ops.append(("count", left, right))
        cases.append(ops)
    return format_input(cases)


def make_exhaustive():
    items = []
    idx = 0
    for center in range(1, 4):
        for width in (1, 3):
            if center - width // 2 < 1 or center + width // 2 > 4:
                continue
            for left in range(1, 5):
                for right in range(left, 5):
                    ops = [("build", center, width), ("count", left, right)]
                    items.append((f"e{idx:02d}", format_input([ops])))
                    idx += 1
    return items


def build_suite():
    verify_oracle()
    suite = Suite(
        "PYRSUM",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )
    suite.sample(SAMPLE)

    suite.add("02_tiny", "single_count_zero", format_input([[("count", 1, 1)]]))
    suite.add("02_tiny", "single_build_count", format_input([[("build", 10, 1), ("count", 10, 10)]]))
    suite.add("02_tiny", "build_only", format_input([[("build", 5, 3)]]))
    suite.add("02_tiny", "two_disjoint", format_input([[("build", 1, 1), ("build", 3, 1), ("count", 2, 2), ("count", 1, 3)]]))

    suite.add("03_boundary", "col_edges", format_input([[
        ("build", 1, 1),
        ("build", MAX_COL, 1),
        ("count", 1, 1),
        ("count", 2, MAX_COL - 1),
        ("count", MAX_COL, MAX_COL),
        ("count", 1, MAX_COL),
    ]]))
    suite.add("03_boundary", "max_odd_width", format_input([[
        ("build", 500_000, 999_999),
        ("count", 1, 1),
        ("count", 500_000, 500_000),
        ("count", 999_999, 999_999),
        ("count", 1_000_000, 1_000_000),
        ("count", 1, 1_000_000),
    ]]))
    suite.add("03_boundary", "shifted_max_width", format_input([[
        ("build", 500_001, 999_999),
        ("count", 1, 1),
        ("count", 2, 2),
        ("count", 500_001, 500_001),
        ("count", 1_000_000, 1_000_000),
        ("count", 1, 1_000_000),
    ]]))
    suite.add("03_boundary", "adjacent_spans", format_input([[
        ("build", 10, 19),
        ("build", 29, 19),
        ("count", 19, 20),
        ("count", 1, 38),
        ("count", 10, 29),
    ]]))

    suite.add("04_structured", "same_center_growing", format_input([[
        ("build", 1000, 2 * k + 1) for k in range(50)
    ] + [("count", 950 + k, 1050 - k) for k in range(50)]]))
    suite.add("04_structured", "same_center_shrinking", format_input([[
        ("build", 1000, 2 * (49 - k) + 1) for k in range(50)
    ] + [("count", 950, 1000), ("count", 1000, 1050), ("count", 1001, 1049)]]))
    suite.add("04_structured", "alternating_sides", format_input([[
        ("build", 100 + k * 2 if k % 2 == 0 else MAX_COL - 100 - k * 2, 199) for k in range(80)
    ] + [("count", 1, 5000), ("count", MAX_COL - 5000, MAX_COL), ("count", 5000, MAX_COL - 5000)]]))
    suite.add("04_structured", "identical_stacked", format_input([[
        ("build", 500, 999) for _ in range(100)
    ] + [("count", 1, 500), ("count", 501, 999), ("count", 1, 1000)]]))

    adv_ops = [("build", 500_000, 999_999) for _ in range(500)]
    for k in range(500):
        adv_ops.append(("count", 100 + k * 200, 999_900 - k * 200))
    suite.add("05_adversarial", "half_build_half_interior", format_input([adv_ops]))
    adv_disjoint = [("build", 10 + k * 20, 19) for k in range(500)]
    for k in range(500):
        adv_disjoint.append(("count", 10 + k * 20, 15 + k * 20))
    suite.add("05_adversarial", "many_disjoint_queries", format_input([adv_disjoint]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)
    suite.exhaustive_cases(make_exhaustive)

    max_in_cases = [[("count", 100_000, 1_000_000) for _ in range(MAX_N)] for _ in range(MAX_T)]
    suite.add("08_max_input", "all_long_counts", format_input(max_in_cases))
    max_in_builds = [[("build", 500_000, 999_999) for _ in range(MAX_N)] for _ in range(MAX_T)]
    suite.add("08_max_input", "all_long_builds", format_input(max_in_builds))

    max_out_case = [("build", 500_000, 999_999) for _ in range(40)] + [
        ("count", 1, MAX_COL) for _ in range(MAX_N - 40)
    ]
    suite.add("09_max_output", "forty_max_builds", format_input([max_out_case for _ in range(MAX_T)]))

    suite.add(
        "10_format",
        "extra_blank_and_spaces",
        "  2 \n\n  3  \n  build   5   3  \n\n  build  6  5\n  count   4  7  \n\n  2\n  build 2 1\n  count 1 2\n",
    )
    suite.add(
        "10_format",
        "uppercase_and_spaces",
        "2\n  2\nBUILD 10 5\nCOUNT 8 12\n  2\nBuild 5 3\nCount 4 6\n",
    )

    suite.add("11_state", "repeated_then_empty", format_input([
        [("build", 500, 999), ("count", 1, 1000)],
        [("count", 1, 1000)],
        [("build", 500, 999), ("count", 1, 1000)],
        [("count", 1, 1000), ("build", 2, 3), ("count", 1, 3)],
        [("count", 1, 1000)],
    ]))
    suite.add("11_state", "many_small_resets", format_input([
        [("build", 10 + i, 1), ("count", 1, 40)] for i in range(MAX_T)
    ]))

    num_case_a = [("build", 500_000, 999_999) for _ in range(995)] + [
        ("count", 1, 1_000_000),
        ("count", 1, 500_000),
        ("count", 500_001, 999_999),
        ("count", 500_000, 500_000),
        ("count", 1_000_000, 1_000_000),
    ]
    num_case_b = [("build", 500_001, 999_999) for _ in range(998)] + [
        ("count", 1, 1_000_000),
        ("count", 2, 1_000_000),
    ]
    suite.add("12_numeric", "max_64bit_sums", format_input([num_case_a, num_case_b]))

    long_case = []
    for k in range(500):
        long_case.append(("build", 500_000 + (k % 2), 999_999))
    for k in range(500):
        long_case.append(("count", 1000 + k * 500, 999_000 - k * 500))
    suite.add("13_long_run", "twenty_worst_cases", format_input([long_case for _ in range(MAX_T)]))

    extreme_cases = []
    for t_idx in range(MAX_T):
        ops = []
        for k in range(40):
            ops.append(("build", 500_000 + ((k + t_idx) % 2), 999_999))
        for k in range(MAX_N - 40):
            if k % 3 == 0:
                ops.append(("count", 1, MAX_COL))
            elif k % 3 == 1:
                ops.append(("count", 1 + (k % 100), 500_000 + (k % 100)))
            else:
                ops.append(("count", 500_000 - (k % 100), MAX_COL - (k % 100)))
        extreme_cases.append(ops)
    suite.add("14_extreme", "combined_maxima", format_input(extreme_cases))

    env_crlf = "2\r\n3\r\nbuild 0005\t0003 \r\nbuild 6 5\r\ncount 04 07\r\n2\r\nbuild 2 1\r\ncount 1 2"
    suite.add("15_envelope", "crlf_tabs_leading_zeros_no_eof", env_crlf, raw=True, expected=oracle(env_crlf))
    env_blank = "\n\n2\n\n  3\n\tbuild\t5\t3  \n  build 6 5\t\n\tcount\t4\t7\n\n2\nbuild 10 5\ncount 8 12"
    suite.add("15_envelope", "leading_blanks_no_eof", env_blank, raw=True, expected=oracle(env_blank))

    suite.skip(
        "16_recursion",
        "Flat build and count command list has no tree, graph, or recursive structure anywhere in the statement.",
    )
    mem_cases = [[("build", 500_000 + (k % 2), 999_999 - 2 * (k % 50)) for k in range(MAX_N - 1)] + [("count", 1, MAX_COL)] for _ in range(MAX_T)]
    suite.add("17_memory", "max_builds_storage", format_input(mem_cases))
    suite.skip(
        "18_precision",
        "Every pyramid width is odd so heights and block counts are exact integers with no floating-point operations.",
    )
    suite.skip(
        "19_collision",
        "Operations are stored in fixed flat arrays indexed sequentially without any hash table or key lookup container.",
    )
    suite.skip(
        "20_heuristic_trap",
        "Range block counting has a unique exact sum with no optimization choice, greedy rule, or heuristic decision.",
    )

    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    build_suite()
