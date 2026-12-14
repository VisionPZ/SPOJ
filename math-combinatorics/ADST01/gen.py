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

MOD = 10 ** 9 + 7
SAMPLE = "1\n2\n"


def closed(n):
    return (5 * (10 ** (n + 1) - 10) + 36 * n) // 81


def brute_sums(limit):
    sums = []
    total = 0
    value = 1
    while len(sums) < 6 and value < limit:
        digits = [int(character) for character in str(value)]
        ordered = all(digits[index] <= digits[index + 1]
                      for index in range(len(digits) - 1))
        tight = max(digits) - min(digits) <= 1
        weight = sum(digits) == 5 * len(digits) + 1
        if ordered and tight and weight:
            total += value
            sums.append(total)
        value += 1
    return sums


for count, brute_total in enumerate(brute_sums(560000), start=1):
    assert closed(count) == brute_total, (count, closed(count), brute_total)


def formula(n):
    return (5 * (pow(10, n + 1, MOD) - 10) + 36 * (n % MOD)) * pow(81, MOD - 2, MOD) % MOD


def oracle(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    lines = []
    for _ in range(case_count):
        n = int(tokens[position])
        position += 1
        lines.append(str(formula(n)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "62\n"


def document(values):
    text = f"{len(values)}\n"
    for value in values:
        text += f"{value}\n"
    return text


MAX = 10 ** 17
MAX_CASES = [MAX] * 30
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

big_outputs = []
candidate = MAX
while len(big_outputs) < 30:
    if len(str(formula(candidate))) == 9:
        big_outputs.append(candidate)
    candidate -= 1
MAX_OUTPUT = document(big_outputs)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_OUTPUT_EXPECTED) == 300

suite = Suite("ADST01", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([0]),
    document([0, 1]),
])
suite.add_many("03_boundary", [
    document([MAX]),
    document([MAX - 1]),
    document([MAX, MAX - 1]),
])
suite.add_many("04_structured", [
    document(list(range(1, 11))),
    document(list(range(10, 0, -1))),
    document([7] * 30),
])
suite.add_many("05_adversarial", [
    document([MAX, 0]),
    document([MOD - 1, MOD, MOD + 1]),
    document([MAX - 1, MAX, 1]),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(0, MAX) for _ in range(rng.randint(1, 30))]),
    seeds=32, per_seed=20)

suite.exhaustive_cases(lambda: (
    (f"g{index:03d}", document(list(range(index, index + 30))))
    for index in (0, 30)
))
suite.add("08_max_input", "thirty_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "nine_digits", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 2 \n",
    "1\r\n2\r\n",
    "2\n1\t2\n",
])
suite.add_many("11_state", [
    document([123456789, 123456789]),
    document([123456789, 987654321]),
])
suite.add_many("12_numeric", [
    document([MAX, MAX - 1, MAX - 2]),
    document([MAX, 5]),
])
suite.add("13_long_run", "below_max_repeated", document([MAX - 1] * 30))
suite.add("14_extreme", "combined_maxima",
          document([MAX, 0, 1, MAX - 1, 50000000000000000] * 6))
suite.add_many("15_envelope", [
    ("leading_zeros", "1\n000000000000000003\n", ""),
    ("spaces", "1\n 3 \n", ""),
])
suite.add("15_envelope", "no_final_newline", "1\n3", raw=True)
suite.add("15_envelope", "two_without_newline", "2\n3\n4", raw=True)
suite.add("18_precision", "modulus_neighbourhood",
          document([MOD, 2 * MOD, MOD - 1, MOD + 1, MAX]))
suite.skip("16_recursion", "no recursion: the solution is a closed-form modular exponentiation loop")
suite.skip("17_memory", "constant memory: a few 64-bit scalars, no arrays or allocation")
suite.skip("19_collision", "no hashing is used: the answer is closed-form arithmetic modulo a prime")
suite.skip("20_heuristic_trap", "the closed form is exact; there is no greedy or heuristic choice to trap")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
