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

LIMIT = 10 ** 40

PRIMORIALS = [1]
value = 1
prime = 2
while value <= LIMIT:
    if all(prime % divisor for divisor in range(2, int(prime ** 0.5) + 1)):
        value *= prime
        if value <= LIMIT:
            PRIMORIALS.append(value)
    prime += 1


def answer(n):
    best = PRIMORIALS[0]
    for candidate in PRIMORIALS:
        if candidate <= n:
            best = candidate
        else:
            break
    return best


def oracle(text):
    return "".join(f"{answer(int(token))}\n" for token in text.split())


def document(values):
    if not isinstance(values, list):
        values = list(values)
    return "".join(f"{item}\n" for item in values)


def phi(m):
    result = m
    remaining = m
    divisor = 2
    while divisor * divisor <= remaining:
        if remaining % divisor == 0:
            while remaining % divisor == 0:
                remaining //= divisor
            result -= result // divisor
        divisor += 1
    if remaining > 1:
        result -= result // remaining
    return result


def brute(n):
    best_m = 1
    best_num = 1
    best_den = 1
    for m in range(1, n + 1):
        denominator = phi(m)
        if m * best_den > best_num * denominator:
            best_num = m
            best_den = denominator
            best_m = m
    return best_m


for probe in list(range(1, 300)) + [1000, 2310, 2311, 30030]:
    assert brute(probe) == answer(probe), probe

SAMPLE = document([10] * 20)
assert oracle(SAMPLE) == "6\n" * 20

MAX_INPUT = document([LIMIT] * 20)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([PRIMORIALS[-1]] * 20)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("NDIVPHI", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1] * 20),
    document([2] * 20),
    document([5] * 20),
    document([6] * 20),
])
suite.add_many("03_boundary", [
    document([LIMIT - 3] * 20),
    document([LIMIT - 2] * 20),
    document([PRIMORIALS[-1] - 1] * 20),
    document([PRIMORIALS[-1] + 1] * 20),
])
suite.add_many("04_structured", [
    document([index * index + 1 for index in range(20)]),
    document([index * index + 1 for index in range(19, -1, -1)]),
    document([LIMIT // 3] * 20),
    document([12345678901234567890 + index for index in range(20)]),
])
suite.add_many("05_adversarial", [
    document([PRIMORIALS[-1] - index for index in range(20)]),
    document([PRIMORIALS[-2] - index for index in range(20)]),
])

suite.random_cases(lambda rng, count: document(
    [rng.randrange(1, LIMIT + 1) for _ in range(20)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(1, 101))
    for index in range(0, len(values), 20):
        yield f"g{index:03d}", document(values[index:index + 20])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "twenty_limits", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "largest_primorial", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "".join("000" + str(item) + "\n" for item in [10] * 20),
    " ".join(str(item) for item in [LIMIT - 1] * 20) + "\n",
    document([10] * 20).replace("\n", "\r\n"),
    document([7] * 20).replace("\n", "\t"),
])
suite.add_many("11_state", [
    document([LIMIT, 1] * 10),
    document([1, LIMIT] * 10),
])
suite.add_many("12_numeric", [
    document([LIMIT - index for index in range(20)]),
    document([2 ** 64 - 1, 2 ** 64, 2 ** 64 + 1] + [10] * 17),
])
suite.add("13_long_run", "near_limit_run", document([LIMIT - 1] * 20))
suite.add_many("14_extreme", [
    document([LIMIT if index % 3 == 0 else 1 for index in range(20)]),
    document([PRIMORIALS[-1] if index % 3 == 0 else PRIMORIALS[-1] + 1
              for index in range(20)]),
])
suite.add("15_envelope", "no_final_newline", document([11] * 20).rstrip("\n"), raw=True)
suite.add_many("15_envelope", [
    document([10] * 20).replace("\n", " \n"),
    "\n\n" + document([30] * 20),
    document([13] * 20).replace("\n", "\r\n"),
])
suite.skip("16_recursion", "the search is a flat loop over at most twenty-six primes")
suite.skip("17_memory", "the state is one forty-digit decimal string and a small table")
suite.add_many("18_precision", [
    document([PRIMORIALS[-1] + index for index in range(20)]),
    document([PRIMORIALS[-1] * 2 - index for index in range(20)]),
])
suite.skip("19_collision", "no hashing, map or keyed lookup appears in the algorithm")
suite.add_many("20_heuristic_trap", [
    document([9] * 20),
    document([PRIMORIALS[-1] + 1] * 19 + [PRIMORIALS[-2]]),
    document([PRIMORIALS[-1] * 2 - 1] * 20),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
