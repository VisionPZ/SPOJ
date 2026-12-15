#!/usr/bin/env python3
import random
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "1\n1\n"
T_MAX = 100000
U64_MAX = 2 ** 64 - 1


def formula(level):
    return level * (10 * level * level + 9 * level + 1)


def crossing(limit):
    lo, hi = 0, 1 << 22
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if formula(mid) <= limit:
            lo = mid
        else:
            hi = mid - 1
    return lo


MAX_LEVEL = crossing(U64_MAX)
SIGNED_LEVEL = crossing(2 ** 63 - 1)


@lru_cache(maxsize=None)
def brute(level):
    side = 3 * level
    origin = -level

    def in_up(a, b):
        return a >= 0 and b >= 0 and a + b <= side

    def in_down(a, b):
        return a <= origin + side and b <= origin + side and a + b >= 2 * origin + side

    cells = set()
    for a in range(-side - 2, 2 * side + 3):
        for b in range(-side - 2, 2 * side + 3):
            if in_up(a, b) and in_up(a + 1, b) and in_up(a, b + 1):
                cells.add((a, b, "u"))
            if in_up(a + 1, b) and in_up(a, b + 1) and in_up(a + 1, b + 1):
                cells.add((a, b, "d"))
            if in_down(a + 1, b) and in_down(a, b + 1) and in_down(a + 1, b + 1):
                cells.add((a, b, "d"))
            if in_down(a, b) and in_down(a + 1, b) and in_down(a, b + 1):
                cells.add((a, b, "u"))

    total = 0
    for size in range(1, side + 1):
        for a in range(-side - 2, 2 * side + 3):
            for b in range(-side - 2, 2 * side + 3):
                upward = all((a + i, b + j, "u") in cells
                             for i in range(size) for j in range(size - i))
                upward = upward and all((a + i, b + j, "d") in cells
                                        for i in range(size - 1) for j in range(size - 1 - i))
                if upward:
                    total += 1
                downward = all((a + size - 1 - i, b + size - 1 - j, "d") in cells
                               for i in range(size) for j in range(size - i))
                downward = downward and all((a + size - 1 - i, b + size - 1 - j, "u") in cells
                                            for i in range(size - 1) for j in range(size - 1 - i))
                if downward:
                    total += 1
    return total


for checked_level in range(1, 7):
    assert brute(checked_level) == formula(checked_level), checked_level


def oracle(text):
    tokens = text.split()
    case_count = int(tokens[0])
    answers = [str(formula(int(tokens[index + 1]))) for index in range(case_count)]
    return "\n".join(answers) + "\n"


assert oracle(SAMPLE) == "20\n"
assert oracle("1\n2\n") == "118\n"
assert oracle("1\n3\n") == "354\n"
assert oracle("2\n1\n4\n") == "20\n788\n"


def document(levels):
    return f"{len(levels)}\n" + "".join(f"{level}\n" for level in levels)


MAX_INPUT = document([MAX_LEVEL] * T_MAX)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([MAX_LEVEL - index % 101 for index in range(T_MAX)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("TCOUNT3", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([0]),
    document([0, 1]),
    document([2]),
])
suite.add_many("03_boundary", [
    document([MAX_LEVEL]),
    document([1, MAX_LEVEL]),
    document([MAX_LEVEL - 1]),
    document([0, MAX_LEVEL]),
])
suite.add_many("04_structured", [
    document(list(range(100))),
    document(list(range(99, -1, -1))),
    document([12345] * 500),
    document([0, MAX_LEVEL] * 250),
    document([7, 7, 8, 8, 9, 9, 7]),
])
suite.add_many("05_adversarial", [
    document([MAX_LEVEL - 1, MAX_LEVEL - 1]),
    document([MAX_LEVEL - 1, MAX_LEVEL]),
    document([2, 3]),
    document([MAX_LEVEL, MAX_LEVEL - 2]),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(0, MAX_LEVEL) for _ in range(count)]), seeds=32, per_seed=20)


def exhaustive_blocks():
    levels = list(range(30))
    for index in range(0, len(levels), 10):
        yield f"g{index:03d}", document(levels[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "twenty_digits", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 1  2 \n",
    "2\r\n3\r\n4\r\n",
    "\n\n2\n\n5\n6\n\n",
])
suite.add_many("11_state", [
    document([5, 5, 5]),
    document([7, 4]),
    document([4, 7]),
    document([MAX_LEVEL, MAX_LEVEL, MAX_LEVEL]),
])
suite.add_many("12_numeric", [
    document([SIGNED_LEVEL - 1, SIGNED_LEVEL, SIGNED_LEVEL + 1]),
    document([MAX_LEVEL, MAX_LEVEL - 1]),
    document([3, 4, 7, 8]),
])
suite.add("13_long_run", "max_repeated", document([MAX_LEVEL] * (T_MAX // 10)))
suite.add("14_extreme", "combined_maxima",
          document([MAX_LEVEL, 0, MAX_LEVEL - 1, 1] * (T_MAX // 4)))
suite.add("15_envelope", "no_final_newline", "3\n1\n2\n3", raw=True)
suite.add_many("15_envelope", [
    "3\n1\t2\t3\n",
    "2\n5  \n6 \n",
    "2\n000005\n000000\n",
])
suite.add("18_precision", "powers_of_two",
          document([1 << shift for shift in range(10, 21)]))
suite.skip("16_recursion", "the closed form is evaluated once per case with no recursion")
suite.skip("17_memory", "one 64-bit accumulator is the whole state")
suite.skip("19_collision", "no hashing or keyed lookup is used anywhere")
suite.skip("20_heuristic_trap", "an exact closed form leaves no choice to misjudge")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
