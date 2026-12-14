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

MAX_N = 2147483647
SAMPLE = "3\n4\n5\n18\n36\n360\n2147483647\n"


def is_prime(value):
    if value < 2:
        return False
    for small in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if value % small == 0:
            return value == small
    reduced = value - 1
    twos = 0
    while reduced % 2 == 0:
        reduced //= 2
        twos += 1
    for base in (2, 3, 5, 7):
        current = pow(base, reduced, value)
        if current == 1 or current == value - 1:
            continue
        for _ in range(twos - 1):
            current = current * current % value
            if current == value - 1:
                break
        else:
            return False
    return True


def pollard(value):
    if value % 2 == 0:
        return 2
    rng = random.Random(value)
    while True:
        constant = rng.randrange(1, value)
        slow = rng.randrange(0, value)
        fast = slow
        divisor = 1
        while divisor == 1:
            slow = (slow * slow + constant) % value
            fast = (fast * fast + constant) % value
            fast = (fast * fast + constant) % value
            divisor = math.gcd(abs(slow - fast), value)
        if divisor != value:
            return divisor


def factor(value, factors):
    if value == 1:
        return
    if is_prime(value):
        factors.append(value)
        return
    divisor = pollard(value)
    factor(divisor, factors)
    factor(value // divisor, factors)


def totient(value):
    factors = []
    factor(value, factors)
    result = value
    for prime in set(factors):
        result -= result // prime
    return result


def brute_totient(value):
    return sum(1 for candidate in range(1, value + 1)
               if math.gcd(candidate, value) == 1)


SIEVE_LIMIT = 200000
sieve_phi = list(range(SIEVE_LIMIT + 1))
for prime in range(2, SIEVE_LIMIT + 1):
    if sieve_phi[prime] == prime:
        for multiple in range(prime, SIEVE_LIMIT + 1, prime):
            sieve_phi[multiple] -= sieve_phi[multiple] // prime
for check in range(1, 2001):
    assert totient(check) == brute_totient(check), check
for check in range(1, SIEVE_LIMIT + 1):
    assert totient(check) == sieve_phi[check], check

answer_cache = {}


def answer(value):
    if value not in answer_cache:
        answer_cache[value] = totient(value) // 2
    return answer_cache[value]


def oracle(text):
    return "".join(f"{answer(int(token))}\n" for token in text.split())


assert oracle(SAMPLE) == "1\n1\n2\n3\n6\n48\n1073741823\n"


def document(values):
    return "".join(f"{value}\n" for value in values)


generator = random.Random(20261214)
MAX_CASES = [generator.randint(3, MAX_N) for _ in range(5000)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([MAX_N] * 5000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("STARSBC", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([3]),
    document([4]),
    document([5]),
    document([6]),
    document([3, 4, 5]),
])
suite.add_many("03_boundary", [
    document([2147483646]),
    document([2147483644, 2147483645, 2147483646]),
    document([2147395600]),
    document([2147395601]),
    document([1073741824]),
    document([46340, 46341]),
])
suite.add_many("04_structured", [
    document(list(range(3, 103))),
    document(list(range(102, 2, -1))),
    document([97] * 100),
    document([101, 103, 107, 109, 113, 127, 131, 137, 139, 149]),
    document([4 if index % 2 else 3 for index in range(100)]),
    document([1000 + index % 7 for index in range(100)]),
])
suite.add_many("05_adversarial", [
    document([MAX_N] * 10),
    document([46337 * 46337]),
    document([46337 * 46327]),
    document([2147483629, 2147483587, 2147483579]),
    document([2 ** 30] * 5),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(2147000000, MAX_N) if index % 3 == 2
     else rng.randint(3, MAX_N) if index % 3 == 1
     else rng.randint(3, 1000) for index in range(count)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(3, 603))
    for index in range(0, len(values), 20):
        yield f"g{index:03d}", document(values[index:index + 20])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "random_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_largest", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 4 \n 5 \n",
    "3\r\n4\r\n5\r\n",
    "\n3\n\n4\n\n",
    "5\n5\n5\n",
])
suite.add_many("11_state", [
    document([18, 18, 18]),
    document([18, 36, 18, 36]),
])
suite.add_many("12_numeric", [
    document([MAX_N]),
    document([2147483645]),
    document([1073741823]),
    document([1073741825]),
])
suite.add("13_long_run", "largest_repeated", document([MAX_N] * 4999))
suite.add("14_extreme", "alternating_maxima",
          document([MAX_N if index % 2 == 0 else 2147483646
                    for index in range(5000)]))
suite.add("15_envelope", "no_final_newline", "3\n4\n5", raw=True)
suite.add("15_envelope", "tabs", "3\t4\t5\n")
suite.add("15_envelope", "leading_zeros", "0003\n000004\n")
suite.add("15_envelope", "trailing_spaces", "3 \n4 \n")
suite.add("15_envelope", "single_token", "2147483647", raw=True)
suite.skip("16_recursion", "the solution is a flat loop over primes, with no recursion")
suite.skip("17_memory", "N stays below 2^31, so the working set is a fixed 46 KB prime sieve")
suite.skip("18_precision", "all arithmetic is exact 64-bit integer totient math")
suite.skip("19_collision", "no hash container is used anywhere in the solution")
suite.skip("20_heuristic_trap", "the totient formula is exact, with no greedy or heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
