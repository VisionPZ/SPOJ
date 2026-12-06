#!/usr/bin/env python3
import math
import random
import sys
from itertools import accumulate
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = """5
1 2 3 4 5
5
1 2 4
0 2 4
1 2 4
0 4 5
1 1 5
4
10 10 10 10
3
1 1 4
0 2 3
1 1 4
"""

SAMPLE_OUT = """Case #1:
9
4
6

Case #2:
40
26

"""

LIMIT_SUM = 10**18
VALUE_LIMIT = LIMIT_SUM - 1


def oracle(text):
    tokens = [int(token) for token in text.split()]
    cursor = 0
    case_number = 1
    lines = []
    while cursor < len(tokens):
        value_count = tokens[cursor]
        cursor += 1
        values = tokens[cursor:cursor + value_count]
        cursor += value_count
        operation_count = tokens[cursor]
        cursor += 1
        prefix = None
        lines.append(f"Case #{case_number}:")
        for _ in range(operation_count):
            kind = tokens[cursor]
            left = tokens[cursor + 1] - 1
            right = tokens[cursor + 2] - 1
            cursor += 3
            if left > right:
                left, right = right, left
            if kind == 0:
                for index in range(left, right + 1):
                    values[index] = math.isqrt(values[index])
                prefix = None
            else:
                if prefix is None:
                    prefix = [0] + list(accumulate(values))
                lines.append(str(prefix[right + 1] - prefix[left]))
        lines.append("")
        case_number += 1
    return "\n".join(lines) + "\n"


def case_text(values, operations):
    lines = [str(len(values)), " ".join(str(value) for value in values), str(len(operations))]
    lines.extend(f"{kind} {left} {right}" for kind, left, right in operations)
    return "\n".join(lines) + "\n"


def pack(cases):
    return "".join(case_text(values, operations) for values, operations in cases)


def range_operations(n, kinds=(0, 1)):
    operations = []
    for kind in kinds:
        for left in range(1, n + 1):
            for right in range(left, n + 1):
                operations.append((kind, left, right))
    return operations


def random_case(rng, max_n=60):
    value_count = rng.randint(1, max_n)
    values = []
    for _ in range(value_count):
        choice = rng.random()
        if choice < 0.25:
            values.append(rng.randint(1, 4))
        elif choice < 0.5:
            values.append(rng.randint(1, 10**6))
        elif choice < 0.8:
            values.append(rng.randint(1, 10**12))
        else:
            values.append(rng.randint(1, LIMIT_SUM // value_count // 4))
    operation_count = rng.randint(1, max_n)
    operations = []
    for _ in range(operation_count):
        left = rng.randint(1, value_count)
        right = rng.randint(1, value_count)
        operations.append((rng.randint(0, 1), left, right))
    return values, operations


def random_block(rng, per_seed):
    return pack([random_case(rng) for _ in range(per_seed)])


def exhaustive_blocks():
    values = (1, 2, 3, 4, 16)
    arrays = []
    for length in (1, 2, 3):
        for code in range(len(values) ** length):
            digits = []
            current = code
            for _ in range(length):
                digits.append(values[current % len(values)])
                current //= len(values)
            arrays.append(digits)
    for start in range(0, len(arrays), 20):
        group = arrays[start:start + 20]
        label = f"g{start // 20:03d}"
        yield label, pack([(array, range_operations(len(array))) for array in group])


def burst_case(rng, value_count=100000, value=10**10, span=6, updates=50000, queries=50000):
    values = [value] * value_count
    operations = []
    for _ in range(updates):
        left = rng.randint(1, value_count - span + 1)
        operations.append((0, left, left + span - 1))
    for _ in range(queries):
        left = rng.randint(1, value_count)
        right = rng.randint(left, value_count)
        operations.append((1, left, right))
    return values, operations


def full_range_case(rng, value_count=100000, value=10**18 - 1, updates=50000, queries=50000,
                    single_updates=49994):
    values = [rng.randint(value // 2, value) for _ in range(value_count)]
    operations = []
    for _ in range(6):
        operations.append((0, 1, value_count))
    for index in range(single_updates):
        position = (index * 7919) % value_count + 1
        operations.append((0, position, position))
    for _ in range(queries):
        left = rng.randint(1, value_count)
        right = rng.randint(left, value_count)
        operations.append((1, left, right))
    assert len(operations) == updates + queries
    return values, operations


assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("1\n16\n5\n1 1 1\n0 1 1\n1 1 1\n0 1 1\n1 1 1\n") == "Case #1:\n16\n4\n2\n\n"
assert oracle("2\n9 8\n2\n1 2 1\n1 1 2\n") == "Case #1:\n17\n17\n\n"
assert math.isqrt(10**18 - 1) == 999999999
assert math.isqrt(10**18 - 1 - 99999) == 999999999

suite = Suite("GSS4", oracle, ROOT, level=2,
              max_input_bytes=2783074, max_output_bytes=1900010)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    case_text([1], [(1, 1, 1), (0, 1, 1), (1, 1, 1)]),
    case_text([2], [(0, 1, 1), (1, 1, 1)]),
    case_text([3], [(1, 1, 1), (0, 1, 1), (1, 1, 1)]),
    case_text([65536], [(1, 1, 1), (0, 1, 1), (1, 1, 1), (0, 1, 1), (1, 1, 1)]),
    case_text([1, 1], [(1, 1, 2), (0, 1, 2), (1, 1, 2)]),
    case_text([1, 1, 1], [(0, 1, 3), (1, 1, 3), (0, 2, 2)]),
])
big_head = LIMIT_SUM - 1 - 99999
suite.add_many("03_boundary", [
    case_text([big_head] + [1] * 99999,
              [(1, 1, 1), (1, 100000, 100000), (1, 1, 100000), (1, 100000, 1)]),
    case_text([LIMIT_SUM - 2, 1], [(1, 1, 2), (0, 1, 1), (0, 2, 2), (1, 1, 2)]),
    case_text([LIMIT_SUM - 1], [(1, 1, 1), (0, 1, 1), (1, 1, 1)]),
    case_text([1], [(0, 1, 1), (1, 1, 1)]),
    case_text([999999999999999998, 1],
              [(0, 1, 2), (1, 1, 2), (0, 2, 1), (1, 2, 1)]),
])
suite.add_many("04_structured", [
    case_text(list(range(1, 1001)), [(1, 1, 1000), (0, 1, 1000), (1, 1, 1000), (1, 500, 1000)]),
    case_text(list(range(1000, 0, -1)), [(0, 1, 1000), (1, 1, 1000), (0, 1, 500), (1, 1, 1000)]),
    case_text([65536] * 1000, [(1, 1, 1000), (0, 1, 1000), (1, 1, 1000), (0, 1, 1000), (1, 1, 1000)]),
    case_text([17] * 1000, [(0, 1, 1000), (0, 1, 1000), (0, 1, 1000), (1, 1, 1000)]),
    case_text([1 if index % 2 == 0 else 10**10 for index in range(1000)],
              [(1, 1, 1000), (0, 1, 1000), (1, 1, 1000), (0, 250, 750)]),
    case_text([10**10] * 500 + [1] * 500,
              [(1, 1, 1000), (0, 1, 1000), (1, 1, 1000), (1, 500, 501)]),
    case_text([(index * 37) % 1000 + 1 for index in range(1000)],
              [(0, 1, 1000), (1, 1, 1000), (0, 2, 999), (1, 1, 1000)]),
    case_text([2, 3, 4, 16, 17, 256, 65536] * 140,
              [(0, 1, 980), (1, 1, 980), (0, 490, 980), (1, 1, 980)]),
])
adversarial_rng = random.Random(20261203)
suite.add("05_adversarial", "max_cases",
          pack([burst_case(adversarial_rng) for _ in range(2)]
                + [full_range_case(adversarial_rng)]))
suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_blocks)
max_input_rng = random.Random(20261204)
suite.add("08_max_input", "max_single_case",
          pack([burst_case(max_input_rng, value=10**13 - 1, span=8,
                           updates=50000, queries=50000)]))
max_output_values = [LIMIT_SUM - 1 - 99999] + [1] * 99999
suite.add("09_max_output", "all_queries",
          case_text(max_output_values, [(1, 1, 100000)] * 100000))
suite.add_many("10_format", [
    "2\r\n9 8\r\n2\r\n1 2 1\r\n0 1 2\r\n",
    "\n\n3\n1 1 1\n3\n1 1 3\n0 1 3\n1 1 3\n\n\n2\n16 4\n2\n0 1 2\n1 1 2\n\n",
    "   2    10   10  \n 3\n 0  1  2 \n 1  1  2 \n 1 2 1 \n",
    "1\n256\n3\n0 1 1\n0 1 1\n1 1 1",
])
state_rng = random.Random(20261205)
state_block = case_text([10**10] * 200, [(0, 1, 200), (1, 1, 200), (0, 50, 150), (1, 1, 200)] * 5)
suite.add_many("11_state", [
    state_block * 20,
    pack([(list(range(1, 51)), [(0, 1, 50), (1, 1, 50)])] * 10
         + [(list(range(10**10, 10**10 + 50)), [(0, 1, 50), (1, 1, 50)])] * 10),
    pack([random_case(state_rng, max_n=8) for _ in range(120)]),
])
suite.add_many("12_numeric", [
    case_text([LIMIT_SUM - 1 - 99999] + [1] * 99999, [(1, 1, 100000), (0, 1, 1), (1, 1, 100000)]),
    case_text([10**13] * 99999 + [1], [(1, 1, 100000), (0, 1, 100000), (1, 1, 100000)]),
    case_text([999999998000000001], [(0, 1, 1), (1, 1, 1), (0, 1, 1), (1, 1, 1)]),
    case_text([999999999999999999], [(0, 1, 1), (1, 1, 1), (0, 1, 1), (1, 1, 1)]),
    case_text([2, 3, 4, 15, 16, 17, 255, 256, 257], [(0, 1, 9), (1, 1, 9), (0, 1, 9), (1, 1, 9)]),
])
long_run_rng = random.Random(20261206)
suite.add("13_long_run", "two_bursts",
          pack([burst_case(long_run_rng, value=10**12 + index, span=6,
                           updates=50000, queries=50000) for index in range(2)]))
extreme_rng = random.Random(20261207)
suite.add("14_extreme", "max_everything",
          pack([full_range_case(extreme_rng, value=VALUE_LIMIT,
                                updates=50000, queries=50000)]))
suite.add_many("15_envelope", [
    "1\r\n4\r\n2\r\n1 1 1\r\n0 1 1",
    "\t1\n\t9\n\t1\n\t1  1  1\n",
    "1\n4\n1\n0 1 1\n",
])
memory_rng = random.Random(20261208)
memory_values = [5000000000000 - index for index in range(100000)]
memory_operations = [(1, 1, 100000)] * 100000
suite.add("17_memory", "max_tables", case_text(memory_values, memory_operations))
suite.skip("16_recursion", "the skip links and the Fenwick tree are walked by loops, not recursion")
suite.skip("18_precision", "every value and answer is an exact integer and the square root uses integer correction")
suite.skip("19_collision", "the statement has no hash container and the solution uses flat arrays")
suite.skip("20_heuristic_trap", "the skip structure is exact and no greedy or approximate choice exists")

if __name__ == "__main__":
    report = suite.write()
    print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
