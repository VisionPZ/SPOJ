#!/usr/bin/env python3
import random
import sys
from functools import lru_cache
from math import gcd
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MAX_T = 100000
MAX_AB = 10000
MAX_N = 1000000000


@lru_cache(maxsize=1 << 17)
def period_answer(divisor_a, divisor_b, target):
    period = divisor_a // gcd(divisor_a, divisor_b) * divisor_b
    first_period = sorted(set(range(divisor_a, period + 1, divisor_a)) |
                          set(range(divisor_b, period + 1, divisor_b)))
    blocks, offset = divmod(target - 1, len(first_period))
    return blocks * period + first_period[offset]


def oracle(text):
    tokens = [int(token) for token in text.split()]
    if not tokens:
        return ""
    case_count = tokens[0]
    cursor = 1
    divisors = [1, 1, 1]
    answers = []
    for _ in range(case_count):
        for slot in range(3):
            if cursor < len(tokens):
                divisors[slot] = tokens[cursor]
                cursor += 1
        answers.append(str(period_answer(divisors[0], divisors[1], divisors[2])))
    return "\n".join(answers) + "\n"


def brute(divisor_a, divisor_b, target):
    found = 0
    value = 0
    while found < target:
        value += 1
        if value % divisor_a == 0 or value % divisor_b == 0:
            found += 1
    return value


def case_block(triples):
    return str(len(triples)) + "\n" + "".join(
        f"{divisor_a} {divisor_b} {target}\n"
        for divisor_a, divisor_b, target in triples)


def truncated_block(triples, case_count):
    return str(case_count) + "\n" + "".join(
        f"{divisor_a} {divisor_b} {target}\n"
        for divisor_a, divisor_b, target in triples)


assert oracle("1\n2 3 10\n") == "15\n"
assert oracle("1\n2 2 5\n") == "10\n"
assert oracle("1\n4 6 8\n") == "24\n"
assert oracle("3\n2 3 10\n4 5 8\n") == "15\n20\n20\n"
assert period_answer(1, 1, MAX_N) == MAX_N
assert period_answer(10000, 10000, MAX_N) == 10000000000000
assert brute(2, 4, 5) == 10
assert brute(9, 10, 7) == 36
assert period_answer(9, 10, 7) == 36

suite = Suite("THREENUMBERS", oracle, ROOT)
suite.sample("1\n2 3 10\n")
suite.add_many("02_tiny", [
    case_block([(1, 1, 1)]),
    case_block([(1, 1, 2), (1, 2, 1), (2, 1, 1), (2, 2, 1)]),
    case_block([(1, MAX_AB, 1), (MAX_AB, 1, 1), (MAX_AB, MAX_AB, 1)]),
    case_block([(1, 1, MAX_N)]),
    case_block([(2, 2, MAX_N)]),
    case_block([(2, 4, 5), (4, 2, 5), (3, 9, 9)]),
])
suite.add_many("03_boundary", [
    case_block([(1, 1, 1), (1, 1, MAX_N)]),
    case_block([(MAX_AB, MAX_AB, 1), (MAX_AB, MAX_AB, MAX_N)]),
    case_block([(MAX_AB, 1, MAX_N), (1, MAX_AB, MAX_N)]),
    case_block([(MAX_AB - 1, MAX_AB, MAX_N), (MAX_AB, MAX_AB - 1, MAX_N)]),
    case_block([(2, MAX_AB, MAX_N), (MAX_AB, MAX_AB - 2, MAX_N)]),
    case_block([(MAX_AB, MAX_AB - 1, 1), (MAX_AB - 1, MAX_AB, 1),
                (MAX_AB, MAX_AB, 2)]),
    case_block([(1, MAX_AB - 1, MAX_N), (MAX_AB - 1, 1, MAX_N)]),
])
suite.add_many("04_structured", [
    case_block([(7, 7, target) for target in
                (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 1000, MAX_N)]),
    case_block([(3, 9999, MAX_N), (9999, 3, MAX_N), (4, MAX_AB, MAX_N),
                (MAX_AB, 4, MAX_N), (2, MAX_AB, MAX_N), (MAX_AB, 2, MAX_N)]),
    case_block([(9999, MAX_AB, MAX_N), (MAX_AB, 9999, MAX_N),
                (9997, 9999, MAX_N), (9998, MAX_AB, MAX_N)]),
    case_block([(5, 7, 100)] * 10),
    case_block([(2, 3, 10), (3, 2, 10)] * 6),
    case_block([(2, 3, target) for target in range(1, 21)]),
    case_block([(9999, MAX_AB, target) for target in
                (1, 2, 5, 10, 100, 1000, 10 ** 6, MAX_N)]),
    case_block([(i, i + 1, MAX_N) for i in range(2, 12)]),
    case_block([(i, i + 1, MAX_N) for i in range(11, 1, -1)]),
])
suite.add_many("05_adversarial", [
    truncated_block([(2, 3, 10)], 2),
    truncated_block([(2, 3, 10)], 4),
    truncated_block([(4, 6, 8), (9999, MAX_AB, MAX_N)], 5),
    truncated_block([(1, 1, MAX_N)], 3),
    truncated_block([(7, 7, 7)] * 99, 100),
    case_block([(9999, MAX_AB, MAX_N)] * 200),
    truncated_block([(1 + i % 9, 2 + i % 8, 1 + (i * 37) % 1000)
                     for i in range(9999)], 10000),
    truncated_block([(1 + i % 11, 2 + i % 7, 1 + (i * 53) % 100000)
                     for i in range(99999)], 100000),
])


def random_block(rng, count):
    triples = []
    for _ in range(count):
        mode = rng.randrange(5)
        if mode == 0:
            divisor_a = rng.randint(1, MAX_AB)
            divisor_b = rng.randint(1, MAX_AB)
            target = rng.randint(1, MAX_N)
        elif mode == 1:
            divisor_a = rng.randint(1, 20)
            divisor_b = rng.randint(1, 20)
            target = rng.randint(1, MAX_N)
        elif mode == 2:
            divisor_a = rng.randint(1, 20)
            divisor_b = rng.randint(1, 20)
            target = rng.randint(1, 100)
        elif mode == 3:
            divisor_a = rng.randint(2, 12)
            divisor_b = divisor_a * rng.randint(1, 12)
            target = rng.randint(1, MAX_N)
        else:
            divisor_a = rng.randint(9000, MAX_AB)
            divisor_b = rng.randint(9000, MAX_AB)
            target = rng.randint(MAX_N // 2, MAX_N)
        triples.append((divisor_a, divisor_b, target))
    return case_block(triples)


suite.random_cases(random_block, seeds=16, per_seed=60)


def exhaustive_blocks():
    triples = [(divisor_a, divisor_b, target)
               for divisor_a in range(1, 7)
               for divisor_b in range(1, 7)
               for target in range(1, 7)]
    for start in range(0, len(triples), 54):
        yield f"g{start // 54:02d}", case_block(triples[start:start + 54])


suite.exhaustive_cases(exhaustive_blocks)
max_pairs = [(MAX_AB - i % 64, MAX_AB - 1 - i % 64) for i in range(64)]
suite.add("08_max_input", "t100000",
          case_block([(max_pairs[i % 64][0], max_pairs[i % 64][1], MAX_N)
                      for i in range(MAX_T)]))
output_pool = [(MAX_AB, MAX_AB, MAX_N), (MAX_AB, MAX_AB, MAX_N),
               (MAX_AB, MAX_AB, MAX_N), (9999, 9999, MAX_N)]
suite.add("09_max_output", "t100000",
          case_block([output_pool[i % 4] for i in range(MAX_T)]))
suite.add_many("10_format", [
    "1\r\n2 3 10\r\n",
    "  1  \n   2   3    10   \n",
    "2\n2 3 10\n\n4 5 8\n",
    "3\r\n2 3 10\r\n4 5 8\r\n9 10 7\r\n",
    "1\n2    3\t10\n",
])
suite.add_many("11_state", [
    case_block([(2, 3, 10)] * 30),
    case_block([(2, 3, 10), (4, 5, 8)] * 15),
    case_block([(9999, MAX_AB, MAX_N)] * 20),
    case_block([(1, 1, MAX_N), (MAX_AB, MAX_AB, MAX_N), (2, 3, 10),
                (4, 5, 8)] * 10),
    truncated_block([(2, 3, 10)] * 10, 12),
])
suite.add_many("12_numeric", [
    case_block([(MAX_AB, MAX_AB, MAX_N), (9999, MAX_AB, MAX_N),
                (MAX_AB, 9999, MAX_N), (9999, 9999, MAX_N)]),
    case_block([(1, 1, MAX_N), (2, 2, MAX_N), (2, 4, MAX_N), (4, 2, MAX_N)]),
    case_block([(9999, MAX_AB, MAX_N - 1), (9998, 9999, MAX_N),
                (MAX_AB, MAX_AB, MAX_N - 1)]),
    case_block([(3, 9999, MAX_N), (9999, 3, MAX_N), (9997, MAX_AB, MAX_N)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
