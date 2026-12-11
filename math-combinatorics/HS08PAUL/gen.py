#!/usr/bin/env python3
import bisect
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

SAMPLE = "4\n1\n2\n10\n9999999\n"
LIMIT = 10000000

flags = bytearray([1]) * (LIMIT + 1)
flags[0] = flags[1] = 0
for value in range(2, int(LIMIT ** 0.5) + 1):
    if flags[value]:
        flags[value * value::value] = bytearray(len(range(value * value, LIMIT + 1, value)))

representable = set()
y = 0
while y ** 4 <= LIMIT:
    x = 0
    while x * x + y ** 4 <= LIMIT:
        representable.add(x * x + y ** 4)
        x += 1
    y += 1

good_primes = sorted(value for value in representable if flags[value])


def oracle(text):
    return "\n".join(str(bisect.bisect_right(good_primes, int(token)))
                     for token in text.split()[1:]) + "\n"


assert oracle(SAMPLE) == "0\n1\n2\n13175\n"

for n in range(1, 3000):
    found = set()
    y = 0
    while y ** 4 <= n:
        x = 0
        while x * x + y ** 4 <= n:
            found.add(x * x + y ** 4)
            x += 1
        y += 1
    direct = 0
    for value in found:
        is_prime = value >= 2
        divisor = 2
        while divisor * divisor <= value:
            if value % divisor == 0:
                is_prime = False
                break
            divisor += 1
        if is_prime:
            direct += 1
    assert direct == bisect.bisect_right(good_primes, n), n


def document(values):
    return f"{len(values)}\n" + "".join(f"{value}\n" for value in values)


generator = random.Random(20261210)
MAX_VALUES = [generator.randint(1, LIMIT - 1) for _ in range(10000)]
MAX_INPUT = document(MAX_VALUES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([LIMIT - 1] * 2000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("HS08PAUL", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([3]),
    document([5]),
])
suite.add_many("03_boundary", [
    document([LIMIT - 1]),
    document([7]),
    document([11]),
])
suite.add_many("04_structured", [
    document([10 ** power for power in range(0, 8)]),
    document([index * 1000 for index in range(1, 100)]),
    document(list(range(2, 102))),
])
suite.add_many("05_adversarial", [
    document([LIMIT - 1] * 20),
    document([9999999, 9999998, 1000000]),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, LIMIT - 1) for _ in range(5)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    for start in range(1, 2001, 100):
        yield f"g{start:04d}", document(list(range(start, start + 100)))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_thousand_values", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "near_limit", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 10 \n 9999999 \n",
    "2\r\n10\r\n9999999\r\n",
])
suite.add("12_numeric", "limit_values", document([LIMIT - 1, LIMIT, LIMIT + 1]))
suite.add("13_long_run", "many_values", document([LIMIT - 1] * 1000))
suite.add("14_extreme", "combined_maxima", document([LIMIT - 1] * 5000))
suite.add("15_envelope", "no_final_newline", "1\n10", raw=True)
suite.add("15_envelope", "tabs", "1\t10\n")
suite.skip("11_state", "the sieve is built once and queries never change it")
suite.skip("16_recursion", "the sieve is iterative")
suite.skip("17_memory", "two byte arrays and a prefix array of ten million entries")
suite.skip("18_precision", "counts are exact integers")
suite.skip("19_collision", "values are indexed directly, never hashed")
suite.skip("20_heuristic_trap", "the sieve is exhaustive, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
