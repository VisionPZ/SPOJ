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

SAMPLE = "1 3\n"
LIMIT = 10**18


def remainder_sum(n):
    return sum(n % k for k in range(1, n + 1))


witnesses = [n for n in range(1, 2001) if remainder_sum(n) == remainder_sum(n - 1)]
assert witnesses == [1 << k for k in range(11)], witnesses


def oracle(text):
    low, high = map(int, text.split())
    total = 0
    power = 1
    while power <= high:
        if power >= low:
            total += power
        power <<= 1
    return f"{total}\n"


assert oracle(SAMPLE) == "3\n"
assert oracle("1 1\n") == "1\n"
assert oracle("3 3\n") == "0\n"
assert oracle(f"1 {LIMIT}\n") == f"{2**60 - 1}\n"


def document(low, high):
    return f"{low} {high}\n"


MAX_INPUT = document(LIMIT, LIMIT)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(1, LIMIT)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("OPMODULO", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(1, 1),
    document(1, 2),
    document(2, 2),
    document(2, 3),
    document(3, 3),
    document(3, 4),
    document(4, 4),
])
suite.add_many("03_boundary", [
    document(LIMIT - 1, LIMIT),
    document(1, LIMIT - 1),
    document(2**59, 2**59),
    document(2**59 + 1, LIMIT),
    document(1, 2**59 - 1),
    document(LIMIT // 2, LIMIT // 2 + 1),
])
suite.add_many("04_structured", [
    document(1, 1024),
    document(1025, 2048),
    document(1000, 2000),
    document(1, 1048576),
    document(524288, 524288),
    document(3, 1000000),
])
suite.add_many("05_adversarial", [
    document(2**30 + 1, 2**31 - 1),
    document(2**40 - 1, 2**40 + 1),
    document(LIMIT // 2 + 1, LIMIT),
    document(2**59 + 2, LIMIT),
    document(1, 2**59),
])


def random_block(rng, count):
    power = 1 << rng.randint(0, 59)
    if rng.random() < 0.5:
        low = max(1, power - rng.randint(0, 1000))
        high = min(LIMIT, power + rng.randint(0, 1000))
    else:
        first = rng.randint(1, LIMIT)
        second = rng.randint(1, LIMIT)
        low, high = min(first, second), max(first, second)
    return document(low, high)


suite.random_cases(random_block, seeds=32, per_seed=1)


def exhaustive_blocks():
    for low in range(11, 21):
        for high in range(low, 21):
            yield f"r{low:02d}_{high:02d}", document(low, high)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "both_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_powers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "1 3\r\n",
    "0001 0003\n",
    " 1  3 \n",
])
suite.add_many("11_state", [
    "8 8\n",
    "8\n8\n",
    "123456789 123456789\n",
])
suite.add_many("12_numeric", [
    document(2**59 - 1, 2**59),
    document(LIMIT - 2, LIMIT - 1),
    document(2**53, 2**53 + 1),
])
suite.add("13_long_run", "long_span", document(2, LIMIT - 2))
suite.add("14_extreme", "top_power_to_max", document(2**59, LIMIT))
suite.add_many("15_envelope", [
    "1\t3\n",
    "1 3   \n",
    "\n\n1 3\n",
])
suite.add("15_envelope", "no_final_newline", "1 3", raw=True)
suite.add_many("18_precision", [
    document(2**58, 2**59),
    document(2**59 + 1, 2**59 + 1),
])
suite.skip("16_recursion", "the solution is a closed-form power scan with no recursion")
suite.skip("17_memory", "two 64-bit integers are the entire state, with no allocation")
suite.skip("19_collision", "no hashing or key clustering exists in this closed-form sum")
suite.skip("20_heuristic_trap", "the criterion is exact: the witnesses are exactly the powers of two, so no legal case can trap a heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
