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

SAMPLE = "5\n5\n6\n7\n8\n9\n"
TMAX = 49999
MAX_VALUE = 1000000
FERMAT = (3, 5, 17, 257, 65537)


def constructible(sides):
    if sides <= 0:
        return False
    while sides % 2 == 0:
        sides //= 2
    for prime in FERMAT:
        if sides % prime == 0:
            sides //= prime
    return sides == 1


def totient(value):
    result = value
    remaining = value
    factor = 2
    while factor * factor <= remaining:
        if remaining % factor == 0:
            while remaining % factor == 0:
                remaining //= factor
            result -= result // factor
        factor += 1
    if remaining > 1:
        result -= result // remaining
    return result


for sides in range(1, 5000):
    assert constructible(sides) == ((totient(sides) & (totient(sides) - 1)) == 0), sides


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    count = int(tokens[0])
    lines = []
    for index in range(count):
        sides = int(tokens[1 + index])
        lines.append("Yes" if constructible(sides) else "No")
    return "\n".join(lines) + "\n" if lines else ""


assert oracle(SAMPLE) == "Yes\nYes\nNo\nYes\nNo\n"


def document(cases):
    return f"{len(cases)}\n" + "".join(f"{case}\n" for case in cases)


def fermat_product(rng, limit):
    value = 1
    for prime in FERMAT:
        if value * prime <= limit and rng.random() < 0.5:
            value *= prime
    return value


def random_sides(rng):
    mode = rng.randrange(6)
    if mode == 0:
        return rng.randint(1, MAX_VALUE)
    if mode == 1:
        return 1 << rng.randint(0, 19)
    if mode == 2:
        value = fermat_product(rng, MAX_VALUE)
        while value << 1 <= MAX_VALUE and rng.random() < 0.6:
            value <<= 1
        return value
    if mode == 3:
        return rng.choice([3, 5, 17, 257, 65537, 65535, 65536, 999999, 1000000])
    if mode == 4:
        return rng.randint(900000, MAX_VALUE)
    return rng.randint(1, 100)


MAX_INPUT = document([MAX_VALUE] * TMAX)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([65536] * TMAX)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "Yes\n" * TMAX

suite = Suite("POLCONST", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([]),
    document([1]),
    document([2]),
    document([3]),
    document([4]),
    document([5]),
    document([6]),
    document([7]),
    document([8, 9]),
])
suite.add_many("03_boundary", [
    document([1, 2, 3, 4, 5, 6, 7, 8, 9]),
    document([65535, 65536, 65537, 65538]),
    document([524287, 524288]),
    document([999982, 999983, 999984]),
    document([999998, 999999, MAX_VALUE]),
    document([131071, 131072, 131073]),
    document([262143, 262144, 262145]),
    document([0]),
])
suite.add_many("04_structured", [
    document(list(range(3, 1003))),
    document(list(range(1002, 2, -1))),
    document([65537] * 500),
    document([5, 5, 17, 17, 257, 257, 65537, 65537]),
    document([3, 7] * 250),
    document([1 << shift for shift in range(20)]),
    document(list(FERMAT) * 20),
    document([index % 9 for index in range(900)]),
])
suite.add_many("05_adversarial", [
    document([65535]),
    document([65535 * 2]),
    document([65535 * 4]),
    document([65535 * 8]),
    document([65536 * 15]),
    document([65537 * 15]),
    document([786432]),
    document([458759]),
    document([917518]),
    document([999999, MAX_VALUE, 2 * 65537 * 7]),
])
suite.random_cases(lambda rng, count: document(
    [random_sides(rng) for _ in range(rng.randint(1, 60))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(1, 1001))
    for start in range(0, len(values), 100):
        yield f"g{start:04d}", document(values[start:start + 100])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "all_max_values", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_yes", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 5 \n 5 \n 6 \n 7 \n 8 \n 9 \n",
    "5\r\n5\r\n6\r\n7\r\n8\r\n9\r\n",
    "5\t5\t6\t7\t8\t9\n",
    "5\n\n\n5\n6\n7\n8\n9\n",
    "00005\n00005\n00006\n00007\n00008\n00009\n",
])
suite.add_many("11_state", [
    document([5, 5, 5, 5]),
    document([65537, 65537, 3, 3]),
    document([MAX_VALUE, MAX_VALUE]),
])
suite.add_many("12_numeric", [
    document([MAX_VALUE, MAX_VALUE - 1, MAX_VALUE - 2]),
    document([65536, 65537, 65536, 65537]),
    document([1 << 19, (1 << 19) - 1]),
])
suite.add("13_long_run", "cyclic_max",
          document([65536, 3, 5, 17, 257, 65537, 7, MAX_VALUE] * 6249 + [65536]))
suite.add("14_extreme", "combined_maxima",
          document([MAX_VALUE if index % 2 == 0 else 65536 for index in range(TMAX)]))
suite.add("15_envelope", "no_final_newline", "5\n5\n6\n7\n8\n9", raw=True)
suite.add("15_envelope", "tabs", "5\n5\t6\t7\t8\t9\n")
suite.add("15_envelope", "trailing_spaces", "5 \n5 \n6 \n7 \n8 \n9 \n")
suite.skip("16_recursion", "the algorithm is a flat loop over the test cases, so recursion depth is one")
suite.skip("17_memory", "only a handful of integers are alive at any moment, with no allocation")
suite.skip("18_precision", "only integer division and modulo on values below 10^6 are used, so no rounding exists")
suite.skip("19_collision", "no hashing, map or keyed structure appears anywhere in the algorithm")
suite.skip("20_heuristic_trap", "the Gauss-Wantzel criterion is exact, with no greedy or heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
