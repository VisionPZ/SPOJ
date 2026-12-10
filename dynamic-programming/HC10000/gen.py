#!/usr/bin/env python3
import random
import sys
from array import array
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MODULUS = 10 ** 9
DIRECT_LIMIT = 2000000
MAX_INDEX = 10 ** 18
MAX_TESTS = 10000
MAX_INPUT_BYTES = 200000
MAX_OUTPUT_BYTES = 100000
MAX_HEIGHT = 62
DEGREE_SPAN = 64

LEVEL_COUNT = [1] * ((MAX_HEIGHT + 1) * DEGREE_SPAN * 2)
WEIGHT_SUM = [0] * len(LEVEL_COUNT)


def shape_slot(height, degree, on_last_level):
    return (height * DEGREE_SPAN + degree) * 2 + on_last_level


def build_shape_tables():
    for height in range(1, MAX_HEIGHT + 1):
        highest_degree = MAX_HEIGHT - height + 1
        for degree in range(highest_degree + 1):
            for on_last_level in (0, 1):
                leaf_total = 0
                for child in range(1, degree + 1):
                    child_on_last = 1 if (child == degree and on_last_level) else 0
                    child_degree = child + 1 if child_on_last else child
                    leaf_total += LEVEL_COUNT[shape_slot(height - 1, child_degree, child_on_last)]
                LEVEL_COUNT[shape_slot(height, degree, on_last_level)] = leaf_total
        for degree in range(highest_degree + 1):
            for on_last_level in (0, 1):
                weight = 0
                offset = 0
                for child in range(1, degree + 1):
                    child_on_last = 1 if (child == degree and on_last_level) else 0
                    child_degree = child + 1 if child_on_last else child
                    sibling = shape_slot(height - 1, child_degree, child_on_last)
                    below = LEVEL_COUNT[shape_slot(height, child_degree, child_on_last)]
                    weight = (weight + WEIGHT_SUM[sibling] +
                              (offset % MODULUS) * (below % MODULUS)) % MODULUS
                    offset += LEVEL_COUNT[sibling]
                WEIGHT_SUM[shape_slot(height, degree, on_last_level)] = weight


build_shape_tables()

LEVEL_BASE = [1, 0]
doubling = 1
for level in range(2, MAX_HEIGHT + 4):
    LEVEL_BASE.append(doubling)
    doubling = doubling * 2 % MODULUS

POWER_TOTAL = [1]
half_count = 1
for exponent in range(1, MAX_HEIGHT + 2):
    level_sum = (half_count % MODULUS) * ((LEVEL_BASE[exponent] + 1) % MODULUS) % MODULUS
    if exponent >= 2:
        level_sum = (level_sum + WEIGHT_SUM[shape_slot(exponent - 2, 2, 1)]) % MODULUS
    POWER_TOTAL.append((POWER_TOTAL[-1] + level_sum) % MODULUS)
    half_count *= 2


def parent_position_prefix(height, degree, on_last_level, leaves):
    parent_level_start = 0
    total = 0
    while True:
        leaf_count = LEVEL_COUNT[shape_slot(height, degree, on_last_level)]
        if leaves == leaf_count:
            whole = (parent_level_start % MODULUS) * (leaf_count % MODULUS) % MODULUS
            if height > 0:
                whole = (whole + WEIGHT_SUM[shape_slot(height - 1, degree, on_last_level)]) % MODULUS
            return (total + whole) % MODULUS
        if height <= 1 or degree == 0:
            return (total + (leaves % MODULUS) * (parent_level_start % MODULUS)) % MODULUS
        consumed_leaves = 0
        running_start = parent_level_start
        child = 1
        while True:
            cut_on_last = 1 if (child == degree and on_last_level) else 0
            cut_degree = child + 1 if cut_on_last else child
            child_leaves = LEVEL_COUNT[shape_slot(height - 1, cut_degree, cut_on_last)]
            if consumed_leaves + child_leaves >= leaves:
                break
            sibling = shape_slot(height - 2, cut_degree, cut_on_last)
            total = (total + (running_start % MODULUS) * (child_leaves % MODULUS) +
                     WEIGHT_SUM[sibling]) % MODULUS
            running_start += LEVEL_COUNT[sibling]
            consumed_leaves += child_leaves
            child += 1
        parent_level_start = running_start
        leaves -= consumed_leaves
        height -= 1
        degree = cut_degree
        on_last_level = cut_on_last


@lru_cache(maxsize=None)
def structural_sum(target):
    if target <= 1:
        return 1
    generation = (target - 1).bit_length()
    half_count_value = 1 << (generation - 1)
    leaves = target - half_count_value
    level_sum = (leaves % MODULUS) * ((LEVEL_BASE[generation] + 1) % MODULUS) % MODULUS
    level_sum = (level_sum + parent_position_prefix(generation - 1, 2, 1, leaves)) % MODULUS
    return (POWER_TOTAL[generation - 1] + level_sum) % MODULUS


direct_prefix = None
direct_reach = 0


def direct_sums(limit):
    global direct_prefix, direct_reach
    if direct_prefix is not None and direct_reach >= limit:
        return direct_prefix
    reach = max(limit, 2)
    values = array("q", bytes(8 * (reach + 1)))
    values[1] = 1
    values[2] = 1
    for index in range(3, reach + 1):
        previous = values[index - 1]
        values[index] = values[previous] + values[index - previous]
    prefix = array("q", bytes(8 * (reach + 1)))
    running = 0
    for index in range(1, reach + 1):
        running = (running + values[index]) % MODULUS
        prefix[index] = running
    direct_prefix = prefix
    direct_reach = reach
    return prefix


def answer(target):
    if target <= DIRECT_LIMIT:
        return direct_sums(min(target, DIRECT_LIMIT))[target]
    return structural_sum(target)


def oracle(text):
    tokens = text.split()
    case_count = int(tokens[0])
    wanted = [int(token) for token in tokens[1:1 + case_count]]
    direct = direct_sums(min(max(wanted), DIRECT_LIMIT))
    answers = []
    for value in wanted:
        if value <= DIRECT_LIMIT:
            answers.append(str(direct[value]))
        else:
            answers.append(str(structural_sum(value)))
    return "\n".join(answers) + "\n"


def block(values):
    return str(len(values)) + "\n" + "\n".join(str(value) for value in values) + "\n"


SAMPLE = """10
1
2
3
4
5
10
100
1000
1000000
1000000000
"""
SAMPLE_OUT = """1
2
4
6
9
32
2818
269446
334706485
137951847
"""

assert oracle(SAMPLE) == SAMPLE_OUT
assert answer(5) == 9
assert answer(10) == 32
assert answer(100) == 2818
assert answer(1000000) == 334706485
assert answer(10 ** 9) == 137951847
assert answer(10 ** 12) == 555218708
assert answer(10 ** 18) == 538475658

checker = random.Random(90210)
for spot in range(1, 4001):
    assert structural_sum(spot) == direct_sums(4000)[spot], spot
for _ in range(400):
    spot = checker.randint(4001, DIRECT_LIMIT)
    assert structural_sum(spot) == direct_sums(DIRECT_LIMIT)[spot], spot
for exponent in range(1, 21):
    spot = 1 << exponent
    for delta in (-2, -1, 1, 2):
        probe = spot + delta
        if 4000 < probe <= DIRECT_LIMIT:
            assert structural_sum(probe) == direct_sums(DIRECT_LIMIT)[probe], probe


def masked_random(rng, count):
    pool_size = count // 4 + 1
    pool = []
    for _ in range(pool_size):
        shape = rng.random()
        if shape < 0.2:
            pool.append(rng.randint(1, 1000))
        elif shape < 0.45:
            pool.append(rng.randint(1, DIRECT_LIMIT))
        elif shape < 0.75:
            pool.append(rng.randint(DIRECT_LIMIT, 10 ** 12))
        else:
            pool.append(rng.randint(10 ** 12, MAX_INDEX))
    return block([pool[rng.randrange(pool_size)] for _ in range(count)])


def exhaustive_blocks():
    yield "upto200", block(list(range(1, 201)))
    yield "upto1000", block(list(range(201, 1001)))
    yield "pairs", block([left * 7 + right for left in range(1, 9) for right in range(1, 9)])
    yield "triples", block([first * 16 + second * 4 + third
                            for first in range(1, 5) for second in range(1, 5)
                            for third in range(1, 5)])


suite = Suite("HC10000", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES, max_output_bytes=MAX_OUTPUT_BYTES)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    block([1]),
    block([2]),
    block([3]),
    block([4]),
    block([1, 2, 3, 4, 5]),
    block([1, 2, 3, 4, 5, 6, 7, 8, 9, 10]),
    block([2] * 7),
    block([2, 3, 4, 5]),
])
suite.add_many("03_boundary", [
    block([1] * 3),
    block([MAX_INDEX]),
    block([MAX_INDEX - 1]),
    block([MAX_INDEX - 2]),
    block([MAX_INDEX - 3]),
    block([10 ** 9]),
    block([10 ** 9 - 1]),
    block([10 ** 9 + 1]),
    block([(1 << 59)]),
    block([(1 << 59) - 1, (1 << 59), (1 << 59) + 1]),
    block([(1 << 40) - 1, (1 << 40), (1 << 40) + 1]),
    block([DIRECT_LIMIT - 1, DIRECT_LIMIT, DIRECT_LIMIT + 1]),
    block([2, MAX_INDEX]),
])
ascending = [1 + index * (MAX_INDEX - 1) // 199 for index in range(200)]
suite.add_many("04_structured", [
    block(ascending),
    block(list(reversed(ascending))),
    block([MAX_INDEX] * 200),
    block([7] * 150),
    block([value for value in ascending[:50] for _ in range(2)]),
    block([1 if index % 2 == 0 else MAX_INDEX for index in range(200)]),
    block(sorted([10 ** 12 + index for index in range(100)] +
                 [MAX_INDEX - index for index in range(100)])),
])
suite.add_many("05_adversarial", [
    block([MAX_INDEX] * (MAX_TESTS - 1) + [1]),
    block([MAX_INDEX - 1] * MAX_TESTS),
    block([(1 << 59)] * MAX_TESTS),
    block([(1 << 59) + 1] * MAX_TESTS),
    block([MAX_INDEX if index % 2 == 0 else MAX_INDEX - 1 for index in range(MAX_TESTS)]),
])
suite.random_cases(masked_random, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_blocks)
suite.add_many("08_max_input", [
    block([MAX_INDEX] * MAX_TESTS),
])
max_output_values = [MAX_INDEX - index for index in range(64)]
suite.add_many("09_max_output", [
    block([max_output_values[index % 64] for index in range(MAX_TESTS)]),
])
suite.add_many("10_format", [
    "5\r\n1\r\n2\r\n10\r\n1000\r\n1000000000\r\n",
    "5\n1\n2\n10\n1000\n1000000000",
    "  5 \n\n1\n\n2\n\n10\n\n1000\n\n1000000000\n\n",
    "5\t1\t2\t10\t1000\t1000000000\n",
    "6\n1\n1\n1\n1\n1\n1\n",
])
suite.add_many("11_state", [
    block([MAX_INDEX] * 120),
    block([1, 2, 3] * 40),
    block([5, MAX_INDEX] * 60),
    block([MAX_INDEX, 1] * 60),
    block([1000000000, 1, 1000000000] * 40),
])
suite.add_many("12_numeric", [
    block([MAX_INDEX, MAX_INDEX - 1, MAX_INDEX - 2]),
    block([999999999999999999, 1000000000, 999999999]),
    block([10 ** 18 - index * 999999937 for index in range(50)]),
    block([10 ** 9 * (index + 1) for index in range(20)]),
])
long_run_values = [MAX_INDEX - step * 7919 for step in range(100)]
suite.add_many("13_long_run", [
    block([long_run_values[index % 100] for index in range(MAX_TESTS)]),
])
extreme_values = [MAX_INDEX if index % 2 == 0 else MAX_INDEX - 1 - index % 200
                  for index in range(MAX_TESTS)]
suite.add_many("14_extreme", [
    block(extreme_values),
])
suite.add("15_envelope", "leading_zeros", "3\n007\n00000010\n0000000000000000001\n")
suite.add("15_envelope", "no_final_newline", "4\n2\n3\n4\n5", raw=True)
suite.add("15_envelope", "crlf_block", "4\r\n3\r\n4\r\n5\r\n6\r\n")
suite.add("15_envelope", "trailing_spaces", "3\n7 \n10 \n100 \n")
suite.add("15_envelope", "huge_token", "1\n000000000000000000000000000000001\n")
suite.add_many("16_recursion", [
    block([(1 << 59) + index % 64 for index in range(MAX_TESTS)]),
])
suite.add_many("17_memory", [
    block([999999999999999999 - (index % 200) * 1000003 for index in range(MAX_TESTS)]),
])
suite.skip("18_precision",
           "The statement asks for exact integer sums modulo 10^9, so no rounding occurs.")
suite.skip("19_collision",
           "The program indexes dense integer tables only, so hash collisions cannot arise.")
suite.skip("20_heuristic_trap",
           "The statement defines the answer exactly; no greedy or approximate choice exists.")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
