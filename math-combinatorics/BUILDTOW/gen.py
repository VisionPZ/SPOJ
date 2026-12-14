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
MAX_N = 10 ** 18

SAMPLE = "2\n5\n10\n"


def fib_pair_mod(index):
    if index == 0:
        return 0, 1
    current, following = fib_pair_mod(index >> 1)
    even = current * (2 * following - current) % MOD
    odd = (current * current + following * following) % MOD
    if index & 1:
        return odd, (even + odd) % MOD
    return even, odd


def formula(n):
    first, second = fib_pair_mod(n + 1)
    return (first * second - 1) % MOD


def brute(n):
    total = 0
    previous, current = 1, 1
    for _ in range(n):
        total += current * current
        previous, current = current, previous + current
    return total % MOD


for trial in range(0, 300):
    assert formula(trial) == brute(trial), trial

assert formula(5) == 103
assert formula(10) == 12815


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    position = 1
    lines = []
    for _ in range(count):
        n = int(tokens[position])
        position += 1
        lines.append("$" + str(formula(n)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "$103\n$12815\n"


def document(cases):
    values = [value for case in cases for value in case]
    text = f"{len(values)}\n"
    text += "".join(f"{value}\n" for value in values)
    return text


def rank_of_apparition():
    candidate = 2 * (MOD + 1)
    remaining = candidate
    primes = []
    factor = 2
    while factor * factor <= remaining:
        if remaining % factor == 0:
            primes.append(factor)
            while remaining % factor == 0:
                remaining //= factor
        factor += 1
    if remaining > 1:
        primes.append(remaining)
    for prime in primes:
        while candidate % prime == 0 and fib_pair_mod(candidate // prime)[0] == 0:
            candidate //= prime
    return candidate


RANK = rank_of_apparition()
assert fib_pair_mod(RANK)[0] == 0
assert fib_pair_mod(RANK - 1)[0] != 0
MAX_ANSWER_N = RANK - 1
assert formula(MAX_ANSWER_N) == MOD - 1

MAX_INPUT = document([[MAX_N] * 20])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[MAX_ANSWER_N] * 20])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("BUILDTOW", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[1]]),
    document([[2]]),
    document([[3]]),
    document([[1], [2], [3]]),
])
suite.add_many("03_boundary", [
    document([[MAX_N]]),
    document([[MAX_N - 1]]),
    document([[MAX_N - 2]]),
    document([[MAX_N], [1]]),
])
fib_values = []
left, right = 1, 2
while len(fib_values) < 20:
    fib_values.append(left)
    left, right = right, left + right
suite.add_many("04_structured", [
    document([list(range(2, 22))]),
    document([list(range(20, 0, -1))]),
    document([[MAX_N - 7] * 20]),
    document([[index * 50000000000000000 for index in range(1, 21)]]),
    document([[MAX_N if index % 2 == 0 else 1 for index in range(20)]]),
    document([[1 << power for power in range(1, 21)]]),
    document([fib_values]),
    document([[value + 1 for value in fib_values]]),
    document([[value + 2 for value in fib_values]]),
])
suite.add_many("05_adversarial", [
    document([[MAX_N - 1] * 20]),
    document([[111111111111111111] * 20]),
    document([[2 ** power - 1 for power in range(40, 60)]]),
    document([[2 ** power for power in range(40, 60)]]),
    document([[2 ** power + 1 for power in range(40, 60)]]),
    document([[index * RANK - 1 for index in range(1, 21)]]),
])

suite.random_cases(lambda rng, count: document(
    [[rng.randint(1, MAX_N)] for _ in range(rng.randint(1, 20))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(1, 201))
    for index in range(0, len(values), 20):
        yield f"g{index:03d}", document([values[index:index + 20]])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "twenty_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "ten_digit_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 5 \n 10 \n",
    "2\r\n5\r\n10\r\n",
    "2\n\t5\n\t10\n",
    "2\n0005\n000000000000000010\n",
    "2\n5 \n10 \n",
])
suite.add_many("11_state", [
    document([[5], [5]]),
    document([[5], [10], [5]]),
    document([[10], [5]]),
    document([[MAX_N], [1], [MAX_N]]),
])
suite.add_many("12_numeric", [
    document([[MAX_N], [MAX_N - 1], [MAX_N - 2]]),
    document([[2 ** 59 - 1], [2 ** 59], [2 ** 59 + 1]]),
    document([[MOD - 1], [MOD], [MOD + 1]]),
    document([[10 ** 9], [10 ** 9 - 1], [10 ** 9 + 1]]),
])
suite.add("13_long_run", "twenty_long_values", document([[MAX_N - 2] * 20]))
suite.add("14_extreme", "alternating_extremes",
          document([[MAX_N if index % 2 == 0 else MAX_N - index for index in range(20)]]))
suite.add("15_envelope", "no_final_newline", "1\n5", raw=True)
suite.add("15_envelope", "tabs_everywhere", "2\n\t\t5\n10\n")
suite.add("15_envelope", "crlf_full", "1\r\n1000000000000000000\r\n")
suite.add("15_envelope", "leading_zeros", "1\n0000000000000000005\n")
suite.add("16_recursion", "deepest_doubling_chain", document([[MAX_N - 5]]))

suite.add("18_precision", "residue_wrap", document([[MAX_ANSWER_N], [RANK], [RANK + 1]]))
suite.add("18_precision", "near_modulus", document([[MAX_N], [MAX_N - 1], [MAX_N // 2]]))

suite.skip("17_memory", "the state is one pair of 64-bit words, with no allocation at all")
suite.skip("19_collision", "the algorithm uses pure modular arithmetic, no hashing or keys")
suite.skip("20_heuristic_trap", "the Fibonacci closed form is exact, so no greedy choice exists")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
