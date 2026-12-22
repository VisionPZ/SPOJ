#!/usr/bin/env python3
from functools import lru_cache
from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_INPUT_TARGET = 1_200_000
MAX_OUTPUT_TARGET = 280_000

SAMPLE_INPUT = """2 2
.*
.*
2 2
.*
*.
0 0
"""


@lru_cache(None)
def brute_row_grundy(mask, width):
    reachable = set()
    for pos in range(width):
        if (mask >> pos) & 1:
            reachable.add(brute_row_grundy(mask ^ (1 << pos), width))
            if pos > 0 and not ((mask >> (pos - 1)) & 1):
                shifted = mask ^ (1 << pos) ^ (1 << (pos - 1))
                reachable.add(brute_row_grundy(shifted, width))
    mex = 0
    while mex in reachable:
        mex += 1
    return mex


@lru_cache(None)
def brute_grid_wins(rows, width):
    for row_index, mask in enumerate(rows):
        for pos in range(width):
            if (mask >> pos) & 1:
                next_remove = list(rows)
                next_remove[row_index] = mask ^ (1 << pos)
                if not brute_grid_wins(tuple(next_remove), width):
                    return True
                if pos > 0 and not ((mask >> (pos - 1)) & 1):
                    next_shift = list(rows)
                    next_shift[row_index] = mask ^ (1 << pos) ^ (1 << (pos - 1))
                    if not brute_grid_wins(tuple(next_shift), width):
                        return True
    return False


def row_mod_three(row_text):
    value = 0
    for ch in row_text:
        value = (value << 1) | (1 if ch == "*" else 0)
    return value % 3


def solve_oracle(text):
    tokens = text.split()
    index = 0
    lines = []
    while index + 1 < len(tokens):
        row_count = int(tokens[index])
        col_count = int(tokens[index + 1])
        index += 2
        if row_count == 0 and col_count == 0:
            break
        nim_sum = 0
        for _ in range(row_count):
            row_text = tokens[index]
            index += 1
            if len(row_text) != col_count:
                raise ValueError(f"row length {len(row_text)} != {col_count}")
            nim_sum ^= row_mod_three(row_text)
        lines.append("Manoj" if nim_sum != 0 else "Pankaj")
    return "\n".join(lines) + ("\n" if lines else "")


def verify_oracle():
    for width in range(1, 10):
        for mask in range(1 << width):
            assert brute_row_grundy(mask, width) == mask % 3
    rng = random.Random(20260713)
    for _ in range(80):
        row_count = rng.randint(1, 3)
        col_count = rng.randint(1, 3)
        masks = tuple(rng.randrange(1 << col_count) for _ in range(row_count))
        expected = brute_grid_wins(masks, col_count)
        xor_value = 0
        for mask in masks:
            xor_value ^= mask % 3
        assert expected == (xor_value != 0)
    assert solve_oracle(SAMPLE_INPUT) == "Pankaj\nManoj\n"
    assert row_mod_three("*" * 200) == 0
    assert row_mod_three("*" + "." * 199) == 2
    assert row_mod_three("." * 199 + "*") == 1


def format_case(rows):
    return f"{len(rows)} {len(rows[0])}\n" + "\n".join(rows) + "\n"


def format_block(cases):
    return "".join(format_case(rows) for rows in cases) + "0 0\n"


def random_grid(rng, rows, cols, density):
    result = []
    for _ in range(rows):
        line = "".join("*" if rng.random() < density else "." for _ in range(cols))
        result.append(line)
    return result


def alternating_row(cols, start_star):
    return "".join("*" if ((i % 2 == 0) == start_star) else "." for i in range(cols))


def build_suite():
    suite = Suite(
        "MAIN73",
        solve_oracle,
        HERE,
        level=2,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )
    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "single_empty", format_block([["."]]))
    suite.add("02_tiny", "single_star", format_block([["*"]]))
    suite.add("02_tiny", "one_by_two_all", format_block([[".."], [".*"], ["*."], ["**"]]))
    suite.add("02_tiny", "two_by_one_all", format_block([[".", "."], [".", "*"], ["*", "."], ["*", "*"]]))
    suite.add("02_tiny", "two_by_two_empty", format_block([["..", ".."]]))
    suite.add("02_tiny", "two_by_two_full", format_block([["**", "**"]]))
    suite.add("02_tiny", "all_empty_mixed", format_block([["." * c for _ in range(r)] for r in (1, 2, 3, 5) for c in (1, 2, 3, 5)]))

    suite.add("03_boundary", "one_by_200_edges", format_block([
        ["." * 200],
        ["*" * 200],
        ["*" + "." * 199],
        ["." * 199 + "*"],
        ["**" + "." * 198],
        ["." * 198 + "**"],
    ]))
    suite.add("03_boundary", "one_by_199_edges", format_block([
        ["." * 199],
        ["*" * 199],
        ["*" + "." * 198],
        ["." * 198 + "*"],
        ["**" + "." * 197],
        ["." * 197 + "**"],
    ]))
    suite.add("03_boundary", "200_by_one_edges", format_block([
        ["."] * 200,
        ["*"] * 200,
        ["*"] + ["."] * 199,
        ["."] * 199 + ["*"],
        ["*"] * 199 + ["."],
    ]))
    suite.add("03_boundary", "corners_200x200", format_block([
        ["*" + "." * 199] + ["." * 200] * 199,
        ["." * 199 + "*"] + ["." * 200] * 199,
        ["." * 200] * 199 + ["*" + "." * 199],
        ["." * 200] * 199 + ["." * 199 + "*"],
        ["*" + "." * 198 + "*"] + ["." * 200] * 198 + ["*" + "." * 198 + "*"],
    ]))
    suite.add("03_boundary", "near_max_dims", format_block([
        [alternating_row(199, r % 2 == 0) for r in range(199)],
        [alternating_row(200, r % 2 == 0) for r in range(199)],
        [alternating_row(199, r % 2 == 0) for r in range(200)],
        [alternating_row(200, r % 2 == 0) for r in range(200)],
    ]))

    suite.add("04_structured", "checkerboards", format_block([
        [alternating_row(c, r % 2 == 0) for r in range(r_cnt)]
        for r_cnt, c in ((10, 10), (10, 11), (11, 10), (11, 11), (200, 200), (199, 199))
    ]))
    suite.add("04_structured", "stripes_and_blocks", format_block([
        [("*" * 100 if r % 2 == 0 else "." * 100) for r in range(100)],
        [("*" * 101 if r % 2 == 0 else "." * 101) for r in range(101)],
        [("*" * 50 + "." * 50) for _ in range(100)],
        [("." * 50 + "*" * 50) for _ in range(100)],
        [("*" * r + "." * (100 - r)) for r in range(1, 101)],
        [("." * (100 - r) + "*" * r) for r in range(1, 101)],
    ]))
    suite.add("04_structured", "diagonals_and_repeats", format_block([
        ["." * r + "*" + "." * (199 - r) for r in range(200)],
        ["." * (199 - r) + "*" + "." * r for r in range(200)],
        [("***..." * 34)[:200] for _ in range(199)],
        [("***..." * 34)[:200] for _ in range(200)],
        [("*.." * 67)[:199] for _ in range(199)],
        [(".*." * 67)[:200] for _ in range(200)],
    ]))

    suite.add("05_adversarial", "xor_combinations_of_012", format_block([
        [".*"],
        ["*."],
        [".*", ".*"],
        ["*.", "*."],
        [".*", "*."],
        [".*", ".*", ".*"],
        ["*.", "*.", "*."],
        [".*", ".*", "*."],
        [".*", "*.", "*."],
        [".*", ".*", "*.", "*."],
        ["**", "**", ".*"],
        ["**", "**", "*."],
        ["**", "**", "**"],
    ]))
    suite.add("05_adversarial", "single_cell_flips_200", format_block([
        [alternating_row(200, True)] * 200,
        [alternating_row(200, True)] * 199 + ["." + alternating_row(200, True)[1:]],
        [alternating_row(200, True)] * 199 + [alternating_row(200, True)[:-1] + "*"],
        [alternating_row(200, False)] * 200,
        [alternating_row(200, False)] * 199 + ["*" + alternating_row(200, False)[1:]],
        [alternating_row(200, False)] * 199 + [alternating_row(200, False)[:-1] + "."],
    ]))
    suite.add("05_adversarial", "parity_and_mod_traps", format_block([
        ["*.*"],
        ["*..*"],
        ["*...*"],
        ["**.."],
        ["**.*"],
        ["***."],
        ["****"],
        ["*....*"],
        ["*.....*"],
        ["*" + "." * 196 + "*"],
        ["*" + "." * 197 + "*"],
        ["*" + "." * 198 + "*"],
    ]))

    def make_random_block(rng, per_seed):
        cases = []
        for idx in range(per_seed):
            if idx < 4:
                rows = rng.randint(1, 5)
                cols = rng.randint(1, 8)
            elif idx < 18:
                rows = rng.randint(1, 30)
                cols = rng.randint(1, 30)
            else:
                rows = rng.randint(1, 15)
                cols = rng.randint(1, 200) if idx % 3 == 0 else rng.randint(1, 60)
            density = rng.choice((0.05, 0.25, 0.5, 0.75, 0.95))
            cases.append(random_grid(rng, rows, cols, density))
        return format_block(cases)

    suite.random_cases(make_random_block, seeds=32, per_seed=24)

    all_one_row = []
    for width in range(1, 6):
        for mask in range(1 << width):
            row = "".join("*" if (mask >> (width - 1 - i)) & 1 else "." for i in range(width))
            all_one_row.append([row])
    all_two_by_two = []
    for mask in range(16):
        bits = [((mask >> (3 - i)) & 1) for i in range(4)]
        row0 = "".join("*" if bits[i] else "." for i in (0, 1))
        row1 = "".join("*" if bits[i] else "." for i in (2, 3))
        all_two_by_two.append([row0, row1])
    suite.exhaustive_cases(lambda: [
        ("all_1x1_to_1x5", format_block(all_one_row)),
        ("all_2x2", format_block(all_two_by_two)),
    ])

    rng_max = random.Random(20260801)
    max_input_cases = [random_grid(rng_max, 200, 200, 0.5) for _ in range(30)]
    suite.add("08_max_input", "thirty_200x200_grids", format_block(max_input_cases))

    max_output_cases = [["."]] * 40000
    suite.add("09_max_output", "forty_thousand_empty_1x1", format_block(max_output_cases))

    mixed_output_cases = [["."] if i % 2 == 0 else ["*"] for i in range(40000)]
    suite.add("09_max_output", "forty_thousand_mixed_1x1", format_block(mixed_output_cases))

    format_text = (
        "\n"
        "  2   2  \n"
        "  .*  \n"
        "  .*  \n"
        "\n"
        "  2\t2\n"
        ".*\n"
        "*.\n"
        "\n\n"
        "  1   4\n"
        "  *..*\n"
        "  0   0  \n"
    )
    suite.add("10_format", "blank_lines_and_spaces", format_text)
    suite.add("10_format", "extra_gaps_and_tabs", "3\t\t3\n\n*.*\n...\n.**\n\n1\t1\n*\n\n0\t0\n")

    state_cases = []
    for k in range(1, 31):
        state_cases.append(["." * k for _ in range(k)])
        state_cases.append(["*" * k for _ in range(k)])
        state_cases.append([alternating_row(k, r % 2 == 0) for r in range(k)])
        state_cases.append([(".*" * ((k + 1) // 2))[:k]])
    suite.add("11_state", "alternating_reset_sequence", format_block(state_cases))

    suite.add("12_numeric", "max_positive_and_negative_diff", format_block([
        [alternating_row(200, False)],
        [alternating_row(200, True)],
        [alternating_row(199, True)],
        [alternating_row(199, False)],
        [alternating_row(200, False)] * 199,
        [alternating_row(200, False)] * 200,
        [alternating_row(200, True)] * 199,
        [alternating_row(200, True)] * 200,
        [alternating_row(199, True)] * 199,
        [alternating_row(199, True)] * 200,
    ]))

    rng_long = random.Random(20261301)
    long_cases = [
        random_grid(rng_long, 200, 200, (idx % 9 + 1) * 0.1)
        for idx in range(28)
    ]
    suite.add("13_long_run", "twenty_eight_200x200_varied", format_block(long_cases))

    many_small = [
        random_grid(rng_long, rng_long.randint(1, 20), rng_long.randint(1, 20), rng_long.random())
        for _ in range(2000)
    ]
    suite.add("13_long_run", "two_thousand_small_grids", format_block(many_small))

    extreme_cases = [
        [alternating_row(200, True) if r % 2 == 0 else alternating_row(200, False) for r in range(200)],
        [alternating_row(200, True) if r % 2 == 0 else alternating_row(200, False) for r in range(199)],
        ["*" * 200 for _ in range(200)],
        ["." * 200 for _ in range(200)],
        ["*" * 200 for _ in range(199)],
        [("*" + "." * 198 + "*") if r % 3 == 0 else alternating_row(200, r % 2 == 1) for r in range(200)],
    ]
    suite.add("14_extreme", "combined_maxima_200x200", format_block(extreme_cases))

    crlf_body = "2 2\r\n.*\r\n.*\r\n002\t002\r\n.*  \r\n*.\t\r\n000 000"
    suite.add("15_envelope", "crlf_tabs_leading_zeros_no_eof_nl", crlf_body, expected="Pankaj\nManoj\n", raw=True)

    trailing_body = "  001 003  \r\n*.*  \r\n001\t003\r\n**.\r\n0 0"
    suite.add("15_envelope", "trailing_spaces_no_final_nl", trailing_body, expected="Manoj\nPankaj\n", raw=True)

    suite.skip(
        "16_recursion",
        "Each row reduces directly to an alternating sum modulo 3, so the solution uses no recursion or graph traversal.",
    )

    memory_cases = [
        ["*" * 200 for _ in range(200)],
        ["." * 200 for _ in range(200)],
        [alternating_row(200, r % 2 == 0) for r in range(200)],
    ]
    suite.add("17_memory", "max_grid_density_triple", format_block(memory_cases))

    suite.skip(
        "18_precision",
        "Every count and Grundy value in {0, 1, 2} is an exact small integer with no floating-point arithmetic or rounding.",
    )

    suite.skip(
        "19_collision",
        "The game state reduces directly to per-row alternating counts modulo 3 without hashing, maps, or key tables.",
    )

    suite.add("20_heuristic_trap", "nim_pile_and_sum_traps", format_block([
        ["*.."],
        ["**."],
        ["*.*", "..*"],
        [".*", "*."],
        ["*.", "*."],
        [".*", ".*", ".*"],
        ["***"],
        ["*..*", ".*.."],
        [".***", "*..."],
        ["*.*.", ".*.*"],
    ]))

    suite.write()


if __name__ == "__main__":
    verify_oracle()
    build_suite()
