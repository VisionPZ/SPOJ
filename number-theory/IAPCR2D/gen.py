#!/usr/bin/env python3
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
for ancestor in ROOT.parents:
    tools_dir = ancestor / "skills" / "spoj" / "tools"
    if (tools_dir / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(tools_dir))
        break
from spoj_hardcases import Suite

MAX_FACTORIAL = 110
QUERY_LIMIT = 10 ** 18
MAX_INPUT_BYTES = 2_000_007
MAX_OUTPUT_BYTES = 400_000


def primes_up_to(limit):
    flags = [True] * (limit + 1)
    flags[0] = flags[1] = False
    for candidate in range(2, int(limit ** 0.5) + 1):
        if flags[candidate]:
            for multiple in range(candidate * candidate, limit + 1, candidate):
                flags[multiple] = False
    return [value for value, flag in enumerate(flags) if flag]


PRIMES = primes_up_to(MAX_FACTORIAL)


def divisor_count_of_factorial(index):
    total = 1
    for prime in PRIMES:
        if prime > index:
            break
        exponent = 0
        power = prime
        while power <= index:
            exponent += index // power
            power *= prime
        total *= exponent + 1
    return total


def incremental_factorial_counts(limit):
    counts = [1] * (limit + 1)
    exponents = [0] * (limit + 1)
    for index in range(2, limit + 1):
        remaining = index
        value = counts[index - 1]
        while remaining > 1:
            prime = 0
            divisor = 2
            while divisor * divisor <= remaining:
                if remaining % divisor == 0:
                    prime = divisor
                    break
                divisor += 1
            if prime == 0:
                prime = remaining
            added = 0
            while remaining % prime == 0:
                remaining //= prime
                added += 1
            old_exponent = exponents[prime]
            new_exponent = old_exponent + added
            value = value // (old_exponent + 1) * (new_exponent + 1)
            exponents[prime] = new_exponent
        counts[index] = value
    return counts


def build_answers():
    answers = {}
    for index in range(1, MAX_FACTORIAL + 1):
        answers.setdefault(divisor_count_of_factorial(index), index)
    return answers


def brute_divisor_count(value):
    count = 0
    divisor = 1
    while divisor * divisor <= value:
        if value % divisor == 0:
            count += 1 if divisor * divisor == value else 2
        divisor += 1
    return count


ANSWERS = build_answers()
VALID = sorted(value for value in ANSWERS if value <= QUERY_LIMIT)
LARGEST_VALID = VALID[-1]

assert ANSWERS[1] == 1 and ANSWERS[2] == 2 and ANSWERS[4] == 3 and ANSWERS[8] == 4
assert ANSWERS[41040] == 20 and ANSWERS[LARGEST_VALID] == 108
assert LARGEST_VALID <= QUERY_LIMIT < divisor_count_of_factorial(109)
assert len(VALID) == 108
incremental = incremental_factorial_counts(MAX_FACTORIAL)
assert incremental[1] == 1
for index in range(2, MAX_FACTORIAL + 1):
    assert incremental[index] == divisor_count_of_factorial(index)
    assert incremental[index] > incremental[index - 1]
for small_index in range(1, 11):
    assert ANSWERS[brute_divisor_count(math.factorial(small_index))] == small_index


def oracle(text):
    tokens = text.split()
    case_count = int(tokens[0])
    answers = []
    for token in tokens[1:case_count + 1]:
        answers.append(str(ANSWERS.get(int(token), "nai")) + "\n")
    return "".join(answers)


def input_text(values):
    return str(len(values)) + "\n" + "\n".join(str(value) for value in values) + "\n"


def random_block(rng, count):
    values = []
    for _ in range(count):
        choice = rng.random()
        if choice < 0.3:
            values.append(rng.choice(VALID))
        elif choice < 0.5:
            values.append(max(0, rng.choice(VALID) + rng.choice([-2, -1, 1, 2])))
        elif choice < 0.7:
            values.append(rng.randint(0, 10 ** 6))
        elif choice < 0.9:
            values.append(rng.randint(0, QUERY_LIMIT))
        else:
            values.append(rng.randint(QUERY_LIMIT - 1000000, QUERY_LIMIT))
    return input_text(values)


def exhaustive_blocks():
    for start in range(0, 100000, 25000):
        yield f"n{start:06d}", input_text(list(range(start, start + 25000)))


def adversarial_gap_heavy():
    rng = random.Random(20261203)
    upper = [value for value in VALID if value >= 10 ** 17]
    values = []
    for index in range(100000):
        if index % 3 == 0:
            base = upper[index % len(upper)]
            values.append(base + (index % 7) - 3)
        else:
            values.append(rng.randint(10 ** 17, QUERY_LIMIT))
    return input_text(values)


def adversarial_near_miss():
    values = []
    for value in VALID[-40:]:
        values.extend([value - 1, value + 1, value - 1000, value + 1000])
    return input_text(values)


def adversarial_prefix():
    values = []
    for value in VALID[-20:]:
        text = str(value)
        for cut in range(10, len(text)):
            values.append(int(text[:cut] + "0" * (len(text) - cut)))
    return input_text(values)


def adversarial_gap_walk():
    return input_text([value + 1 for value in VALID])


assert oracle(input_text([1, 2, 3, 4, 5])) == "1\n2\nnai\n3\nnai\n"
assert oracle(input_text([0])) == "nai\n"

suite = Suite("IAPCR2D", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES, max_output_bytes=MAX_OUTPUT_BYTES)
suite.sample("""5
1
2
3
4
5
""")
suite.add_many("02_tiny", [
    input_text([0]),
    input_text([1]),
    input_text([2]),
    input_text([3]),
    input_text([4]),
    input_text([5]),
    input_text([0, 1, 2, 3, 4]),
    input_text([8, 9]),
])
suite.add_many("03_boundary", [
    input_text([0, 1, QUERY_LIMIT - 1, QUERY_LIMIT]),
    input_text([LARGEST_VALID, LARGEST_VALID - 1, LARGEST_VALID + 1]),
    input_text([VALID[0], VALID[1], VALID[2], VALID[-2], VALID[-1]]),
    input_text([QUERY_LIMIT - 1, QUERY_LIMIT]),
    input_text([0, 1] * 50000),
])
suite.add_many("04_structured", [
    input_text(VALID),
    input_text(list(reversed(VALID))),
    input_text([LARGEST_VALID] * 200),
    input_text([value for value in VALID for _ in range(2)]),
    input_text([value if index % 2 == 0 else value + 1
                for index, value in enumerate(VALID)]),
    input_text(list(range(0, 1000))),
])
suite.add_many("05_adversarial", [
    ("gap_heavy", adversarial_gap_heavy(), "20261203"),
    ("near_miss", adversarial_near_miss(), "20261204"),
    ("prefix", adversarial_prefix(), "20261205"),
    ("gap_walk", adversarial_gap_walk(), "20261206"),
])
suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ascending_19_digit",
          input_text([QUERY_LIMIT + index for index in range(100000)]))
suite.add("09_max_output", "max_lines",
          input_text([0] * 100000))
suite.add_many("10_format", [
    "5\r\n1\r\n2\r\n3\r\n4\r\n5\r\n",
    "5\n 1 \n 2 \n 3 \n 4 \n 5 \n",
    "5\n1\n2\n4\n8\n16",
])
suite.add_many("11_state", [
    input_text([1, 2, 3, 4, 5] * 20000),
    input_text([0, LARGEST_VALID] * 50000),
    input_text(([1, 2, 3, 4, 5, 0, LARGEST_VALID] * 14286)[:100000]),
])
suite.add_many("12_numeric", [
    input_text([QUERY_LIMIT, QUERY_LIMIT - 1, 2, 1, 0]),
    input_text([LARGEST_VALID, LARGEST_VALID + 1, VALID[-2], VALID[-2] + 1]),
    input_text([QUERY_LIMIT] * 1000 + [0] * 1000),
])
suite.add("13_long_run", "largest_valid_repeated",
          input_text([LARGEST_VALID] * 100000))
suite.add("14_extreme", "descending_19_digit",
          input_text([QUERY_LIMIT + 99999 - index for index in range(100000)]))
suite.add_many("15_envelope", [
    "7\r\n0001\r\n\t2\r\n3 \r\n0000000000000000000004\n5\r\n0\r\n798687560466432000",
    str(len(VALID) * 5) + "\t" + "\t".join(str(value) for value in VALID * 5) + "   \n",
])
suite.skip("16_recursion", "statement has no recursive shape; every query is an independent table lookup")
suite.add("17_memory", "wide_table_no_match",
          input_text([2 * QUERY_LIMIT + index for index in range(100000)]))
suite.add("18_precision", "long_18_digit_counts",
          input_text(list(range(LARGEST_VALID - 500, LARGEST_VALID + 500))
                     + [10 ** 17 - 1, 10 ** 17, 10 ** 17 + 1, 999999999999999999]))
suite.add("19_collision", "clustered_valid_counts",
          input_text(VALID * 9 + [value - 1 for value in VALID]))
suite.add("20_heuristic_trap", "gap_after_largest",
          input_text([LARGEST_VALID + 1, LARGEST_VALID - 1,
                      divisor_count_of_factorial(107) + 1,
                      QUERY_LIMIT, QUERY_LIMIT - 1, 123456789012345678]))

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
