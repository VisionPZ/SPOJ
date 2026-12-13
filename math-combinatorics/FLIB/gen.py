#!/usr/bin/env python3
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

MOD = 1000000007
MAX_N = (1 << 51) - 1

SAMPLE = "2\n2\n4\n"


def fib_pair(index):
    a, b = 0, 1
    for bit in range(index.bit_length() - 1, -1, -1):
        c = a * ((2 * b - a) % MOD) % MOD
        d = (a * a + b * b) % MOD
        if (index >> bit) & 1:
            a, b = d, (c + d) % MOD
        else:
            a, b = c, d
    return a, b


@lru_cache(maxsize=None)
def g(n):
    a, b = fib_pair(2 * n)
    return a * b % MOD


def brute_g(n):
    total = 0
    previous, current = 0, 1
    for index in range(1, 4 * n + 1):
        previous, current = current, previous + current
        if index % 4 == 3:
            total += previous
    return total % MOD


for n in range(0, 40):
    assert g(n) == brute_g(n), n


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    lines = [str(g(int(tokens[1 + index]))) for index in range(count)]
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "15\n714\n"


def document(values):
    return f"{len(values)}\n" + "".join(f"{value}\n" for value in values)


def nine_digit(n):
    while g(n) < 10 ** 8 and n < MAX_N:
        n += 1
    while g(n) < 10 ** 8 and n > 0:
        n -= 1
    assert g(n) >= 10 ** 8
    return n


MAX_INPUT = document([MAX_N] * 39999)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

output_rng = random.Random(20261213)
MAX_OUTPUT = document([nine_digit(output_rng.randrange(0, MAX_N + 1))
                       for _ in range(39999)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert max(len(line) for line in MAX_OUTPUT_EXPECTED.split()) == 9

suite = Suite("FLIB", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([0]),
    document([1]),
    document([0, 0, 0]),
    document([1, 0, 1, 0]),
])
suite.add_many("03_boundary", [
    document([MAX_N]),
    document([0, MAX_N]),
    document([MAX_N - 1]),
    document([1 << 50, (1 << 50) - 1, (1 << 50) + 1]),
])
suite.add_many("04_structured", [
    document(list(range(100))),
    document(list(range(100, 0, -1))),
    document([123456789] * 50),
    document([MAX_N if index % 2 else 0 for index in range(100)]),
    document([MAX_N // 2] * 10 + [MAX_N // 2 + 1] * 10),
])
suite.add_many("05_adversarial", [
    document([MAX_N if index % 2 else MAX_N - 1 for index in range(39999)]),
    document([MAX_N - 2] * 39999),
])

suite.random_cases(lambda rng, count: document([
    rng.choice([
        rng.randrange(0, 64),
        rng.getrandbits(51),
        rng.randrange(0, MAX_N + 1),
        rng.choice([0, 1, 2, MAX_N, MAX_N - 1, 1 << 50, (1 << 32) - 1]),
        min(MAX_N, rng.randrange(1, 1 << 20) * rng.randrange(1, 1 << 31)),
    ])
    for _ in range(count)
]), seeds=32, per_seed=20)


def exhaustive_blocks():
    for n in range(2, 41):
        yield f"single_{n:02d}", document([n])
    pairs = [[a, b] for a in range(8) for b in range(8)]
    for index in range(0, len(pairs), 8):
        block = pairs[index:index + 8]
        yield f"pair{index:03d}", document(
            [value for pair in block for value in pair])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_lines", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "wide_values", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 2 \n 4 \n",
    "2\r\n2\r\n4\r\n",
    "2\n\n2\n\n4\n",
    "2\t\n2\t\n4\t\n",
])
suite.add_many("11_state", [
    document([123456789] * 100),
    document([MAX_N] * 1000),
    document([0] * 1000),
    document([7, 7, 7, 8, 7, 7, 7]),
])
suite.add_many("12_numeric", [
    document([MAX_N, MAX_N - 1, MAX_N - 2]),
    document([(1 << 32) - 1, 1 << 32, (1 << 32) + 1]),
    document([(1 << 50) - 1, 1 << 50, (1 << 50) + 1]),
    document([10 ** 15, 10 ** 15 + 1, 10 ** 15 + 2]),
])
suite.add_many("13_long_run", [
    document([index % 10 for index in range(39999)]),
    document([2] * 39999),
])
EXTREME_N = nine_digit(987654321)
suite.add_many("14_extreme", [
    document([MAX_N if index % 2 == 0 else EXTREME_N
              for index in range(39999)]),
])
suite.add("15_envelope", "no_final_newline", "1\n2251799813685247", raw=True)
suite.add("15_envelope", "leading_zeros", "1\n0000000000000002\n")
suite.add("15_envelope", "tabs", "2\n\t2\n4\n")
suite.add("15_envelope", "trailing_spaces", "2\n2   \n4 \n")
suite.add("15_envelope", "crlf_no_newline", "1\r\n2251799813685247\r\n")
suite.skip("16_recursion",
           "fast doubling is an iterative 52-bit loop, so no recursion depth exists")
suite.skip("17_memory",
           "the solver keeps two 64-bit words per case, far below the 1536 MB limit")
suite.skip("18_precision",
           "all arithmetic is exact integer multiplication modulo 1000000007")
suite.skip("19_collision",
           "the solution uses no hashing, only arithmetic modulo a prime")
suite.skip("20_heuristic_trap",
           "Binet rounding would be the trap, but fast doubling is exact")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
