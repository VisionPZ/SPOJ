#!/usr/bin/env python3
import math
import random
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "5 58 33\n2 4 3\n0 0 0\n"


def brute(x, z, k):
    k %= z
    seen = set()
    cur = 1 % z
    y = 0
    while cur not in seen:
        if cur == k:
            return y
        seen.add(cur)
        cur = cur * x % z
        y += 1
    return None


@lru_cache(maxsize=16)
def baby_steps(base, mod):
    n = math.isqrt(mod)
    if n * n < mod:
        n += 1
    table = {}
    power = 1 % mod
    for j in range(n):
        if power not in table:
            table[power] = j
        power = power * base % mod
    return n, table, pow(power, -1, mod)


@lru_cache(maxsize=8192)
def solve_case(x, z, k):
    if z == 1:
        return 0
    x %= z
    k %= z
    power = 1 % z
    for y in range(65):
        if power == k:
            return y
        power = power * x % z
    mod, target, removed = z, k, 0
    while True:
        g = math.gcd(x % mod, mod)
        if g == 1:
            break
        if target % g:
            return None
        target //= g
        mod //= g
        target = target * pow(x // g, -1, mod) % mod
        removed += 1
    if mod == 1:
        return removed
    n, table, step = baby_steps(x % mod, mod)
    gamma = target % mod
    for i in range(n):
        if gamma in table:
            return removed + i * n + table[gamma]
        gamma = gamma * step % mod
    return None


for trial in range(200):
    generator = random.Random(9100 + trial)
    z = generator.randint(1, 60)
    x = generator.randint(1, 60)
    k = generator.randint(0, 60)
    assert solve_case(x, z, k) == brute(x, z, k), (x, z, k)


def oracle(text):
    tokens = [int(token) for token in text.split()]
    position = 0
    lines = []
    while position + 3 <= len(tokens):
        x, z, k = tokens[position:position + 3]
        position += 3
        if x == 0 and z == 0 and k == 0:
            break
        answer = solve_case(x, z, k)
        lines.append("No Solution" if answer is None else str(answer))
    return "\n".join(lines) + ("\n" if lines else "")


assert oracle(SAMPLE) == "9\nNo Solution\n"


def document(cases):
    return "".join(f"{x} {z} {k}\n" for x, z, k in cases) + "0 0 0\n"


MAX_INPUT_CASES = [(1000000000, 1000000000, 1000000000)] * 600
MAX_INPUT = document(MAX_INPUT_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_CASES = [(2, 4, 3)] * 600
MAX_OUTPUT = document(MAX_OUTPUT_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("MOD", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1, 1)]),
    document([(1, 2, 1)]),
    document([(1, 2, 2)]),
    document([(2, 4, 2)]),
    document([(2, 4, 3)]),
    document([(4, 2, 1)]),
    document([(4, 2, 2)]),
    document([(3, 3, 3)]),
])
suite.add_many("03_boundary", [
    document([(1, 1000000000, 1)]),
    document([(1, 1000000000, 2)]),
    document([(1000000000, 1000000000, 1000000000)]),
    document([(1000000000, 999999999, 1)]),
    document([(999999999, 1000000000, 999999999)]),
    document([(2, 999999937, 1)]),
    document([(2, 999999937, 999999936)]),
    document([(999999937, 2, 2)]),
])
suite.add_many("04_structured", [
    document([(2, 1000000000, 1 << power) for power in range(1, 20)]),
    document([(3, 1000000, pow(3, power, 1000000)) for power in range(1, 15)]),
    document([(10, 999999937, pow(10, power, 999999937)) for power in range(1, 12)]),
    document([(7, 1000, 7 * 7)]),
    document([(5, 58, 33)] * 3),
    document([(999999999, 1000000000, 1), (999999999, 1000000000, 999999999)]),
])
ADVERSARIAL_CASES = [
    (2 + index, 999999937, (123456789 + index * 7919) % 999999937)
    for index in range(300)
]
suite.add("05_adversarial", "prime_modulus_full_scan", document(ADVERSARIAL_CASES))

suite.random_cases(lambda rng, count: document(
    [(rng.randint(1, 1000000000), rng.randint(1, 1000000000),
      rng.randint(1, 1000000000)) for _ in range(count)]),
    seeds=32, per_seed=5)


def exhaustive_blocks():
    cases = [(x, z, k) for z in range(1, 9) for x in range(1, 9) for k in range(0, 9)]
    for index in range(0, len(cases), 40):
        yield f"g{index:03d}", document(cases[index:index + 40])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "six_hundred_max_lines", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "six_hundred_no_solution", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 5 58 33 \n 2 4 3 \n 0 0 0 \n",
    "\n\n5 58 33\n\n2 4 3\n\n0 0 0\n\n",
    "5 58 33\r\n2 4 3\r\n0 0 0\r\n",
    "5  58  33\n2  4  3\n0  0  0\n",
])
suite.add_many("11_state", [
    document([(5, 58, 33), (5, 58, 33)]),
    document([(2, 1000000000, 4), (999999937, 1000000000, 2), (2, 1000000000, 4)]),
    document([(3, 7, 2), (3, 8, 2), (3, 9, 2), (3, 10, 2)]),
])
suite.add_many("12_numeric", [
    document([(999999999, 1000000000, 999999998)]),
    document([(1000000000, 999999999, 999999998)]),
    document([(999999999, 999999937, 123456789)]),
])
suite.add("13_long_run", "six_hundred_repeats", document([(5, 58, 33)] * 600))
suite.add("14_extreme", "combined_maxima", document(
    [(1000000000, 1000000000, 1000000000 - index) for index in range(600)]))
suite.add_many("15_envelope", [
    "5\t58\t33\n2\t4\t3\n0\t0\t0\n",
    "000005 000058 000033\n000002 000004 000003\n000 000 000\n",
    "5 58 33 \n2 4 3 \n0 0 0 \n",
])
suite.add("15_envelope", "no_final_newline", "5 58 33\n2 4 3\n0 0 0", raw=True)
suite.add("15_envelope", "eof_without_terminator", "5 58 33\n2 4 3", raw=True)
suite.skip("16_recursion", "the solution is an iterative loop over cases; the statement has no recursive structure")
suite.add("17_memory", "largest_allocation", document([(2, 999999937, pow(2, 500000, 999999937))]))
suite.add("18_precision", "product_near_2_pow_60", document([
    (999999999, 1000000000, 999999998),
    (999999936, 999999937, 2),
    (999999935, 999999937, 999999936),
]))
suite.skip("19_collision", "the hash table is internal; the input can only choose modular values, never its keys")
suite.add_many("20_heuristic_trap", [
    document([(5, 58, 33 + 58)]),
    document([(5, 58, 33 + 2 * 58)]),
    document([(10, 7, 4)]),
    document([(123456789, 1, 987654321)]),
    document([(2, 8, 6)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
