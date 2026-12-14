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
SAMPLE = "3\n1\n2\n3\n"


def fibonacci(n):
    if n == 0:
        return 0, 1
    a, b = fibonacci(n >> 1)
    even = a * ((2 * b - a) % MOD) % MOD
    odd = (a * a + b * b) % MOD
    if n & 1:
        return odd, (even + odd) % MOD
    return even, odd


def answer(n):
    return (fibonacci(2 * n)[0] - n) % MOD


def brute(n):
    total = 0
    pending = [([], n)]
    while pending:
        parts, left = pending.pop()
        if left == 0:
            if len(parts) >= 2:
                product = 1
                for part in parts:
                    product *= part
                total += product
            continue
        for part in range(1, left + 1):
            pending.append((parts + [part], left - part))
    return total % MOD


for value in range(1, 13):
    assert answer(value) == brute(value), value


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    lines = []
    for index in range(count):
        lines.append(str(answer(int(tokens[1 + index]))))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "0\n1\n5\n"


def document(cases):
    return f"{len(cases)}\n" + "".join(f"{value}\n" for value in cases)


MAX_INPUT = document([1000000000] * 1000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

OUTPUT_CASES = []
candidate = 1000000000
while len(OUTPUT_CASES) < 1000:
    if answer(candidate) >= 100000000:
        OUTPUT_CASES.append(candidate)
    candidate -= 1
MAX_OUTPUT = document(OUTPUT_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("SUMMUL", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [document([value]) for value in (1, 2, 3, 4, 5, 6)])
suite.add_many("03_boundary", [
    document([1000000000]),
    document([1, 1000000000]),
    document([999999999, 1000000000]),
])
suite.add_many("04_structured", [
    document(list(range(1, 1001))),
    document(list(range(1000, 0, -1))),
    document([7] * 1000),
    document([1, 2] * 500),
    document([index % 97 + 1 for index in range(1000)]),
])
suite.add_many("05_adversarial", [
    document([1000000000] * 999 + [1]),
    document([536870912] * 1000),
    document([999999937] * 1000),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, 1000000000) for _ in range(rng.randint(1, 40))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    for index in range(0, 200, 10):
        yield f"g{index:03d}", document(list(range(index + 1, index + 11)))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full_limit", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "widest_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 5 \n",
    "1\r\n6\r\n",
    "2\n\n7\n\n8\n\n",
])
suite.add_many("11_state", [
    document([1000000000, 1, 1000000000, 1]),
    document([5, 5, 5, 5]),
    document([6, 7, 6, 7]),
])
suite.add_many("12_numeric", [
    document([1000000000, 999999999, 536870912, 1]),
    document([2 ** 29, 2 ** 29 - 1, 2 ** 29 + 1]),
])
suite.add("13_long_run", "near_limit", document([999999999] * 1000))
suite.add("14_extreme", "mixed_maxima", document([1, 1000000000] * 500))
suite.add("15_envelope", "no_final_newline", "1\n7", raw=True)
suite.add_many("15_envelope", [
    "1\n\t8\t\n",
    "1\n000000009\n",
    "1\n10   \n",
])
suite.add("16_recursion", "power_of_two", document([536870912]))
suite.skip("17_memory", "the solution keeps a fixed handful of scalars, so memory is O(1) for every input")
suite.add("18_precision", "wrap_around", document([123456789, 987654321, 555555555]))
suite.skip("19_collision", "no hash table, string key or pointer value appears in this numeric solution")
suite.add("20_heuristic_trap", "small_values", document(list(range(4, 25))))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
