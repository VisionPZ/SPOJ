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

SAMPLE = "2\n6\n8\n"


def max_exponent(value):
    best = 0
    divisor = 2
    while divisor * divisor <= value:
        exponent = 0
        while value % divisor == 0:
            value //= divisor
            exponent += 1
        if exponent > best:
            best = exponent
        divisor += 1
    if value > 1 and best < 1:
        best = 1
    return best


def is_squarefree(value):
    divisor = 2
    while divisor * divisor <= value:
        if value % (divisor * divisor) == 0:
            return False
        divisor += 1
    return True


@lru_cache(maxsize=None)
def fewest_squarefree_factors(value):
    if is_squarefree(value):
        return 1
    best = value
    for divisor in range(2, value):
        if value % divisor == 0 and is_squarefree(divisor):
            best = min(best, 1 + fewest_squarefree_factors(value // divisor))
    return best


for checked in range(2, 3001):
    assert max_exponent(checked) == fewest_squarefree_factors(checked), checked


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    lines = []
    for index in range(1, count + 1):
        lines.append(str(max_exponent(int(tokens[index]))))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "1\n3\n"


def document(values):
    return f"{len(values)}\n" + "".join(f"{value}\n" for value in values)


generator = random.Random(20261212)
MAX_INPUT = document([1000000] * 10000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([524288] * 10000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert max(len(line) for line in MAX_OUTPUT_EXPECTED.splitlines()) == 2

suite = Suite("AMR10C", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([2]),
    document([3]),
    document([4]),
    document([5]),
    document([6]),
    document([8]),
    document([9]),
])
suite.add_many("03_boundary", [
    document([1000000]),
    document([999983]),
    document([524288]),
    document([531441]),
    document([2, 1000000]),
    document([1000000, 2]),
])
suite.add_many("04_structured", [
    document([2 ** exponent for exponent in range(1, 20)]),
    document([3 ** exponent for exponent in range(1, 13)]),
    document([720720, 831600, 942480, 997920]),
    document([999983, 999979, 999961]),
    document([2, 4, 8, 16, 32, 64]),
    document([64, 32, 16, 8, 4, 2]),
])
suite.add_many("05_adversarial", [
    document([720720]),
    document([831600]),
    document([720720, 720720]),
    document([524288, 531441, 1000000]),
])
suite.random_cases(lambda rng, count: document(
    [rng.randint(2, 1000000) for _ in range(count)]), seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(2, 402))
    for index in range(0, len(values), 100):
        yield f"g{index:03d}", document(values[index:index + 100])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_million_factor", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_nineteen", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 6 \n 8 \n",
    "2\r\n6\r\n8\r\n",
    "2\n6\t8\n",
])
suite.add_many("11_state", [
    document([720720, 720720, 720720]),
    document([720720, 524288, 720720]),
    document([524288, 720720, 524288]),
])
suite.add_many("12_numeric", [
    document([1000000, 999983, 524288]),
    document([999999, 999998, 999997]),
    document([999936]),
])
suite.add("13_long_run", "ten_thousand_cases", document(
    [2 + (index * 7919) % 999999 for index in range(10000)]))
suite.add("14_extreme", "alternating_maxima", document(
    [524288 if index % 2 == 0 else 1000000 for index in range(10000)]))
suite.add("15_envelope", "no_final_newline", "1\n720720", raw=True)
suite.add("15_envelope", "trailing_spaces", "2\n720720   \n524288   \n")
suite.add("15_envelope", "blank_lines", "2\n\n720720\n\n524288\n\n")
suite.skip("16_recursion", "the sieve and the factorisation are iterative loops, with no recursion")
suite.skip("17_memory", "the only allocation is a fixed four megabyte sieve, far below the limit")
suite.skip("18_precision", "every value is an integer exponent below twenty, with no floating point")
suite.skip("19_collision", "no hash container or keyed lookup is used anywhere")
suite.skip("20_heuristic_trap", "the maximum exponent is exact, with no heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
