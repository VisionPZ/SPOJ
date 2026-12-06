#!/usr/bin/env python3
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

sys.set_int_max_str_digits(2000000)
MAX_SIDE = 100
MAX_TOTAL = MAX_SIDE * MAX_SIDE
ANSWER_CACHE = {}

BUS_PAIRS = {}
for bus_count in range(1, MAX_SIDE + 1):
    for bus_capacity in range(1, MAX_SIDE + 1):
        BUS_PAIRS.setdefault(bus_count * bus_capacity, (bus_count, bus_capacity))


def largest_totals(count, offset=0):
    ordered = sorted(BUS_PAIRS, reverse=True)[offset:offset + count]
    return [BUS_PAIRS[total] for total in ordered]


def divisor_count(value):
    total = 0
    index = 1
    while index * index <= value:
        if value % index == 0:
            total += 1 if index * index == value else 2
        index += 1
    return total


def most_divisor_totals(count):
    ordered = sorted(BUS_PAIRS, key=lambda total: (-divisor_count(total), -total))
    return [BUS_PAIRS[total] for total in ordered[:count]]


def uniform_partition_count(total, block_size):
    group_count = total // block_size
    if block_size == 1:
        return 1
    return math.factorial(total) // (
        (math.factorial(block_size) ** group_count) * math.factorial(group_count))


def answer_for(total):
    if total not in ANSWER_CACHE:
        total_answer = 0
        for divisor in range(1, total + 1):
            if total % divisor == 0:
                total_answer += uniform_partition_count(total, divisor)
        ANSWER_CACHE[total] = total_answer
    return ANSWER_CACHE[total]


def oracle(text):
    values = [int(value) for value in text.split()]
    case_count = values[0]
    cursor = 1
    lines = []
    for _ in range(case_count):
        bus_count = values[cursor]
        bus_capacity = values[cursor + 1]
        cursor += 2
        lines.append(str(answer_for(bus_count * bus_capacity)))
    return "\n".join(lines) + "\n"


def rendered(pairs):
    return str(len(pairs)) + "\n" + "".join(
        f"{bus_count} {bus_capacity}\n" for bus_count, bus_capacity in pairs)


SAMPLE = "3\n2 2\n1 6\n2 3\n"
SAMPLE_OUT = "5\n27\n27\n"
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("1\n1 4\n") == "5\n"
assert oracle("1\n1 1\n") == "1\n"
assert oracle("1\n3 2\n") == "27\n"
assert answer_for(6) == 27
assert answer_for(12) == 32034
assert answer_for(16) == 4661087

suite = Suite("TMB", oracle, ROOT, level=2, max_input_bytes=804,
              max_output_bytes=2657400)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    rendered([(1, 1), (2, 2)]),
    rendered([(2, 1), (1, 2)]),
    rendered([(1, 2), (3, 1)]),
    rendered([(3, 2), (2, 3)]),
    rendered([(1, 10)]),
    rendered([(5, 5)]),
    rendered([(6, 1), (1, 6)]),
    rendered([(2, 7), (7, 2)]),
])

suite.add_many("03_boundary", [
    rendered([(1, 1), (3, 3)]),
    rendered([(1, 100)]),
    rendered([(100, 1)]),
    rendered([(100, 100)]),
    rendered([(100, 99)]),
    rendered([(99, 100)]),
    rendered([(2, 100)]),
    rendered([(100, 2)]),
])

suite.add_many("04_structured", [
    rendered([(1, 6), (2, 3), (3, 2), (6, 1)]),
    rendered([(2, 6), (3, 4), (4, 3), (6, 2)]),
    rendered([(4, 4), (2, 8), (8, 2), (1, 16)]),
    rendered([(5, 5), (1, 25), (25, 1)]),
    rendered([(10, 10), (4, 25), (25, 4)]),
    rendered([(6, 6), (4, 9), (9, 4), (36, 1)]),
    rendered([(7, 7), (1, 49), (49, 1)]),
    rendered([(8, 8), (4, 16), (16, 4)]),
])

suite.add_many("05_adversarial", [
    rendered([(100, 100)] * 5),
    rendered([(97, 97)] * 5),
    rendered([(64, 64)] * 5),
    rendered([(100, 99), (99, 100), (98, 100), (100, 98)]),
    rendered([(89, 89), (83, 83), (79, 79), (73, 73)]),
    rendered(most_divisor_totals(MAX_SIDE)),
])


def random_block(rng, per_seed):
    pairs = []
    for _ in range(per_seed):
        pairs.append((rng.randint(1, 30), rng.randint(1, 30)))
    return rendered(pairs)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_cases():
    for bus_count in range(1, 5):
        for bus_capacity in range(1, 5):
            yield (f"n{bus_count}_k{bus_capacity}",
                   rendered([(bus_count, bus_capacity)]))


suite.exhaustive_cases(exhaustive_cases)

suite.add("08_max_input", "hundred_max_pairs", rendered([(100, 100)] * MAX_SIDE))

suite.add("09_max_output", "hundred_max_answers",
          rendered([(100, 100)] * (MAX_SIDE - 1)))

suite.add_many("10_format", [
    "3\r\n2 2\r\n1 6\r\n2 3\r\n",
    "3\n 2  2 \n1 6\n2 3\n",
    "3\t2\t2\n1\t6\n2\t3\n",
    "\n3\n\n2 2\n\n1 6\n\n2 3\n\n",
])
suite.add("10_format", "no_final_newline", "3\n2 2\n1 6\n2 3", raw=True)

suite.add_many("11_state", [
    rendered([(2, 2), (2, 2), (2, 2), (2, 2)]),
    rendered([(3, 2), (2, 3), (3, 2), (2, 3)]),
    rendered([(1, 6), (6, 1), (1, 6), (6, 1)]),
    rendered([(4, 4), (2, 8), (4, 4), (2, 8)]),
])

suite.add_many("12_numeric", [
    rendered([(100, 100), (100, 99)]),
    rendered([(99, 99), (99, 98)]),
    rendered([(100, 1), (99, 1)]),
    rendered([(1, 100), (1, 99)]),
    rendered([(100, 100), (99, 99), (100, 1), (1, 100)]),
])

suite.add("13_long_run", "hundred_largest_distinct_totals",
          rendered(largest_totals(MAX_SIDE)))

suite.add("14_extreme", "hundred_next_distinct_totals",
          rendered(largest_totals(MAX_SIDE, MAX_SIDE)))

suite.add("15_envelope", "no_final_newline",
          "2\n2 2\n1 6", raw=True)
suite.add("15_envelope", "tabs",
          "2\t2\t2\n1\t6\n", raw=True)
suite.add("15_envelope", "crlf",
          "2 2 2\r\n1 6\r\n", raw=True)
suite.add("15_envelope", "leading_zeros",
          "0002\n0002 0002\n0001 0006\n", raw=True)
suite.add("15_envelope", "blank_lines",
          "\n\n2\n\n2 2\n\n1 6\n\n", raw=True)

suite.add("17_memory", "max_total_ninety_nine",
          rendered([(100, 99)] * MAX_SIDE))
suite.add("17_memory", "hundred_third_distinct_totals",
          rendered(largest_totals(MAX_SIDE, 2 * MAX_SIDE)))

suite.skip("16_recursion", "The count is a product of binomial recurrences over integers; the statement defines no recursive depth limit.")
suite.skip("18_precision", "All counts and answers are exact integers; the statement has no floating-point quantity.")
suite.skip("19_collision", "Bus layouts are small integer pairs with no hash container or adversary-chosen key family.")
suite.skip("20_heuristic_trap", "The divisor sweep enumerates every legal team size exactly; the statement offers no greedy choice.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
