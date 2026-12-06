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
from sympy import prevprime

MAX_PRIME_LIMIT = 4 * 10 ** 18
PRIME_LIMIT = MAX_PRIME_LIMIT - 1
PRIMES = [int(prevprime(PRIME_LIMIT - index * 10 ** 6)) for index in range(400)]
SMALL_PRIMES = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61,
                67, 71, 73, 79, 83, 89, 97, 101, 211, 307, 401, 503, 1009, 10007,
                999983, 1000000007, 1000000009, 999999999989]


def case_text(pairs):
    return f"{len(pairs)}\n" + "".join(f"{limit} {prime}\n" for limit, prime in pairs)


def answer_for(limit, prime):
    if limit >= prime:
        return 0
    distance = prime - 1 - limit
    if distance > 200000:
        raise ValueError(f"distance {distance} is outside the statement bound")
    if limit < distance:
        result = 1
        for number in range(1, limit + 1):
            result = result * number % prime
        return result
    residue = math.factorial(distance) % prime
    inverse = pow(residue, prime - 2, prime)
    if distance % 2 == 0:
        return (-inverse) % prime
    return inverse


def brute(limit, prime):
    result = 1
    for number in range(1, limit + 1):
        result = result * number % prime
    return result


def oracle(text):
    tokens = [int(value) for value in text.split()]
    count = tokens[0]
    answers = []
    position = 1
    for _ in range(count):
        limit = tokens[position]
        prime = tokens[position + 1]
        position += 2
        answers.append(str(answer_for(limit, prime)))
    return "\n".join(answers) + "\n"


SAMPLE = """3
2 5
5 11
21 71
"""
SAMPLE_OUT = """2
10
6
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert answer_for(2, 5) == 2
assert answer_for(5, 11) == 10
assert answer_for(21, 71) == 6
assert answer_for(5, 5) == 0
assert answer_for(4, 5) == 4
for prime in (2, 3, 5, 7, 11, 13, 43, 101):
    for limit in range(1, prime + 3):
        assert answer_for(limit, prime) == brute(limit, prime)

suite = Suite("BORING", oracle, ROOT, level=2,
              max_input_bytes=400000, max_output_bytes=200000)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    case_text([(1, 2)]),
    case_text([(1, 3)]),
    case_text([(2, 3)]),
    case_text([(1, 5), (2, 5), (3, 5), (4, 5)]),
    case_text([(5, 5), (6, 5)]),
    case_text([(1, 2), (1, 3), (2, 3)]),
    case_text([(PRIMES[0] - 1, PRIMES[0])]),
    case_text([(PRIMES[0] - 2, PRIMES[0])]),
])
suite.add_many("03_boundary", [
    case_text([(1, 2), (2, 2), (3, 2)]),
    case_text([(1, 3), (2, 3), (3, 3), (4, 3)]),
    case_text([(PRIMES[0] - 10000, PRIMES[0])]),
    case_text([(PRIMES[1] - 1, PRIMES[1]), (PRIMES[1], PRIMES[1]), (PRIMES[1] + 1, PRIMES[1])]),
    case_text([(PRIMES[2] - 1, PRIMES[2])]),
    case_text([(PRIMES[2] - 10000, PRIMES[2])]),
    case_text([(PRIMES[2], PRIMES[2])]),
    case_text([(PRIMES[2] + 1, PRIMES[2])]),
    case_text([(1, 2), (1, 3), (2, 3), (1, 5), (4, 5), (5, 5)]),
])
suite.add_many("04_structured", [
    case_text([(prime - 1 - distance, prime) for prime in SMALL_PRIMES[:8] for distance in (0, 1, 2)]),
    case_text([(prime - 1 - distance, prime) for prime in PRIMES[:8] for distance in (0, 1, 9998, 9999)]),
    case_text([(index + 1, 101) for index in range(100)]),
    case_text([(100 - index, 101) for index in range(100)]),
    case_text([(50, 101)] * 50),
    case_text([(1, prime) for prime in SMALL_PRIMES[:26]]),
    case_text([(prime - 1, prime) for prime in SMALL_PRIMES[:26]]),
])
suite.add_many("05_adversarial", [
    case_text([(PRIMES[9] - 1 - 9999, PRIMES[9])]),
    case_text([(PRIMES[1] - 1 - 9999, PRIMES[1]), (PRIMES[2] - 1 - 9999, PRIMES[2])]),
    case_text([(PRIMES[index] - 1 - 9999, PRIMES[index]) for index in range(20)]),
    case_text([(int(prevprime(10 ** 18 + 10000)) - 1 - 9999, int(prevprime(10 ** 18 + 10000)))]),
    case_text([(PRIMES[index] - 1 - (index % 10000), PRIMES[index]) for index in range(100)]),
])


def random_block(rng, per_seed):
    pairs = []
    for _ in range(per_seed):
        prime = rng.choice(SMALL_PRIMES + PRIMES[:150])
        distance = rng.randint(0, min(9999, prime - 2))
        pairs.append((prime - 1 - distance, prime))
    return case_text(pairs)


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_cases():
    for prime in (103, 107, 109):
        for limit in range(1, prime + 4):
            yield f"p{prime}_n{limit}", case_text([(limit, prime)])


suite.exhaustive_cases(exhaustive_cases)

max_pairs = [(PRIMES[index % len(PRIMES)] - 1 - (index * 997) % 10000, PRIMES[index % len(PRIMES)])
             for index in range(9999)]
suite.add("08_max_input", "max_lines", case_text(max_pairs))
long_pairs = [(PRIMES[(index * 37) % len(PRIMES)] - 1 - (index * 7919) % 10000,
               PRIMES[(index * 37) % len(PRIMES)]) for index in range(9999)]
suite.add("09_max_output", "long_answers", case_text(long_pairs))
suite.add_many("10_format", [
    "3\r\n2 5\r\n5 11\r\n21 71\r\n",
    "  3 \n 2  5 \n5  11\n21 71\n",
    "3\n2\t5\n5\t11\n21\t71\n",
    "3\n\n2 5\n\n5 11\n21 71\n",
    "2\n2 5\n5 11",
])
suite.add_many("11_state", [
    case_text([(PRIMES[3] - 1 - 9999, PRIMES[3])] * 100),
    case_text([(PRIMES[4] - 1 - distance, PRIMES[4]) for distance in (0, 1, 2, 3, 4)] * 40),
    case_text([(SMALL_PRIMES[index % len(SMALL_PRIMES)] - 1,
                SMALL_PRIMES[index % len(SMALL_PRIMES)]) for index in range(200)]),
])
suite.add_many("12_numeric", [
    case_text([(1, 2), (1, 3), (2, 3), (3, 3), (4, 3)]),
    case_text([(PRIMES[5] - 1, PRIMES[5]), (PRIMES[5] - 2, PRIMES[5])]),
    case_text([(PRIMES[6] - 1, PRIMES[6]), (PRIMES[6] - 2, PRIMES[6])]),
    case_text([(PRIMES[7] - 1, PRIMES[7]), (PRIMES[7] - 9999, PRIMES[7])]),
    case_text([(PRIMES[8] - 1, PRIMES[8])]),
])
long_run = [(PRIMES[(index + 200) % len(PRIMES)] - 1 - 9999,
             PRIMES[(index + 200) % len(PRIMES)]) for index in range(9999)]
suite.add("13_long_run", "max_work", case_text(long_run))
extreme = [(PRIMES[(index * 13 + 7) % len(PRIMES)] - 1 - (9999 - index % 10),
            PRIMES[(index * 13 + 7) % len(PRIMES)]) for index in range(9999)]
suite.add("14_extreme", "max_combined", case_text(extreme))
suite.add("15_envelope", "no_newline", "2\n2 5\n5 11", raw=True)
suite.add("15_envelope", "tabs", "2\t\n2\t5\t\n5\t11\n", raw=True)
suite.add("15_envelope", "blank_lines", "\n\n2\n\n2 5\n\n5 11\n\n", raw=True)
suite.add("15_envelope", "leading_zeros", "2\n0002 0005\n0005 0011\n", raw=True)
suite.add("17_memory", "max_input_reversed", case_text(list(reversed(max_pairs))))
suite.skip("16_recursion", "The Wilson-theorem reduction is an iterative loop over the short factorial tail; the statement has no recursion.")
suite.skip("18_precision", "All values are integers below 4e18 and the program uses exact modular arithmetic.")
suite.skip("19_collision", "The input is plain integers and the program uses no hash container or adversary-chosen keys.")
suite.skip("20_heuristic_trap", "Wilson's theorem gives an exact closed form, so the program makes no greedy or approximate choice.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
