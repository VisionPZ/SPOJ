#!/usr/bin/env python3
import random
import sys
from pathlib import Path

from sympy import factorint

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

CODE = "FIBFACT"
SAMPLE = "2\n3\n8\n"
TABLE_MAX = 119
LEGAL_MAX = 118
WORD_LIMIT = 1 << 64

fib = [0, 1]
for _ in range(2, TABLE_MAX + 1):
    fib.append(fib[-1] + fib[-2])

primitive_part = [0] * (TABLE_MAX + 1)
for n in range(1, TABLE_MAX + 1):
    value = fib[n]
    for divisor in range(1, n):
        if n % divisor == 0:
            value //= primitive_part[divisor]
    primitive_part[n] = value

cache = {}


def rank_of_apparition(prime, n):
    for divisor in range(1, n + 1):
        if n % divisor == 0 and fib[divisor] % prime == 0:
            return divisor
    return n


def smallest_primitive_prime(n):
    if n in cache:
        return cache[n]
    answer = None
    if n == 5:
        answer = 5
    else:
        for prime in sorted(factorint(primitive_part[n])):
            if rank_of_apparition(prime, n) == n:
                answer = int(prime)
                break
    cache[n] = answer
    return answer


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    lines = []
    for index in range(count):
        answer = smallest_primitive_prime(int(tokens[1 + index]))
        lines.append("IMPOSSIBLE" if answer is None else str(answer))
    return "\n".join(lines) + "\n"


def case(values):
    return f"{len(values)}\n" + "\n".join(map(str, values)) + "\n"


def random_block(rng, per_seed):
    generated = []
    favorites = [3, 4, 5, 6, 12, 43, 47, 65, 73, 83, 93, 101, 107, 109, 111, 118]
    for _ in range(per_seed):
        roll = rng.random()
        if roll < 0.55:
            generated.append(rng.randint(3, LEGAL_MAX))
        elif roll < 0.8:
            generated.append(rng.randint(3, 24))
        else:
            generated.append(rng.choice(favorites))
    return case(rng.sample(generated, 20))


def exhaustive_blocks():
    values = list(range(3, LEGAL_MAX + 1))
    for start in range(0, len(values), 20):
        yield f"c{start:03d}", case(values[start:start + 20])


assert oracle(SAMPLE) == "2\n7\n"
assert smallest_primitive_prime(83) == 99194853094755497
assert smallest_primitive_prime(6) is None
assert smallest_primitive_prime(12) is None
assert smallest_primitive_prime(119) > WORD_LIMIT

suite = Suite(CODE, oracle, ROOT, level=2,
              max_input_bytes=82, max_output_bytes=360)

suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    case([3]),
    case([4]),
    case([5]),
    case([3, 3, 3]),
    case([6, 12]),
])

suite.add_many("03_boundary", [
    case([3, 4]),
    case([117, 118]),
    case([118]),
    case([5, 6]),
    case([116, 117, 118]),
])

suite.add_many("04_structured", [
    case(sorted([83, 3, 118, 5, 47, 12, 109])),
    case(sorted([83, 3, 118, 5, 47, 12, 109], reverse=True)),
    case([7] * 20),
    case([3, 3, 4, 4, 5, 5, 6, 6]),
    case([3, 118] * 10),
    case(list(range(50, 70))),
])

suite.add_many("05_adversarial", [
    case([101] * 20),
    case([107] * 20),
    case([83, 118] * 10),
    case([64] * 20),
    case([96, 105, 108, 112] * 5),
])

suite.random_cases(random_block, seeds=32, per_seed=200)

suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "twenty_three_digit",
          case([118, 117, 116, 115, 114, 113, 112, 111, 110, 109,
                108, 107, 106, 105, 104, 103, 102, 101, 100, 99]))
suite.add("09_max_output", "twenty_largest_answer", case([83] * 20))

suite.add_many("10_format", [
    " 2 \n 3 \n 8 \n",
    "3\r\n4\r\n5\r\n6\r\n",
    "2\n\n3\n\n8\n\n",
    "2\t3\t8\n",
    "\n\n2\n3\n8\n",
])

suite.add_many("11_state", [
    case([17] * 20),
    case([17, 17, 18, 18] * 5),
    case([3, 4, 5] * 6 + [3, 4]),
])

suite.add_many("12_numeric", [
    case([118, 83, 111, 93, 65, 47, 43]),
    case([118, 117, 116, 115, 114]),
    case([83, 83, 111, 111, 118, 118]),
])

suite.add_many("13_long_run", [
    case([118] * 20),
    case([109] * 20),
])

suite.add("14_extreme", "combined_hardest",
          case([83, 109, 101, 107, 118, 111, 93, 65, 47, 43,
                105, 106, 112, 98, 94, 82, 76, 75, 74, 73]))

suite.add("15_envelope", "no_trailing_newline", "2\n3\n8", raw=True)
suite.add("15_envelope", "leading_zeros", "2\n003\n00118\n")
suite.add("15_envelope", "crlf", "2\r\n3\r\n8\r\n", raw=True)
suite.add("15_envelope", "trailing_spaces", "2  \n3  \n8  \n", raw=True)
suite.add("15_envelope", "zero_padded_token", "1\n" + "0" * 40 + "118\n")
suite.add("15_envelope", "blank_separators", "2\n\n\n3\n\n\n8\n", raw=True)

suite.skip("16_recursion",
           "the factor search recurses once per prime factor of the primitive part, at most four levels for n <= 118")
suite.skip("17_memory",
           "the largest allocation is the fixed 119-entry Fibonacci and cyclotomic table; n never grows it")
suite.skip("18_precision",
           "the solution uses exact Python integers only; the statement has no floating-point values")
suite.skip("19_collision",
           "the solution uses lists and integer arithmetic; there is no hash container to collide")
suite.skip("20_heuristic_trap",
           "the Fermat pre-check is the only heuristic, and every legal n from 3 to 118 is enumerated against the exact oracle")

report = suite.write()
print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")
