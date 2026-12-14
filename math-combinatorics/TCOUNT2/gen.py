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

MAX_LEVEL = 1740272
T_MAX = 100000
SAMPLE = "1\n1\n"


def formula(level):
    return (14 * level ** 3 + 9 * level ** 2 + 2 * level) // 4


@lru_cache(maxsize=None)
def brute(level):
    def inside(a, b):
        return abs(a) <= level and abs(b) <= level and abs(a + b) <= level

    points = set()
    for a in range(-level - 1, level + 2):
        for b in range(-level - 1, level + 2):
            if inside(a, b):
                points.add((a, b))
    limit = 2 * level + 1
    total = 0
    for side in range(1, limit + 1):
        for a in range(-limit - 1, limit + 2):
            for b in range(-limit - 1, limit + 2):
                if (a, b) in points and (a + side, b) in points and (a, b + side) in points:
                    total += 1
                if (a + side, b) in points and (a, b + side) in points and (a + side, b + side) in points:
                    total += 1
    return total


for level in range(9):
    assert brute(level) == formula(level), level


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    answers = [str(formula(int(tokens[index + 1]))) for index in range(count)]
    return "\n".join(answers) + "\n"


assert oracle(SAMPLE) == "6\n"
assert oracle("1\n1000000\n") == "3500002250000500000\n"


def document(levels):
    return f"{len(levels)}\n" + "".join(f"{level}\n" for level in levels)


def crossing():
    lo, hi = 0, MAX_LEVEL
    while lo < hi:
        mid = (lo + hi) // 2
        if formula(mid) >= 2 ** 63:
            hi = mid
        else:
            lo = mid + 1
    return lo


SIGNED_EDGE = crossing()

MAX_INPUT = document([MAX_LEVEL] * T_MAX)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([MAX_LEVEL - index % 101 for index in range(T_MAX)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("TCOUNT2", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "2\n0\n1\n",
    "1\n2\n",
    "2\n2\n1\n",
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
    document([SIGNED_EDGE - 1, SIGNED_EDGE, SIGNED_EDGE + 1]),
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
suite.add("18_precision", "remainders_mod_four",
          document([MAX_LEVEL - offset for offset in range(4)] +
                   [1000000 + offset for offset in range(4)]))
suite.skip("16_recursion", "the closed form is evaluated once per case with no recursion")
suite.skip("17_memory", "one 64-bit accumulator is the whole state")
suite.skip("19_collision", "no hashing or keyed lookup is used anywhere")
suite.skip("20_heuristic_trap", "an exact closed form leaves no choice to misjudge")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
