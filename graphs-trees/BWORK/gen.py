#!/usr/bin/env python3
from __future__ import annotations

import itertools
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_T = 2500
MAX_N = 79

SAMPLE_INPUT = """3
3 3 1 2
6 4 5 6 1 3 2
5 3 4 5 2 1
"""

SAMPLE_OUTPUT = """Case #1:
+-o
|
o+
 |
 o
Case #2:
+--o+
|   |
o-+ o+
  |  |
 +o  o
 |
 o
Case #3:
 +o+
 | |
+o o+
|   |
o   o
"""


class Node:
    __slots__ = ("key", "left", "right")

    def __init__(self, key: int) -> None:
        self.key = key
        self.left: Node | None = None
        self.right: Node | None = None


def insert_bst(root: Node | None, key: int) -> Node:
    if root is None:
        return Node(key)
    cur = root
    while True:
        if key < cur.key:
            if cur.left is None:
                cur.left = Node(key)
                return root
            cur = cur.left
        else:
            if cur.right is None:
                cur.right = Node(key)
                return root
            cur = cur.right


def render_case_grid(perm: list[int], verify_geometry: bool = False) -> list[str]:
    n = len(perm)
    assert 1 <= n <= MAX_N
    assert sorted(perm) == list(range(1, n + 1))
    root: Node | None = None
    for key in perm:
        root = insert_bst(root, key)
    assert root is not None

    max_depth = 0
    stack: list[tuple[Node, int]] = [(root, 0)]
    node_entries: list[tuple[Node, int]] = []
    while stack:
        node, d = stack.pop()
        if d > max_depth:
            max_depth = d
        node_entries.append((node, d))
        if node.left is not None:
            stack.append((node.left, d + 1))
        if node.right is not None:
            stack.append((node.right, d + 1))

    height = 2 * max_depth + 1
    grid = [[" "] * n for _ in range(height)]

    for node, d in node_entries:
        r = 2 * d
        c = node.key - 1
        assert grid[r][c] == " "
        grid[r][c] = "o"
        if node.left is not None:
            lc = node.left.key - 1
            assert grid[r][lc] == " "
            grid[r][lc] = "+"
            for mid in range(lc + 1, c):
                assert grid[r][mid] == " "
                grid[r][mid] = "-"
            assert grid[r + 1][lc] == " "
            grid[r + 1][lc] = "|"
        if node.right is not None:
            rc = node.right.key - 1
            assert grid[r][rc] == " "
            grid[r][rc] = "+"
            for mid in range(c + 1, rc):
                assert grid[r][mid] == " "
                grid[r][mid] = "-"
            assert grid[r + 1][rc] == " "
            grid[r + 1][rc] = "|"

    lines = ["".join(row).rstrip(" ") for row in grid]

    if verify_geometry:
        assert all(line and not line.endswith(" ") for line in lines)
        count_o = sum(line.count("o") for line in lines)
        count_plus = sum(line.count("+") for line in lines)
        count_bar = sum(line.count("|") for line in lines)
        assert count_o == n
        assert count_plus == n - 1
        assert count_bar == n - 1
        for r, line in enumerate(lines):
            for c, ch in enumerate(line):
                if ch == "|":
                    assert r > 0 and c < len(lines[r - 1]) and lines[r - 1][c] == "+"
                    assert r + 1 < len(lines) and c < len(lines[r + 1]) and lines[r + 1][c] == "o"
        for node, _ in node_entries:
            col = node.key - 1
            o_rows = [r for r, line in enumerate(lines) if col < len(line) and line[col] == "o"]
            assert len(o_rows) == 1

    return lines


def oracle(text: str, verify_geometry: bool = False) -> str:
    tokens = [int(tok) for tok in text.split()]
    if not tokens:
        return ""
    t = tokens[0]
    pos = 1
    out_lines: list[str] = []
    for case_num in range(1, t + 1):
        n = tokens[pos]
        pos += 1
        perm = tokens[pos : pos + n]
        pos += n
        assert len(perm) == n
        out_lines.append(f"Case #{case_num}:")
        out_lines.extend(render_case_grid(perm, verify_geometry=verify_geometry))
    assert pos == len(tokens)
    return "\n".join(out_lines) + "\n"


def format_cases(perms: list[list[int]]) -> str:
    lines = [str(len(perms))]
    for perm in perms:
        lines.append(f"{len(perm)} " + " ".join(str(x) for x in perm))
    return "\n".join(lines) + "\n"


def zigzag_lo(n: int) -> list[int]:
    lo, hi = 1, n
    res: list[int] = []
    turn = 0
    while lo <= hi:
        if turn == 0:
            res.append(lo)
            lo += 1
        else:
            res.append(hi)
            hi -= 1
        turn ^= 1
    return res


def zigzag_hi(n: int) -> list[int]:
    lo, hi = 1, n
    res: list[int] = []
    turn = 0
    while lo <= hi:
        if turn == 0:
            res.append(hi)
            hi -= 1
        else:
            res.append(lo)
            lo += 1
        turn ^= 1
    return res


def balanced_order(lo: int, hi: int) -> list[int]:
    if lo > hi:
        return []
    mid = (lo + hi) // 2
    return [mid] + balanced_order(lo, mid - 1) + balanced_order(mid + 1, hi)


def two_branch_comb(n: int) -> list[int]:
    mid = (n + 1) // 2
    left = zigzag_lo(mid - 1)
    right = [x + mid for x in zigzag_hi(n - mid)]
    return [mid] + left + right


def compute_max_output_target() -> int:
    perm = zigzag_lo(MAX_N)
    one_bytes = len("\n".join(render_case_grid(perm, verify_geometry=True)) + "\n")
    header_bytes = sum(len(f"Case #{i}:\n") for i in range(1, MAX_T + 1))
    return header_bytes + MAX_T * one_bytes


def trace_sample() -> str:
    perm = [3, 1, 2]
    n = len(perm)
    insert_pos = [0] * (n + 2)
    for idx, key in enumerate(perm):
        insert_pos[key] = idx + 1
    prev_key = [k - 1 for k in range(n + 2)]
    next_key = [k + 1 for k in range(n + 2)]
    parent_key = [0] * (n + 1)
    lines = [f"perm = {perm}"]
    for idx in range(n - 1, 0, -1):
        key = perm[idx]
        pred = prev_key[key]
        succ = next_key[key]
        next_key[pred] = succ
        prev_key[succ] = pred
        if insert_pos[pred] > insert_pos[succ]:
            parent = pred
            side = "right"
        else:
            parent = succ
            side = "left"
        parent_key[key] = parent
        lines.append(f"unlink key={key}: pred={pred} (pos {insert_pos[pred]}), succ={succ} (pos {insert_pos[succ]}) -> {side} child of {parent}")
    depth = {perm[0]: 0}
    for key in perm[1:]:
        depth[key] = depth[parent_key[key]] + 1
    lines.append("depths = " + ", ".join(f"{k}:{depth[k]}" for k in range(1, n + 1)))
    lines.append("rendered grid:")
    lines.extend(render_case_grid(perm, verify_geometry=True))
    return "\n".join(lines)


def build_suite() -> Suite:
    assert oracle(SAMPLE_INPUT, verify_geometry=True) == SAMPLE_OUTPUT

    max_input_target = len(format_cases([list(range(1, MAX_N + 1))] * MAX_T))
    max_output_target = compute_max_output_target()

    suite = Suite(
        "BWORK",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=max_input_target,
        max_output_bytes=max_output_target,
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "n1", format_cases([[1], [1]]))
    suite.add("02_tiny", "n2_both", format_cases([[1, 2], [2, 1], [1]]))
    suite.add("02_tiny", "n3_shapes", format_cases([[2, 1, 3], [1, 3, 2], [3, 2, 1]]))

    suite.add("03_boundary", "t1_n79_zig", format_cases([zigzag_lo(MAX_N)]))
    suite.add("03_boundary", "n78_n79_edges", format_cases([
        list(range(1, 79)),
        list(range(78, 0, -1)),
        list(range(1, 80)),
        list(range(79, 0, -1)),
        balanced_order(1, 79),
    ]))
    suite.add("03_boundary", "t2500_n1", format_cases([[1]] * MAX_T))
    suite.add("03_boundary", "n9_n10_n11", format_cases([
        zigzag_lo(9),
        zigzag_lo(10),
        zigzag_hi(10),
        zigzag_lo(11),
    ]))

    suite.add("04_structured", "inc_dec", format_cases([
        list(range(1, 16)),
        list(range(15, 0, -1)),
        list(range(1, 79)),
        list(range(79, 0, -1)),
    ]))
    suite.add("04_structured", "zigzags", format_cases([
        zigzag_lo(12),
        zigzag_hi(12),
        zigzag_lo(79),
        zigzag_hi(79),
    ]))
    suite.add("04_structured", "balanced_sizes", format_cases([
        balanced_order(1, 7),
        balanced_order(1, 15),
        balanced_order(1, 31),
        balanced_order(1, 63),
        balanced_order(1, 79),
    ]))
    suite.add("04_structured", "v_and_inv_v", format_cases([
        [1, 79] + list(range(78, 1, -1)),
        [79, 1] + list(range(2, 79)),
        [40] + list(range(39, 0, -1)) + list(range(41, 80)),
        [40] + list(range(1, 40)) + list(range(79, 40, -1)),
    ]))
    suite.add("04_structured", "block_pattern", format_cases([
        [b + i for b in range(1, 79, 4) for i in (2, 1, 0, 3) if b + i <= 79],
        [b + i for b in range(1, 79, 3) for i in (1, 0, 2) if b + i <= 79],
    ]))

    suite.add("05_adversarial", "deep_chains", format_cases([
        list(range(1, 80)),
        list(range(79, 0, -1)),
        zigzag_lo(79),
        zigzag_hi(79),
    ]))
    suite.add("05_adversarial", "two_branch_comb", format_cases([
        two_branch_comb(79),
        two_branch_comb(78),
        [1, 79, 2, 78, 3, 77] + balanced_order(4, 76),
        [79, 1, 78, 2, 77, 3] + balanced_order(4, 76),
    ]))
    suite.add("05_adversarial", "wide_dashes_mixed", format_cases([
        [1, 9, 5, 2, 8, 4, 6, 3, 7],
        [1, 9, 2, 8, 7, 6, 3, 4, 5],
        [5, 1, 9, 4, 6, 2, 8, 3, 7],
    ]))

    def make_random_block(rng: random.Random, per_seed: int) -> str:
        cases: list[list[int]] = []
        for _ in range(per_seed):
            n = rng.randint(1, MAX_N)
            perm = list(range(1, n + 1))
            rng.shuffle(perm)
            cases.append(perm)
        return format_cases(cases)

    suite.random_cases(make_random_block, seeds=32, per_seed=15)

    for n in (1, 2, 3, 4):
        perms = [list(p) for p in itertools.permutations(range(1, n + 1))]
        suite.add("07_exhaustive", f"all_n{n}", format_cases(perms))

    bal79 = balanced_order(1, MAX_N)
    rng_max = random.Random(20269999)
    max_in_cases: list[list[int]] = [bal79]
    for _ in range(MAX_T - 1):
        p = bal79[:]
        for _ in range(2):
            i = rng_max.randrange(MAX_N)
            j = rng_max.randrange(MAX_N)
            p[i], p[j] = p[j], p[i]
        max_in_cases.append(p)
    suite.add("08_max_input", "t2500_n79_balanced", format_cases(max_in_cases))

    zig_lo = zigzag_lo(MAX_N)
    zig_hi = zigzag_hi(MAX_N)
    suite.add("09_max_output", "t2500_n79_zigzag_lo", format_cases([zig_lo] * MAX_T))

    fmt_text = (
        "\n  4  \n\n"
        "  3   3   1   2  \n"
        "\n"
        "1\t1\n\n"
        "6\n4 5 6\n1 3 2\n"
        "5   3  4  5  2  1   \n\n"
    )
    suite.add("10_format", "blank_lines_and_wrapping", fmt_text)

    state_perms = [
        zig_lo,
        [1],
        list(range(79, 0, -1)),
        [2, 1],
        list(range(1, 80)),
        [1],
        two_branch_comb(79),
        [3, 1, 2],
        bal79,
        [1],
        zig_hi,
        [1, 2],
    ] * 4
    suite.add("11_state", "alternating_max_min", format_cases(state_perms))

    num_perms = [[1]] * 1001
    num_perms[0] = [1]
    num_perms[8] = [2, 1]
    num_perms[9] = list(range(1, 10))
    num_perms[98] = list(range(10, 0, -1))
    num_perms[99] = zigzag_lo(11)
    num_perms[998] = zigzag_hi(12)
    num_perms[999] = balanced_order(1, 79)
    num_perms[1000] = [1, 79, 2, 78] + list(range(3, 78))
    suite.add("12_numeric", "header_and_key_digit_bounds", format_cases(num_perms))

    inc79 = list(range(1, MAX_N + 1))
    dec79 = list(range(MAX_N, 0, -1))
    long_run_cases: list[list[int]] = []
    for i in range(MAX_T):
        if i % 4 == 0:
            long_run_cases.append(inc79)
        elif i % 4 == 1:
            long_run_cases.append(dec79)
        elif i % 4 == 2:
            long_run_cases.append(bal79)
        else:
            long_run_cases.append(two_branch_comb(MAX_N))
    suite.add("13_long_run", "t2500_n79_mixed_cycles", format_cases(long_run_cases))

    extreme_cases = [zig_lo if i % 2 == 0 else zig_hi for i in range(MAX_T)]
    suite.add("14_extreme", "t2500_n79_zigzag_mix", format_cases(extreme_cases))

    env_crlf = (
        "03\r\n"
        "003\t03\t01\t02   \r\n"
        "006  04  05  06  01  03  02\t\r\n"
        "05 03 04 05 02 01"
    )
    env_expected = oracle(SAMPLE_INPUT)
    suite.add("15_envelope", "crlf_tabs_leading_zeros_no_eof_nl", env_crlf, expected=env_expected, raw=True)

    env_spaces = (
        "\r\n\t 2 \r\n"
        " 01   01 \r\n"
        " 04 \t 04 \t 01 \t 03 \t 02   "
    )
    suite.add("15_envelope", "leading_blank_and_trailing_spaces", env_spaces, expected=oracle("2\n1 1\n4 4 1 3 2\n"), raw=True)

    rec_cases = [
        inc79,
        dec79,
        zig_lo,
        zig_hi,
        [1, 79] + list(range(2, 79)),
        [79, 1] + list(range(78, 1, -1)),
        [1, 2, 79, 3, 78] + list(range(4, 78)),
        [79, 78, 1, 77, 2] + list(range(76, 2, -1)),
    ] * 10
    suite.add("16_recursion", "deep_n79_chains", format_cases(rec_cases))

    suite.add("17_memory", "flush_boundary_32_33_40", format_cases([zig_lo] * 32))
    suite.add("17_memory", "flush_boundary_33", format_cases([zig_lo] * 33))
    suite.add("17_memory", "flush_boundary_100", format_cases([zig_lo] * 100))

    suite.skip(
        "18_precision",
        "BWORK only compares permutation keys 1..79 and draws ASCII glyphs with no floating-point or rounding arithmetic",
    )
    suite.skip(
        "19_collision",
        "BWORK keys form a dense permutation of 1..N with N < 80, requiring no hashing or collision-prone lookup keys",
    )

    trap_cases = [
        [1, 8, 2, 7, 3, 6, 4, 5],
        [5, 1, 4, 2, 3, 9, 6, 8, 7],
        [10, 2, 9, 3, 8, 4, 7, 5, 6, 1],
        [1, 10, 9, 8, 7, 6, 5, 4, 3, 2],
        [10, 1, 2, 3, 4, 5, 6, 7, 8, 9],
        [1, 79] + balanced_order(2, 78),
    ]
    suite.add("20_heuristic_trap", "tight_packing_and_wide_spans", format_cases(trap_cases))

    return suite


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == "--trace":
        print(trace_sample())
        return
    suite = build_suite()
    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, "
        f"in={report['total_input_bytes']}B, out={report['total_output_bytes']}B, "
        f"total={report['total_input_bytes'] + report['total_output_bytes']}B, "
        f"max_in={report['max_input_bytes']}/{report['max_input_target']}, "
        f"max_out={report['max_output_bytes']}/{report['max_output_target']}"
    )


if __name__ == "__main__":
    main()
