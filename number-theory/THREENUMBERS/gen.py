#!/usr/bin/env python3
import random
import sys
from math import gcd
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MAX_CASES = 100000
MAX_DIVISOR = 10000
MAX_POSITION = 1000000000
MAX_INPUT_BYTES = 7 + MAX_CASES * 23
MAX_OUTPUT_BYTES = MAX_CASES * 15

period_cache = {}


def period_table(divisor_first, divisor_second):
    key = (divisor_first, divisor_second)
    table = period_cache.get(key)
    if table is not None:
        return table
    common_multiple = divisor_first // gcd(divisor_first, divisor_second) * divisor_second
    first_period = sorted(
        set(range(divisor_first, common_multiple + 1, divisor_first)) |
        set(range(divisor_second, common_multiple + 1, divisor_second)))
    table = (common_multiple, first_period)
    period_cache[key] = table
    return table


def period_answer(divisor_first, divisor_second, target):
    common_multiple, first_period = period_table(divisor_first, divisor_second)
    blocks, offset = divmod(target - 1, len(first_period))
    return blocks * common_multiple + first_period[offset]


def oracle(text):
    tokens = [int(token) for token in text.split()]
    if not tokens:
        return ""
    case_count = tokens[0]
    cursor = 1
    slots = [1, 1, 1]
    answers = []
    for _ in range(case_count):
        for slot in range(3):
            if cursor < len(tokens):
                slots[slot] = tokens[cursor]
                cursor += 1
        answers.append(str(period_answer(slots[0], slots[1], slots[2])))
    return "\n".join(answers) + "\n"


def brute(divisor_first, divisor_second, target):
    found = 0
    value = 0
    while found < target:
        value += 1
        if value % divisor_first == 0 or value % divisor_second == 0:
            found += 1
    return value


def case_block(triples):
    return str(len(triples)) + "\n" + "".join(
        f"{divisor_first} {divisor_second} {target}\n"
        for divisor_first, divisor_second, target in triples)


def truncated_block(triples, case_count):
    return str(case_count) + "\n" + "".join(
        f"{divisor_first} {divisor_second} {target}\n"
        for divisor_first, divisor_second, target in triples)


for first in range(1, 8):
    for second in range(1, 8):
        for position in range(1, 8):
            assert period_answer(first, second, position) == brute(
                first, second, position), (first, second, position)

assert oracle("1\n2 3 10\n") == "15\n"
assert oracle("1\n2 2 5\n") == "10\n"
assert oracle("1\n4 6 8\n") == "24\n"
assert oracle("3\n2 3 10\n4 5 8\n") == "15\n20\n20\n"
assert oracle("2\n1 1 1\n") == "1\n1\n"
assert period_answer(1, 1, MAX_POSITION) == MAX_POSITION
assert period_answer(MAX_DIVISOR, MAX_DIVISOR, MAX_POSITION) == 10000000000000
assert period_answer(6, 10, 8) == 36
assert period_answer(2, 4, 5) == 10
assert brute(2, 4, 5) == 10
assert brute(9, 10, 7) == 36
assert period_answer(9, 10, 7) == 36

suite = Suite("THREENUMBERS", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES,
              max_output_bytes=MAX_OUTPUT_BYTES)
suite.sample("1\n2 3 10\n")
suite.add_many("02_tiny", [
    case_block([(1, 1, 1)]),
    case_block([(1, 1, 2), (1, 2, 1), (2, 1, 1), (2, 2, 1)]),
    case_block([(1, MAX_DIVISOR, 1), (MAX_DIVISOR, 1, 1),
                (MAX_DIVISOR, MAX_DIVISOR, 1)]),
    case_block([(1, 1, MAX_POSITION)]),
    case_block([(2, 2, MAX_POSITION)]),
    case_block([(2, 4, 5), (4, 2, 5), (3, 9, 9)]),
])
suite.add_many("03_boundary", [
    case_block([(1, 1, 1), (1, 1, MAX_POSITION)]),
    case_block([(MAX_DIVISOR, MAX_DIVISOR, 1),
                (MAX_DIVISOR, MAX_DIVISOR, MAX_POSITION)]),
    case_block([(MAX_DIVISOR, 1, MAX_POSITION), (1, MAX_DIVISOR, MAX_POSITION)]),
    case_block([(MAX_DIVISOR - 1, MAX_DIVISOR, MAX_POSITION),
                (MAX_DIVISOR, MAX_DIVISOR - 1, MAX_POSITION)]),
    case_block([(2, MAX_DIVISOR, MAX_POSITION),
                (MAX_DIVISOR, MAX_DIVISOR - 2, MAX_POSITION)]),
    case_block([(MAX_DIVISOR, MAX_DIVISOR - 1, 1),
                (MAX_DIVISOR - 1, MAX_DIVISOR, 1),
                (MAX_DIVISOR, MAX_DIVISOR, 2)]),
    case_block([(1, MAX_DIVISOR - 1, MAX_POSITION),
                (MAX_DIVISOR - 1, 1, MAX_POSITION)]),
])
suite.add_many("04_structured", [
    case_block([(7, 7, target) for target in
                (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 1000, MAX_POSITION)]),
    case_block([(3, 9999, MAX_POSITION), (9999, 3, MAX_POSITION),
                (4, MAX_DIVISOR, MAX_POSITION),
                (MAX_DIVISOR, 4, MAX_POSITION),
                (2, MAX_DIVISOR, MAX_POSITION),
                (MAX_DIVISOR, 2, MAX_POSITION)]),
    case_block([(9999, MAX_DIVISOR, MAX_POSITION),
                (MAX_DIVISOR, 9999, MAX_POSITION),
                (9997, 9999, MAX_POSITION),
                (9998, MAX_DIVISOR, MAX_POSITION)]),
    case_block([(5, 7, 100)] * 10),
    case_block([(2, 3, 10), (3, 2, 10)] * 6),
    case_block([(2, 3, target) for target in range(1, 21)]),
    case_block([(9999, MAX_DIVISOR, target) for target in
                (1, 2, 5, 10, 100, 1000, 10 ** 6, MAX_POSITION)]),
    case_block([(value, value + 1, MAX_POSITION) for value in range(2, 12)]),
    case_block([(value, value + 1, MAX_POSITION) for value in range(11, 1, -1)]),
])
suite.add_many("05_adversarial", [
    truncated_block([(2, 3, 10)], 2),
    truncated_block([(2, 3, 10)], 4),
    truncated_block([(4, 6, 8), (9999, MAX_DIVISOR, MAX_POSITION)], 5),
    truncated_block([(1, 1, MAX_POSITION)], 3),
    truncated_block([(7, 7, 7)] * 99, 100),
    case_block([(9999, MAX_DIVISOR, MAX_POSITION)] * 200),
    truncated_block([(1 + index % 9, 2 + index % 8, 1 + (index * 37) % 1000)
                     for index in range(9999)], 10000),
    truncated_block([(1 + index % 11, 2 + index % 7, 1 + (index * 53) % 100000)
                     for index in range(99999)], 100000),
])


def random_block(random_source, count):
    wide_pairs = [(MAX_DIVISOR, MAX_DIVISOR - 1), (MAX_DIVISOR - 1, MAX_DIVISOR),
                  (MAX_DIVISOR - 2, MAX_DIVISOR - 1),
                  (MAX_DIVISOR, MAX_DIVISOR - 3),
                  (MAX_DIVISOR - 1, MAX_DIVISOR - 7),
                  (MAX_DIVISOR, MAX_DIVISOR - 9),
                  (MAX_DIVISOR - 2, MAX_DIVISOR - 3),
                  (MAX_DIVISOR, MAX_DIVISOR - 1)]
    triples = []
    for _ in range(count):
        mode = random_source.randrange(5)
        if mode == 0:
            divisor_first = random_source.randint(1, 50)
            divisor_second = random_source.randint(1, 50)
            target = random_source.randint(1, MAX_POSITION)
        elif mode == 1:
            divisor_first = random_source.randint(1, 12)
            divisor_second = random_source.randint(1, 12)
            target = random_source.randint(1, MAX_POSITION)
        elif mode == 2:
            divisor_first = random_source.randint(1, 20)
            divisor_second = random_source.randint(1, 20)
            target = random_source.randint(1, 100)
        elif mode == 3:
            divisor_first = random_source.randint(2, 12)
            divisor_second = divisor_first * random_source.randint(1, 12)
            target = random_source.randint(1, MAX_POSITION)
        else:
            divisor_first, divisor_second = wide_pairs[
                random_source.randrange(len(wide_pairs))]
            target = random_source.randint(MAX_POSITION // 2, MAX_POSITION)
        triples.append((divisor_first, divisor_second, target))
    return case_block(triples)


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_blocks():
    triples = [(divisor_first, divisor_second, target)
               for divisor_first in range(1, 7)
               for divisor_second in range(1, 7)
               for target in range(1, 7)]
    for start in range(0, len(triples), 54):
        yield (f"g{start // 54:02d}",
               case_block(triples[start:start + 54]))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "t100000",
          case_block([(MAX_DIVISOR - index % 2, MAX_DIVISOR, MAX_POSITION)
                      for index in range(MAX_CASES)]))
suite.add("09_max_output", "t100000",
          case_block([(MAX_DIVISOR, MAX_DIVISOR - index % 2, MAX_POSITION)
                      for index in range(MAX_CASES)]))
suite.add_many("10_format", [
    "1\r\n2 3 10\r\n",
    "  1  \n   2   3    10   \n",
    "2\n2 3 10\n\n4 5 8\n",
    "3\r\n2 3 10\r\n4 5 8\r\n9 10 7\r\n",
    "1\n2    3\t10\n",
])
suite.add_many("11_state", [
    case_block([(2, 3, 10)] * 30),
    case_block([(2, 3, 10), (4, 5, 8)] * 15),
    case_block([(9999, MAX_DIVISOR, MAX_POSITION)] * 20),
    case_block([(1, 1, MAX_POSITION), (MAX_DIVISOR, MAX_DIVISOR, MAX_POSITION),
                (2, 3, 10), (4, 5, 8)] * 10),
    truncated_block([(2, 3, 10)] * 10, 12),
])
suite.add_many("12_numeric", [
    case_block([(MAX_DIVISOR, MAX_DIVISOR, MAX_POSITION),
                (9999, MAX_DIVISOR, MAX_POSITION),
                (MAX_DIVISOR, 9999, MAX_POSITION),
                (9999, 9999, MAX_POSITION)]),
    case_block([(1, 1, MAX_POSITION), (2, 2, MAX_POSITION),
                (2, 4, MAX_POSITION), (4, 2, MAX_POSITION)]),
    case_block([(9999, MAX_DIVISOR, MAX_POSITION - 1),
                (9998, 9999, MAX_POSITION),
                (MAX_DIVISOR, MAX_DIVISOR, MAX_POSITION - 1)]),
    case_block([(3, 9999, MAX_POSITION), (9999, 3, MAX_POSITION),
                (9997, MAX_DIVISOR, MAX_POSITION)]),
])
suite.add("13_long_run", "t100000",
          case_block([(2, 3, MAX_POSITION)] * MAX_CASES))
suite.add("14_extreme", "combined_maxima",
          "3\n10000 10000 1000000000\n10000 9999 1000000000\n1 1 1000000000\n")
suite.add_many("15_envelope", [
    "1\n0002 0003 00010",
    "2\t2 3 10\r\n\t4 5 8",
    "1\n2 3 10   \n   ",
    "\n\n1\n\n2 3 10\n\n\n",
    "3\n2 3 10\n4 5 8",
])
suite.skip("16_recursion",
           "The statement gives no recursive structure: each (a, b, n) triple "
           "is solved on its own with a loop, so no chain can nest.")
suite.skip("17_memory",
           "The statement bounds every case at 10000 10000 1000000000, so the "
           "largest legal allocation is the 2.3 MB input file already used by "
           "class 08, and no variable-size structure is requested.")
suite.skip("18_precision",
           "The answer is an exact integer count with no division remainder and "
           "no floating point, so there is no rounding boundary to probe.")
suite.skip("19_collision",
           "The statement asks for exact division tests on small integers; the "
           "solution keeps no hash table, so no key can be clustered.")
suite.add_many("20_heuristic_trap", [
    case_block([(2, 4, 5), (6, 10, 8), (2, 3, 1), (6, 10, 1),
                (6, 10, 2), (10, 15, 4)]),
    case_block([(7, 14, 9), (12, 18, 10), (15, 21, 12), (4, 6, 5)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
