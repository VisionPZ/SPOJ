#!/usr/bin/env python3
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE
while ROOT != ROOT.parent and not (ROOT / "skills" / "spoj").is_dir() and not (ROOT / "bin" / "spoj_hardcases.py").is_file():
    ROOT = ROOT.parent
TOOLS = ROOT / "skills" / "spoj" / "tools"
if not TOOLS.is_dir():
    TOOLS = ROOT / "bin"
sys.path.insert(0, str(TOOLS))

from spoj_hardcases import Suite

MAX_T = 10000
MAX_SIDE = 10**10
SAMPLE = "3\n5 5\n3 4\n2 2\n"


def solve_pair(rows, cols):
    if rows > cols:
        rows, cols = cols, rows
    if rows <= 1 or cols <= 2:
        return 0
    return rows * (rows - 1) * (3 * cols * cols - 9 * cols + 2 * rows + 2) // 3


def brute_pair(rows, cols):
    total = 0
    for r1 in range(rows):
        for c1 in range(cols):
            for r2 in range(rows):
                for c2 in range(cols):
                    if r1 == r2 or c1 == c2:
                        continue
                    if abs(r1 - r2) == abs(c1 - c2):
                        continue
                    total += 1
    return total


def verify_formula_with_brute():
    for rows in range(2, 11):
        for cols in range(rows, 11):
            expected = brute_pair(rows, cols)
            got = solve_pair(rows, cols)
            assert got == expected, f"mismatch at ({rows}, {cols}): {got} != {expected}"
    for rows in (2, 3, 5, 7, 10**9, MAX_SIDE):
        for cols in (rows, MAX_SIDE):
            total_pairs = rows * cols * (rows * cols - 1)
            row_attacks = rows * cols * (cols - 1)
            col_attacks = cols * rows * (rows - 1)
            diag_one = 2 * sum_k_k_minus_1(rows) + (cols - rows + 1) * rows * (rows - 1)
            expected = total_pairs - row_attacks - col_attacks - 2 * diag_one
            got = solve_pair(rows, cols)
            assert got == expected, f"identity mismatch at ({rows}, {cols}): {got} != {expected}"


def sum_k_k_minus_1(limit):
    return limit * (limit - 1) * (limit - 2) // 3


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    case_count = int(tokens[0])
    out = []
    pos = 1
    for _ in range(case_count):
        rows = int(tokens[pos])
        cols = int(tokens[pos + 1])
        pos += 2
        out.append(str(solve_pair(rows, cols)))
    return "\n".join(out) + ("\n" if out else "")


def fmt_cases(pairs):
    return f"{len(pairs)}\n" + "\n".join(f"{r} {c}" for r, c in pairs) + "\n"


def make_random_block(rng, count):
    pairs = []
    for idx in range(count):
        mode = idx % 5
        if mode == 0:
            rows = rng.randint(2, 40)
            cols = rng.randint(rows, 60)
        elif mode == 1:
            rows = rng.randint(2, 10**6)
            cols = rng.randint(rows, 10**9)
        elif mode == 2:
            rows = rng.randint(10**9 - 5000, 10**9 + 5000)
            cols = rng.randint(rows, MAX_SIDE)
        elif mode == 3:
            rows = rng.randint(MAX_SIDE - 10**7, MAX_SIDE)
            cols = rng.randint(rows, MAX_SIDE)
        else:
            rows = rng.randint(2, MAX_SIDE)
            cols = rng.randint(rows, MAX_SIDE)
        pairs.append((rows, cols))
    return fmt_cases(pairs)


def main():
    verify_formula_with_brute()
    assert oracle(SAMPLE) == "280\n40\n0\n"

    max_input_bytes = len(f"{MAX_T}\n") + MAX_T * len(f"{MAX_SIDE} {MAX_SIDE}\n")
    max_output_bytes = MAX_T * (len(str(solve_pair(MAX_SIDE, MAX_SIDE))) + 1)

    suite = Suite(
        "ITRIX_E",
        oracle,
        HERE,
        level=2,
        min_random_seeds=32,
        max_input_bytes=max_input_bytes,
        max_output_bytes=max_output_bytes,
    )

    suite.skip(
        "16_recursion",
        "The closed-form arithmetic formula evaluates each board independently with no recursion or graph depth.",
    )
    suite.skip(
        "17_memory",
        "Each test case uses constant stack arrays of twelve fixed limbs regardless of board size.",
    )
    suite.skip(
        "19_collision",
        "No hash table, dictionary, or key grouping is used anywhere in the closed-form calculation.",
    )
    suite.skip(
        "20_heuristic_trap",
        "The exact counting formula computes the unique answer directly without greedy or heuristic choices.",
    )

    suite.sample(SAMPLE)

    suite.add("02_tiny", "min_2x2", fmt_cases([(2, 2)]))
    suite.add("02_tiny", "rect_2x3_to_2x6", fmt_cases([(2, 3), (2, 4), (2, 5), (2, 6)]))
    suite.add("02_tiny", "small_squares", fmt_cases([(2, 2), (3, 3), (4, 4), (5, 5), (6, 6)]))
    suite.add("02_tiny", "small_rects", fmt_cases([(3, 4), (3, 5), (4, 5), (4, 6), (5, 6)]))

    suite.add(
        "03_boundary",
        "min_row_max_col",
        fmt_cases([(2, 3), (2, 4), (2, 999999999), (2, 10**9), (2, MAX_SIDE - 1), (2, MAX_SIDE)]),
    )
    suite.add(
        "03_boundary",
        "max_square_neighbors",
        fmt_cases([
            (MAX_SIDE - 4, MAX_SIDE - 4),
            (MAX_SIDE - 3, MAX_SIDE - 2),
            (MAX_SIDE - 2, MAX_SIDE - 1),
            (MAX_SIDE - 1, MAX_SIDE),
            (MAX_SIDE, MAX_SIDE),
        ]),
    )
    suite.add(
        "03_boundary",
        "mod3_boundaries",
        fmt_cases([
            (3, 3), (4, 4), (5, 5),
            (999999999, MAX_SIDE),
            (10**9, MAX_SIDE),
            (10**9 + 1, MAX_SIDE),
            (MAX_SIDE - 2, MAX_SIDE),
            (MAX_SIDE - 1, MAX_SIDE),
            (MAX_SIDE, MAX_SIDE),
        ]),
    )
    suite.add(
        "03_boundary",
        "col_equals_three",
        fmt_cases([(2, 3), (3, 3), (2, 4), (3, 4), (4, 4)]),
    )

    suite.add(
        "04_structured",
        "squares_seq",
        fmt_cases([(k, k) for k in range(2, 60)]),
    )
    suite.add(
        "04_structured",
        "thin_strips",
        fmt_cases([(2, k) for k in range(2, 80)] + [(3, k) for k in range(3, 80)]),
    )
    suite.add(
        "04_structured",
        "consecutive_and_reverse",
        fmt_cases(
            [(k, k + 1) for k in range(2, 50)]
            + [(k, k + 1) for k in range(50, 1, -1)]
        ),
    )
    suite.add(
        "04_structured",
        "duplicates_equal",
        fmt_cases([(5, 5)] * 40 + [(MAX_SIDE, MAX_SIDE)] * 20),
    )

    suite.add(
        "05_adversarial",
        "limb_base_crossings",
        fmt_cases([
            (10**9 - 2, 10**9 - 1),
            (10**9 - 1, 10**9 - 1),
            (10**9 - 1, 10**9),
            (10**9, 10**9),
            (10**9, 10**9 + 1),
            (10**9 + 1, 10**9 + 1),
            (2 * 10**9 - 1, 2 * 10**9),
            (2 * 10**9, 2 * 10**9 + 1),
        ]),
    )
    suite.add(
        "05_adversarial",
        "uint64_uint128_crossings",
        fmt_cases([
            (65535, 65536),
            (65536, 65536),
            (2**31 - 1, 2**31),
            (2**32 - 1, 2**32 - 1),
            (2**32 - 1, 2**32),
            (2**32, 2**32),
            (3 * 10**9, 3 * 10**9 + 1),
            (5 * 10**9 - 1, 5 * 10**9),
            (MAX_SIDE - 1, MAX_SIDE),
        ]),
    )
    suite.add(
        "05_adversarial",
        "all_mod3_pairs_large",
        fmt_cases([
            (MAX_SIDE - r_off, MAX_SIDE - c_off)
            for r_off in (0, 1, 2, 3, 4, 5)
            for c_off in (0, 1, 2)
            if MAX_SIDE - r_off <= MAX_SIDE - c_off
        ]),
    )
    suite.add(
        "05_adversarial",
        "zero_intermediate_limbs",
        fmt_cases([
            (10**9, MAX_SIDE),
            (2 * 10**9, 9 * 10**9),
            (3 * 10**9, 6 * 10**9),
            (10**9 + 1, 10**10 - 1),
            (10**9 - 1, 10**10 - 2),
        ]),
    )

    suite.random_cases(make_random_block, seeds=36, per_seed=64)

    all_small = [(r, c) for r in range(2, 16) for c in range(r, 16)]
    suite.exhaustive_cases(lambda: [
        ("all_2_to_15", fmt_cases(all_small)),
        ("all_2_to_12_reversed", fmt_cases(list(reversed([(r, c) for r in range(2, 13) for c in range(r, 13)])))),
    ])

    suite.add("08_max_input", "all_max_10k", fmt_cases([(MAX_SIDE, MAX_SIDE)] * MAX_T))
    suite.add(
        "09_max_output",
        "distinct_max_10k",
        fmt_cases([(MAX_SIDE - (idx % 5000), MAX_SIDE) for idx in range(MAX_T)]),
    )

    suite.add(
        "10_format",
        "blank_lines_and_spaces",
        "\n  4  \n\n  5   5 \n   3\t\t4\n\n  2   2  \n  10000000000   10000000000 \n\n",
    )
    suite.add("10_format", "single_line", "4 2 2 3 4 5 5 1000000000 10000000000\n")
    suite.add("10_format", "sparse_newlines", "3\n\n2\n3\n\n4\n\n5\n\n10\n20\n")

    suite.add(
        "11_state",
        "max_zero_max_cycle",
        fmt_cases(
            [(MAX_SIDE, MAX_SIDE), (2, 2), (MAX_SIDE - 1, MAX_SIDE), (2, 3), (MAX_SIDE - 2, MAX_SIDE), (3, 3)] * 50
        ),
    )
    suite.add(
        "11_state",
        "alternating_mod3",
        fmt_cases([(3 * k + r, MAX_SIDE) for k in range(1, 30) for r in (0, 1, 2)]),
    )

    suite.add(
        "12_numeric",
        "powers_of_ten",
        fmt_cases([(10**a, 10**b) for a in range(1, 11) for b in range(a, 11)]),
    )
    suite.add(
        "12_numeric",
        "powers_of_two",
        fmt_cases([(2**a, 2**b) for a in range(1, 34) for b in (a, min(a + 1, 33)) if 2**b <= MAX_SIDE]),
    )
    suite.add(
        "12_numeric",
        "overflow_edges",
        fmt_cases([
            (10**4, 10**4),
            (10**5, 10**5),
            (10**6, 10**6),
            (10**7, 10**7),
            (10**8, 10**8),
            (10**9, 10**9),
            (10**9 + 7, 10**10),
            (3162277660, 3162277661),
            (4294967295, 4294967296),
            (9999999999, 10000000000),
            (10000000000, 10000000000),
        ]),
    )

    suite.add(
        "13_long_run",
        "mod3_cycle_10k",
        fmt_cases([(MAX_SIDE - 10000 + idx, MAX_SIDE) for idx in range(MAX_T)]),
    )
    anchors = [2, 3, 4, 5, 10**9 - 1, 10**9, 10**9 + 1, 2**32 - 1, 2**32, MAX_SIDE - 2, MAX_SIDE - 1, MAX_SIDE]
    extreme_pairs = []
    for idx in range(MAX_T):
        first = anchors[idx % len(anchors)]
        second = anchors[(idx * 5 + 3) % len(anchors)]
        if first > second:
            first, second = second, first
        extreme_pairs.append((first, second))
    suite.add("14_extreme", "mixed_anchors_10k", fmt_cases(extreme_pairs))

    env_crlf = "4\r\n5\t5\r\n0003   0004 \r\n2 2\r\n0010000000000\t10000000000\r\n"
    suite.add("15_envelope", "crlf_tabs_leading_zeros", env_crlf, expected=oracle(env_crlf), raw=True)
    env_no_eof_nl = "3\n2 2\n5 5\n10000000000 10000000000"
    suite.add("15_envelope", "no_trailing_newline", env_no_eof_nl, expected=oracle(env_no_eof_nl), raw=True)
    env_leading_blanks = "\r\n\t\r\n0002\t\r\n00002 00003   \r\n009999999999\t010000000000  "
    suite.add("15_envelope", "leading_blanks_no_nl", env_leading_blanks, expected=oracle(env_leading_blanks), raw=True)

    suite.add(
        "18_precision",
        "beyond_float64_and_u128",
        fmt_cases([
            (10**6, 10**6),
            (10**7, 10**8),
            (10**9 - 1, 10**9 + 1),
            (3 * 10**9 + 2, 7 * 10**9 + 1),
            (5 * 10**9, 10**10),
            (10**10 - 1, 10**10 - 1),
            (10**10 - 2, 10**10),
            (10**10, 10**10),
        ]),
    )
    suite.add(
        "18_precision",
        "exact_division_by_three",
        fmt_cases([(r, c) for r in range(10**10 - 12, 10**10 + 1) for c in (r, 10**10)]),
    )

    suite.write()
    print(f"generated {len(suite.cases)} cases")


if __name__ == "__main__":
    main()
