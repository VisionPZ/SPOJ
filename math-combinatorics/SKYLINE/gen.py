#!/usr/bin/env python3
import itertools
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

SAMPLE = "3\n4\n0\n"
MOD = 1000000
MAX_N = 1000
MAX_CASES = 100000


def catalan(n):
    return math.comb(2 * n, n) // (n + 1)


CATALAN_REMAINDERS = [catalan(n) % MOD for n in range(MAX_N + 1)]


def avoids_increasing_triple(values):
    count = len(values)
    for first in range(count):
        for second in range(first + 1, count):
            if values[second] <= values[first]:
                continue
            for third in range(second + 1, count):
                if values[third] > values[second]:
                    return False
    return True


def brute(n):
    return sum(1 for perm in itertools.permutations(range(1, n + 1))
               if avoids_increasing_triple(perm))


for small in range(0, 8):
    assert brute(small) == catalan(small), small


def oracle(text):
    tokens = text.split()
    position = 0
    lines = []
    while position < len(tokens):
        n = int(tokens[position])
        position += 1
        if n == 0:
            break
        lines.append(str(CATALAN_REMAINDERS[n]))
    return "".join(line + "\n" for line in lines)


assert oracle(SAMPLE) == "5\n14\n"


def document(cases):
    return "".join(f"{n}\n" for n in cases) + "0\n"


BEST_N = max(range(3, MAX_N + 1), key=lambda n: CATALAN_REMAINDERS[n])
MAX_INPUT = document([MAX_N] * MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([BEST_N] * MAX_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("SKYLINE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([3]),
    document([3, 3]),
    document([3, 4, 5]),
    document([4]),
])
suite.add_many("03_boundary", [
    document([1000]),
    document([999, 1000]),
    document([3, 1000]),
    document([1000, 1000, 1000]),
])
suite.add_many("04_structured", [
    document(list(range(3, 51))),
    document(list(range(50, 2, -1))),
    document([7] * 40),
    document([3, 4, 5, 6, 7, 8, 9, 10] * 5),
    document([3, 1000, 4, 999, 5, 998]),
    document([500] * 20 + list(range(495, 505))),
])
suite.add_many("05_adversarial", [
    document(list(range(3, 1001))),
    document([1000] * 1000 + [999] * 1000),
    document(list(range(1000, 2, -1))),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(3, 1000) for _ in range(count)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = list(range(5, 21))
    cases += [value for first in range(3, 9) for second in range(3, 9)
              for value in (first, second)]
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_buildings", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "longest_answers", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 4 \n 0 \n",
    "3\r\n4\r\n0\r\n",
    "3\n\n4\n\n0\n",
    "3 4 5 0\n",
])
suite.add_many("11_state", [
    document([3, 4, 3, 4]),
    document([409, 3, 409]),
    document([1000] * 5 + [3] * 5 + [1000] * 5),
])
suite.add_many("12_numeric", [
    document([BEST_N]),
    document([1000] * 50),
    document([BEST_N, 1000, 3]),
])
suite.add_many("13_long_run", [
    document([999] * MAX_CASES),
    document(list(range(3, 1001)) * 100),
])
suite.add("14_extreme", "combined_maxima",
          document([1000] * 50000 + [BEST_N] * 50000))
suite.add("15_envelope", "no_final_newline", "3\n4\n0", raw=True)
suite.add_many("15_envelope", [
    "3\t4\t0\n",
    "0003\n0004\n0000\n",
    "3   \n4   \n0   \n",
    "\n\n3\n\n4\n\n0\n\n",
])
suite.skip("16_recursion",
           "the algorithm is an iterative big-integer recurrence with no recursive call")
suite.skip("17_memory",
           "the whole state is 1001 answer values plus one hundred-limb integer")
suite.skip("18_precision",
           "all arithmetic is exact integer in base 10^9 limbs, with no floating point")
suite.skip("19_collision",
           "no hash table or keyed container is used, only a flat vector of limbs")
suite.add("20_heuristic_trap", "naive_modular_division",
          document([3, 4, 7, 9, 19]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
