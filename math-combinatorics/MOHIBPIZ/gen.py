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

MAX_CUTS = 10 ** 9
MAX_CASES = 10 ** 6

SAMPLE = "2\n1\n2\n"


def slices(cuts):
    return cuts * (cuts + 1) // 2 + 1


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        cuts = int(tokens[position])
        position += 1
        lines.append(str(slices(cuts)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "2\n4\n"
assert [slices(cuts) for cuts in range(1, 7)] == [2, 4, 7, 11, 16, 22]


def document(cases):
    return f"{len(cases)}\n" + "".join(f"{case}\n" for case in cases)


MAX_INPUT = document([MAX_CUTS] * MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([500000000] * MAX_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_OUTPUT_EXPECTED) == 19 * MAX_CASES

suite = Suite("MOHIBPIZ", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([3]),
    document([1, 2, 3]),
])
suite.add_many("03_boundary", [
    document([MAX_CUTS]),
    document([MAX_CUTS - 1]),
    document([4]),
    document([1, MAX_CUTS]),
])
suite.add_many("04_structured", [
    document(list(range(1, 101))),
    document(list(range(100, 0, -1))),
    document([7] * 100),
    document([1 if index % 2 == 0 else MAX_CUTS for index in range(100)]),
])
suite.add_many("05_adversarial", [
    document([1 if index % 2 == 0 else MAX_CUTS for index in range(20000)]),
    document([MAX_CUTS - index for index in range(1000)]),
])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        pick = rng.random()
        if pick < 0.1:
            cases.append(MAX_CUTS)
        elif pick < 0.2:
            cases.append(rng.randint(1, 10))
        else:
            cases.append(rng.randint(1, MAX_CUTS))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(1, 401))
    for index in range(0, len(values), 20):
        yield f"g{index:03d}", document(values[index:index + 20])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "million_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "million_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 1 \n 2 \n",
    "2\r\n1\r\n2\r\n",
    "2\n\t1\t\n2\n",
    "3\n 1 2 3 \n",
])
suite.add_many("11_state", [
    document([MAX_CUTS, 1, MAX_CUTS, 1]),
    document([5, 5, 5, 5]),
])
suite.add_many("12_numeric", [
    document([46340, 46341, 65535, 65536]),
    document([MAX_CUTS, MAX_CUTS - 1, MAX_CUTS - 2]),
    document([999999937]),
])
suite.add("13_long_run", "hundred_thousand_max", document([MAX_CUTS] * 100000))
suite.add("14_extreme", "mixed_maxima", document([MAX_CUTS] + [MAX_CUTS - 1] * 99999))
suite.add_many("15_envelope", [
    "1\n5",
    "1\n0000000007\n",
    "1\r\n9\r\n",
    "1\n\t8\t\n",
    "1\n10 \n",
])
suite.skip("16_recursion", "the solution is a flat loop with no recursion at all")
suite.skip("17_memory", "the solution stores one 64-bit value per case, no allocation")
suite.skip("18_precision", "all arithmetic is exact 64-bit integer math, no rounding")
suite.skip("19_collision", "no hashing or keyed containers are used anywhere")
suite.add("20_heuristic_trap", "doubling_guess", document([1, 2, 3, 4, 5, 6, 63, 64]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
