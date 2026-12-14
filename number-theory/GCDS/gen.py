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

MAX_VALUE = 10 ** 7
SAMPLE = "3\n3\n5 7 25\n4\n1 2 3 4\n1\n2\n"


def build_primes(limit):
    sieve = bytearray(b"\x01") * (limit + 1)
    sieve[0:2] = b"\x00\x00"
    for value in range(2, int(limit ** 0.5) + 1):
        if sieve[value]:
            sieve[value * value::value] = b"\x00" * len(range(value * value, limit + 1, value))
    return [value for value in range(2, limit + 1) if sieve[value]]


PRIMES = build_primes(MAX_VALUE)


def smallest_allowed_prime(values):
    if len(values) <= 2000:
        forbidden = set()
        for value in values:
            remaining = value
            for prime in PRIMES:
                if prime * prime > remaining:
                    break
                if remaining % prime == 0:
                    forbidden.add(prime)
                    while remaining % prime == 0:
                        remaining //= prime
            if remaining > 1:
                forbidden.add(remaining)
        for prime in PRIMES:
            if prime not in forbidden:
                return prime
        return None
    present = bytearray(max(values) + 1)
    for value in values:
        present[value] = 1
    view = memoryview(present)
    for prime in PRIMES:
        if not any(view[prime::prime]):
            return prime
    return None


def answer_for(values):
    answer = smallest_allowed_prime(values)
    assert answer is not None, values
    return answer


def oracle(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    answers = []
    for _ in range(case_count):
        value_count = int(tokens[position])
        position += 1
        values = [int(token) for token in tokens[position:position + value_count]]
        position += value_count
        answers.append(str(answer_for(values)))
    return "\n".join(answers) + "\n"


def brute(values):
    candidate = 2
    while True:
        if all(math.gcd(candidate, value) == 1 for value in values):
            return candidate
        candidate += 1


assert oracle(SAMPLE) == "2\n5\n3\n"
assert smallest_allowed_prime([9699690] * 3) == 23
assert smallest_allowed_prime([1] * 5) == 2
for trial in range(200):
    generator = random.Random(9100 + trial)
    values = [generator.randint(1, 40) for _ in range(generator.randint(1, 4))]
    assert answer_for(values) == brute(values), values


def document(cases):
    text = f"{len(cases)}\n"
    for values in cases:
        text += f"{len(values)}\n" + " ".join(map(str, values)) + "\n"
    return text


MAX_INPUT_RNG = random.Random(20261214)
MAX_INPUT = document([[MAX_INPUT_RNG.randint(1, MAX_VALUE) for _ in range(100000)]
                      for _ in range(10)])
MAX_OUTPUT = document([PRIMES[:100000] for _ in range(10)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_OUTPUT_EXPECTED) == 80

suite = Suite("GCDS", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[1]]),
    document([[1, 1]]),
    document([[2]]),
    document([[1], [1]]),
    document([[2, 4]]),
    document([[1, 2]]),
])
suite.add_many("03_boundary", [
    document([[MAX_VALUE]]),
    document([[MAX_VALUE - 1]]),
    document([[1] * 100000]),
    document([[MAX_VALUE] * 1000]),
    document([[2 ** 23]]),
    document([[9999997]]),
])
suite.add_many("04_structured", [
    document([list(range(1, 1001))]),
    document([list(range(1000, 0, -1))]),
    document([[7] * 1000]),
    document([[index % 1000 + 1 for index in range(100000)]]),
    document([[index % 2 + 2 for index in range(1000)]]),
])
suite.add_many("05_adversarial", [
    document([PRIMES[:100000]]),
    document([[9699690] * 1000]),
    document([[MAX_VALUE] * 100000]),
    document([[9999990] * 100000]),
])


def random_block(generator, count):
    case_count = generator.randint(1, 3)
    cases = []
    for _ in range(case_count):
        value_count = generator.randint(1, max(1, count // case_count))
        cases.append([generator.randint(1, MAX_VALUE) for _ in range(value_count)])
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_blocks():
    cases = []
    for size in range(1, 4):
        cases.extend([list(values) for values in itertools.product(range(1, 6), repeat=size)])
    for start in range(0, len(cases), 10):
        yield f"g{start:03d}", document(cases[start:start + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full", MAX_INPUT)
suite.add("09_max_output", "ten_max_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 3 \n 5  7  25 \n 4 \n 1 2 3 4 \n 1 \n 2 \n",
    "3\r\n3\r\n5 7 25\r\n4\r\n1 2 3 4\r\n1\r\n2\r\n",
    "3\n\n3\n5 7 25\n\n4\n1 2 3 4\n\n1\n2\n\n",
    "1\n1\n1\n\n1\n1\n1\n",
])
suite.add_many("11_state", [
    document([[5, 7, 25], [5, 7, 25]]),
    document([[2, 3, 5], [7, 11, 13], [2, 3, 5]]),
    document([[MAX_VALUE], [MAX_VALUE], [1]]),
    document([[6, 10, 15], [6, 10, 15], [6, 10, 15]]),
])
suite.add_many("12_numeric", [
    document([[MAX_VALUE - 2] * 100000]),
    document([[2 ** 23] * 1000]),
    document([[9999991]]),
    document([[3163 * 3161]]),
])
suite.add("13_long_run", "ten_prime_cases",
          document([PRIMES[:100000][::-1] for _ in range(10)]))
EXTREME_RNG = random.Random(777001)
suite.add("14_extreme", "combined", document(
    [[EXTREME_RNG.randint(9000000, MAX_VALUE) for _ in range(100000)] for _ in range(10)]))
suite.add("15_envelope", "no_final_newline", "1\n3\n5 7 25", expected="2\n", raw=True)
suite.add("15_envelope", "tabs", "1\n3\n5\t7\t25\n")
suite.add("15_envelope", "leading_zeros", "1\n3\n00005 00007 00025\n")
suite.add("15_envelope", "crlf", "1\r\n3\r\n5 7 25\r\n")
suite.add("15_envelope", "trailing_spaces", "1\n3\n5 7 25   \n")
suite.add("15_envelope", "blank_only_separators", "\n\n1\n\n3\n\n5 7 25\n\n")
suite.skip("16_recursion", "The method is an iterative sieve plus a scan; the statement describes no recursion.")
suite.add("17_memory", "max_values", document([[9999999] * 100000 for _ in range(10)]))
suite.skip("18_precision", "Every value is an exact integer below 10^8; the statement has no floating point.")
suite.skip("19_collision", "The program marks prime flags in direct arrays and uses no hash container.")
suite.skip("20_heuristic_trap", "The answer is the exact smallest prime; there is no greedy or approximate choice.")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
