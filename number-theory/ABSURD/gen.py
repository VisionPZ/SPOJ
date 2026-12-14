#!/usr/bin/env python3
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

SAMPLE = "4\n99\n49998\n90000\n970000000\n"


def absurdity(value):
    while value % 10 == 0:
        value //= 10
    digits = len(str(value))
    return 2 * digits - (1 if value % 10 == 5 else 0)


def block_minimum(low, high):
    digits = len(str(low))
    block_end = 10 ** digits - 1
    last = min(high, block_end)
    ending_in_five = low - low % 10 + 5
    if ending_in_five < low:
        ending_in_five += 10
    return 2 * digits - (1 if ending_in_five <= last else 0)


def minimal_absurdity(low, high):
    best = 10 ** 9
    scale = 1
    while scale <= high:
        left = (low + scale - 1) // scale
        right = high // scale
        if left <= right:
            best = min(best, block_minimum(left, right))
        scale *= 10
    return best


def is_absurd(price):
    low = (19 * price + 19) // 20
    high = 21 * price // 20
    return minimal_absurdity(low, high) < absurdity(price)


def brute(price):
    low = (19 * price + 19) // 20
    high = 21 * price // 20
    own = absurdity(price)
    return any(absurdity(candidate) < own for candidate in range(low, high + 1))


for price in range(1, 2001):
    assert is_absurd(price) == brute(price), price
for trial in range(200):
    generator = random.Random(9137 + trial)
    price = generator.randint(1, 100000)
    assert is_absurd(price) == brute(price), price


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    lines = []
    for index in range(count):
        price = int(tokens[1 + index])
        lines.append("absurd" if is_absurd(price) else "not absurd")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "absurd\nabsurd\nnot absurd\nabsurd\n"


def document(cases):
    return f"{len(cases)}\n" + "".join(f"{case}\n" for case in cases)


generator = random.Random(20261214)
MAX_CASES = [generator.randint(1, 10 ** 9) for _ in range(200000)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([10 ** 9] * 200000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ABSURD", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([5]),
    document([9]),
    document([10]),
    document([19, 20, 21]),
])
suite.add_many("03_boundary", [
    document([1000000000]),
    document([999999999]),
    document([500000000]),
    document([100000000]),
    document([100000001]),
    document([999999937]),
    document([1, 1000000000]),
])
suite.add_many("04_structured", [
    document(list(range(1, 201))),
    document(list(range(200, 0, -1))),
    document([999999999] * 50),
    document([10 ** power for power in range(1, 10)] * 20),
    document([999999998 if index % 2 else 1 for index in range(100)]),
])
suite.add_many("05_adversarial", [
    document([24, 26, 49, 51, 249, 251]),
    document([4999, 5001, 49999, 50001]),
    document([950000000, 1000000000]),
    document([952380952, 952380953, 476190476]),
    document([999999998, 999999999, 1000000000]),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, 10 ** 9) for _ in range(count)]), seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = list(range(1, 2001))
    for index in range(0, len(cases), 50):
        yield f"g{index:04d}", document(cases[index:index + 50])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "random_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_not_absurd", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 99 \n",
    "1\r\n99\r\n",
    "2\n\t99\n90000\t\n",
])
suite.add_many("11_state", [
    document([99, 99, 99]),
    document([90000, 99, 90000]),
    document([999999999, 999999999, 1]),
])
suite.add_many("12_numeric", [
    document([536870912]),
    document([2 ** 30 - 1]),
    document([500000000, 500000001]),
    document([123456789, 987654321, 555555555]),
])
suite.add("13_long_run", "repeated_max", document([999999999] * 100000))
suite.add("14_extreme", "mixed_maxima",
          document([1000000000, 999999999] * 100000))
suite.add("15_envelope", "no_final_newline", "1\n99", raw=True)
suite.add_many("15_envelope", [
    "1\n0099\n",
    "2\n99\n90000\n\n\n",
    "\t1\n\t99\t\n",
])
suite.add_many("18_precision", [
    document([20, 40, 60, 80, 100]),
    document([19, 21, 39, 41, 59, 61]),
    document([1, 3, 7, 11, 13, 17]),
    document([190000000, 380000000, 570000000]),
    document([999999980, 999999990, 1000000000]),
])
suite.add_many("20_heuristic_trap", [
    document([100, 1000, 10000, 100000, 10000000]),
    document([24, 26, 25]),
    document([5, 15, 25, 35, 45, 55]),
    document([499999999, 500000001]),
    document([950000000, 999999999, 1000000000]),
    document([9, 11, 12]),
    document([99, 101]),
])
suite.skip("16_recursion",
           "the algorithm is a bounded loop over at most ten digit scales")
suite.skip("17_memory",
           "only a handful of scalar variables are stored, so memory is constant")
suite.skip("19_collision",
           "no hashing, sorting or associative containers are used")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
