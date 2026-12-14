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

SAMPLE = "5 2\n3\n4\n\n7 2\n3\n4\n\n0 0\n"
MAX_PRIME = 2147483647


def is_prime(value):
    if value < 2:
        return False
    for small in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if value % small == 0:
            return value == small
    odd = value - 1
    shifts = 0
    while odd % 2 == 0:
        odd //= 2
        shifts += 1
    for base in (2, 3, 5, 7):
        witness = pow(base, odd, value)
        if witness == 1 or witness == value - 1:
            continue
        for _ in range(shifts - 1):
            witness = witness * witness % value
            if witness == value - 1:
                break
        else:
            return False
    return True


def prime_factors(value):
    factors = []
    divisor = 2
    while divisor * divisor <= value:
        if value % divisor == 0:
            factors.append(divisor)
            while value % divisor == 0:
                value //= divisor
        divisor += 1
    if value > 1:
        factors.append(value)
    return factors


def is_primitive_root(candidate, prime):
    candidate %= prime
    if candidate == 0:
        return False
    return all(pow(candidate, (prime - 1) // factor, prime) != 1
               for factor in prime_factors(prime - 1))


def multiplicative_order(candidate, prime):
    candidate %= prime
    if candidate == 0:
        return 0
    order = 1
    value = candidate
    while value != 1:
        value = value * candidate % prime
        order += 1
    return order


for prime in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53,
              59, 61, 67, 71, 73, 79, 83, 89, 97):
    for candidate in range(prime):
        assert is_primitive_root(candidate, prime) == (
            multiplicative_order(candidate, prime) == prime - 1), (prime, candidate)
assert is_prime(MAX_PRIME)
assert prime_factors(MAX_PRIME - 1) == [2, 3, 7, 11, 31, 151, 331]


def smallest_primitive_root(prime):
    for candidate in range(2, prime):
        if is_primitive_root(candidate, prime):
            return candidate
    return 0


def oracle(text):
    tokens = text.split()
    position = 0
    lines = []
    while position + 1 < len(tokens):
        prime = int(tokens[position])
        count = int(tokens[position + 1])
        position += 2
        if prime == 0 and count == 0:
            break
        for _ in range(count):
            candidate = int(tokens[position])
            position += 1
            lines.append("YES" if is_primitive_root(candidate, prime) else "NO")
    return "\n".join(lines) + ("\n" if lines else "")


assert oracle(SAMPLE) == "YES\nNO\nYES\nNO\n"


def document(cases):
    text = ""
    for prime, values in cases:
        text += f"{prime} {len(values)}\n"
        for value in values:
            text += f"{value}\n"
        text += "\n"
    return text + "0 0\n"


generator = random.Random(20261214)
MAX_INPUT = document([[MAX_PRIME, [MAX_PRIME - 1 - offset for offset in range(100)]]
                      for _ in range(60)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[3, [2] * 100] for _ in range(60)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_OUTPUT_EXPECTED) == 60 * 100 * len("YES\n")

suite = Suite("PROOT", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[2, [1]]]),
    document([[2, [0]]]),
    document([[3, [2]]]),
    document([[3, [1]]]),
    document([]),
])
suite.add_many("03_boundary", [
    document([[MAX_PRIME, [1]]]),
    document([[MAX_PRIME, [MAX_PRIME - 1]]]),
    document([[3, [2] * 100]]),
    document([[5, [4]]]),
    document([[2, [1, 0]]]),
])
suite.add_many("04_structured", [
    document([[17, list(range(17))]]),
    document([[17, list(range(16, -1, -1))]]),
    document([[17, [3] * 17]]),
    document([[17, [3, 3, 5, 5, 7, 7, 11, 11]]]),
    document([[17, [1, 16] * 8]]),
])
root = smallest_primitive_root(MAX_PRIME)
suite.add_many("05_adversarial", [
    document([[MAX_PRIME, [root, root * root % MAX_PRIME,
                           root * root * root % MAX_PRIME,
                           pow(root, 7, MAX_PRIME), pow(root, 11, MAX_PRIME),
                           pow(root, 31, MAX_PRIME), pow(root, 151, MAX_PRIME),
                           pow(root, 331, MAX_PRIME), 1, MAX_PRIME - 1]]]),
    document([[7, [3, 2, 4, 5, 6, 1]]]),
])


def random_prime(rng):
    while True:
        candidate = rng.randrange(2, MAX_PRIME + 1)
        if is_prime(candidate):
            return candidate


def random_block(rng, count):
    cases = []
    for _ in range(rng.randint(1, 4)):
        prime = random_prime(rng)
        values = [rng.randrange(0, prime) for _ in range(rng.randint(1, 100))]
        cases.append([prime, values])
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    pairs = []
    for prime in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43):
        for candidate in range(prime):
            pairs.append([prime, [candidate]])
    for index in range(0, len(pairs), 10):
        yield f"g{index:03d}", document(pairs[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "sixty_worst_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_yes", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 5  2 \n 3 \n 4 \n\n7 2\n3\n4\n\n0 0\n",
    "5 2\r\n3\r\n4\r\n\r\n7 2\r\n3\r\n4\r\n\r\n0 0\r\n",
    "05 02\n03\n04\n\n0 0\n",
    "\n\n5 2\n3\n4\n\n\n\n0 0\n\n",
])
suite.add_many("11_state", [
    document([[5, [2, 3]], [5, [2, 3]]]),
    document([[5, [2, 3]], [7, [3, 2, 5]]]),
    document([[7, [3]], [5, [3]], [3, [2]]]),
])
suite.add_many("12_numeric", [
    document([[MAX_PRIME, [0, 1, 2, MAX_PRIME - 2, MAX_PRIME - 1]]]),
    document([[2, [1, 0, 1]]]),
    document([[5, [4, 3, 2, 1, 0]]]),
])
long_run_rng = random.Random(424242)
LONG_RUN = document([[1000000007, [long_run_rng.randrange(1, 1000000007)
                                   for _ in range(100)]] for _ in range(60)])
suite.add("13_long_run", "sixty_full_cases", LONG_RUN)
suite.add("14_extreme", "combined_maxima", document([[MAX_PRIME, [
    MAX_PRIME - 1, MAX_PRIME - 2, 0, 1, 2, 3, 46340, 46341,
] + [MAX_PRIME - 3 - offset for offset in range(92)]]]))
suite.add("15_envelope", "no_final_newline", "5 2\n3\n4\n\n0 0", raw=True)
suite.add("15_envelope", "tabs", "5\t2\n3\n4\n\n0\t0\n", raw=True)
suite.add("15_envelope", "trailing_spaces", "5 2 \n3 \n4 \n\n0 0 \n", raw=True)
suite.skip("16_recursion", "there is no recursion; trial division is a bounded loop of at most 46341 steps")
suite.skip("17_memory", "the solution stores at most ten prime factors, far below any memory limit")
suite.add("18_precision", "product_boundary", document([[MAX_PRIME, [
    2, 3, 5, 7, 11, 46340, 46341, MAX_PRIME - 1, MAX_PRIME - 2]]]))
suite.skip("19_collision", "no hashing or keyed containers are used, so collisions cannot occur")
suite.add("20_heuristic_trap", "partial_factor_checks", document([[31, [
    3, 9, 27, 26, 11, 12, 13, 17, 21, 22, 24]]]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
