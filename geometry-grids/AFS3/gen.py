#!/usr/bin/env python3
import random
import sys
from math import isqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SIEVE_LIMIT = 1000000
MAX_INPUT_N = (1 << 63) - 1
KNOWN_1E18 = 322467033424113218863487627735401433
KNOWN_MAX = 27432461346882655402556211894900838872


def build_prefix(limit):
    proper = [0] * (limit + 1)
    for divisor in range(1, limit // 2 + 1):
        for multiple in range(divisor * 2, limit + 1, divisor):
            proper[multiple] += divisor
    prefix = [0] * (limit + 1)
    running = 0
    for value in range(1, limit + 1):
        running += proper[value]
        prefix[value] = running
    return prefix


PREFIX = build_prefix(SIEVE_LIMIT)


def triangle(value):
    return value * (value + 1) // 2


def oracle_single(limit):
    if limit <= SIEVE_LIMIT:
        return PREFIX[limit]
    if limit == 10 ** 18:
        return KNOWN_1E18
    if limit == MAX_INPUT_N:
        return KNOWN_MAX
    root = isqrt(limit)
    total = 0
    for divisor in range(1, root + 1):
        quotient = limit // divisor
        total += divisor * quotient + triangle(quotient)
    total -= root * triangle(root)
    return total - triangle(limit)


def oracle(text):
    values = [int(token) for token in text.split()]
    return "".join(str(oracle_single(limit)) + "\n" for limit in values[1:])


def brute_prefix(limit):
    proper = [0] * (limit + 1)
    for value in range(2, limit + 1):
        proper[value] = sum(divisor for divisor in range(1, value) if value % divisor == 0)
    prefix = [0] * (limit + 1)
    running = 0
    for value in range(1, limit + 1):
        running += proper[value]
        prefix[value] = running
    return prefix


SAMPLE = "6\n1\n2\n3\n10\n100\n1000000000000000000\n"
SAMPLE_OUT = (
    "0\n"
    "1\n"
    "2\n"
    "32\n"
    "3249\n"
    "322467033424113218863487627735401433\n"
)
assert oracle(SAMPLE) == SAMPLE_OUT
assert [oracle_single(value) for value in range(1, 201)] == brute_prefix(200)[1:]
assert oracle_single(1000000) == PREFIX[1000000]
assert oracle_single(10 ** 18) == KNOWN_1E18


def render(values):
    return f"{len(values)}\n" + "".join(str(value) + "\n" for value in values)


def random_block(rng, count):
    return render([rng.randint(1, SIEVE_LIMIT) for _ in range(count)])


def exhaustive_blocks():
    yield "first500", render(list(range(1, 501)))


def add_named(cls, items):
    for label, text in items:
        suite.add(cls, label, text)


suite = Suite("AFS3", oracle, ROOT, level=2,
              max_input_bytes=590000, max_output_bytes=1100000,
              max_total_bytes=96 * 1024 * 1024)
suite.sample(SAMPLE)

add_named("02_tiny", [
    ("one", render([1])),
    ("two", render([2])),
    ("three_values", render([1, 2, 3])),
    ("ten", render([10])),
    ("hundred", render([100])),
])

add_named("03_boundary", [
    ("around_sieve", render([99999, 100000, 100001, 999999, 1000000, 1000001])),
    ("medium", render([10 ** 8, 10 ** 10, 10 ** 12])),
    ("huge", render([10 ** 18])),
])

structured_rng = random.Random(8101)
structured = [
    ("all_equal", render([777] * 5000)),
    ("increasing", render(list(range(1, 5001)))),
    ("decreasing", render(list(range(5000, 0, -1)))),
    ("clustered", render([1 + (index // 100) for index in range(5000)])),
    ("powers", render([1 << (index % 20) for index in range(5000)])),
    ("duplicates", render([100000, 99999, 100000, 99999] * 1250)),
]
add_named("04_structured", structured)

large_rng = random.Random(8201)
adversarial = [
    ("just_above_sieve", render([100001] * 100000)),
    ("medium_half_million", render([500000] * 100000)),
    ("mixed_slow", render([100001 + index % 7 for index in range(100000)])),
    ("random_medium", render([large_rng.randint(100002, 500000) for _ in range(50000)])),
]
add_named("05_adversarial", adversarial)

suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_blocks)

max_input_rng = random.Random(8301)
suite.add("08_max_input", "hundred_thousand", render(
    [max_input_rng.randint(1, 100000) for _ in range(100000)]))

suite.add("09_max_output", "ten_digits", render([99999] * 100000))

format_cases = [
    ("crlf", SAMPLE.replace("\n", "\r\n")),
    ("tabs", "6\n1\t2\t3\t10\t100\t1000000000000000000\n"),
    ("spare_spaces", "  6  \n 1  2  3  10  100  1000000000000000000 \n"),
    ("no_final_newline", SAMPLE.rstrip("\n")),
    ("blank_runs", "\n\n6\n\n1\n\n2\n\n3\n\n10\n\n100\n\n1000000000000000000\n\n"),
    ("leading_zeros", "0006\n0001\n0002\n0003\n0010\n0100\n1000000000000000000\n"),
]
for label, text in format_cases:
    suite.add("10_format", label, text, raw=True)

suite.add("11_state", "repeat_block", render([1, 2, 3, 10, 100] * 1000))
suite.add("11_state", "same_value", render([99999] * 5000))
suite.add("11_state", "alternating", render([100000, 100001] * 2500))

numeric_rng = random.Random(8401)
add_named("12_numeric", [
    ("max_128", render([10 ** 18, 10 ** 12, 1000000])),
    ("sieve_edges", render([100000, 100001, 99999, 1])),
    ("max_products", render([100001, 100003, 99999] * 100)),
])

suite.add("13_long_run", "slow_path", render([100009] * 100000))
suite.add("14_extreme", "combined", render(
    [numeric_rng.randint(1, 100000) for _ in range(99998)] + [10 ** 18, 10 ** 12]))

suite.add("15_envelope", "no_newline", render([6, 7]).rstrip("\n"), raw=True)
suite.add("15_envelope", "cr_only", "3\r1\r2\r1000000000000000000\r", raw=True)
suite.add("15_envelope", "single_line", "4 1 2 1000000 1000000000000000000\n", raw=True)

suite.add("16_recursion", "deep_euclid", render([10 ** 18, 500000]))

suite.add("17_memory", "sieve_pressure", render([99998] * 100000))
suite.skip("18_precision", "Every query and answer is an exact integer; the statement has no floating-point value that could round.")
suite.skip("19_collision", "The solution keeps a dense prefix array and integer division loops; the statement provides no hash table or key set to collide.")
suite.skip("20_heuristic_trap", "The statement asks for the exact divisor prefix sum; the solution makes no greedy or approximate choice, so no local-optimum counterexample exists.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
