#!/usr/bin/env python3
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

MAX_FACTORIAL = 110
QUERY_LIMIT = 10 ** 18


def primes_up_to(limit):
    sieve = [True] * (limit + 1)
    sieve[0] = sieve[1] = False
    for candidate in range(2, int(limit ** 0.5) + 1):
        if sieve[candidate]:
            for multiple in range(candidate * candidate, limit + 1, candidate):
                sieve[multiple] = False
    return [value for value, flag in enumerate(sieve) if flag]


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


def build_answers():
    answers = {}
    for index in range(1, MAX_FACTORIAL + 1):
        answers.setdefault(divisor_count_of_factorial(index), index)
    return answers


ANSWERS = build_answers()
VALID = sorted(value for value in ANSWERS if value <= QUERY_LIMIT)
LARGEST_VALID = VALID[-1]


def oracle(text):
    tokens = text.split()
    case_count = int(tokens[0])
    answers = []
    for token in tokens[1:case_count + 1]:
        answers.append(str(ANSWERS.get(int(token), "nai")) + "\n")
    return "".join(answers)


def input_text(values):
    return str(len(values)) + "\n" + "\n".join(str(value) for value in values) + "\n"


def brute_divisor_count(value):
    count = 0
    divisor = 1
    while divisor * divisor <= value:
        if value % divisor == 0:
            count += 1 if divisor * divisor == value else 2
        divisor += 1
    return count


assert oracle(input_text([1, 2, 3, 4, 5])) == "1\n2\nnai\n3\nnai\n"
assert ANSWERS[1] == 1 and ANSWERS[2] == 2 and ANSWERS[4] == 3 and ANSWERS[8] == 4
assert ANSWERS[41040] == 20
assert ANSWERS[LARGEST_VALID] == 108
for small_index in range(1, 9):
    assert ANSWERS[brute_divisor_count(math.factorial(small_index))] == small_index


def random_block(rng, count):
    values = []
    for _ in range(count):
        choice = rng.random()
        if choice < 0.3:
            values.append(rng.choice(VALID))
        elif choice < 0.55:
            values.append(rng.randint(0, 10 ** 6))
        elif choice < 0.8:
            values.append(rng.randint(0, QUERY_LIMIT))
        else:
            values.append(rng.randint(QUERY_LIMIT - 1000000, QUERY_LIMIT))
    return input_text(values)


def exhaustive_blocks():
    for start in range(0, 100000, 25000):
        values = list(range(start, start + 25000))
        yield f"n{start:06d}", input_text(values)


def adversarial_heavy():
    rng = random.Random(20261203)
    top = [value for value in VALID if value >= 10 ** 17]
    values = []
    for index in range(100000):
        if index % 3:
            base = top[index % len(top)]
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


suite = Suite("IAPCR2D", oracle, ROOT)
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
    input_text([10 ** 18 - 1, 10 ** 18]),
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
    ("heavy_19digit", adversarial_heavy(), "20261203"),
    ("near_miss", adversarial_near_miss(), "20261204"),
    ("prefix", adversarial_prefix(), "20261205"),
])
suite.random_cases(random_block, seeds=16, per_seed=120)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "descending_19digit",
          input_text([QUERY_LIMIT - index * 7919 for index in range(100000)]))
suite.add("09_max_output", "max_lines",
          input_text([LARGEST_VALID if index % 2 == 0 else QUERY_LIMIT - 1
                      for index in range(100000)]))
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

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
