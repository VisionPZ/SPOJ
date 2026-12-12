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
LIMIT = 10**18
SAMPLE = "1\n1\n"


def fib_pair(index):
    if index == 0:
        return 0, 1
    a, b = fib_pair(index >> 1)
    even = a * ((2 * b - a) % MOD) % MOD
    odd = (a * a + b * b) % MOD
    if index & 1:
        return odd, (even + odd) % MOD
    return even, odd


def fib_mod(index):
    return fib_pair(index)[0]


def formula(n):
    if n < 2:
        return 2 * n
    return fib_mod(n + 3)


def steps(a, b):
    count = 0
    while b:
        a, b = b, a % b
        count += 1
    return count


def brute_min_sum(target):
    best = None
    for a in range(0, 400):
        for b in range(0, a + 1):
            if steps(a, b) == target:
                total = a + b
                if best is None or total < best:
                    best = total
    return best


def fib_exact(index):
    a, b = 0, 1
    for _ in range(index):
        a, b = b, a + b
    return a


for n in range(0, 12):
    assert formula(n) == brute_min_sum(n), n
for n in range(2, 400):
    assert formula(n) == fib_exact(n + 3) % MOD, n
for n in range(2):
    assert formula(n) == 2 * n


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    values = [int(token) for token in tokens[1:1 + count]]
    return "".join(f"{formula(value)}\n" for value in values)


assert oracle(SAMPLE) == "2\n"


def document(cases):
    text = f"{len(cases)}\n"
    for value in cases:
        text += f"{value}\n"
    return text


generator = random.Random(20261212)
MAX_INPUT = document([LIMIT] * 50)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([LIMIT - 1] * 50)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("MAIN74", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=max(len(MAX_INPUT_EXPECTED.encode("ascii")),
                                   len(MAX_OUTPUT_EXPECTED.encode("ascii"))))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([0]),
    document([2]),
    document([1, 0]),
    document([2, 1]),
])
suite.add_many("03_boundary", [
    document([LIMIT]),
    document([LIMIT - 1]),
    document([LIMIT - 2]),
    document([LIMIT, 0]),
])
suite.add_many("04_structured", [
    document(list(range(50))),
    document(list(range(49, -1, -1))),
    document([7] * 50),
    document([index % 2 for index in range(50)]),
])
suite.add_many("05_adversarial", [
    document([10**12 + 1]),
    document([LIMIT, 10**12 + 1]),
    document([91, 92, 93, 94]),
    document([89, 90]),
])
suite.random_cases(lambda rng, count: document(
    [rng.randint(0, LIMIT) for _ in range(rng.randint(1, 50))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    for start in range(0, 100, 10):
        yield f"g{start:03d}", document(list(range(start, start + 10)))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "fifty_maxima", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "fifty_near_maxima", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 \n",
    "1\r\n3\r\n",
    "1\n\n3\n",
    "1\n3\t\n",
])
suite.add_many("11_state", [
    document([5, 5]),
    document([5, 6, 5]),
])
suite.add("12_numeric", "modulus_neighbours",
          document([MOD - 3, MOD - 2, MOD - 1, MOD, MOD + 1]))
suite.add("13_long_run", "fifty_long_chains", document([LIMIT - 2] * 50))
suite.add("14_extreme", "combined_maxima",
          document([0, LIMIT, 1, LIMIT - 1, 2, LIMIT - 2] + [LIMIT] * 44))
suite.add_many("15_envelope", [
    "1\n3",
    "2\n0\t1\n",
    "1 \n2 \n",
    "1\n0000000000000000005\n",
])
suite.add("20_heuristic_trap", "small_values_break_fibonacci", document([0, 1]))
suite.skip("16_recursion", "the input is flat; fast doubling recurses 60 levels")
suite.skip("17_memory", "only two 64-bit values are alive at any time")
suite.skip("18_precision", "the answer is exact modular arithmetic with no rounding")
suite.skip("19_collision", "no hashing is used anywhere in the solution")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
