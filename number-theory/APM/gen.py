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

SAMPLE = "3\n2\n3\n5\n"
UPPER_BOUND = 10 ** 18


def is_prime(value):
    if value < 2:
        return False
    for small in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if value % small == 0:
            return value == small
    odd_part = value - 1
    shift = 0
    while odd_part % 2 == 0:
        odd_part //= 2
        shift += 1
    for base in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        residue = pow(base, odd_part, value)
        if residue in (1, value - 1):
            continue
        for _ in range(shift - 1):
            residue = residue * residue % value
            if residue == value - 1:
                break
        else:
            return False
    return True


def prime_below(limit):
    candidate = limit if limit % 2 else limit - 1
    while candidate >= 3 and not is_prime(candidate):
        candidate -= 2
    return candidate


def primes_descending(limit, count):
    found = []
    candidate = limit - 1
    if candidate % 2 == 0:
        candidate -= 1
    while len(found) < count:
        if is_prime(candidate):
            found.append(candidate)
        candidate -= 2
    return found


def answer_pair(value):
    if value % 2 == 0:
        return None
    return ((value + 1) // 2, (value - 1) // 2)


def oracle(text):
    tokens = text.split()
    case_count = int(tokens[0])
    lines = []
    for case in range(case_count):
        value = int(tokens[1 + case])
        pair = answer_pair(value)
        if pair is None:
            assert value % 2 == 0
            lines.append("-1")
        else:
            assert pair[0] * pair[0] - pair[1] * pair[1] == value
            lines.append(f"{pair[0]} {pair[1]}")
    return "\n".join(lines) + "\n"


def brute_pair(value):
    for larger in range(0, value + 3):
        for smaller in range(0, larger + 1):
            if larger * larger - smaller * smaller == value:
                return (larger, smaller)
    return None


for number in range(2, 300):
    if not is_prime(number):
        continue
    pair = answer_pair(number)
    found = brute_pair(number)
    if pair is None:
        assert found is None, (number, found)
    else:
        assert found is not None, number
        assert pair[0] ** 2 - pair[1] ** 2 == number, (number, pair)

assert oracle(SAMPLE) == "-1\n2 1\n3 2\n"


def document(values):
    return f"{len(values)}\n" + "".join(f"{value}\n" for value in values)


BIG_PRIMES = primes_descending(UPPER_BOUND, 100)
assert all(is_prime(value) and value <= UPPER_BOUND for value in BIG_PRIMES)

MAX_INPUT = document(BIG_PRIMES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([BIG_PRIMES[0]] * 100)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("APM", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([2]),
    document([3]),
    document([5]),
    document([7]),
])
suite.add_many("03_boundary", [
    document([2, 3]),
    document([BIG_PRIMES[0]]),
    document([BIG_PRIMES[1]]),
    document([3, BIG_PRIMES[0]]),
])
suite.add_many("04_structured", [
    document(sorted([2, 3, 5, 7, 11, 13, 17, 19])),
    document(sorted([2, 3, 5, 7, 11, 13, 17, 19], reverse=True)),
    document([11] * 10),
    document([5, 5, 3, 3, 2, 2]),
    document([2, BIG_PRIMES[0], 3, BIG_PRIMES[1], 5, BIG_PRIMES[2]]),
])
suite.add_many("05_adversarial", [
    document([2 if index % 2 == 0 else BIG_PRIMES[index % 100]
              for index in range(100)]),
    document([BIG_PRIMES[0]] + [2] * 99),
    document([2] * 99 + [BIG_PRIMES[0]]),
])


def random_document(rng, count):
    values = []
    for _ in range(rng.randint(1, 40)):
        if rng.random() < 0.2:
            values.append(2)
            continue
        bits = rng.choice([8, 16, 32, 60])
        ceiling = min(UPPER_BOUND, 1 << bits)
        values.append(prime_below(max(3, rng.randrange(2, ceiling))))
    return document(values)


suite.random_cases(random_document, seeds=32, per_seed=1)


def exhaustive_blocks():
    primes = [number for number in range(2, 101) if is_prime(number)]
    for index in range(0, len(primes), 10):
        yield f"g{index:03d}", document(primes[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_primes", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "long_series", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 \n",
    "1\r\n3\r\n",
    "2\n\n3\n\n5\n",
    "2\n3 5\n",
])
suite.add_many("11_state", [
    document([3, 3, 3]),
    document([BIG_PRIMES[2], 2, BIG_PRIMES[2], 2]),
])
suite.add_many("12_numeric", [
    document([BIG_PRIMES[0], 2, BIG_PRIMES[1], 3]),
    document([BIG_PRIMES[2]]),
    document([3, 5, 7, 11, 13]),
])
suite.add("13_long_run", "repeated_big_prime", document([BIG_PRIMES[10]] * 100))
suite.add("14_extreme", "combined_maxima",
          document([BIG_PRIMES[0]] * 99 + [2]))
suite.add("15_envelope", "no_final_newline", "1\n3", raw=True)
suite.add("15_envelope", "tab_separated", "1\n\t3\n")
suite.add("15_envelope", "trailing_spaces", "1\n  3  \n")
suite.skip("16_recursion", "the input is at most 100 flat numbers; the statement has no recursion or nested structure")
suite.skip("17_memory", "at most 100 64-bit values are read; the statement allows no large allocation")
suite.skip("18_precision", "every value is an exact integer below 10^18; the statement has no floating point")
suite.skip("19_collision", "the statement has only integers, with no strings, keys or hash containers")
suite.skip("20_heuristic_trap", "the closed-form answer is exact for every prime; no greedy or heuristic choice exists")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
