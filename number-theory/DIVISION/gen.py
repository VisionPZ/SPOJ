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

MOD = 1000000007
INV3 = pow(3, MOD - 2, MOD)
LIMIT = 2 * 10**18


def answer(n):
    addend = 2 if n % 2 == 0 else 1
    return ((pow(2, n, MOD) + addend) % MOD) * INV3 % MOD


def exact_answer(n):
    return ((1 << n) - 1) // 3 + 1


def brute(n):
    return sum(1 for value in range(1 << n) if value % 3 == 0)


for n in range(1, 15):
    assert brute(n) == exact_answer(n), n
for n in range(1, 400):
    assert answer(n) == exact_answer(n) % MOD, n


def oracle(text):
    lines = [str(answer(int(token))) for token in text.split()]
    return "\n".join(lines) + "\n" if lines else ""


SAMPLE = "1\n2\n"
assert oracle(SAMPLE) == "1\n2\n"


def document(values):
    return "".join(f"{value}\n" for value in values)


MAX_LINES = 50000
MAX_RNG = random.Random(20261214)
MAX_VALUES = [MAX_RNG.randint(10**18, LIMIT - 1) for _ in range(MAX_LINES)]
MAX_INPUT = document(MAX_VALUES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

OUTPUT_VALUES = []
candidate = LIMIT - 1
while len(OUTPUT_VALUES) < MAX_LINES:
    if answer(candidate) >= 10**8:
        OUTPUT_VALUES.append(candidate)
    candidate -= 1
MAX_OUTPUT = document(OUTPUT_VALUES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

EXTREME_VALUES = []
EXTREME_POOL = [LIMIT - 1, 1, MOD - 1, MOD, 2**60, LIMIT // 2, 3, 10**18]
for index in range(MAX_LINES):
    EXTREME_VALUES.append(EXTREME_POOL[index % len(EXTREME_POOL)])
EXTREME_INPUT = document(EXTREME_VALUES)
EXTREME_EXPECTED = oracle(EXTREME_INPUT)

suite = Suite("DIVISION", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "1\n",
    "2\n",
    "3\n",
    "4\n",
    "1\n2\n3\n4\n5\n6\n",
])
suite.add_many("03_boundary", [
    document([LIMIT - 1]),
    document([LIMIT - 2]),
    document([LIMIT // 2]),
    document([LIMIT // 2 - 1]),
    document([7]),
    document([8]),
])
suite.add_many("04_structured", [
    document(range(1, 101)),
    document(range(100, 0, -1)),
    document([777] * 100),
    document([1, 2] * 50),
    document([123456789012345678] * 40),
])
suite.add_many("05_adversarial", [
    document([LIMIT - 1, 1] * 25),
    document([LIMIT - 1] * 10),
    document([2, 3] * 25),
    document([MOD - 1, MOD, MOD + 1]),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, LIMIT - 1) for _ in range(count)]), seeds=32, per_seed=50)


def exhaustive_blocks():
    values = list(range(1, 257))
    for index in range(0, len(values), 16):
        yield f"g{index:03d}", document(values[index:index + 16])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_thousand", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "nine_digit_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 2 \n",
    "1\r\n2\r\n",
    "1 2 3\n",
    "\n\n  4\n\n5  \n\n",
    "4\t5\t6\n",
])
suite.add_many("11_state", [
    document([5] * 10),
    document([6, 5] * 10),
    document([LIMIT - 1, 2] * 10),
])
suite.add_many("12_numeric", [
    document([10]),
    document([100]),
    document([1000]),
    document([10**18 + 2]),
    document([10**18 + 1]),
    document([2**60]),
    document([MOD - 1]),
    document([MOD]),
    document([MOD + 1]),
    document([LIMIT - 3]),
])
suite.add("13_long_run", "max_value_run", document([LIMIT - 1] * 50000))
suite.add("14_extreme", "combined_maxima", EXTREME_INPUT, expected=EXTREME_EXPECTED)
suite.add("15_envelope", "no_final_newline", "1\n2\n3", raw=True)
suite.add_many("15_envelope", [
    "7\t8\t9\n",
    "3\r\n4\r\n",
    "0001\n0002\n",
])
suite.add_many("18_precision", [
    document([k * (MOD - 1) for k in (2, 3, 1900000000, 1900000001)]),
    document([2 * (MOD - 1) + 1, 3 * (MOD - 1) + 1]),
])
suite.add_many("20_heuristic_trap", [
    document(list(range(1, 102, 2))),
    document([MOD - 1, 2 * (MOD - 1)]),
])
suite.skip("16_recursion", "the solution is a flat while loop with no recursion or call chain")
suite.skip("17_memory", "only a handful of scalars are stored, so memory use is constant")
suite.skip("19_collision", "no hashing or keyed containers appear in this arithmetic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
