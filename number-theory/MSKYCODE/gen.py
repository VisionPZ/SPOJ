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

SAMPLE = "4\n2 3 4 5\n4\n2 4 6 8\n7\n2 3 4 5 7 6 8\n"
MAX_VALUE = 10000

MU = [0] * (MAX_VALUE + 1)
COMPOSITE = [False] * (MAX_VALUE + 1)
PRIMES = []
MU[1] = 1
for value in range(2, MAX_VALUE + 1):
    if not COMPOSITE[value]:
        PRIMES.append(value)
        MU[value] = -1
    for prime in PRIMES:
        nxt = value * prime
        if nxt > MAX_VALUE:
            break
        COMPOSITE[nxt] = True
        if value % prime == 0:
            MU[nxt] = 0
            break
        MU[nxt] = -MU[value]

DIVISORS = [[] for _ in range(MAX_VALUE + 1)]
for divisor in range(1, MAX_VALUE + 1):
    for multiple in range(divisor, MAX_VALUE + 1, divisor):
        DIVISORS[multiple].append(divisor)

CHOOSE4 = [0] * (MAX_VALUE + 1)
for count in range(4, MAX_VALUE + 1):
    CHOOSE4[count] = count * (count - 1) * (count - 2) * (count - 3) // 24

DIVISIBLE = [0] * (MAX_VALUE + 1)


def solve(values):
    touched = []
    for value in values:
        for divisor in DIVISORS[value]:
            if DIVISIBLE[divisor] == 0:
                touched.append(divisor)
            DIVISIBLE[divisor] += 1
    total = 0
    for divisor in touched:
        count = DIVISIBLE[divisor]
        DIVISIBLE[divisor] = 0
        if count >= 4 and MU[divisor] != 0:
            total += MU[divisor] * CHOOSE4[count]
    return total


def brute(values):
    total = 0
    for subset in itertools.combinations(values, 4):
        common = 0
        for value in subset:
            common = math.gcd(common, value)
        if common == 1:
            total += 1
    return total


for trial in range(300):
    generator = random.Random(9100 + trial)
    count = generator.randint(1, 8)
    values = [generator.randint(1, 30) for _ in range(count)]
    assert solve(values) == brute(values), values


def oracle(text):
    tokens = [int(token) for token in text.split()]
    position = 0
    lines = []
    while position < len(tokens):
        star_count = tokens[position]
        position += 1
        values = tokens[position:position + star_count]
        position += star_count
        lines.append(str(solve(values)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "1\n0\n34\n"


def document(cases):
    text = ""
    for values in cases:
        text += f"{len(values)}\n" + " ".join(map(str, values)) + "\n"
    return text


generator = random.Random(20261213)
MAX_INPUT = document([[generator.randint(1, MAX_VALUE) for _ in range(MAX_VALUE)]
                      for _ in range(10)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[1, 1, 1, 1] for _ in range(2048)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("MSKYCODE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[1]]),
    document([[2]]),
    document([[1, 1]]),
    document([[1, 1, 1]]),
    document([[10000]]),
    document([[1, 1, 1, 1]]),
    document([[2, 2, 2, 2]]),
])
suite.add_many("03_boundary", [
    document([[1, 10000]]),
    document([[1, 2, 3, 4]]),
    document([[9999, 10000]]),
    document([[9999, 9999, 9999, 9999]]),
    document([[1, 1, 1, 2]]),
    document([[10000, 1, 10000, 1]]),
])
suite.add_many("04_structured", [
    document([list(range(1, 101))]),
    document([list(range(100, 0, -1))]),
    document([[7] * 100]),
    document([[2, 2, 2, 3, 3, 3, 4, 4]]),
    document([[1, 2] * 50]),
    document([[6 * index for index in range(1, 101)]]),
    document([[2 ** power for power in range(14)]]),
])
suite.add_many("05_adversarial", [
    document([list(range(2, 10002, 2))]),
    document([[210 * index for index in range(1, 48)]]),
    document([[10000] * 1000]),
    document([[2310] * 4]),
    document([[6] * 4]),
    document([[2, 4, 8, 16, 32, 64, 128, 256, 512, 1024]]),
])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        star_count = rng.randint(1, 200)
        cases.append([rng.randint(1, MAX_VALUE) for _ in range(star_count)])
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [[a, b] for a in range(1, 11) for b in range(1, 11)]
    cases += [[a, b, c] for a in range(1, 4) for b in range(1, 4)
              for c in range(1, 4)]
    cases += [list(combo) for combo in
              itertools.combinations_with_replacement(range(1, 7), 4)]
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "many_small_cases", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "\n4\n1 2 3 4\n\n4\n5 6 7 8\n\n",
    "4\n2   3    4 5\n",
    "4\n1 2 3 4 4\n5 6 7 8\n",
    "4\n2 3 4 5   \n",
])
suite.add_many("11_state", [
    document([[6, 10, 15, 30], [6, 10, 15, 30]]),
    document([[2, 4, 6, 8], [8, 6, 4, 2]]),
    document([[2, 3, 5, 7], [2, 3, 5, 7], [2, 3, 5, 7]]),
])
suite.add_many("12_numeric", [
    document([[10000, 9999, 9998, 9997]]),
    document([[10000] * 4]),
    document([[9999, 9999, 9999, 9998]]),
    document([[5000, 2500, 1250, 625]]),
    document([[1, 10000, 9999, 9998]]),
])
suite.add_many("13_long_run", [
    document([[10000] * 10000]),
    document([[1] * 10000]),
    document([[6] * 10000]),
])
suite.add_many("14_extreme", [
    document([[10000] * 9999 + [1]]),
    document([[1] * 9999 + [10000]]),
    document([list(range(1, 10001))]),
])
suite.add("15_envelope", "no_final_newline", "4\n2 3 4 5", raw=True)
suite.add("15_envelope", "crlf", "4\r\n2 3 4 5\r\n", raw=True)
suite.add("15_envelope", "tabs", "4\n2\t3\t4\t5\n", raw=True)
suite.add("15_envelope", "spare_spaces", " 4 \n 2  3  4  5 \n", raw=True)
suite.add("15_envelope", "leading_zeros", "4\n02 03 04 05\n", raw=True)
suite.skip("16_recursion", "the solution is a flat Möbius loop with no recursive call")
suite.skip("17_memory", "the only storage is a 10001-entry frequency table")
suite.skip("18_precision", "subset counts are exact 64-bit integers, with no floating point")
suite.skip("19_collision", "divisor indices are used directly, so there is no hashing")
suite.skip("20_heuristic_trap", "Möbius inversion is exact and makes no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
