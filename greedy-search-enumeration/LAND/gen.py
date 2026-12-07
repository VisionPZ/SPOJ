#!/usr/bin/env python3
import random
import sys
from math import isqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOOLS = None
for parent in ROOT.parents:
    for candidate in (parent / "skills" / "spoj" / "tools", parent / "bin"):
        if (candidate / "spoj_hardcases.py").exists():
            TOOLS = candidate
            break
    if TOOLS is not None:
        break
sys.path.insert(0, str(TOOLS))
from spoj_hardcases import Suite

MAX_BLOCK_COUNT = 10000
ALL_BLOCK_COUNTS = list(range(1, MAX_BLOCK_COUNT + 1))

HARD_VALUES = [9587, 8093, 9437, 8747, 8807, 9902, 9998, 8933, 8117, 9818,
               9293, 6563, 9949, 302, 359, 6621]

SQUARE_HALVES = [2, 8, 18, 32, 50, 72, 98, 128]

SOLUTION_CACHE = {}


def minimal_sides(block_count):
    cached = SOLUTION_CACHE.get(block_count)
    if cached is not None:
        return cached
    doubled_area = 2 * block_count
    root_area = isqrt(doubled_area)
    if root_area * root_area == doubled_area:
        pair = (root_area, 1)
    else:
        side_length = root_area
        block_side = 1
        residual = root_area * root_area - doubled_area
        while residual != 1:
            magnitude = abs(residual)
            inverse = pow(block_side % magnitude, -1, magnitude)
            base_multiplier = (-side_length * inverse) % magnitude
            step = (root_area - base_multiplier) // magnitude
            chosen_multiplier = base_multiplier + step * magnitude
            chosen_gap = abs(chosen_multiplier * chosen_multiplier - doubled_area)
            for offset in (-1, 0, 1, 2):
                candidate = base_multiplier + (step + offset) * magnitude
                if candidate <= 0:
                    continue
                gap = abs(candidate * candidate - doubled_area)
                if gap < chosen_gap or (gap == chosen_gap and candidate < chosen_multiplier):
                    chosen_gap = gap
                    chosen_multiplier = candidate
            side_length, block_side, residual = (
                (side_length * chosen_multiplier + doubled_area * block_side) // magnitude,
                (side_length + block_side * chosen_multiplier) // magnitude,
                (chosen_multiplier * chosen_multiplier - doubled_area) // residual,
            )
        pair = (side_length, block_side)
    SOLUTION_CACHE[block_count] = pair
    return pair


def brute_sides(doubled_area):
    candidate = isqrt(doubled_area)
    while True:
        candidate += 1
        remainder = candidate * candidate - 1
        if remainder % doubled_area != 0:
            continue
        quotient = remainder // doubled_area
        block_side = isqrt(quotient)
        if block_side > 0 and block_side * block_side == quotient:
            return (candidate, block_side)


def oracle(text):
    lines = []
    case_number = 0
    for token in text.split():
        block_count = int(token)
        if block_count == 0:
            break
        case_number += 1
        side_length, block_side = minimal_sides(block_count)
        lines.append(f"Case {case_number}: {side_length} {block_side}")
    return "\n".join(lines) + "\n" if lines else ""


def block_text(counts):
    return "".join(f"{value}\n" for value in counts) + "0\n"


def random_block(random_source, count):
    picked = []
    for index in range(count):
        if index % 3 == 0:
            picked.append(random_source.choice(HARD_VALUES))
        else:
            picked.append(random_source.randint(1, MAX_BLOCK_COUNT))
    return block_text(picked)


def exhaustive_blocks():
    for start in range(1, 401, 20):
        yield f"n{start:04d}", block_text(list(range(start, start + 20)))


for block_count in ALL_BLOCK_COUNTS:
    doubled_area = 2 * block_count
    side_length, block_side = minimal_sides(block_count)
    root_area = isqrt(doubled_area)
    wanted_residual = 0 if root_area * root_area == doubled_area else 1
    achieved_residual = side_length * side_length - doubled_area * block_side * block_side
    assert achieved_residual == wanted_residual

for block_count in ALL_BLOCK_COUNTS:
    doubled_area = 2 * block_count
    root_area = isqrt(doubled_area)
    if root_area * root_area == doubled_area:
        continue
    if minimal_sides(block_count)[0] <= 4000:
        assert brute_sides(doubled_area) == minimal_sides(block_count)

for block_count in (1, 2, 3, 5, 8, 302, 359, 6621, 9587, 9949):
    doubled_area = 2 * block_count
    root_area = isqrt(doubled_area)
    if root_area * root_area != doubled_area and minimal_sides(block_count)[0] <= 20000:
        assert brute_sides(doubled_area) == minimal_sides(block_count)

assert minimal_sides(1) == (3, 2)
assert minimal_sides(2) == (2, 1)
assert minimal_sides(3) == (5, 2)
assert minimal_sides(5) == (19, 6)
assert minimal_sides(8) == (4, 1)
assert oracle("1\n2\n0\n") == "Case 1: 3 2\nCase 2: 2 1\n"
assert len(str(minimal_sides(9587)[0])) == 148
assert len(str(minimal_sides(9949)[0])) == 42

MAX_INPUT_TEXT = block_text(ALL_BLOCK_COUNTS)
MAX_OUTPUT_TEXT = oracle(MAX_INPUT_TEXT)

shuffled_counts = list(ALL_BLOCK_COUNTS)
random.Random(20261207).shuffle(shuffled_counts)

suite = Suite("LAND", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT_TEXT.encode()),
              max_output_bytes=len(MAX_OUTPUT_TEXT.encode()))
suite.sample("1\n2\n0\n")
suite.add_many("02_tiny", [
    block_text([1]),
    block_text([2]),
    block_text([3]),
    block_text([4]),
    block_text([5]),
    block_text([1, 2, 3]),
    block_text([1, 2, 3, 4, 5]),
])
suite.add_many("03_boundary", [
    block_text([1, MAX_BLOCK_COUNT]),
    block_text([MAX_BLOCK_COUNT, 1]),
    block_text([9999, MAX_BLOCK_COUNT]),
    block_text([MAX_BLOCK_COUNT]),
    block_text([9999]),
    block_text(SQUARE_HALVES),
    block_text([2, 8, 18, 32]),
    block_text([9587, 9999]),
])
suite.add_many("04_structured", [
    block_text(list(range(1, 101))),
    block_text(list(range(100, 0, -1))),
    block_text([7] * 30),
    block_text([3, 9] * 15),
    block_text(list(range(298, 307))),
    block_text([2, 4, 6, 8, 10, 12, 14, 16] * 2),
])
suite.add_many("05_adversarial", [
    block_text([302]),
    block_text([302, 359]),
    block_text(HARD_VALUES),
    block_text(sorted(HARD_VALUES, reverse=True)),
    block_text([6621, 302]),
    block_text([9587] * 3),
])
suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "all_counts", MAX_INPUT_TEXT)
suite.add("09_max_output", "shuffled_counts", block_text(shuffled_counts))
suite.add("10_format", "crlf", "1\r\n302\r\n0\r\n", raw=True)
suite.add("10_format", "spaces_tabs", " 1 \n\t302\t\n 0 \n", raw=True)
suite.add("10_format", "short_with_blank", "9999\n  0\n", raw=True)
suite.add("10_format", "leading_zeros", "0001\n0002\n0009587\n0\n", raw=True)
suite.add("10_format", "no_final_break", "1\n2\n3\n0", raw=True)
suite.add_many("11_state", [
    block_text([9587] * 20),
    block_text([9949, 9587] * 10),
    block_text([1, MAX_BLOCK_COUNT, 2, 9999] * 10),
    block_text([359, 6621, 359, 6621, 302, 302] * 5),
])
suite.add_many("12_numeric", [
    block_text([9949]),
    block_text([MAX_BLOCK_COUNT, 9999, 9998, 9997, 9996]),
    block_text([9587, 9949]),
    block_text(list(range(9990, MAX_BLOCK_COUNT + 1))),
    block_text([6, 12, 20, 30, 42, 56, 72, 90]),
])
suite.add_many("13_long_run", [
    ("cycle_thousand", block_text([index % 1000 + 1 for index in range(8000)]), ""),
    ("cycle_997", block_text([index % 997 + 1 for index in range(6000)]), ""),
])
suite.add_many("14_extreme", [
    ("paired_giants", block_text([HARD_VALUES[index % 2] for index in range(4000)]), ""),
    ("two_giants", block_text([9998] * 2000 + [9587] * 2000), ""),
])
suite.add("15_envelope", "no_final_break_pair", "9587\n302\n0", raw=True)
suite.add("15_envelope", "blank_around_crlf", "\r\n1\r\n2\r\n0\r\n", raw=True)
suite.add("15_envelope", "trailing_blank_lines", "1\n2\n0\n\n\n\n", raw=True)
suite.add("17_memory", "descending_counts", block_text(list(range(MAX_BLOCK_COUNT, 0, -1))))
suite.add_many("20_heuristic_trap", [
    block_text([2, 3, 5, 6, 7, 8, 10, 11, 12, 13, 14, 15, 17, 18, 19, 20]),
    block_text([302, 359, 6621, 9949, 9587, 8093]),
])
suite.skip("16_recursion", "The statement is a flat list of independent block counts, so no recursive or chained structure exists to exercise.")
suite.skip("18_precision", "The statement asks for exact integer side lengths only, so no floating-point rounding boundary exists.")
suite.skip("19_collision", "The oracle and the solution use continued fractions and no hash container, so key collisions cannot arise.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
