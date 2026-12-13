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

SAMPLE = "3\n1 3\n0 10\n5 8\n"
LIMIT = 1000000

digit_sums = [0] * (LIMIT + 1)
for value in range(1, LIMIT + 1):
    digit_sums[value] = digit_sums[value // 10] + value % 10

is_generated = [False] * (LIMIT + 1)
for value in range(1, LIMIT + 1):
    for step in range(1, 55):
        root = value - step
        if root < 1:
            break
        if digit_sums[root] == step:
            is_generated[value] = True
            break

small_primes = [candidate for candidate in range(2, 1001)
                if all(candidate % factor
                       for factor in range(2, int(candidate ** 0.5) + 1))]


def is_prime(value):
    if value < 2:
        return False
    for prime in small_primes:
        if prime * prime > value:
            return True
        if value % prime == 0:
            return value == prime
    return True


prefix_count = [0] * (LIMIT + 1)
running = 0
for value in range(LIMIT + 1):
    if not is_generated[value] and is_prime(value):
        running += 1
    prefix_count[value] = running


def brute_generated(value):
    return any(root + sum(int(digit) for digit in str(root)) == value
               for root in range(1, value))


for value in range(1, 2000):
    assert is_generated[value] == brute_generated(value), value


def oracle(text):
    tokens = text.split()
    query_count = int(tokens[0])
    position = 1
    lines = []
    for _ in range(query_count):
        lower = int(tokens[position])
        upper = int(tokens[position + 1])
        position += 2
        before = prefix_count[lower - 1] if lower > 0 else 0
        lines.append(str(prefix_count[upper] - before))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "1\n3\n2\n"


def document(pairs):
    text = f"{len(pairs)}\n"
    for lower, upper in pairs:
        text += f"{lower} {upper}\n"
    return text


MAX_INPUT = document([(0, LIMIT)] * 100000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(1, LIMIT)] * 100000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_OUTPUT_EXPECTED) == len(MAX_INPUT_EXPECTED)

suite = Suite("HARSHAD", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(0, 0)]),
    document([(0, 1)]),
    document([(1, 1)]),
    document([(2, 2)]),
    document([(3, 3)]),
])
suite.add_many("03_boundary", [
    document([(0, LIMIT)]),
    document([(LIMIT, LIMIT)]),
    document([(LIMIT - 1, LIMIT)]),
    document([(0, 2)]),
    document([(2, LIMIT)]),
])
suite.add_many("04_structured", [
    document([(value, value) for value in range(0, 1000)]),
    document([(0, value) for value in range(0, 1000, 3)]),
    document([(value, LIMIT) for value in range(LIMIT - 500, LIMIT + 1)]),
])
suite.add_many("05_adversarial", [
    document([(500000, 500000)] * 100000),
    document([(LIMIT // 2, LIMIT)] * 50000 + [(0, LIMIT // 2)] * 50000),
    document([(value, LIMIT) for value in range(0, 100000)]),
])


def random_document(rng, count):
    pairs = []
    for index in range(count):
        if index % 3 == 0:
            lower = rng.randint(0, LIMIT)
            upper = min(LIMIT, lower + rng.randint(0, 1000))
        else:
            lower = rng.randint(0, LIMIT)
            upper = rng.randint(lower, LIMIT)
        pairs.append((lower, upper))
    return document(pairs)


suite.random_cases(random_document, seeds=32, per_seed=50)


def exhaustive_blocks():
    pairs = [(lower, upper) for lower in range(0, 16) for upper in range(lower, 16)]
    for index in range(0, len(pairs), 10):
        yield f"g{index:03d}", document(pairs[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full_range_queries", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "max_answer_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 1 3 \n 0 10 \n 5 8 \n",
    "3\r\n1\t3\r\n0 10\r\n5 8\r\n",
])
suite.add_many("11_state", [
    document([(1, 100)] * 2),
    document([(100, 200), (1, 100), (100, 200)]),
])
suite.add_many("12_numeric", [
    document([(LIMIT, LIMIT), (0, LIMIT), (999999, LIMIT)]),
    document([(0, 0), (1, LIMIT)]),
])
suite.add("13_long_run", "mixed_max_queries", document(
    [(0, LIMIT), (LIMIT, LIMIT), (LIMIT // 2, LIMIT)] * 33333 + [(0, LIMIT)]))
suite.add("14_extreme", "combined_maxima", document(
    [(0, LIMIT), (LIMIT, LIMIT), (999999, LIMIT), (0, 0)] * 25000))
suite.add("15_envelope", "no_final_newline", "1\n0 1000000", raw=True)
suite.add_many("15_envelope", [
    ("tabs_and_spaces", "2\t\n\t0\t1000000 \n 500000   1000000\n", ""),
    ("leading_zeros", "2\n000000 000010\n000500 000500\n", ""),
])
suite.skip("16_recursion", "the program is a flat sieve plus a prefix pass, with no recursion")
suite.add("17_memory", "max_queries_second_shape", document([(0, LIMIT - 1)] * 100000))
suite.skip("18_precision", "all arithmetic is integer counting, with no floating point")
suite.skip("19_collision", "no hash container is used; arrays are indexed directly")
suite.skip("20_heuristic_trap", "an exact sieve and prefix sum leave no heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
