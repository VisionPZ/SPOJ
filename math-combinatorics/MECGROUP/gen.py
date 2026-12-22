#!/usr/bin/env python3
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
while ROOT != ROOT.parent and not (ROOT / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    ROOT = ROOT.parent
sys.path.insert(0, str(ROOT / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_CASES = 20
MAX_BOYS = 30
MAX_GIRLS = 30
MIN_BOYS = 4
MIN_GIRLS = 1
MAX_INPUT_BYTES = 183
MAX_OUTPUT_BYTES = 380


def oracle_case(boy_count: int, girl_count: int, group_size: int) -> int:
    total = math.comb(boy_count + girl_count, group_size)
    no_girls = math.comb(boy_count, group_size) if group_size <= boy_count else 0
    few_boys = 0
    for chosen_boys in range(0, MIN_BOYS):
        chosen_girls = group_size - chosen_boys
        if chosen_boys <= boy_count and 0 <= chosen_girls <= girl_count:
            few_boys += math.comb(boy_count, chosen_boys) * math.comb(girl_count, chosen_girls)
    return total - no_girls - few_boys


assert oracle_case(4, 1, 5) == 1
assert oracle_case(30, 30, 20) == 4191318957352590
assert oracle_case(30, 30, 30) == 118264581548187697
assert oracle_case(5, 1, 5) == 5
assert oracle_case(4, 5, 5) == 5


def oracle(text: str) -> str:
    tokens = text.split()
    case_count = int(tokens[0])
    results = []
    pos = 1
    for _ in range(case_count):
        boy_count = int(tokens[pos])
        girl_count = int(tokens[pos + 1])
        group_size = int(tokens[pos + 2])
        pos += 3
        results.append(str(oracle_case(boy_count, girl_count, group_size)))
    return "\n".join(results) + "\n"


def format_cases(cases: list[tuple[int, int, int]]) -> str:
    assert 1 <= len(cases) <= MAX_CASES
    lines = [str(len(cases))]
    for boy_count, girl_count, group_size in cases:
        assert MIN_BOYS <= boy_count <= MAX_BOYS
        assert MIN_GIRLS <= girl_count <= MAX_GIRLS
        assert MIN_BOYS + MIN_GIRLS <= group_size <= boy_count + girl_count
        lines.append(f"{boy_count} {girl_count} {group_size}")
    return "\n".join(lines) + "\n"


def make_random_block(rng: random.Random, per_seed: int) -> str:
    count = min(MAX_CASES, per_seed)
    cases = []
    for idx in range(count):
        if idx % 4 == 0:
            boy_count = rng.randint(MIN_BOYS, 10)
            girl_count = rng.randint(MIN_GIRLS, 10)
        elif idx % 4 == 1:
            boy_count = rng.randint(20, MAX_BOYS)
            girl_count = rng.randint(20, MAX_GIRLS)
        else:
            boy_count = rng.randint(MIN_BOYS, MAX_BOYS)
            girl_count = rng.randint(MIN_GIRLS, MAX_GIRLS)
        group_size = rng.randint(MIN_BOYS + MIN_GIRLS, boy_count + girl_count)
        cases.append((boy_count, girl_count, group_size))
    return format_cases(cases)


def build_exhaustive() -> list[tuple[str, str]]:
    triples = []
    for boy_count in range(MIN_BOYS, 9):
        for girl_count in range(MIN_GIRLS, 9):
            for group_size in range(MIN_BOYS + MIN_GIRLS, boy_count + girl_count + 1):
                triples.append((boy_count, girl_count, group_size))
    blocks = []
    for chunk_idx in range(0, len(triples), MAX_CASES):
        chunk = triples[chunk_idx:chunk_idx + MAX_CASES]
        blocks.append((f"small_{chunk_idx // MAX_CASES:02d}", format_cases(chunk)))
    return blocks


def main() -> None:
    root = Path(__file__).resolve().parent
    suite = Suite(
        "MECGROUP",
        oracle,
        root,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("2\n4 1 5\n30 30 20\n")

    suite.add("02_tiny", "min_single", format_cases([(4, 1, 5)]))
    suite.add("02_tiny", "extra_boy", format_cases([(5, 1, 5), (5, 1, 6)]))
    suite.add("02_tiny", "extra_girl", format_cases([(4, 2, 5), (4, 2, 6)]))
    suite.add("02_tiny", "small_mix", format_cases([(5, 2, 5), (5, 2, 6), (5, 2, 7), (6, 2, 5), (6, 2, 8)]))

    corner_low = [
        (4, 1, 5), (4, 30, 5), (4, 30, 34), (4, 30, 19), (4, 2, 6),
        (5, 1, 5), (5, 1, 6), (5, 30, 5), (5, 30, 35), (5, 30, 6),
        (30, 1, 5), (30, 1, 30), (30, 1, 31), (30, 2, 5), (30, 2, 31),
        (30, 2, 32), (29, 1, 30), (29, 30, 5), (29, 30, 59), (30, 29, 59),
    ]
    corner_high = [
        (30, 30, 5), (30, 30, 6), (30, 30, 59), (30, 30, 60), (30, 30, 30),
        (30, 30, 31), (30, 30, 29), (30, 30, 32), (29, 29, 58), (29, 29, 29),
        (4, 29, 33), (29, 2, 31), (30, 3, 33), (30, 4, 34), (30, 5, 35),
        (6, 30, 36), (7, 30, 37), (8, 30, 38), (9, 30, 39), (10, 30, 40),
    ]
    suite.add("03_boundary", "corners_low", format_cases(corner_low))
    suite.add("03_boundary", "corners_high", format_cases(corner_high))

    suite.add("04_structured", "sweep_t", format_cases([(10, 10, t) for t in range(5, 21)]))
    suite.add("04_structured", "sweep_girls", format_cases([(4, g, 5) for g in range(1, 21)]))
    suite.add("04_structured", "sweep_boys", format_cases([(b, 1, 5) for b in range(4, 24)]))
    suite.add("04_structured", "equal_pools", format_cases([(s, s, s) for s in range(5, 25)]))

    suite.add("05_adversarial", "wide_sum_range", format_cases([(30, 30, t) for t in range(21, 41)]))
    suite.add("05_adversarial", "tight_high_boys", format_cases([(30, 1 + (i % 5), 27 + (i % 5)) for i in range(20)]))
    suite.add("05_adversarial", "tight_low_boys", format_cases([(4 + (i % 5), 30, 5 + i) for i in range(20)]))

    suite.random_cases(make_random_block, seeds=32, per_seed=20)

    suite.exhaustive_cases(build_exhaustive)

    suite.add("08_max_input", "all_max_t", format_cases([(30, 30, 60)] * 20))
    suite.add("08_max_input", "descending_t", format_cases([(30, 30, 60 - i) for i in range(20)]))

    suite.add("09_max_output", "all_peak_ways", format_cases([(30, 30, 30)] * 20))
    near_peak = [(30, 30, 30), (30, 30, 29), (30, 30, 31), (30, 29, 30), (29, 30, 30)] * 4
    suite.add("09_max_output", "near_peak_mix", format_cases(near_peak))

    suite.add("10_format", "blank_lines", "\n\n3\n\n4 1 5\n\n30 30 20\n\n12 8 10\n\n", raw=True)
    suite.add("10_format", "extra_spaces", "  3   \n  4   1    5  \n   30   30   30 \n 15  10   12  \n", raw=True)
    suite.add("10_format", "crlf_layout", "4\r\n4 1 5\r\n\r\n10 5 8\r\n30 30 20\r\n30 30 30\r\n", raw=True)

    suite.add("11_state", "repeated_identical", format_cases([(30, 30, 20)] * 20))
    suite.add("11_state", "alternating_min_max", format_cases([(4, 1, 5) if i % 2 == 0 else (30, 30, 30) for i in range(20)]))

    peak_list = [
        (30, 30, 30), (30, 30, 29), (30, 30, 31), (30, 30, 28), (30, 30, 32),
        (30, 30, 15), (30, 30, 45), (30, 30, 5), (30, 30, 59), (30, 30, 60),
        (29, 30, 29), (30, 29, 29), (28, 30, 29), (30, 28, 29), (30, 15, 22),
        (15, 30, 22), (25, 25, 25), (20, 30, 25), (30, 20, 25), (26, 26, 26),
    ]
    suite.add("12_numeric", "peak_values", format_cases(peak_list))
    int32_edge = [
        (18, 18, 15), (18, 18, 16), (17, 17, 17), (16, 17, 16), (17, 16, 16),
        (18, 17, 17), (17, 18, 17), (19, 17, 18), (20, 15, 17), (20, 16, 17),
        (20, 16, 18), (21, 15, 18), (22, 14, 18), (23, 13, 18), (24, 12, 18),
        (25, 11, 18), (26, 10, 18), (27, 9, 18), (28, 8, 18), (29, 7, 18),
    ]
    suite.add("12_numeric", "around_int32", format_cases(int32_edge))

    suite.add("13_long_run", "max_work_t31", format_cases([(30, 30, 31)] * 20))
    suite.add("13_long_run", "max_work_cycle", format_cases([(30, 30, 28 + (i % 5)) for i in range(20)]))

    extreme_cases = [(30, 30, 30)] * 10 + [(30, 30, 60), (30, 30, 59), (30, 30, 31), (30, 30, 29), (30, 30, 32), (30, 30, 28), (30, 30, 33), (30, 30, 27), (30, 30, 34), (30, 30, 26)]
    suite.add("14_extreme", "combined_max", format_cases(extreme_cases))

    suite.add("15_envelope", "no_trailing_newline", "3\n4 1 5\n30 30 20\n30 30 30", raw=True)
    leading_zero_lines = ["020"] + [f"030\t030\t0{25 + i}" if i < 10 else f"00{4 + (i % 5)}\t0{10 + i}\t0{15 + (i % 4)}  " for i in range(19)]
    leading_zero_lines.append("004\t001\t005")
    suite.add("15_envelope", "leading_zeros_tabs_crlf", "\r\n".join(leading_zero_lines), raw=True)
    suite.add("15_envelope", "blank_only_separators", "2\n   \t  \n4 1 5\n\t\t\n30 30 30\n   \n", raw=True)

    suite.skip(
        "16_recursion",
        "Combinatorial summation over a fixed Pascal triangle uses flat iterative loops with no recursion, trees, or graphs.",
    )
    suite.skip(
        "17_memory",
        "Input bounds cap B and G at 30, so the entire binomial table uses a fixed 31x31 array of int64 with no dynamic allocation.",
    )
    suite.skip(
        "18_precision",
        "All inputs and outputs are exact integers computed with integer addition and multiplication; the problem contains no floating-point values or rounding.",
    )
    suite.skip(
        "19_collision",
        "The algorithm indexes a dense 2D array by small integers B and G at most 30 and uses no hash tables, maps, or key lookups.",
    )
    suite.skip(
        "20_heuristic_trap",
        "The problem asks for an exact count of valid groups via Vandermonde summation; there is no greedy choice, optimization, or heuristic.",
    )

    report = suite.write()
    print(f"wrote {report['case_count']} cases for {report['code']}")


if __name__ == "__main__":
    main()
