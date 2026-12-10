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

SAMPLE = "2\n1\n2\n"

lucky = []
value = 2
while len(lucky) < 1000:
    remaining = value
    factors = set()
    divisor = 2
    while divisor * divisor <= remaining:
        while remaining % divisor == 0:
            factors.add(divisor)
            remaining //= divisor
        divisor += 1
    if remaining > 1:
        factors.add(remaining)
    if len(factors) >= 3:
        lucky.append(value)
    value += 1


def oracle(text):
    tokens = text.split()
    return "\n".join(str(lucky[int(tokens[index + 1]) - 1])
                     for index in range(int(tokens[0]))) + "\n"


assert oracle(SAMPLE) == "30\n42\n"
assert lucky[0] == 30 and lucky[1] == 42


def document(ranks):
    return f"{len(ranks)}\n" + "".join(f"{rank}\n" for rank in ranks)


generator = random.Random(20261210)
MAX_INPUT = document([generator.randint(1, 1000) for _ in range(20)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(list(range(21, 41)))
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("AMR11E", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([2, 1]),
    document([3]),
])
suite.add_many("03_boundary", [
    document([1000]),
    document([5]),
    document([999, 1000]),
])
suite.add_many("04_structured", [
    document(list(range(1, 21))),
    document(list(range(981, 1001))),
    document([index for index in range(1, 1001, 100)]),
])
suite.add_many("05_adversarial", [
    document([1000] * 20),
    document([1] * 20),
    document([500] * 20),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, 1000) for _ in range(5)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    for start in range(1, 101, 10):
        yield f"g{start:03d}", document(list(range(start, start + 10)))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "twenty_ranks", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "twenty_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 1 \n",
    "1\r\n1\r\n",
    "1\n7",
])
suite.add_many("11_state", [
    document([5, 5, 5]),
    document([5, 6, 5]),
])
suite.add("12_numeric", "largest_rank", document([1000, 1000]))
suite.add("13_long_run", "repeated_max", document([1000] * 20 + [999] * 20))
suite.add("14_extreme", "combined_maxima", document([1000, 1] * 10))
suite.add("15_envelope", "no_final_newline", "1\n1", raw=True)
suite.add("15_envelope", "tabs", "1\t1\n")
suite.skip("16_recursion", "the sieve and the lookup are flat loops")
suite.skip("17_memory", "a sieve of a hundred thousand small counters")
suite.skip("18_precision", "the count of distinct prime factors is exact")
suite.skip("19_collision", "the sieve marks multiples directly, with no hashing")
suite.skip("20_heuristic_trap", "the sieve is exhaustive, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
